import os
import base64
import xml.etree.ElementTree as ET
import re
from PIL import Image
from io import BytesIO

def hex_to_rgb(hex_code):
    hex_code = hex_code.lstrip('#')
    if len(hex_code) == 3:
        hex_code = ''.join([c*2 for c in hex_code])
    return tuple(int(hex_code[i:i+2], 16) for i in (0, 2, 4))

def get_svg_dimensions(filepath):
    """Parses SVG file to find width/height or viewBox."""
    try:
        tree = ET.parse(filepath)
        root = tree.getroot()
        w_str = root.get('width')
        h_str = root.get('height')
        viewbox = root.get('viewBox')

        def parse_val(val):
            if not val: return None
            match = re.search(r'([\d.]+)', val)
            return float(match.group(1)) if match else None

        w = parse_val(w_str)
        h = parse_val(h_str)

        if w and h:
            return w, h
        if viewbox:
            parts = viewbox.replace(',', ' ').split()
            if len(parts) >= 4:
                return float(parts[2]), float(parts[3])
    except:
        pass
    return (100, 100) # Default fallback

def image_to_base64(filepath, mime_type):
    with open(filepath, "rb") as f:
        return base64.b64encode(f.read()).decode('utf-8')

def create_svg_avatar():
    files = [f for f in os.listdir('.') if f.lower().endswith(('.svg', '.png', '.jpg', '.jpeg', '.webp'))]
    files.sort()

    if not files:
        print("No image files found.")
        return

    print("\n--- Select an Image ---")
    for i, f in enumerate(files):
        print(f"[{i+1}] {f}")

    try:
        idx = int(input("\nEnter file number: ").strip()) - 1
        filename = files[idx]
    except:
        print("Invalid selection")
        return

    # 1. Background
    bg_hex = input("Enter Background Hex (default #000000): ").strip() or "#000000"

    # 2. Options
    print("\n--- Options ---")
    print("[1] Original Colors")
    print("[2] Invert Colors (CSS Filter)")
    print("[3] Flatten to Single Color (CSS Filter)")
    opt = input("Select [1-3]: ").strip() or "1"

    filter_attr = ""
    if opt == '2':
        filter_attr = 'filter="invert(1)"'
    elif opt == '3':
        # Brightness 0 makes it black. If user wants another color,
        # simple CSS filters are tricky. For now, we assume Black/Dark silhouette
        # or just Invert for White.
        # A simple "make it white" filter is brightness(0) invert(1)
        flat_choice = input("Flatten to [B]lack or [W]hite? ").lower().strip()
        if flat_choice == 'w':
             filter_attr = 'filter="brightness(0) invert(1)"'
        else:
             filter_attr = 'filter="brightness(0)"'

    # Processing
    ext = os.path.splitext(filename)[1].lower()
    is_svg = ext == '.svg'

    output_size = 512
    padding = 75
    target_size = output_size - (padding * 2)
    center = output_size / 2

    # Get Data & Dimensions
    if is_svg:
        # Vector Path
        img_w, img_h = get_svg_dimensions(filename)
        b64_data = image_to_base64(filename, "image/svg+xml")
        mime = "image/svg+xml"
    else:
        # Raster Path (Use Pillow to process/cleanup)
        img = Image.open(filename).convert("RGBA")

        # Simple white bg removal for raster
        data = list(img.getdata())
        new_data = []
        for item in data:
            if item[0]>230 and item[1]>230 and item[2]>230:
                new_data.append((255,255,255,0))
            else:
                new_data.append(item)
        img.putdata(new_data)

        # Save to buffer
        buf = BytesIO()
        img.save(buf, format="PNG")
        b64_data = base64.b64encode(buf.getvalue()).decode('utf-8')
        mime = "image/png"
        img_w, img_h = img.size

    # Calculate Aspect Ratio Fit
    scale = min(target_size / img_w, target_size / img_h)
    final_w = img_w * scale
    final_h = img_h * scale
    pos_x = (output_size - final_w) / 2
    pos_y = (output_size - final_h) / 2

    # Generate SVG Content
    svg_content = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {output_size} {output_size}" width="{output_size}" height="{output_size}">
  <!-- Background -->
  <circle cx="{center}" cy="{center}" r="{center}" fill="{bg_hex}" />

  <!-- Content -->
  <image
      href="data:{mime};base64,{b64_data}"
      x="{pos_x}" y="{pos_y}"
      width="{final_w}" height="{final_h}"
      {filter_attr}
  />
</svg>"""

    out_name = os.path.splitext(filename)[0] + "-avatar.svg"
    with open(out_name, "w") as f:
        f.write(svg_content)

    print(f"\nSuccess! Created vector SVG: {out_name}")

if __name__ == "__main__":
    create_svg_avatar()

