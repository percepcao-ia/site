"""Recorta a imagem de referência para o padrão do blog (3:2, 1536x1024) e grava o crédito no canto.
Uso: python3 automacao/imagem_blog.py entrada.jpg saida.jpg "Foto: Fulano/Agência Brasil"
"""
import sys
from PIL import Image, ImageDraw, ImageFont

def main(src, dst, credit):
    im = Image.open(src).convert("RGB")
    W, H = 1536, 1024
    r = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
    x = (im.width - W) // 2; y = max(0, (im.height - H) // 3)  # favorece o topo (rostos)
    im = im.crop((x, y, x + W, y + H))
    if credit:
        d = ImageDraw.Draw(im, "RGBA")
        try:
            f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", 26)
        except OSError:
            f = ImageFont.load_default()
        tw = d.textlength(credit, font=f)
        pad = 12
        d.rectangle((W - tw - 2 * pad - 16, H - 26 - 2 * pad - 16, W - 16, H - 16), fill=(0, 0, 0, 150))
        d.text((W - tw - pad - 16, H - 26 - pad - 16 - 3), credit, font=f, fill=(255, 255, 255, 235))
    im.save(dst, quality=85)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "")
