/**
 * preview-entry.tsx — standalone Remotion root for cloth/water proof stills.
 * Not the film entry (src/index.tsx); used only for review/v5-plan proofs.
 */
import { Composition, registerRoot } from 'remotion';
import { ClothWaterPreview, type ClothWaterPreviewProps } from './ClothWaterPreview';

const defaults: ClothWaterPreviewProps = { startFrame: 0, prefer: 'v2', showWater: true, cameraPreset: 'door' };

export const ClothWaterPreviewRoot: React.FC = () => (
  <Composition
    id="ClothWaterProof"
    component={ClothWaterPreview}
    durationInFrames={240}
    fps={30}
    width={1080}
    height={1920}
    defaultProps={defaults}
  />
);

registerRoot(ClothWaterPreviewRoot);
