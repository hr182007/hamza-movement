"""Generate the HAMZA varsity sweatshirt print file (transparent PNG) and the web mark."""
import math, sys
from PIL import Image, ImageDraw, ImageFont

FONT = "C:/Windows/Fonts/georgiab.ttf"
SMALL = "C:/Windows/Fonts/bahnschrift.ttf"


def arched_text(img, text, cx, cy, radius, size, layers, tracking=0.08):
    """Draw text along an upward arch. layers = [(color, stroke_px), ...] outermost first;
    each layer is drawn for every letter before the next, so outlines never cover fills."""
    font = ImageFont.truetype(FONT, size)
    widths = [font.getlength(ch) * (1 + tracking) for ch in text]
    total = sum(widths)
    pos, angles = -total / 2, []
    for w in widths:
        angles.append((pos + w / 2) / radius)
        pos += w
    pad = int(size * 0.6)
    for color, stroke in layers:
        for ch, ang in zip(text, angles):
            tile = Image.new("RGBA", (size + pad * 2, size + pad * 2), (0, 0, 0, 0))
            d = ImageDraw.Draw(tile)
            d.text((tile.width // 2, tile.height // 2), ch, font=font, anchor="mm",
                   fill=color, stroke_width=stroke, stroke_fill=color)
            tile = tile.rotate(-math.degrees(ang), resample=Image.BICUBIC, expand=True)
            x = cx + radius * math.sin(ang)
            y = cy - radius * math.cos(ang)
            img.alpha_composite(tile, (int(x - tile.width / 2), int(y - tile.height / 2)))


def design(w, fill, o1, o2, sub):
    k = w / 4500
    img = Image.new("RGBA", (w, int(5400 * k)), (0, 0, 0, 0))
    size = int(900 * k)
    arched_text(img, "HAMZA", w // 2, int(4200 * k), int(3000 * k), size,
                [(o2, int(size * 0.14)), (o1, int(size * 0.09)), (fill, 0)])
    # Small lines: cream fill with navy outline, so they read on light AND dark garments.
    d = ImageDraw.Draw(img)
    d.text((w // 2, int(2000 * k)), "EST.  2026", font=ImageFont.truetype(SMALL, int(280 * k)),
           anchor="mm", fill=fill, stroke_width=max(1, int(26 * k)), stroke_fill=o1)
    d.text((w // 2, int(2320 * k)), "THE  MOVEMENT  ·  ATHENS, GA",
           font=ImageFont.truetype(SMALL, int(170 * k)), anchor="mm", fill=fill,
           stroke_width=max(1, int(18 * k)), stroke_fill=o1)
    return img.crop(img.getbbox())


if __name__ == "__main__":
    out = sys.argv[1]
    cream, navy = (250, 244, 230, 255), (24, 39, 76, 255)
    p = design(4500, cream, navy, cream, navy)
    canvas = Image.new("RGBA", (4500, 5400), (0, 0, 0, 0))  # Printify front print area
    canvas.alpha_composite(p, ((4500 - p.width) // 2, 300))
    canvas.save(f"{out}/hamza-print-file.png")
    design(1500, cream, navy, cream, navy).save(f"{out}/hamza-mark.png")
