# Icon Avatar Maker

A Python utility that converts raw logos (SVG, PNG, JPG) into professional, high-quality social media avatars. It automatically handles centering, background colors, and format conversion—fixing common issues like blurriness in SVGs and white background artifacts.

## Example

| Original Image | Avatar version |
| :------------: | :------------: |
| ![gemini-color.svg](./img/gemini-color.svg) | ![gemini-color-avatar.svg](./img/gemini-color-avatar.svg) |

## Features

*   **High-Quality SVG Rendering**: Uses `CairoSVG` (with `svglib` fallback) to render vector logos at perfect resolution, preserving complex gradients and details .
*   **Smart Background Removal**: Automatically detects and removes white bounding boxes from logo files.
*   **Perfect Centering**: Calculates the optimal padding to fit square logos inside a circular or rounded avatar frame.
*   **Color Modes**:
    *   **Keep Original**: Preserves rainbow/gradient colors (e.g., Google, Instagram logos).
    *   **Invert**: Swaps colors (e.g., Black → White) for dark mode compatibility.
    *   **Flatten**: Converts the logo to a single solid color (silhouette style).
*   **Custom Backgrounds**: Accepts any Hex color code for the avatar background.

## Prerequisites

*   Python 3.7+
*   **System Dependencies** (Required for CairoSVG):
    *   **Windows**: [GTK+ Runtime](https://github.com/tschoonj/GTK-for-Windows-Runtime-Environment-Installer) is usually required.
    *   **macOS**: `brew install cairo pango gdk-pixbuf libffi`
    *   **Linux**: `sudo apt-get install libcairo2-dev`

## Installation

1.  Clone the repository:
    ```bash
    git clone https://github.com/yourusername/icon-avatar-maker.git
    cd icon-avatar-maker
    ```

2.  Install Python dependencies:
    ```bash
    pip install pillow cairosvg svglib reportlab
    ```

## Usage

1.  Place your logo files (`.svg`, `.png`, `.jpg`) in the same folder as the script.
2.  Run the script:
    ```bash
    python avatar_maker.py
    ```
3.  Follow the interactive prompts:
    *   **Select Image**: Choose the file number from the list.
    *   **Background Color**: Enter a hex code (e.g., `#000000` for black).
    *   **Color Option**: Choose between keeping original colors, inverting them, or flattening them.

### Example Workflow
```text
--- Select an Image ---
[1] company_logo.svg
[2] icon.png

Enter file number: 1
Enter Background Hex color (default #000000): #FFFFFF

--- Color Options ---
[1] Keep Original Colors (Recommended for rainbow/gradient logos)
[2] Invert Colors (Swaps colors, preserves gradients)
[3] Flatten to Single Color (Silhouettes only)
Select option [1-3] (default 1): 1

Success! Saved as: company_logo-avatar.png
```

