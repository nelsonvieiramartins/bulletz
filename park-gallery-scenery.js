import { WIDTH, HEIGHT, PARK_VIEW, rooms } from './park-gallery-core.js?v=24'

const { horizon: HORIZON, focalLength: FOCAL_LENGTH, cameraHeight: CAMERA_HEIGHT,
  road: ROAD_EDGE, sidewalk: SIDEWALK_EDGE } = PARK_VIEW
const GATE_Z = 27.5   // o portão fica bem mais longe (a alameda e os postes foram esticados até lá)
export const WAVE_DISTANCE = 1.53
const FLOOR_SECTION = 7
const GRASS_WIDTH = 13
const GRASS_LENGTH = 4.4
const FENCE_EDGE = SIDEWALK_EDGE + .42

export const sceneryFiles = Object.fromEntries([
  'mata-recortada', 'poste', 'portao', 'grama', 'caminho-molhado', 'calcada-esquerda', 'calcada-direita',
  'grade-lateral', ...Array.from({ length: 8 }, (_, i) => `arvore-${i}`)
].map(name => [name, `assets/fase3.1/cenario/${name}.png`]))
sceneryFiles['caixa-faces'] = 'assets/fase3.1/cenario/caixa-faces.png'   // texturas das faces: 4 níveis de dano x 4 variantes
sceneryFiles['caixa-destrocos'] = 'assets/fase3.1/cenario/caixa-destrocos.png'
sceneryFiles.predios = 'assets/fase3/ceu-goiania-noite.png'   // fundo de prédios da Fase 3

export function sceneTravel(game) {
  return (game.mode === 'win' ? 1 : (game.advance?.progress ?? 0)) * WAVE_DISTANCE
}

export function sceneCamera(game) {
  const previousWaves = rooms.slice(0, game.room).reduce((sum, room) => sum + room.waves.length, 0)
  return (previousWaves + game.wave) * WAVE_DISTANCE + sceneTravel(game)
}

export function sceneryActor(x, y, travel) {
  const z = CAMERA_HEIGHT / (y - HORIZON)
  const depth = z - travel
  if (depth < 1.25) return null
  const scale = z / depth
  return { x: WIDTH / 2 + (x - WIDTH / 2) * scale, y: HORIZON + CAMERA_HEIGHT / depth, scale }
}

const banks = [
  [2.9, 0, 4],
  [5.3, 5, 3],
  [7.8, 4, 7],
  [10.3, 2, 0],
  [12.8, 6, 5],
  [15.3, 1, 2],
  [17.8, 3, 6],
  [20.3, 0, 4],
  [22.8, 5, 3],
  [25.3, 4, 7]
]

const trees = banks.flatMap(([z, left, right], i) => [
  [z, -5.85, left, 4.9 + i % 3 * .30],
  [z + .41, 6.02, right, 5.25 - i % 3 * .24],
  [z + .90, i % 2 ? -8.7 : 8.8, (i + 1) % 8, 6.5]
]).sort((a, b) => b[0] - a[0])

function toScreen(x, z) {
  const scale = FOCAL_LENGTH / z
  return { x: WIDTH / 2 + x * scale, y: HORIZON + CAMERA_HEIGHT / z, scale }
}

function makeLayer() {
  const canvas = document.createElement('canvas')
  canvas.width = WIDTH * 2
  canvas.height = HEIGHT * 2
  const ctx = canvas.getContext('2d')
  ctx.scale(2, 2)
  ctx.imageSmoothingEnabled = false
  return [canvas, ctx]
}

export function createParkScenery(images) {
  const [scene, paint] = makeLayer()
  let lastCamera

  function billboard(key, x, worldZ, camera, width) {
    const z = worldZ - camera
    if (z < 1.25) return
    const point = toScreen(x, z)
    const image = images[key]
    const w = width * point.scale
    const h = w * image.height / image.width
    const left = Math.round(point.x - w / 2)
    if (left >= WIDTH || left + w <= 0) return
    paint.drawImage(image, left, Math.round(point.y - h), Math.ceil(w), Math.ceil(h))
  }

  function stripe(image, v, left, right, y) {
    const start = Math.round(left)
    const width = Math.round(right) - start
    if (width <= 0 || start >= WIDTH || right <= 0) return
    paint.drawImage(image, 0, Math.floor(v * (image.height - 1)), image.width, 1, start, y, width, 1)
  }

  function grassRow(worldZ, scale, y) {
    const tileWidth = GRASS_WIDTH * scale
    const start = WIDTH / 2 - tileWidth / 2
    const first = Math.floor(-start / tileWidth)
    const v = worldZ / GRASS_LENGTH % 1
    // O gramado perde contraste até se misturar à névoa da mata.
    paint.globalAlpha = Math.min(1, (y - HORIZON - 6) / 32)
    for (let left = start + first * tileWidth; left < WIDTH; left += tileWidth)
      stripe(images.grama, v, left, left + tileWidth, y)
    paint.globalAlpha = 1
  }

  function pavement(camera) {
    const farEdge = Math.round(toScreen(0, GATE_Z - camera).y)
    for (let y = HORIZON + 8; y < HEIGHT; y++) {
      // Interseção de cada linha da tela com o plano horizontal da alameda.
      const z = CAMERA_HEIGHT / (y + .5 - HORIZON)
      const { scale } = toScreen(0, z)
      const worldZ = z + camera
      grassRow(worldZ, scale, y)
      if (y < farEdge) continue
      const section = Math.floor(worldZ / FLOOR_SECTION)
      const fraction = worldZ / FLOOR_SECTION - section
      const v = section % 2 ? 1 - fraction : fraction
      const inner = ROAD_EDGE * scale
      const outer = SIDEWALK_EDGE * scale
      const left = WIDTH / 2 - inner, right = WIDTH / 2 + inner
      stripe(images['caminho-molhado'], v, left, right, y)
      stripe(images['calcada-esquerda'], v, WIDTH / 2 - outer, left, y)
      stripe(images['calcada-direita'], v, right, WIDTH / 2 + outer, y)
    }
  }

  function sideFences(camera) {
    const texture = images['grade-lateral']
    const half = WIDTH / 2
    const edge = FENCE_EDGE * FOCAL_LENGTH
    const far = Math.ceil(edge / (GATE_Z - camera))
    for (let offset = far; offset < half; offset++) {
      // As laterais são dois planos verticais, com as barras no mesmo eixo da alameda.
      const z = edge / (offset + .5)
      const point = toScreen(0, z)
      const height = 1.3 * point.scale
      const u = (z + camera) / 1.42 % 1
      const column = Math.floor(u * texture.width)
      for (const x of [half - offset - 1, half + offset]) {
        paint.drawImage(texture, column, 0, 1, texture.height, x, Math.round(point.y - height), 1, Math.ceil(height))
      }
    }
  }

  function drawPark(ctx, camera) {
    if (camera !== lastCamera) {
      const forestZoom = 1 + camera * .004
      // ao fundo, os prédios da Fase 3 aparecem pelo recorte da mata (o céu da mata é transparente); andam bem devagar
      paint.fillStyle = '#17102b'
      paint.fillRect(0, 0, WIDTH, HEIGHT)
      const city = images.predios, cityH = 165, cityW = cityH * city.width / city.height
      paint.drawImage(city, -Math.min(camera * .9, cityW - WIDTH), 0, cityW, cityH)
      paint.drawImage(images['mata-recortada'], WIDTH * (1 - forestZoom) / 2, HORIZON * (1 - forestZoom),
        WIDTH * forestZoom, HEIGHT * forestZoom)
      pavement(camera)
      for (const [z, x, index, width] of trees) billboard(`arvore-${index}`, x, z, camera, width)
      sideFences(camera)
      billboard('portao', 0, GATE_Z, camera, 7.7)
      for (let i = banks.length - 1; i >= 0; i--) {
        const [z] = banks[i]
        billboard('poste', -3.98, z - .21, camera, .68)
        billboard('poste', 3.98, z - .05, camera, .68)
      }
      lastCamera = camera
    }
    ctx.drawImage(scene, 0, 0, WIDTH, HEIGHT)
  }
  // Onde estão as lâmpadas dos postes na tela: { x, y (a lâmpada), base (o pé do poste), k (tamanho em relação a um poste de perto) }
  drawPark.lamps = (camera) => {
    const list = []
    const image = images.poste
    for (const [z] of banks) {
      for (const [x, dz] of [[-3.98, .21], [3.98, .05]]) {
        const depth = z - dz - camera
        if (depth < 1.25) continue
        const point = toScreen(x, depth)
        const w = .68 * point.scale, h = w * image.height / image.width
        if (point.x < -60 || point.x > WIDTH + 60) continue
        list.push({ x: point.x, y: point.y - h * .9, base: point.y, k: Math.max(.2, Math.min(1.4, h / 130)), intensidade: .9 })
      }
    }
    return list
  }
  return drawPark
}
