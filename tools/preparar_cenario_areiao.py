"""Recorta as peças originais e planifica o piso para a projeção do Areião."""

from shutil import copyfile

from PIL import Image, ImageChops, ImageDraw, ImageEnhance

from preparar_sprites_areiao import ASSETS, CANDIDATES, ROOT, SOURCE, load


SCENERY = SOURCE / "cenario"
REVIEW = CANDIDATES / "cenario"
TARGET = ASSETS / "cenario"


def export(name, image):
    path = REVIEW / f"{name}.png"
    image.save(path, optimize=True)
    copyfile(path, TARGET / path.name)


def cut(image, polygon):
    mask = Image.new("L", image.size)
    ImageDraw.Draw(mask).polygon(polygon, fill=255)
    alpha = ImageChops.multiply(image.getchannel("A"), mask)
    result = image.copy()
    result.putalpha(alpha)
    return result.crop(alpha.getbbox())


def clear_vegetation_gaps(image):
    # Nas folhas e grades, o fundo quadriculado também aparece em áreas fechadas.
    r, g, b, alpha = image.split()
    low = ImageChops.darker(ImageChops.darker(r, g), b)
    high = ImageChops.lighter(ImageChops.lighter(r, g), b)
    light = low.point(lambda value: 255 if value >= 188 else 0)
    neutral = ImageChops.subtract(high, low).point(lambda value: 255 if value < 30 else 0)
    image.putalpha(ImageChops.subtract(alpha, ImageChops.multiply(light, neutral)))
    return image


def floor_texture(image, far, near, width, inset):
    texture = Image.new("RGB", (width, 512))
    alpha = image.getchannel("A")

    def edges(y):
        left, _, right, _ = alpha.crop((0, y, image.width, y + 1)).getbbox()
        margin = max(2, round((right - left) * inset))
        return left + margin, right - margin

    far_edges, near_edges = edges(far), edges(near)
    ratio = (near_edges[1] - near_edges[0]) / (far_edges[1] - far_edges[0])
    for row in range(texture.height):
        depth = row / (texture.height - 1)
        # A seção mais próxima ocupa mais linhas no original em perspectiva.
        y = round(far + (near - far) * (1 - depth) / (1 + (ratio - 1) * depth))
        left, right = edges(y)
        strip = image.crop((left, y, right, y + 1)).convert("RGB")
        texture.paste(strip.resize((width, 1), Image.Resampling.NEAREST), (0, row))
    return texture


def main():
    for folder in (REVIEW, TARGET):
        folder.mkdir(parents=True, exist_ok=True)

    layout = load("Pixel Art Lantern Pathway.png", SCENERY)
    vegetation = clear_vegetation_gaps(layout.copy())
    export("grade-lateral", vegetation.crop((55, 425, 245, 532)))
    lamp = layout.crop((622, 226, 710, 516))
    export("poste", lamp.crop(lamp.getchannel("A").getbbox()))

    foliage = load("Pixel Art Forest Foliage Collection.png", SCENERY)
    for index in range(8):
        row, col = divmod(index, 4)
        bounds = (round(col * foliage.width / 4), round(row * foliage.height / 2),
                  round((col + 1) * foliage.width / 4), round((row + 1) * foliage.height / 2))
        tree = foliage.crop(bounds)
        export(f"arvore-{index}", tree.crop(tree.getchannel("A").getbbox()))

    road = load("Neon Wet Cobblestone Walkway.png", SCENERY)
    export("caminho-molhado", floor_texture(road, 150, 615, 1536, .027))
    sidewalks = load("Mirrored Sunset Sidewalk Platforms.png", SCENERY)
    half = sidewalks.width // 2
    export("calcada-esquerda", floor_texture(sidewalks.crop((0, 0, half, sidewalks.height)), 70, 572, 512, .012))
    export("calcada-direita", floor_texture(sidewalks.crop((half, 0, sidewalks.width, sidewalks.height)), 70, 572, 512, .012))

    with Image.open(SCENERY / "Seamless Pixel-Art Grass Field.png") as grass:
        tile = grass.convert("RGB").resize((1086, 362), Image.Resampling.NEAREST)
        night = ImageEnhance.Brightness(tile).enhance(.60)
        export("grama", Image.blend(night, Image.new("RGB", night.size, "#170c37"), .24))
    with Image.open(SCENERY / "Misty Midnight Purple Forest (1).png") as forest:
        export("mata", forest.resize((960, 540), Image.Resampling.NEAREST))

    with Image.open(ROOT / "assets/fase3/parque-areiao-portao.png") as gate:
        export("portao", cut(gate.convert("RGBA"), [
            (1436, 292), (1436, 285), (1445, 285), (1445, 273), (1460, 273), (1460, 262),
            (1484, 256), (1514, 262), (1514, 273), (1529, 273), (1534, 303),
            (1602, 282), (1675, 270), (1740, 268), (1810, 272), (1884, 286), (1936, 303),
            (1943, 284), (1956, 273), (1968, 262), (1990, 256), (2015, 264), (2015, 274),
            (2028, 274), (2040, 285), (2040, 301), (2034, 301), (2034, 625), (1441, 625), (1441, 301)
        ]))


if __name__ == "__main__":
    main()
