"""Otimiza as fotos reais do projeto Fischer Coberturas para WebP."""

from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"
OUT = PUBLIC / "images" / "otimizadas"
OUT.mkdir(parents=True, exist_ok=True)


def load(name: str) -> Image.Image:
    img = Image.open(PUBLIC / name)
    img = ImageOps.exif_transpose(img).convert("RGB")
    return img


def crop_ratio(img: Image.Image, ratio: float, anchor: str = "center") -> Image.Image:
    """Recorta centralizado (ou com âncora) para a proporção desejada."""
    w, h = img.size
    target_h = round(w / ratio)
    if target_h <= h:
        excess = h - target_h
        if anchor == "top":
            top = 0
        elif anchor == "bottom":
            top = excess
        else:
            top = excess // 2
        return img.crop((0, top, w, top + target_h))

    target_w = round(h * ratio)
    excess = w - target_w
    left = excess // 2
    return img.crop((left, 0, left + target_w, h))


def save(img: Image.Image, name: str, max_width: int) -> None:
    if img.width > max_width:
        height = round(img.height * max_width / img.width)
        img = img.resize((max_width, height), Image.LANCZOS)
    out = OUT / name
    img.save(out, "WEBP", quality=84, method=6)
    print(f"{name}: {img.width}x{img.height} ({out.stat().st_size / 1024:.0f} KB)")


# hero-cobertura: nova foto real, remove 10% da borda direita (cortina
# desfocada), ajusta para 4:3 e limita a largura em 1400
img = load("cobertura.jpeg")
w, h = img.size
img = img.crop((0, 0, w - round(w * 0.10), h))
img = crop_ratio(img, 4 / 3)

# variantes responsivas para o LCP no mobile
for variant_width, variant_name in (
    (640, "hero-cobertura-640.webp"),
    (900, "hero-cobertura-900.webp"),
):
    variant = img.copy()
    variant = variant.resize(
        (variant_width, round(variant.height * variant_width / variant.width)),
        Image.LANCZOS,
    )
    save(variant, variant_name, variant_width)

save(img, "hero-cobertura.webp", 1400)

# cobertura-fixa: 4:3, largura máx. 900
img = crop_ratio(load("foto (3).jpeg"), 4 / 3)
save(img, "cobertura-fixa.webp", 900)

# cobertura-retratil: nova foto real, remove 15% da base (escada/paletes),
# 4:3, largura máx. 900
img = load("cobertura-retratil-nova.jpeg")
w, h = img.size
img = img.crop((0, 0, w, int(h * 0.85)))
img = crop_ratio(img, 4 / 3)
save(img, "cobertura-retratil.webp", 900)

# toldo-articulado: foto da sacada, padroniza 4:3, largura máx. 900
img = crop_ratio(load("toldo-articulado.jpeg"), 4 / 3)
save(img, "toldo-articulado.webp", 900)

# projeto-toldo-pergolado: remove 12% da base (data 2022/12/27) e 6% da
# esquerda (objeto escuro), centraliza no toldo, 4:3, largura máx. 900
img = load("projeto-toldo-pergolado.jpeg")
w, h = img.size
img = img.crop((round(w * 0.06), 0, w, int(h * 0.88)))
img = crop_ratio(img, 4 / 3)
save(img, "projeto-toldo-pergolado.webp", 900)

# projeto-garagem: corta 18% da esquerda, largura máx. 1000
img = load("foto (1).jpeg")
w, h = img.size
img = img.crop((int(w * 0.18), 0, w, h))
save(img, "projeto-garagem.webp", 1000)

# projeto-corredor: largura máx. 900
save(load("foto (4).jpeg"), "projeto-corredor.webp", 900)

# projeto-amplo: remove o excesso de piso até 4:3, largura máx. 900
img = crop_ratio(load("foto (6).jpeg"), 4 / 3, anchor="top")
save(img, "projeto-amplo.webp", 900)

# projeto-varanda: crop leve na base/direita, sem upscale
img = load("foto (2).jpeg")
w, h = img.size
img = img.crop((0, 0, w - round(w * 0.04), h - round(h * 0.04)))
save(img, "projeto-varanda.webp", 600)

# projeto-residencial: antiga foto do hero, 4:3, largura máx. 900
img = crop_ratio(load("foto (7).jpeg"), 4 / 3)
save(img, "projeto-residencial.webp", 900)

# toldo-retratil: 4:3 centralizado no toldo, corta o excesso de céu no topo
# e de grama na base, largura máx. 900
img = load("toldo retratil .jpeg")
w, h = img.size
target_h = round(w * 3 / 4)
top = round(h * 0.145)
img = img.crop((0, top, w, top + target_h))
save(img, "toldo-retratil.webp", 900)
