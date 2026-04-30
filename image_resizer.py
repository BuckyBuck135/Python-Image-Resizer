"""
Batch Image Resizer and Compressor
Resizes and compresses images in a folder while maintaining aspect ratio
"""

from PIL import Image
import os
from pathlib import Path


# ===== CONFIGURATION =====
INPUT_FOLDER = "input_images"  # Folder with your original images
OUTPUT_FOLDER = "resized_images"  # Where to save resized images
MAX_WIDTH = 1280  # Maximum width in pixels
MAX_HEIGHT = 720  # Maximum height in pixels
QUALITY = 80  # JPEG quality (1-100, higher = better quality but larger file)
# =========================
# Configure decompression bomb protection
# Increase the limit to handle large images safely (default is 178 million pixels)
Image.MAX_IMAGE_PIXELS = 250_000_000  # ~250 megapixels max
# Set to None to disable completely (NOT recommended for untrusted sources)
# =========================


def resize_and_compress(input_path, output_path, max_width, max_height, quality):
    """Resize and compress a single image"""
    try:
        # Open image
        img = Image.open(input_path)
        
        # Check image size for safety
        width, height = img.size
        total_pixels = width * height
        if total_pixels > Image.MAX_IMAGE_PIXELS:
            print(f"  SKIPPED: Image too large ({width}x{height} = {total_pixels:,} pixels)")
            print(f"  Exceeds safety limit of {Image.MAX_IMAGE_PIXELS:,} pixels")
            return False
        
        # Convert RGBA to RGB only when saving as JPEG (JPEG doesn't support transparency)
        save_format = Path(output_path).suffix.lower()
        if save_format in ('.jpg', '.jpeg') and img.mode in ('RGBA', 'LA', 'P'):
            background = Image.new('RGB', img.size, (255, 255, 255))
            if img.mode == 'P':
                img = img.convert('RGBA')
            background.paste(img, mask=img.split()[-1] if img.mode in ('RGBA', 'LA') else None)
            img = background
        
        # Calculate new dimensions while maintaining aspect ratio
        original_width, original_height = img.size
        ratio = min(max_width / original_width, max_height / original_height)
        
        # Only resize if image is larger than max dimensions
        if ratio < 1:
            new_width = int(original_width * ratio)
            new_height = int(original_height * ratio)
            img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
            print(f"  Resized from {original_width}x{original_height} to {new_width}x{new_height}")
        else:
            print(f"  Kept original size {original_width}x{original_height}")
        
        # Save with compression
        if save_format in ('.jpg', '.jpeg'):
            img.save(output_path, "JPEG", quality=quality, optimize=True)
        elif save_format == '.png':
            img.save(output_path, "PNG", optimize=True)
        elif save_format == '.webp':
            img.save(output_path, "WEBP", quality=quality)
        else:
            img.save(output_path)
        
        # Show file size reduction
        input_size = os.path.getsize(input_path) / 1024  # KB
        output_size = os.path.getsize(output_path) / 1024  # KB
        reduction = ((input_size - output_size) / input_size) * 100
        print(f"  Size: {input_size:.1f}KB → {output_size:.1f}KB ({reduction:.1f}% reduction)")
        
        return True
    except Image.DecompressionBombError as e:
        print(f"  BLOCKED: Image is too large (decompression bomb protection)")
        print(f"  {str(e)}")
        return False
    except Exception as e:
        print(f"  ERROR: {str(e)}")
        return False

def main():
    # Create output folder if it doesn't exist
    output_dir = Path(OUTPUT_FOLDER)
    output_dir.mkdir(exist_ok=True)
    
    # Get all image files
    input_dir = Path(INPUT_FOLDER)
    if not input_dir.exists():
        print(f"Error: Input folder '{INPUT_FOLDER}' not found!")
        print("Please create the folder and add your images, or edit INPUT_FOLDER in the script.")
        input("\nPress Enter to exit...")
        return
    
    image_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp'}
    image_files = [f for f in input_dir.iterdir() 
                   if f.is_file() and f.suffix.lower() in image_extensions]
    
    if not image_files:
        print(f"No images found in '{INPUT_FOLDER}'")
        input("\nPress Enter to exit...")
        return
    
    print(f"Found {len(image_files)} images to process")
    print(f"Max dimensions: {MAX_WIDTH}x{MAX_HEIGHT}")
    print(f"Quality: {QUALITY}")
    print("-" * 60)
    
    # Process each image
    success_count = 0
    for i, img_file in enumerate(image_files, 1):
        print(f"\n[{i}/{len(image_files)}] Processing: {img_file.name}")
        
        output_path = output_dir / img_file.name
        if resize_and_compress(img_file, output_path, MAX_WIDTH, MAX_HEIGHT, QUALITY):
            success_count += 1
    
    print("\n" + "=" * 60)
    print(f"Complete! Processed {success_count}/{len(image_files)} images")
    print(f"Output folder: {OUTPUT_FOLDER}")
    input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()
