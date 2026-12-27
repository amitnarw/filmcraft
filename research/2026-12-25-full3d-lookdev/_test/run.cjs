const http = require('http'), fs = require('fs'), path = require('path');
const { chromium } = require('C:/Users/Narwal/Desktop/projects/remotion/node_modules/playwright-core');
const HERE = __dirname;
const THREE_DIR = 'C:/Users/Narwal/Desktop/projects/remotion/node_modules/three';
const MIME = { '.html':'text/html; charset=utf-8', '.js':'text/javascript; charset=utf-8', '.png':'image/png', '.jpg':'image/jpeg' };
const server = http.createServer((req,res)=>{
  let p = decodeURIComponent(new URL(req.url,'http://x').pathname);
  let file;
  if (p.startsWith('/three/')) file = path.join(THREE_DIR, p.slice(7));
  else file = path.join(HERE, p === '/' ? 'accum.html' : p);
  if (!fs.existsSync(file) || fs.statSync(file).isDirectory()) { res.writeHead(404); return res.end('nf '+p); }
  res.writeHead(200, {'content-type': MIME[path.extname(file)] || 'application/octet-stream'});
  fs.createReadStream(file).pipe(res);
});
(async()=>{
  await new Promise(r=>server.listen(0,'127.0.0.1',r));
  const port = server.address().port;
  const browser = await chromium.launch({ executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe', headless:true, args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist','--enable-webgl','--disable-gpu-vsync','--hide-scrollbars'] });
  const page = await browser.newPage({ viewport:{width:540,height:960}, deviceScaleFactor:1 });
  const logs=[]; page.on('console',m=>logs.push(m.type()+': '+m.text())); page.on('pageerror',e=>logs.push('PAGEERROR: '+e.message));
  await page.goto(`http://127.0.0.1:${port}/accum.html`, {waitUntil:'load'});
  await page.waitForFunction(()=>window.__test && (window.__test.ready || window.__test.error), null, {timeout:60000});
  const state = await page.evaluate(()=>window.__test);
  console.log('STATE', JSON.stringify(state));
  console.log('LOGS', logs.join('\n'));
  await page.screenshot({path:path.join(HERE,'accum-test.png'), type:'png'});
  await browser.close(); server.close();
})().catch(e=>{ console.error(e); process.exit(1); });
