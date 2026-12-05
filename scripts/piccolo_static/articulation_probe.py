"""Independent rigid 2D pose probes; emits one contact sheet, never frames or a rig."""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'evidence/piccolo-static'
OUTPUT = ROOT / 'evidence/piccolo-articulation/comparison.png'
SIZE = (800, 820)
# World-space estimates from the static report. Positive angles turn CCW.
PIVOTS = {19: (280, 240), 21: (455, 240), 28: (355, 430), 33: (410, 425)}
CASES = [
    ('A  Base estatica', {}),
    ('B  Ombro proximo: +6 graus', {19: 6}),
    ('C  Ombro distante: -6 graus', {21: -6}),
    ('D  Ambos os ombros', {19: 6, 21: -6}),
    ('E  Quadril proximo: -4 graus', {28: -4}),
    ('F  Quadril distante: +4 graus', {33: 4}),
    ('G  Ambos os quadris', {28: -4, 33: 4}),
    ('H  Ombros + quadris', {19: 6, 21: -6, 28: -4, 33: 4}),
]


def compose(placements, parts, angles):
    """Rotate each selected whole cutout about one fixed pivot, preserving layer order."""
    image = Image.new('RGBA', SIZE)
    for item in placements:
        idx = item['id']
        layer = Image.new('RGBA', SIZE)
        layer.alpha_composite(parts[idx], tuple(item['xy']))
        if idx in angles:
            layer = layer.rotate(angles[idx], Image.BICUBIC, center=PIVOTS[idx])
        image.alpha_composite(layer)
    return image


def main():
    """Reproduce the base exactly and lay out eight independent diagnostic poses."""
    metadata = json.loads((SOURCE / 'inspection.json').read_text())
    placements = metadata['placements_back_to_front']
    assert {item['id'] for item in placements} == {1, 14, 19, 21, 28, 33}
    parts = {item['id']: Image.open(SOURCE / 'parts' / f"{item['id']:02}.png").convert('RGBA') for item in placements}
    base = compose(placements, parts, {})
    reference = Image.open(SOURCE / 'idle-static-native.png').convert('RGBA')
    assert base.tobytes() == reference.tobytes(), 'Baseline changed'
    try:
        font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 16)
        small_font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 12)
    except OSError:
        font = small_font = ImageFont.load_default()
    sheet = Image.new('RGB', (1760, 1880), (32, 35, 40))
    d = ImageDraw.Draw(sheet)
    d.text((15, 10), 'PICCOLO | Provas independentes de rotacao rigida | Sem rig, sem animacao | Aprovacao pendente', font=font, fill='white')
    for index, (title, angles) in enumerate(CASES):
        x, y = (index % 4)*440, 45+(index//4)*910
        frame = compose(placements, parts, angles)
        backed = Image.new('RGBA', SIZE, (65, 68, 75, 255))
        backed.alpha_composite(frame)
        # All panels use the same crop, scale and reference floor; no foot correction.
        panel = backed.crop((190, 65, 630, 790)).convert('RGB')
        pd = ImageDraw.Draw(panel)
        pd.line((0, 694, 439, 694), fill=(120, 125, 135))
        for idx in angles:
            px, py = PIVOTS[idx]
            pd.ellipse((px-193, py-68, px-187, py-62), outline=(255, 210, 65), width=1)
        sheet.paste(panel, (x, y+30))
        d.text((x+8, y+5), title, font=font, fill='white')
        # Fixed diagnostic windows; identical aspect ratio and scale across cases.
        for offset, box, label in [
            (0, (260, 210, 480, 326), 'Ombros: detalhe 1x'),
            (220, (325, 355, 435, 413), 'Faixa / raizes: detalhe 2x'),
        ]:
            crop = backed.crop(box)
            crop = crop.resize((220, 116), Image.NEAREST)
            sheet.paste(crop.convert('RGB'), (x+offset, y+775))
            d.text((x+offset+4, y+757), label, font=small_font, fill='white')
        d.line((x, y+904, x+439, y+904), fill=(100, 100, 100))
    d.text((15, 1860), 'Circulos amarelos: pivos estimados. Linha cinza: chao da base. Janelas inferiores fixas; ampliacao sem suavizacao.', font=small_font, fill='white')
    OUTPUT.parent.mkdir(exist_ok=True)
    sheet.save(OUTPUT)
    print(f'PASS: baseline RGBA byte-identical; 6 existing parts; 8 independent poses; single sheet: {OUTPUT.relative_to(ROOT)}')


if __name__ == '__main__':
    main()
