# watermauto

A CLI tool for watermarking PDFs and images — recursively, robustly, and fast.

## What it does

watermauto traverses a directory (or single file), applies a diagonal tiled watermark to every PDF and image, and mirrors the folder structure in a new output directory. Images (JPG, PNG) are automatically converted to PDF before watermarking. Other file types are copied as-is.

The watermark is designed to resist automated removal:
- Diagonal tiling across the full page
- Random affine transforms (skew, scale jitter) per text instance
- Color tint variation (red/blue) per instance
- Interference lines and mesh grid overlay

## Requirements

- Python ≥ 3.14
- [uv](https://github.com/astral-sh/uv)

## Installation

```bash
git clone https://github.com/lucasduport/watermauto.git
cd watermauto
uv sync
```

## Usage

```bash
uv run watermauto <path> "<watermark text>"
```

| Argument | Description |
|---|---|
| `path` | File or directory to process |
| `watermark` | Text to stamp on every page |

### Examples

```bash
# Watermark a whole folder
uv run watermauto ./documents "CONFIDENTIAL"

# Watermark a single PDF
uv run watermauto ./report.pdf "DRAFT"

# Watermark a single image
uv run watermauto ./scan.jpg "DO NOT DISTRIBUTE"
```

Output is written to a new sibling directory: `<name>_watermarked_<WATERMARK_TEXT>/`

## Supported formats

| Format | Behavior |
|---|---|
| `.pdf` | Watermarked in place |
| `.jpg` / `.jpeg` / `.png` | Converted to PDF, then watermarked |
| Everything else | Copied unchanged |

## License

MIT
