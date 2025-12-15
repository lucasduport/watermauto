import os
import shutil
import io
import random
import math
from pathlib import Path
import click
from pypdf import PdfWriter, PdfReader
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from PIL import Image

# Constants
WATERMARK_FONT_SIZE = 30
GRID_STEP_X = 200
GRID_STEP_Y = 200
ROTATION_ANGLE_DEG = 45
MESH_STEP = 50
INTERFERENCE_LINE_STEP = 40

def create_watermark_pdf(text: str, width: float, height: float) -> io.BytesIO:
    """
    Creates a temporary PDF in memory with tiled watermark text and interference lines.
    
    The watermark is robust against automated removal by using:
    - Diagonal tiling across the page
    - Random interference lines and mesh grid
    - Geometric distortions (skew/jitter)
    - Subtle color variations
    """
    packet = io.BytesIO()
    c = canvas.Canvas(packet, pagesize=(width, height))
    
    c.setFont("Helvetica-Bold", WATERMARK_FONT_SIZE)
    c.setFillColor(colors.grey, alpha=0.3)
    
    c.saveState()
    
    # Iterate over a grid larger than the page to ensure coverage after rotation
    for x in range(-int(width), int(width*2), GRID_STEP_X):
        for y in range(-int(height), int(height*2), GRID_STEP_Y):
            c.saveState()
            c.translate(x, y)
            
            # Geometric Distortion (Torsion)
            # Standard rotation 45 degrees with random skew/jitter
            angle_rad = math.radians(ROTATION_ANGLE_DEG)
            cos_a = math.cos(angle_rad)
            sin_a = math.sin(angle_rad)
            
            skew_x = random.uniform(-0.2, 0.2)
            skew_y = random.uniform(-0.2, 0.2)
            scale_x = random.uniform(0.9, 1.1)
            scale_y = random.uniform(0.9, 1.1)
            
            # Apply Affine Transform: [scale_x*cos, sin+skew_y, -sin+skew_x, scale_y*cos, 0, 0]
            c.transform(
                scale_x * cos_a, 
                sin_a + skew_y, 
                -sin_a + skew_x, 
                scale_y * cos_a, 
                0, 0
            )
            
            # Randomize color tint (Blue or Red) for difficulty in removal
            base = random.uniform(0.5, 0.7)
            tint = random.uniform(0.05, 0.2)
            
            if random.random() > 0.5:
                r, g, b = base + tint, base, base # Red tint
            else:
                r, g, b = base, base, base + tint # Blue tint

            c.setFillColor(colors.Color(min(1.0, r), min(1.0, g), min(1.0, b)), alpha=0.3)
            c.drawCentredString(0, 0, text)
            c.restoreState()
    c.restoreState()

    # Draw interference lines
    c.setStrokeColor(colors.lightgrey, alpha=0.4)
    c.setLineWidth(1)
    
    c.saveState()
    c.rotate(ROTATION_ANGLE_DEG)
    
    max_dim = int(width + height) * 2
    for x in range(-max_dim, max_dim, INTERFERENCE_LINE_STEP):
        c.line(x, -max_dim, x, max_dim)
    c.restoreState()
        
    # Draw mesh grid
    c.setLineWidth(0.5)
    for x in range(0, int(width), MESH_STEP):
        c.line(x, 0, x, height)
    for y in range(0, int(height), MESH_STEP):
        c.line(0, y, width, y)

    c.save()
    packet.seek(0)
    return packet

def process_pdf(input_path: Path, output_path: Path, watermark_text: str) -> None:
    """Reads a PDF, applies the watermark to every page, and saves it."""
    try:
        reader = PdfReader(str(input_path))
        writer = PdfWriter()

        for page in reader.pages:
            width = float(page.mediabox.width)
            height = float(page.mediabox.height)
            
            watermark_io = create_watermark_pdf(watermark_text, width, height)
            watermark_reader = PdfReader(watermark_io)
            watermark_page = watermark_reader.pages[0]

            page.merge_page(watermark_page)
            writer.add_page(page)

        with open(output_path, "wb") as f:
            writer.write(f)
        print(f"Watermarked PDF: {output_path}")
    except Exception as e:
        print(f"Error processing PDF {input_path}: {e}")

def convert_image_to_pdf(input_path: Path) -> io.BytesIO:
    """Converts an image file to a in-memory PDF."""
    img = Image.open(input_path)
    img = img.convert('RGB')
    pdf_bytes = io.BytesIO()
    img.save(pdf_bytes, format='PDF')
    pdf_bytes.seek(0)
    return pdf_bytes

def process_image(input_path: Path, output_path: Path, watermark_text: str) -> None:
    """Converts an image to PDF, applies watermark, and saves the result."""
    try:
        pdf_data = convert_image_to_pdf(input_path)
        
        reader = PdfReader(pdf_data)
        writer = PdfWriter()
        
        for page in reader.pages:
            width = float(page.mediabox.width)
            height = float(page.mediabox.height)
            
            watermark_io = create_watermark_pdf(watermark_text, width, height)
            watermark_reader = PdfReader(watermark_io)
            watermark_page = watermark_reader.pages[0]
            
            page.merge_page(watermark_page)
            writer.add_page(page)
            
        output_pdf_path = output_path.with_name(output_path.name + ".pdf")
        
        with open(output_pdf_path, "wb") as f:
            writer.write(f)
        print(f"Converted & Watermarked Image: {output_pdf_path}")
    except Exception as e:
        print(f"Error processing Image {input_path}: {e}")

@click.command()
@click.argument('path', type=click.Path(exists=True, resolve_path=True))
@click.argument('watermark')
def main(path: str, watermark: str) -> None:
    """
    Watermarks PDF and Image files in the given PATH with WATERMARK text.
    
    - Recursive: Mirrors input directory structure.
    - Robust: Applies difficult-to-remove watermarks.
    - Supported: PDF, JPG, PNG (Images are converted to PDF).
    """
    input_path = Path(path).resolve()
    
    if not input_path.exists():
        print(f"Error: Path '{input_path}' does not exist.")
        return

    parent = input_path.parent
    name = input_path.name
    output_dir_name = f"{name}_watermarked_{watermark.replace(' ', '_')}"
    output_path = parent / output_dir_name
    
    if output_path.exists():
        print(f"Warning: Output path '{output_path}' already exists.")
    else:
        if input_path.is_dir():
            output_path.mkdir(parents=True)

    if input_path.is_file():
        if input_path.suffix.lower() == '.pdf':
             process_pdf(input_path, output_path.with_suffix('.pdf'), watermark)
        elif input_path.suffix.lower() in ['.jpg', '.jpeg', '.png']:
             process_image(input_path, output_path, watermark)
        else:
             shutil.copy2(input_path, output_path)
             
    else:
        for root, dirs, files in os.walk(input_path):
            rel_path = Path(root).relative_to(input_path)
            dest_dir = output_path / rel_path
            
            if not dest_dir.exists():
                dest_dir.mkdir(parents=True, exist_ok=True)
            
            for file in files:
                file_path = Path(root) / file
                dest_file_path = dest_dir / file
                
                suffix = file_path.suffix.lower()
                
                if suffix == '.pdf':
                    process_pdf(file_path, dest_file_path, watermark)
                elif suffix in ['.jpg', '.jpeg', '.png']:
                    process_image(file_path, dest_file_path, watermark)
                else:
                    shutil.copy2(file_path, dest_file_path)

def entry_point():
    """Entry point for the console script."""
    main()

if __name__ == '__main__':
    entry_point()
