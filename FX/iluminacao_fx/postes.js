// Iluminação dos postes a partir do protótipo Canvas 2D em index.html.
// A queda linear da luz e o produto escalar com a normal são calculados uma vez para a calçada.
export const posteAlcance = 108
const pisoLargura = 176, pisoAltura = 41, pisoCentro = pisoLargura / 2
let luzDoPiso
let mascaraNoturna
let aberturaDoPoste
const reflexosDaCidade = new WeakMap()

function mapaDeJanelas(imagem) {
  const existente = reflexosDaCidade.get(imagem)
  if (existente) return existente
  const mapa = document.createElement('canvas')
  mapa.width = Math.min(imagem.width, 1440)
  mapa.height = Math.max(1, Math.round(mapa.width * imagem.height / imagem.width))
  const ctx = mapa.getContext('2d')
  ctx.drawImage(imagem, 0, 0, mapa.width, mapa.height)
  const pixels = ctx.getImageData(0, 0, mapa.width, mapa.height)
  for (let i = 0; i < pixels.data.length; i += 4) {
    const [r, g, b, alpha] = [pixels.data[i], pixels.data[i + 1], pixels.data[i + 2], pixels.data[i + 3]]
    // Só as janelas quentes entram na máscara. A paleta violeta do céu e das fachadas fica fora.
    const brilho = Math.min(1, Math.max(0, (r - 174) / 65), Math.max(0, (g - b - 28) / 65))
    pixels.data[i] = 255
    pixels.data[i + 1] = 173
    pixels.data[i + 2] = 84
    pixels.data[i + 3] = Math.round(alpha * brilho * .48)
  }
  ctx.putImageData(pixels, 0, 0)

  const difuso = document.createElement('canvas')
  difuso.width = mapa.width
  difuso.height = mapa.height
  const luz = difuso.getContext('2d')
  luz.filter = 'blur(1.5px)'
  luz.drawImage(mapa, 0, 0)
  luz.filter = 'none'
  luz.drawImage(mapa, 0, 0)
  reflexosDaCidade.set(imagem, difuso)
  return difuso
}

export function drawCityWindows(ctx, imagem, x, y, largura, altura, tempo) {
  ctx.save()
  ctx.globalCompositeOperation = 'screen'
  ctx.globalAlpha = .20 + .025 * Math.sin(tempo * .75)
  ctx.drawImage(mapaDeJanelas(imagem), x, y, largura, altura)
  ctx.restore()
}

function mapaDoPiso() {
  if (luzDoPiso) return luzDoPiso
  luzDoPiso = document.createElement('canvas')
  luzDoPiso.width = pisoLargura
  luzDoPiso.height = pisoAltura
  const ctx = luzDoPiso.getContext('2d')
  const pixels = ctx.createImageData(pisoLargura, pisoAltura)
  const altura = y => y < 24 ? 1 : Math.max(0, 1 - (y - 24) * .22)
  for (let y = 0; y < pisoAltura; y++) {
    // Estima a normal da superfície pelo desnível do meio-fio.
    const ny = (altura(y - 2) - altura(y + 2)) * 1.4, nz = .85
    const normal = Math.hypot(ny, nz)
    for (let x = 0; x < pisoLargura; x++) {
      const dx = pisoCentro - x, dy = -y - 9, dz = 62
      const queda = Math.max(0, 1 - Math.hypot(dx, dy * 1.55) / pisoCentro)
      const angulo = Math.max(0, (ny * dy + nz * dz) / (normal * Math.hypot(dx, dy, dz)))
      const borda = Math.min(1, y / 5, (pisoAltura - 1 - y) / 7)
      const i = (y * pisoLargura + x) * 4
      pixels.data[i] = 255
      pixels.data[i + 1] = 155 + Math.round(64 * queda)
      pixels.data[i + 2] = 58 + Math.round(95 * queda)
      pixels.data[i + 3] = Math.round(135 * queda * angulo * borda)
    }
  }
  ctx.putImageData(pixels, 0, 0)
  return luzDoPiso
}

function halo(ctx, x, y, raio, stops) {
  const grad = ctx.createRadialGradient(x, y, 0, x, y, raio)
  for (const [ponto, cor] of stops) grad.addColorStop(ponto, cor)
  ctx.fillStyle = grad
  ctx.fillRect(x - raio, y - raio, raio * 2, raio * 2)
}

// Escurece a cena já desenhada e recorta a sombra dentro do alcance de cada luminária.
// A máscara fica em resolução de jogo e reaproveita a mesma abertura em todos os postes.
export function drawNightShade(ctx, postes, largura, altura, topoPiso) {
  if (!mascaraNoturna) mascaraNoturna = document.createElement('canvas')
  if (mascaraNoturna.width !== largura) mascaraNoturna.width = largura
  if (mascaraNoturna.height !== altura) mascaraNoturna.height = altura
  const sombra = mascaraNoturna.getContext('2d')
  sombra.globalCompositeOperation = 'source-over'
  sombra.globalAlpha = 1
  sombra.clearRect(0, 0, largura, altura)
  sombra.fillStyle = 'rgba(6, 8, 25, .54)'
  sombra.fillRect(0, 0, largura, altura)

  if (!aberturaDoPoste) {
    aberturaDoPoste = document.createElement('canvas')
    aberturaDoPoste.width = aberturaDoPoste.height = posteAlcance * 2
    halo(aberturaDoPoste.getContext('2d'), posteAlcance, posteAlcance, posteAlcance, [
      [0, 'rgba(0, 0, 0, 1)'],
      [.36, 'rgba(0, 0, 0, .94)'],
      [.66, 'rgba(0, 0, 0, .48)'],
      [1, 'rgba(0, 0, 0, 0)']
    ])
  }
  sombra.globalCompositeOperation = 'destination-out'
  for (const { x, y, intensidade, escala = 1 } of postes) {
    const centroY = y + (topoPiso - y) * .56
    const raioX = posteAlcance * escala, raioY = posteAlcance * 1.1 * escala
    sombra.globalAlpha = intensidade
    sombra.drawImage(aberturaDoPoste, x - raioX, centroY - raioY, raioX * 2, raioY * 2)
  }
  // Escurece apenas os pixels já cobertos pela camada do parque, inclusive nas bordas das copas.
  ctx.save()
  ctx.globalCompositeOperation = 'source-atop'
  ctx.drawImage(mascaraNoturna, 0, 0)
  ctx.restore()
}

// Dois planos: luz junto à luminária e poça de luz sobre a calçada.
export function drawLampLights(ctx, postes, topoPiso, tempo, comPiso = true) {   // cada poste pode ter 'escala' (1 = tamanho original)   // comPiso = false: só a luz da lâmpada, sem a poça de luz no chão
  if (!postes.length) return
  const piso = comPiso ? mapaDoPiso() : null
  ctx.save()
  ctx.globalCompositeOperation = 'screen'
  for (const { x, y, intensidade, escala = 1 } of postes) {
    const pulso = intensidade * (.95 + .034 * Math.sin(tempo * 2.1 + y + x * .009))
    ctx.globalAlpha = pulso
    halo(ctx, x, y, 56 * escala, [
      [0, 'rgba(255, 242, 202, .47)'],
      [.17, 'rgba(255, 186, 89, .27)'],
      [.48, 'rgba(255, 133, 64, .10)'],
      [1, 'rgba(255, 112, 39, 0)']
    ])
    if (piso) ctx.drawImage(piso, x - pisoCentro, topoPiso, pisoLargura, pisoAltura)
  }
  ctx.restore()
}

// Luz ambiente mais suave sobre personagens, veículos e objetos no primeiro plano.
export function drawLampSpill(ctx, postes, topoPiso) {
  if (!postes.length) return
  ctx.save()
  ctx.globalCompositeOperation = 'soft-light'
  for (const { x, y, intensidade } of postes) {
    ctx.globalAlpha = intensidade
    halo(ctx, x, y + (topoPiso - y) * .68, posteAlcance, [
      [0, 'rgba(255, 210, 138, .40)'],
      [.48, 'rgba(255, 183, 107, .19)'],
      [1, 'rgba(255, 174, 103, 0)']
    ])
  }
  ctx.restore()
}
