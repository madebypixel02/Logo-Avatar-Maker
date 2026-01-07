import os
import base64
import xml.etree.ElementTree as ET
import re
from PIL import Image
from io import BytesIO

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
    print("[2] Invert Colors (For Black Logo -> White)")
    print("[3] Flatten to Single Color (Hex Input)")
    opt = input("Select [1-3]: ").strip() or "1"

    target_flat_color = None
    image_filter = ""

    if opt == '2':
        image_filter = 'filter="invert(1)"'
    elif opt == '3':
        target_flat_color = input("Enter Logo Hex Color (default #FFFFFF): ").strip() or "#FFFFFF"

    # Processing
    ext = os.path.splitext(filename)[1].lower()
    is_svg = ext == '.svg'

    output_size = 512
    padding = 75
    target_size = output_size - (padding * 2)
    center = output_size / 2

    # Get Data & Dimensions
    if is_svg:
        img_w, img_h = get_svg_dimensions(filename)
        b64_data = image_to_base64(filename, "image/svg+xml")
        mime = "image/svg+xml"
    else:
        # Raster Processing
        img = Image.open(filename).convert("RGBA")
        data = list(img.getdata())
        new_data = []
        for item in data:
            if item[0]>230 and item[1]>230 and item[2]>230:
                new_data.append((255,255,255,0))
            else:
                new_data.append(item)
        img.putdata(new_data)

        buf = BytesIO()
        img.save(buf, format="PNG")
        b64_data = base64.b64encode(buf.getvalue()).decode('utf-8')
        mime = "image/png"
        img_w, img_h = img.size

    # Calculate Layout
    scale = min(target_size / img_w, target_size / img_h)
    final_w = img_w * scale
    final_h = img_h * scale
    pos_x = (output_size - final_w) / 2
    pos_y = (output_size - final_h) / 2

    # SVG Construction
    if target_flat_color:
        # ROBUST MASKING FIX:
        # We apply a filter to the IMAGE INSIDE THE MASK to turn it Pure White.
        # brightness(0) -> Black. invert(1) -> White.
        # This forces the mask to be "Visible" regardless of the original logo color (Black, Red, etc).
        content = f"""
        <defs>
            <filter id="force-white">
                <feColorMatrix type="matrix" values="0 0 0 0 1
                                                   0 0 0 0 1
                                                   0 0 0 0 1
                                                   0 0 0 1 0"/>
            </filter>
            <mask id="logo-mask">
                <image href="data:{mime};base64,{b64_data}"
                       x="{pos_x}" y="{pos_y}"
                       width="{final_w}" height="{final_h}"
                       filter="url(#force-white)" />
            </mask>
        </defs>
        <rect x="0" y="0" width="{output_size}" height="{output_size}"
              fill="{target_flat_color}" mask="url(#logo-mask)" />
        """
    else:
        # DIRECT EMBED (Original or Simple Invert)
        content = f"""
        <image href="data:{mime};base64,{b64_data}"
               x="{pos_x}" y="{pos_y}"
               width="{final_w}" height="{final_h}"
               {image_filter} />
        """

    svg_output = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {output_size} {output_size}" width="{output_size}" height="{output_size}">
  <circle cx="{center}" cy="{center}" r="{center}" fill="{bg_hex}" />
  {content}
</svg>"""

    out_name = os.path.splitext(filename)[0] + "-avatar.svg"
    with open(out_name, "w") as f:
        f.write(svg_output)

    print(f"\nSuccess! Created vector SVG: {out_name}")

if __name__ == "__main__":
    create_svg_avatar()

