import os
import sys
from io import BytesIO
from PIL import Image, ImageDraw, ImageOps

# Try CairoSVG first (best for gradients), then svglib as fallback
try:
    import cairosvg
    CAIROSVG_SUPPORT = True
    print("Using CairoSVG (supports gradients)")
except ImportError:
    CAIROSVG_SUPPORT = False

try:
    from svglib.svglib import svg2rlg
    from reportlab.graphics import renderPM
    SVG_SUPPORT = True
except ImportError:
    SVG_SUPPORT = False

def hex_to_rgba(hex_code):
    hex_code = hex_code.lstrip('#')
    if len(hex_code) == 3:
        hex_code = ''.join([c*2 for c in hex_code])
    return tuple(int(hex_code[i:i+2], 16) for i in (0, 2, 4)) + (255,)

def list_image_files():
    extensions = ['.png', '.jpg', '.jpeg', '.webp']
    if CAIROSVG_SUPPORT or SVG_SUPPORT:
        extensions.append('.svg')
    files = [f for f in os.listdir('.') if any(f.lower().endswith(ext) for ext in extensions)]
    return sorted(files)

def load_image(filename, target_width=None):
    """Load SVG with CairoSVG (gradients) or svglib (fallback)."""
    if filename.lower().endswith('.svg'):
        if CAIROSVG_SUPPORT:
            print("Converting SVG with CairoSVG (gradient support)...")
            scale_factor = target_width / 100.0 if target_width else 1.0
            png_data = cairosvg.svg2png(url=filename, output_width=target_width, scale=scale_factor)
            return Image.open(BytesIO(png_data)).convert("RGBA")
        elif SVG_SUPPORT:
            print("Converting SVG with svglib (limited gradient support)...")
            drawing = svg2rlg(filename)
            if target_width and drawing.width > 0:
                scale_factor = target_width / drawing.width
                drawing.width *= scale_factor
                drawing.height *= scale_factor
                drawing.scale(scale_factor, scale_factor)
            png_data = renderPM.drawToString(drawing, fmt='PNG')
            return Image.open(BytesIO(png_data)).convert("RGBA")
        else:
            raise ImportError("No SVG support. Install 'cairosvg' or 'svglib reportlab'")
    else:
        return Image.open(filename).convert("RGBA")

def remove_white_background(img, tolerance=230):
    """Makes white pixels transparent."""
    print("Applying white background removal...")
    img = img.convert("RGBA")

    # FIX: Convert to list to avoid DeprecationWarning and ensure compatibility
    datas = list(img.getdata())
    new_data = []

    for item in datas:
        # Check if pixel is white/near-white
        if item[0] > tolerance and item[1] > tolerance and item[2] > tolerance and item[3] > 0:
            new_data.append((255, 255, 255, 0))
        else:
            new_data.append(item)

    img.putdata(new_data)
    return img

def recolor_image(img, color):
    """Flatten to single color (silhouette)."""
    print(f"Flattening logo to single color...")
    colored_img = Image.new("RGBA", img.size, color)
    mask = img.split()[3]
    colored_img.putalpha(mask)
    return colored_img

def invert_logo_color(img):
    """Invert all colors (preserves gradients)."""
    print("Inverting logo colors...")
    if img.mode == 'RGBA':
        r, g, b, a = img.split()
        r = ImageOps.invert(r)
        g = ImageOps.invert(g)
        b = ImageOps.invert(b)
        return Image.merge('RGBA', (r, g, b, a))
    else:
        return ImageOps.invert(img)

def create_avatar():
    files = list_image_files()
    if not files:
        print("No supported image files found.")
        return

    print("\n--- Select an Image ---")
    for i, file in enumerate(files):
        print(f"[{i + 1}] {file}")

    try:
        selection = input("\nEnter file number: ").strip()
        filename = files[int(selection) - 1]
    except (ValueError, IndexError): # FIX: Changed IndexIndex to IndexError
        print("Invalid selection.")
        return

    # 1. Background Color
    bg_input = input("Enter Background Hex color (default #000000): ").strip()
    bg_color = hex_to_rgba(bg_input) if bg_input else (0, 0, 0, 255)

    # 2. Color Processing Options
    print("\n--- Color Options ---")
    print("[1] Keep Original Colors (Recommended for rainbow/gradient logos)")
    print("[2] Invert Colors (Swaps colors, preserves gradients)")
    print("[3] Flatten to Single Color (Silhouettes only)")

    color_choice = input("Select option [1-3] (default 1): ").strip() or '1'

    target_flat_color = None
    should_invert = False

    if color_choice == '2':
        should_invert = True
    elif color_choice == '3':
        flat_hex = input("Enter Hex color for the logo (e.g. #FFFFFF): ").strip()
        if flat_hex:
            try:
                target_flat_color = hex_to_rgba(flat_hex)
            except ValueError:
                print("Invalid hex. Skipping recolor.")

    # Settings
    output_size = (512, 512)
    padding = 75

    try:
        # FIX: Define BOTH width and height targets
        target_logo_w = output_size[0] - (padding * 2)
        target_logo_h = output_size[1] - (padding * 2)

        # Load
        img = load_image(filename, target_width=target_logo_w)

        # Process
        img = remove_white_background(img)

        if target_flat_color:
            img = recolor_image(img, target_flat_color)
        elif should_invert:
            img = invert_logo_color(img)

        # Resize
        width_ratio = target_logo_w / img.width
        # FIX: Now target_logo_h is defined, this line works
        height_ratio = target_logo_h / img.height
        scale_factor = min(width_ratio, height_ratio)

        new_size = (int(img.width * scale_factor), int(img.height * scale_factor))
        img = img.resize(new_size, Image.Resampling.LANCZOS)

        # Compose
        avatar = Image.new("RGBA", output_size, (0, 0, 0, 0))
        mask = Image.new("L", output_size, 0)
        draw = ImageDraw.Draw(mask)
        draw.ellipse([(0, 0), output_size], fill=255)

        base_circle = Image.new("RGBA", output_size, bg_color)
        avatar.paste(base_circle, (0, 0), mask=mask)

        pos_x = (output_size[0] - img.width) // 2
        pos_y = (output_size[1] - img.height) // 2

        avatar.paste(img, (pos_x, pos_y), mask=img)

        name, _ = os.path.splitext(filename)
        output_filename = f"{name}-avatar.png"
        avatar.save(output_filename)

        print(f"\nSuccess! Saved as: {output_filename}")

    except Exception as e:
        print(f"\nError: {e}")
        if "cairosvg" in str(e) or "svglib" in str(e):
             print("Install dependencies: pip install cairosvg svglib reportlab")

if __name__ == "__main__":
    create_avatar()

