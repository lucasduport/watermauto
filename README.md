# Watermauto

**Watermauto** is a robust, production-ready CLI tool for watermarking directories of PDFs and Images. It automatically traverses folders, converts images to PDF, and applies a customizable, robust watermark to every document.

## Features

- **Recursive Processing**: Handles deep directory structures, mirroring the hierarchy in the output.
- **Robust Watermarking**:
  - **Tiled Pattern**: Watermark text is repeated diagonally across the entire page.
  - **Interference**: Adds random lines and a mesh grid to prevent AI removal/inpainting.
  - **Transparency**: Ensures content remains readable while secured.
- **Format Support**:
  - **PDF**: Direct watermarking.
  - **Images (JPG, PNG)**: Automatic conversion to PDF before watermarking.
  - **Other Files**: Copied as-is to maintain project integrity.

## Installation

This project uses `uv` for dependency management.

```bash
# Clone the repository
git clone https://github.com/lucasduport/watermauto.git
cd watermauto
```

## Usage

You can run the tool directly using `uv`:

```bash
uv run watermauto <input_path> "<watermark_text>"
```

### Arguments

- `input_path`: Path to a file or directory to process.
- `watermark_text`: The text to use as the watermark (e.g., "CONFIDENTIAL", "DRAFT").

### Example

```bash
uv run watermauto ./documents "DO NOT DISTRIBUTE"
```

This will create a new folder `./documents_watermarked_DO_NOT_DISTRIBUTE` containing all your files with the robust watermark applied.