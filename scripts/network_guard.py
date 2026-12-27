#!/usr/bin/env python3
"""network_guard.py - block non-loopback network calls around offline QA/render code.

Clean-room implementation; ideas only, no code copied:
  * T7 (research/2026-12-25-tool-review/T7-openmontage.md): OpenMontage's
    tests/conftest.py pattern of monkey-patching socket connect during tests
    so a run cannot silently phone home or spend money.  OpenMontage is
    AGPL-3.0; this module is written from scratch for Filmcraft.
  * T12 (research/2026-12-25-tool-review/T12-rea-video.md): VLM / model
    download / paid-service egress is rejected for Film 003, so offline QA
    should be able to prove no non-loopback connection was attempted.

Public API (importable):
    from network_guard import network_guard, NetworkBlockedError

    with network_guard() as guard:
        ...  # local code; 127.0.0.1 / ::1 / localhost allowed
    print(guard.blocked_count, guard.attempts)

Inside the context:
  * socket.socket.connect / connect_ex / sendto,
    socket.create_connection and socket.getaddrinfo (for non-local hostnames)
    are patched.  Any non-loopback target raises NetworkBlockedError
    (a PermissionError subclass) BEFORE the OS sees the address.
  * loopback (127.0.0.0/8, ::1, "localhost") is allowed when allow_loopback=True.
  * bind/listen/accept are not patched, so local test servers still work.
  * the patches are process-wide while the context is active (not per-thread)
    and are always restored on exit, including on exceptions; nested guards
    restore in LIFO order.

CLI self-test:
    python network_guard.py --selftest      (or just: python network_guard.py)
Runs allow-loopback, block-TCP, block-DNS/create_connection, block-UDP,
restore-on-exit and restore-on-exception checks and prints PASS lines.
Exit code 0 if every check passes, 1 otherwise.
"""
from __future__ import annotations

import argparse
import ipaddress
import socket
import sys

__all__ = ["network_guard", "NetworkGuard", "NetworkBlockedError",
           "is_loopback_host", "is_local_host"]


class NetworkBlockedError(PermissionError):
    """Raised when guarded code tries to reach a non-loopback network target."""

    def __init__(self, address, kind: str = "connect", reason: str = ""):
        self.address = address
        self.kind = kind
        msg = "network blocked by network_guard (%s): %r" % (kind, address)
        if reason:
            msg += " - " + reason
        super().__init__(msg)


def _host_str(host) -> str:
    if isinstance(host, (bytes, bytearray)):
        return bytes(host).decode("ascii", "replace")
    return str(host)


def _parse_ip(host):
    try:
        return ipaddress.ip_address(host)
    except ValueError:
        return None


def is_loopback_host(host) -> bool:
    """True only for numeric loopback IPs or the literal name 'localhost'."""
    if host is None:
        return False
    h = _host_str(host).strip().lower()
    if h.startswith("[") and h.endswith("]"):
        h = h[1:-1]
    if "%" in h:  # strip IPv6 zone id
        h = h.split("%", 1)[0]
    if h in ("localhost", "localhost.localdomain"):
        return True
    ip = _parse_ip(h)
    return bool(ip is not None and ip.is_loopback)


def is_local_host(host) -> bool:
    """Loopback name/IP or numeric IP literal (numeric handled at connect)."""
    if host is None:
        return True
    h = _host_str(host).strip()
    if h == "":
        return True
    if is_loopback_host(h):
        return True
    return _parse_ip(h.strip("[]")) is not None


def _extract_host(address):
    """Return (is_ipc, host) for a socket address."""
    if isinstance(address, (str, bytes, bytearray)):
        return True, None  # AF_UNIX / local IPC path, not IP networking
    if isinstance(address, tuple) and address:
        return False, address[0]
    return True, None


class NetworkGuard:
    """Context manager installing the socket patches; see module docstring."""

    def __init__(self, allow_loopback: bool = True, block_dns: bool = True,
                 on_block=None):
        self.allow_loopback = bool(allow_loopback)
        self.block_dns = bool(block_dns)
        self.on_block = on_block
        self.attempts = []       # [{"kind", "address", "host", "port"}]
        self.blocked_count = 0
        self.allowed_count = 0
        self._saved = []
        self._entered = False

    # ---- patch bookkeeping ----
    def _patch(self, owner, name, new):
        d = getattr(owner, "__dict__", {})
        had = name in d
        old = d.get(name) if had else getattr(owner, name)
        self._saved.append((owner, name, had, old))
        setattr(owner, name, new)

    def _restore(self):
        while self._saved:
            owner, name, had, old = self._saved.pop()
            try:
                if had:
                    setattr(owner, name, old)
                else:
                    delattr(owner, name)
            except Exception:  # noqa: BLE001 - best effort restore
                pass

    def _check(self, address, kind: str):
        is_ipc, host = _extract_host(address)
        if is_ipc:
            self.allowed_count += 1
            return
        ok = self.allow_loopback and is_loopback_host(host)
        if ok:
            self.allowed_count += 1
            return
        port = address[1] if isinstance(address, tuple) and len(address) > 1 else None
        rec = {"kind": kind, "address": repr(address), "host": _host_str(host),
               "port": port}
        self.attempts.append(rec)
        self.blocked_count += 1
        if self.on_block is not None:
            try:
                self.on_block(rec)
            except Exception:  # noqa: BLE001 - callback must not defeat the guard
                pass
        reason = "non-loopback host" if self.allow_loopback else "loopback disabled"
        raise NetworkBlockedError(address, kind=kind, reason=reason)

    def _check_resolve(self, host, port):
        # Allow local-only names / IP literals; block remote DNS queries.
        if host is None:
            return
        if is_local_host(host):
            return
        if not self.block_dns:
            return
        rec = {"kind": "getaddrinfo", "address": repr((host, port)),
               "host": _host_str(host), "port": port}
        self.attempts.append(rec)
        self.blocked_count += 1
        if self.on_block is not None:
            try:
                self.on_block(rec)
            except Exception:  # noqa: BLE001
                pass
        raise NetworkBlockedError((host, port), kind="getaddrinfo",
                                  reason="remote hostname resolution blocked")

    # ---- context manager ----
    def __enter__(self) -> "NetworkGuard":
        if self._entered:
            raise RuntimeError("NetworkGuard is not re-entrant; create a new guard")
        self._entered = True
        guard = self
        orig_connect = socket.socket.__dict__.get("connect", socket.socket.connect)
        orig_connect_ex = socket.socket.__dict__.get("connect_ex", socket.socket.connect_ex)
        orig_sendto = socket.socket.__dict__.get("sendto", getattr(socket.socket, "sendto", None))
        orig_create = socket.create_connection
        orig_gai = socket.getaddrinfo

        def connect(sock, address):
            guard._check(address, "connect")
            return orig_connect(sock, address)

        def connect_ex(sock, address):
            guard._check(address, "connect_ex")
            return orig_connect_ex(sock, address)

        def sendto(sock, data, *args):
            if args:
                address = args[-1]
                guard._check(address, "sendto")
            return orig_sendto(sock, data, *args)

        def create_connection(address, *args, **kwargs):
            guard._check(address, "create_connection")
            return orig_create(address, *args, **kwargs)

        def getaddrinfo(host, port, *args, **kwargs):
            guard._check_resolve(host, port)
            return orig_gai(host, port, *args, **kwargs)

        self._patch(socket.socket, "connect", connect)
        self._patch(socket.socket, "connect_ex", connect_ex)
        if orig_sendto is not None:
            self._patch(socket.socket, "sendto", sendto)
        self._patch(socket, "create_connection", create_connection)
        self._patch(socket, "getaddrinfo", getaddrinfo)
        return self

    def __exit__(self, exc_type, exc, tb):
        self._restore()
        self._entered = False
        return False

    def summary(self) -> dict:
        return {"blocked_count": self.blocked_count,
                "allowed_count": self.allowed_count,
                "attempts": list(self.attempts)}


def network_guard(allow_loopback: bool = True, block_dns: bool = True, on_block=None) -> NetworkGuard:
    """Return a context manager that blocks non-loopback network access.

    Example:
        with network_guard() as g:
            run_offline_qa()
        assert g.blocked_count == 0
    """
    return NetworkGuard(allow_loopback=allow_loopback, block_dns=block_dns,
                        on_block=on_block)


# ---------------------------------------------------------------------------
# Self-test
# ---------------------------------------------------------------------------
def _selftest() -> int:
    results = []

    def check(name: str, fn):
        try:
            fn()
            results.append((name, True, ""))
        except Exception as e:  # noqa: BLE001
            results.append((name, False, "%s: %s" % (type(e).__name__, e)))

    orig_connect = socket.socket.__dict__.get("connect")
    orig_connect_ex = socket.socket.__dict__.get("connect_ex")
    orig_sendto = socket.socket.__dict__.get("sendto")
    orig_create = socket.create_connection
    orig_gai = socket.getaddrinfo

    state = {}

    def t_allow_loopback():
        srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind(("127.0.0.1", 0))
        srv.listen(1)
        port = srv.getsockname()[1]
        try:
            with network_guard() as g:
                cli = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                cli.settimeout(3.0)
                cli.connect(("127.0.0.1", port))
                conn, _ = srv.accept()
                cli.sendall(b"ping")
                data = conn.recv(16)
                conn.close()
                cli.close()
                assert data == b"ping", "loopback data mismatch"
                assert g.blocked_count == 0 and g.allowed_count >= 1
                # localhost name must also pass create_connection + getaddrinfo
                c2 = socket.create_connection(("localhost", port), timeout=3.0)
                conn2, _ = srv.accept()
                c2.close()
                conn2.close()
        finally:
            srv.close()

    def t_block_tcp():
        with network_guard() as g:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            try:
                try:
                    s.connect(("1.1.1.1", 80))
                    raise AssertionError("connect was not blocked")
                except NetworkBlockedError:
                    pass
                assert g.blocked_count == 1
                assert g.attempts[0]["kind"] == "connect"
            finally:
                s.close()

    def t_block_connect_ex_and_udp():
        with network_guard() as g:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            try:
                try:
                    s.connect_ex(("8.8.8.8", 53))
                    raise AssertionError("connect_ex was not blocked")
                except NetworkBlockedError:
                    pass
            finally:
                s.close()
            u = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            try:
                try:
                    u.sendto(b"x", ("8.8.8.8", 53))
                    raise AssertionError("sendto was not blocked")
                except NetworkBlockedError:
                    pass
            finally:
                u.close()
            assert g.blocked_count == 2

    def t_block_create_connection_and_dns():
        with network_guard() as g:
            try:
                socket.create_connection(("example.com", 80), timeout=1.0)
                raise AssertionError("create_connection was not blocked")
            except NetworkBlockedError:
                pass
            try:
                socket.getaddrinfo("example.com", 80)
                raise AssertionError("getaddrinfo was not blocked")
            except NetworkBlockedError:
                pass
            assert g.blocked_count == 2

    def t_restore_on_normal_exit():
        with network_guard():
            pass
        assert socket.socket.__dict__.get("connect") == orig_connect
        assert socket.socket.__dict__.get("connect_ex") == orig_connect_ex
        assert socket.socket.__dict__.get("sendto") == orig_sendto
        assert socket.create_connection is orig_create
        assert socket.getaddrinfo is orig_gai

    def t_restore_on_exception_and_on_block_callback():
        seen = []
        try:
            with network_guard(on_block=lambda rec: seen.append(rec["kind"])):
                try:
                    socket.socket(socket.AF_INET, socket.SOCK_STREAM).connect(("9.9.9.9", 53))
                except NetworkBlockedError:
                    pass
                raise ValueError("boom")
        except ValueError:
            pass
        assert seen == ["connect"], "on_block callback not called"
        assert socket.socket.__dict__.get("connect") == orig_connect
        assert socket.create_connection is orig_create
        assert socket.getaddrinfo is orig_gai

    def t_nested_guards():
        with network_guard() as outer:
            with network_guard() as inner:
                try:
                    socket.socket(socket.AF_INET, socket.SOCK_STREAM).connect(("9.9.9.9", 53))
                except NetworkBlockedError:
                    pass
                assert inner.blocked_count == 1
            # outer guard must still be active after inner exits
            assert socket.socket.__dict__.get("connect") != orig_connect
            try:
                socket.socket(socket.AF_INET, socket.SOCK_STREAM).connect(("9.9.9.9", 53))
            except NetworkBlockedError:
                pass
            assert outer.blocked_count == 1
        assert socket.socket.__dict__.get("connect") == orig_connect

    def t_disable_loopback_option():
        with network_guard(allow_loopback=False) as g:
            try:
                socket.socket(socket.AF_INET, socket.SOCK_STREAM).connect(("127.0.0.1", 9))
                raise AssertionError("loopback should be blocked when allow_loopback=False")
            except NetworkBlockedError:
                pass
            assert g.blocked_count == 1

    check("allows loopback 127.0.0.1 / localhost", t_allow_loopback)
    check("blocks TCP connect to 1.1.1.1:80", t_block_tcp)
    check("blocks connect_ex + UDP sendto", t_block_connect_ex_and_udp)
    check("blocks create_connection + getaddrinfo for remote host", t_block_create_connection_and_dns)
    check("restores socket functions on normal exit", t_restore_on_normal_exit)
    check("restores on exception + on_block callback fires", t_restore_on_exception_and_on_block_callback)
    check("nested guards restore correctly", t_nested_guards)
    check("allow_loopback=False blocks loopback", t_disable_loopback_option)

    print("network_guard self-test (Python %s, %s)" % (sys.version.split()[0], sys.platform))
    ok_all = True
    for name, ok, err in results:
        print("  [%s] %s%s" % ("PASS" if ok else "FAIL", name, "" if ok else "  -> " + err))
        ok_all = ok_all and ok
    # Be transparent after the self-test: no patches may remain installed.
    leftover = (socket.socket.__dict__.get("connect") != orig_connect or
                socket.socket.__dict__.get("connect_ex") != orig_connect_ex or
                socket.socket.__dict__.get("sendto") != orig_sendto or
                socket.create_connection is not orig_create or
                socket.getaddrinfo is not orig_gai)
    if leftover:
        print("  [FAIL] socket state not restored after self-test")
        ok_all = False
    print("SELFTEST: %s" % ("PASS" if ok_all else "FAIL"))
    return 0 if ok_all else 1


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Loopback-only network guard (importable + self-test)")
    p.add_argument("--selftest", action="store_true", help="run built-in self-test (default action)")
    args = p.parse_args(argv)
    return _selftest()


if __name__ == "__main__":
    sys.exit(main())
