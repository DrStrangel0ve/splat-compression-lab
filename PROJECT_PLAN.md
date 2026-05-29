# Project Plan

## Milestone 1: Baseline asset accounting

- Collect `.ply` exports from several Nerfstudio Splatfacto runs.
- Record Gaussian count, file size, and approximate bytes per Gaussian.
- Add a one-table report for every source scene.

## Milestone 2: Lossy compression experiments

- Add opacity pruning.
- Add simple scale pruning.
- Add attribute quantization profiles.
- Track size reduction and metric deltas against the uncompressed baseline.

## Milestone 3: Viewer-facing optimization

- Test load time in a browser viewer.
- Track FPS on desktop and mobile GPUs.
- Compare binary PLY, compressed PLY, and viewer-native splat formats.
