"""Prepara as folhas fornecidas para a galeria do Areião (requer Pillow)."""

from pathlib import Path
from shutil import copyfile

from PIL import Image, ImageChops, ImageDraw


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "GRAPHIC/fase3.1"
CANDIDATES = ROOT / "GRAPHIC/agent-sprite-forge/areiao-galeria"
ASSETS = ROOT / "assets/fase3.1"
CELL = (256, 256)
ANCHOR = (108, 222)


def load(name, source_dir=SOURCE):
    with Image.open(source_dir / name) as source:
        rgba = source.convert("RGBA")
        if "A" not in source.getbands() and "transparency" not in source.info:
            r, g, b, _ = rgba.split()
            low = ImageChops.darker(ImageChops.darker(r, g), b)
            high = ImageChops.lighter(ImageChops.lighter(r, g), b)
            neutral = ImageChops.subtract(high, low).point(lambda v: 255 if v < 19 else 0)
            light = low.point(lambda v: 255 if v >= 222 else 0)
            background = Image.new("L", (rgba.width + 2, rgba.height + 2), 255)
            background.paste(ImageChops.multiply(neutral, light), (1, 1))
            ImageDraw.floodfill(background, (0, 0), 128)
            rgba.putalpha(background.crop((1, 1, rgba.width + 1, rgba.height + 1))
                          .point(lambda v: 0 if v == 128 else 255))
        return rgba


def normalized(image, bounds, origin, ratio):
    frame = image.crop(bounds)
    frame = frame.resize(tuple(round(side * ratio) for side in frame.size), Image.Resampling.NEAREST)
    offset = tuple(anchor - round((axis - start) * ratio)
                   for anchor, axis, start in zip(ANCHOR, origin, bounds[:2]))
    visible = frame.getchannel("A").getbbox()
    if visible and any(visible[i] + offset[i % 2] < 0 for i in (0, 1)):
        raise ValueError(f"Sprite excede a margem esquerda ou superior: {bounds}")
    if visible and any(visible[i + 2] + offset[i] > CELL[i] for i in (0, 1)):
        raise ValueError(f"Sprite excede a margem direita ou inferior: {bounds}")
    result = Image.new("RGBA", CELL)
    result.alpha_composite(frame, offset)
    return result


def strip(name, filename, edges, anchors, ratio, top=0, bottom=724):
    image = load(filename)
    save(name, [normalized(image, (left, top, right, bottom), anchor, ratio)
                for left, right, anchor in zip(edges, edges[1:], anchors)])


def grid(name, filename, ratio, feet, first_row_edges=None, pivots=None):
    image = load(filename)
    cells = []
    pivots = pivots or {}
    default_edges = [round(i * image.width / 4) for i in range(5)]
    for row in range(2):
        edges = first_row_edges if row == 0 and first_row_edges else default_edges
        for column in range(4):
            left, right = edges[column:column + 2]
            top, bottom = (round(i * image.height / 2) for i in (row, row + 1))
            index = row * 4 + column
            center = pivots.get(index, (column + .5) * image.width / 4)
            baseline = feet[index]
            cells.append(normalized(image, (left, top, right, bottom), (center, baseline), ratio))
    save(name, cells)


def save(name, frames):
    sheet = Image.new("RGBA", (CELL[0] * len(frames), CELL[1]))
    for i, frame in enumerate(frames):
        sheet.alpha_composite(frame, (i * CELL[0], 0))
    target = CANDIDATES / f"{name}.png"
    sheet.save(target, optimize=True)
    copyfile(target, ASSETS / target.name)


def main():
    for folder in (CANDIDATES, ASSETS):
        folder.mkdir(parents=True, exist_ok=True)
    edges = [round(i * 2172 / 8) for i in range(9)]
    strip("operador-corrida", "Pixel Art Tactical Running Sprite Sheet.png",
          edges, [(120 + i * 271.5, 581) for i in range(8)], .43, 130, 612)
    strip("operador-disparo", "Pixel-Art Tactical Shooting Animation.png",
          [0, 271, 542, 846, 1119, 1390, 1650, 1907, 2172],
          [(118 + i * 271.5, 563) for i in range(8)], .47, 138, 597)
    # O terceiro quadro invade a área nominal do segundo na folha original.
    grid("operador-esquiva", "Pixel Soldier Side-Roll Spritesheet.png", .45,
         (427, 421, 411, 395, 826, 833, 845, 845), first_row_edges=(0, 443, 850, 1330, 1774),
         pivots={2: 1075})
    strip("operador-queda", "Pixel-Art Tactical Fall Sequence.png",
          [0, 255, 497, 762, 1010, 1240, 1502, 1836, 2172],
          list(zip([122, 359, 601, 873, 1116, 1343, 1653, 1998], [574] * 6 + [592, 596])),
          .43, 115, 650)
    save("robo-idle", [normalized(load(f"South_{i:04d}.png"), (56, 27, 200, 233),
                                  (128, 225), 1) for i in range(1, 10)])
    strip("robo-disparo", "Futuristic Soldier Firing Sprite Sheet.png",
          edges, [((left + right) / 2, 582) for left, right in zip(edges, edges[1:])],
          .40, 75, 618)
    grid("robo-esquiva", "Futuristic Soldier Sideways Roll Sprite Sheet.png", .47,
         (416, 416, 416, 416, 798, 830, 830, 844))
    grid("robo-explosao", "Robot Soldier Explosion Animation.png", .46, (420,) * 4 + (850,) * 4)


if __name__ == "__main__":
    main()
