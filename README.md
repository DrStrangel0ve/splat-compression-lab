# Splat Compression Lab

Experiments for making Gaussian splat assets smaller, faster to load, and easier to stream. The first workload focuses on exported Nerfstudio `.ply` splats, then measures how pruning and quantization change file size and reconstruction quality.

## Workload

- Export baseline Gaussian splats from Nerfstudio.
- Measure raw `.ply` size, vertex count, and bytes per Gaussian.
- Try pruning by opacity, scale, and contribution.
- Try quantization for positions, rotations, colors, scale, and opacity.
- Re-evaluate rendered quality after each compression setting.

## Metrics

| Metric | Why it matters |
| --- | --- |
| file bytes | storage and download size |
| vertex count | number of Gaussians retained |
| bytes per Gaussian | storage efficiency |
| load time | web and app responsiveness |
| FPS | runtime rendering speed |
| PSNR/SSIM/LPIPS delta | visual cost of compression |

## Quick Start

```bash
python scripts/ply_stats.py exports/example.ply
python scripts/ply_stats.py exports/*.ply --markdown
python scripts/gzip_assets.py --input-root exports --output-root compressed/gzip
```

## Populated Contents

This repo includes the open-video Gaussian `.ply` exports from the NCC full-frame experiment under `exports/`.

- `results/ply_stats.md`: Gaussian count and storage stats for each exported `.ply`.
- `compressed/gzip/`: gzip-compressed copies of the exported splats.
- `results/gzip_summary.md`: raw size, compressed size, ratio, and saved bytes for each asset.

The gzip pass is intentionally a boring baseline. It gives the compression project a measurable floor before pruning and quantization work starts.

## Repository Shape

- `configs/compression_matrix.json` defines the first compression sweep.
- `scripts/ply_stats.py` extracts basic PLY counts and storage stats.
- `scripts/gzip_assets.py` creates compressed baseline assets.
- `results/` is reserved for compression tables.

## License

MIT for code and project scaffolding. Splat assets keep the license of their source captures.
