from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "public" / "logo-original.jpg"
OUTPUT = ROOT / "public" / "images" / "otimizadas"
MARGIN = 8

source = Image.open(SOURCE).convert("RGB")
rgb = np.asarray(source).astype(np.float32)
height, width = rgb.shape[:2]

max_channel = rgb.max(axis=2)
min_channel = rgb.min(axis=2)
saturation = max_channel - min_channel

ink = (max_channel < 180) | ((max_channel < 215) & (saturation > 18))
ys, xs = np.where(ink)
left = max(0, int(xs.min()) - MARGIN)
top = max(0, int(ys.min()) - MARGIN)
right = min(width, int(xs.max()) + 1 + MARGIN)
bottom = min(height, int(ys.max()) + 1 + MARGIN)

rgb = rgb[top:bottom, left:right]
height, width = rgb.shape[:2]
max_channel = rgb.max(axis=2)
min_channel = rgb.min(axis=2)
saturation = max_channel - min_channel

stripe = (np.indices((height, width))[0] + np.indices((height, width))[1]) % 4
base = np.where(stripe < 2, 253.0, 213.0)
luma = rgb.mean(axis=2)
delta = np.maximum(base - luma, 0)
color_delta = np.maximum(base[:, :, None] - rgb, 0)
color_strength = color_delta.max(axis=2)

alpha = np.clip((delta - 45) / 90, 0, 1)
alpha = np.maximum(alpha, np.clip((saturation - 25) / 60, 0, 1))
alpha = np.where(max_channel < 175, 1, alpha)
alpha = np.where(max_channel > 232, 0, alpha)

alpha_image = Image.fromarray(np.uint8(np.round(alpha * 255)), "L")
alpha_image = alpha_image.filter(ImageFilter.MedianFilter(3))
alpha = np.asarray(alpha_image).astype(np.float32) / 255

foreground = np.where(
    (saturation > 22)[:, :, None] & (max_channel > 70)[:, :, None],
    rgb,
    np.minimum(rgb, 42),
)
foreground = np.uint8(np.clip(np.round(foreground), 0, 255))
rgba = np.dstack((foreground, np.uint8(np.round(alpha * 255))))
logo = Image.fromarray(rgba, "RGBA")

OUTPUT.mkdir(parents=True, exist_ok=True)

dark_mask = (alpha > 0.5) & (saturation < 34)
light_rgb = rgb.copy()
light_rgb[dark_mask] = 255
light_rgba = np.dstack((np.uint8(light_rgb), np.uint8(np.round(alpha * 255))))
light_logo = Image.fromarray(light_rgba, "RGBA")

icon = logo.crop((0, 0, int(width * 0.46), int(height * 0.56)))
icon_bbox = icon.getchannel("A").getbbox()
if icon_bbox:
    icon = icon.crop(icon_bbox)
size = max(icon.size)
favicon = Image.new("RGBA", (size, size), (0, 0, 0, 0))
offset = ((size - icon.width) // 2, (size - icon.height) // 2)
favicon.alpha_composite(icon, offset)
favicon = favicon.resize((128, 128), Image.Resampling.LANCZOS)
favicon.save(ROOT / "public" / "favicon.png", optimize=True)
favicon.save(ROOT / "public" / "favicon.webp", "WEBP", lossless=True, method=6, quality=100)


def trim_transparent(image: Image.Image, threshold: int = 8) -> Image.Image:
    """Remove as bordas transparentes vazias ao redor da arte."""
    alpha_mask = image.getchannel("A").point(
        lambda value: 255 if value > threshold else 0
    )
    bbox = alpha_mask.getbbox()
    return image.crop(bbox) if bbox else image


logo = trim_transparent(logo)
light_logo = trim_transparent(light_logo)

logo.save(OUTPUT / "logo-fischer.png", optimize=True)
logo.save(OUTPUT / "logo-fischer.webp", "WEBP", lossless=True, method=6, quality=100)
light_logo.save(OUTPUT / "logo-fischer-light.webp", "WEBP", lossless=True, method=6, quality=100)

print(f"logo: {logo.size}, crop: {(left, top, right, bottom)}")
print(f"light: {light_logo.size}, favicon: {favicon.size}")
for name in (
    "logo-fischer.webp",
    "logo-fischer.png",
    "logo-fischer-light.webp",
):
    print(name, (OUTPUT / name).stat().st_size)
