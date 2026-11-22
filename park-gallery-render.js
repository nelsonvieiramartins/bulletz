import { PARK_VIEW, WIDTH, HEIGHT, DEATH_TIME, PLAYER_ROLL_TIME, ROBOT_ROLL_TIME, enemyBox, propBox, ground, weapons } from './park-gallery-core.js?v=25'
import { drawLampLights, drawNightShade } from './FX/iluminacao_fx/postes.js?v=7'   // a iluminação dos postes do jogo
import { createParkScenery, sceneCamera, sceneTravel, sceneryActor, sceneryFiles, WAVE_DISTANCE } from './park-gallery-scenery.js?v=13'

const spriteFiles = {
  run: 'operador-corrida', fire: 'operador-disparo', roll: 'operador-esquiva', fall: 'operador-queda',
  robot: 'robo-idle', robotFire: 'robo-disparo', robotRoll: 'robo-esquiva', robotDeath: 'robo-explosao'
}
const HERO_STRETCH = 1.12   // Operador um pouco esticado na vertical
const WRECK_FADE_AFTER = 1.55
const WRECK_DURATION = 2
const spriteFrame = progress => Math.max(0, Math.min(7, Math.floor(progress * 8)))
const fxColor = ['#ffc979', '#ff764a', '#ffebad']

export async function createGalleryRenderer(canvas) {
  const ctx = canvas.getContext('2d')
  const images = {}
  const paths = {
    ...sceneryFiles,
    medal: 'assets/medalha-bulletz.png',
    ...Object.fromEntries(Object.entries(spriteFiles).map(([key, file]) => [key, 'assets/fase3.1/' + file + '.png']))
  }
  await Promise.all(Object.entries(paths).map(async ([key, path]) => {
    const image = new Image()
    image.src = path + (sceneryFiles[key] ? '?v=6' : spriteFiles[key] ? '?v=5' : '')
    await image.decode()
    images[key] = image
  }))
  const drawScenery = createParkScenery(images)

  function box(paint, x, y, w, h, color) {
    paint.fillStyle = color
    paint.fillRect(Math.round(x), Math.round(y), w, h)
  }
  function poly(paint, points, color) {
    paint.fillStyle = color
    paint.beginPath()
    for (const [i, point] of points.entries()) {
      if (i) paint.lineTo(...point)
      else paint.moveTo(...point)
    }
    paint.closePath()
    paint.fill()
  }
  function line(paint, x1, y1, x2, y2, color, thickness = 1) {
    paint.strokeStyle = color; paint.lineWidth = thickness
    paint.beginPath(); paint.moveTo(x1, y1); paint.lineTo(x2, y2); paint.stroke()
  }
  function ellipse(paint, x, y, rx, ry, color) {
    paint.fillStyle = color
    paint.beginPath(); paint.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2); paint.fill()
  }
  function text(value, x, y, size, color = '#ffe2ae', align = 'center') {
    ctx.textAlign = align
    ctx.font = `bold ${size}px monospace`
    ctx.fillStyle = '#150c22'
    ctx.fillText(value, x + 1, y + 1)
    ctx.fillStyle = color
    ctx.fillText(value, x, y)
  }


  function atlas(sheet, frame, x, y, scale, face = 1, stretch = 1) {
    const size = 256
    ctx.save()
    ctx.translate(Math.round(x), Math.round(y))
    ctx.scale(scale * face, scale * stretch)
    ctx.drawImage(images[sheet], frame * size, 0, size, size, -108, -222, size, size)
    ctx.restore()
  }


  // Sombra do personagem: a própria silhueta do quadro, achatada e deitada no chão (sem cor nova ao pegar upgrade)
  function silhouetteShadow(sheet, frame, x, y, scale, face = 1, stretch = 1) {
    const size = 256
    ctx.save()
    ctx.translate(Math.round(x), Math.round(y))
    ctx.transform(scale * face, 0, scale * face * .42, -scale * stretch * .17, 0, 0)
    ctx.globalAlpha = .34
    ctx.filter = 'brightness(0) blur(2.5px)'   // mais difusa e mais leve
    ctx.drawImage(images[sheet], frame * size, 0, size, size, -108, -222, size, size)
    ctx.restore()
  }

  // Caixa de cobertura em 3D: frente, lateral e tampo recebem as texturas das tábuas (caixa-faces.png: 4 variantes por nível de dano) e,
  // quando quebra, vira a pilha de destroços. A lateral e o tampo são deformados para seguir a perspectiva da alameda.
  function texturedFace(image, col, row, origin, u, v) {
    const C = 192
    ctx.save()
    ctx.transform(u[0] / C, u[1] / C, v[0] / C, v[1] / C, origin[0], origin[1])
    ctx.drawImage(image, col * C, row * C, C, C, 0, 0, C, C)
    ctx.restore()
  }

  function drawCoverCrate(p, x, y, w, h) {
    const d = 17, vx = WIDTH / 2
    const base = y + h
    const right = x + w / 2 < vx   // caixa à esquerda do centro: aparece a lateral direita; à direita, a esquerda
    const bx0 = x + (vx - x) * .12, bx1 = x + w + (vx - x - w) * .12
    const run = right ? -1 : 1
    // sombra no chão: a pegada da caixa escurece o piso e se espalha um pouco para o lado oposto ao centro da alameda
    ellipse(ctx, p.x + run * 7, base - d * .35, w * .70, d * 1.15, '#0a061266')
    ellipse(ctx, p.x + run * 3, base - d * .3, w * .60, d * .85, '#07040d88')
    if (p.hp <= 0) {   // destroços
      const dw = w * 1.3, dh = dw * images['caixa-destrocos'].height / images['caixa-destrocos'].width
      ctx.save()
      ctx.imageSmoothingEnabled = true
      ctx.drawImage(images['caixa-destrocos'], p.x - dw / 2, base - dh + 3, dw, dh)
      ctx.restore()
      return
    }
    ellipse(ctx, p.x, base - 1, w * .54, 3.2, '#040208aa')
    const ratio = p.hp / 8
    const row = ratio > .85 ? 0 : ratio > .6 ? 1 : ratio > .3 ? 2 : 3   // nível de dano
    const tex = images['caixa-faces']
    ctx.save()
    ctx.imageSmoothingEnabled = true
    ctx.imageSmoothingQuality = 'high'
    if (p.flash > 0) ctx.filter = 'brightness(1.55)'
    const wood = '#5b2d12'   // miolo escuro: as rasgaduras do dano mostram madeira por dentro, não o cenário
    poly(ctx, [[x, y], [x + w, y], [bx1, y - d], [bx0, y - d]], '#7b4720')
    box(ctx, x, y, w, h, wood)
    if (right) {   // lateral direita (vai para o fundo)
      poly(ctx, [[x + w, y], [bx1, y - d], [bx1, base - d], [x + w, base]], wood)
      texturedFace(tex, 1, row, [x + w, y], [bx1 - x - w, -d], [0, h])
      poly(ctx, [[x + w, y], [bx1, y - d], [bx1, base - d], [x + w, base]], '#0a05103c')
    } else {       // lateral esquerda
      poly(ctx, [[x, y], [bx0, y - d], [bx0, base - d], [x, base]], wood)
      texturedFace(tex, 1, row, [bx0, y - d], [x - bx0, d], [0, h])
      poly(ctx, [[x, y], [bx0, y - d], [bx0, base - d], [x, base]], '#0a05103c')
    }
    // tampo: trapézio exato (a borda de trás é mais estreita), em faixas de 1 px para encaixar na frente e na lateral
    const C = 192, rows = Math.ceil(d)
    for (let i = 0; i < rows; i++) {
      const t0 = i / rows, t1 = (i + 1) / rows
      const l0 = bx0 + (x - bx0) * t0, r0 = bx1 + (x + w - bx1) * t0
      const inset = 10   // tira a moldura da textura: as bordas do tampo vêm da frente e da lateral
      ctx.drawImage(tex, 3 * C + inset, row * C + inset + t0 * (C - 2 * inset), C - 2 * inset, (C - 2 * inset) * (t1 - t0) + .6, l0, y - d + i, r0 - l0, 1.25)
    }
    poly(ctx, [[x, y], [x + w, y], [bx1, y - d], [bx0, y - d]], '#ffe8b81a')
    texturedFace(tex, 0, row, [x, y], [w, 0], [0, h])                       // frente
    box(ctx, x, y - 1, w, 1.4, '#2b1409')                                    // emenda reta entre o tampo e a frente
    ctx.restore()
  }

  function drawProp(p) {
    if (p.cover) { const { x, y, w, h } = propBox(p); drawCoverCrate(p, x, y, w, h); return }
    if (p.hp <= 0) {
      ellipse(ctx, p.x, ground(p.depth), 9, 2, '#191522c0')
      for (let i = 0; i < 3; i++) box(ctx, p.x - 7 + i * 5, ground(p.depth) - i % 2 - 2, 4, 2, '#74605e')
      return
    }
    const { x, y, w, h } = propBox(p)
    ellipse(ctx, p.x + 1, y + h, w * .56, 3, '#10101d99')
    const top = p.type === 'stone' ? '#74798a' : p.type === 'crate' ? '#9e6951' : '#62958f'
    const base = p.type === 'stone' ? '#464856' : p.type === 'crate' ? '#684336' : '#2a5760'
    box(ctx, x, y + 3, w, h - 3, p.flash > 0 ? '#d5ada3' : base)
    poly(ctx, [[x, y + 3], [x + 3, y], [x + w - 2, y], [x + w, y + 3]], top)
    if (p.type !== 'stone') {
      box(ctx, x + 2, y + 5, w - 4, 2, top)
      box(ctx, x + 2, y + h - 4, w - 4, 2, top)
      if (p.type === 'power') text('⚡', p.x, y + h - 4, 9, '#9ffff2')
      if (p.type === 'life') ctx.drawImage(images.medal, p.x - 3, y + h - 12, 6, 8)
    }
  }

  function drawEnemy(e, time) {
    if (e.hp <= 0 && e.dead >= WRECK_DURATION) return
    const bounds = enemyBox(e), floor = ground(e.depth)
    const warning = e.warn > 0
    const age = e.warnDuration ? 1 - e.warn / e.warnDuration : 0
    ctx.save()
    if (e.hp <= 0) ctx.globalAlpha = Math.min(1, (WRECK_DURATION - e.dead) / (WRECK_DURATION - WRECK_FADE_AFTER))
    else if (e.age < .62) ctx.globalAlpha = Math.max(0, Math.min(1, (e.age - .4) / .2))   // o teleporte (FX do jogo) dura ~.5 s: o corpo aparece no fim
    ellipse(ctx, e.x, floor, bounds.w * .55, 3, '#120d1ca3')
    if (e.hp > 0 && e.flash > 0) ctx.filter = 'brightness(1.75) saturate(0.72)'
    if (e.hp <= 0) {
      atlas('robotDeath', spriteFrame(e.dead / .85), e.x, floor, bounds.h / 187)
    } else if (e.roll) {
      atlas('robotRoll', spriteFrame(e.roll.elapsed / ROBOT_ROLL_TIME), e.x, floor, bounds.h / 187, e.roll.direction)
    } else if (e.shotFlash > 0 || warning) {
      const frame = e.shotFlash > 0 ? 3 + Math.min(4, Math.floor((.24 - e.shotFlash) * 21))
        : Math.min(2, Math.floor(age * 3))
      atlas('robotFire', frame, e.x, floor, bounds.h / 187)
    } else {
      atlas('robot', Math.floor(time * 9 + e.x * .1) % 9, e.x, floor, bounds.h / 187)
    }
    ctx.filter = 'none'
    if (warning && e.hp > 0) {
      const y = bounds.y - 6
      box(ctx, e.x - 9, y, 18, 2, '#201018')
      box(ctx, e.x - 9, y, 18 * age, 2, '#ff825d')
    }
    if (e.type === 'blindado' && e.hp > 0 && !e.roll) box(ctx, e.x - 7, bounds.y + 3, 14 * e.hp / e.maxHp, 1, '#73bacf')
    ctx.restore()
  }

  function drawHero(p, game) {
    const travel = game.advance?.progress ?? 0
    const perspective = 1 - .08 * Math.sin(Math.PI * travel)
    if (!game.advance && !p.dead && !p.roll && p.inv > .35 && p.hurt <= 0 && Math.floor(game.clock * 16) % 2) return
    let sheet = 'fire', frame = 0, face = p.face
    if (p.dead) { sheet = 'fall'; frame = spriteFrame((DEATH_TIME - game.deathTime) / .95) }
    else if (travel > 0) { sheet = 'run'; frame = Math.floor(p.stride / 10) % 8; face = 1 }
    else if (p.roll > 0) {
      sheet = 'roll'; frame = spriteFrame(1 - p.roll / PLAYER_ROLL_TIME); face = p.rollDir
    } else if (p.duck) { sheet = 'roll'; frame = 6 }
    else if (p.hurt > .15) { sheet = 'fall'; frame = 1 }
    else if (p.flash > 0) frame = 2 + Math.min(3, Math.floor((.09 - p.flash) * 45))
    else if (Math.abs(p.vx) > 7) { sheet = 'run'; frame = Math.floor(p.stride / 10) % 8 }
    if (!p.dead) silhouetteShadow(sheet, frame, p.x, p.y, .5 * perspective, face, HERO_STRETCH)
    ctx.save()
    if (p.hurt > 0) ctx.filter = 'brightness(1.45) saturate(1.55)'
    // ao morrer o corpo cai mais para baixo, até onde ficava a sombra
    atlas(sheet, frame, p.x, p.y + (p.dead ? 17 * Math.min(1, frame / 6) : 0), .5 * perspective, face, HERO_STRETCH)
    ctx.restore()
  }

  // options.hud = false: sem nome do chefe, barra, medalhas e avisos (o jogo principal desenha o HUD dele)
  function draw(game, aim, options = {}) {
    const showHud = options.hud !== false
    ctx.setTransform(2, 0, 0, 2, 0, 0)
    ctx.imageSmoothingEnabled = false
    const camera = sceneCamera(game)
    const movement = sceneTravel(game)
    drawScenery(ctx, camera)
    // os postes da frente iluminam mais (e pegam mais nos personagens); os do fundo são fracos
    const lampPower = l => Math.min(1, .22 + .85 * Math.pow(Math.min(1, l.k), 1.15))
    const lampSize = l => Math.max(.4, l.k) * 1.55   // o halo acompanha o tamanho do poste na perspectiva e ficou maior que o original
    // Noite: escurece o parque e deixa claro o alcance de cada poste (a luz acende por cima, depois dos personagens)
    const lamps = drawScenery.lamps(camera)
    if (lamps.length) {
      // noite mais fechada: duas passadas da sombra (a segunda mais leve); só os postes iluminam
      const night = lamps.map(l => ({ x: l.x, y: (l.y - .56 * HEIGHT) / .44, intensidade: lampPower(l), escala: lampSize(l) }))
      for (const alpha of [1, .55]) {
        ctx.save()
        ctx.globalAlpha = alpha
        drawNightShade(ctx, night, WIDTH, HEIGHT, HEIGHT)
        ctx.restore()
      }
    }
    // objetos do mapa do trecho de agora e, durante o avanço, os do próximo trecho chegando de longe (andam com o cenário)
    const incoming = (game.incoming || []).flatMap((list, i) => (list || [])
      .filter(p => p.cover || (game.advance && i === 0))
      .map(p => ({ depth: p.depth, kind: 'prop', value: p, travel: movement - (i + 1) * WAVE_DISTANCE })))
    const near = () => false   // as caixas de cobertura entram na ordem normal de profundidade: o Operador (mais perto) é desenhado por cima
    const actors = [...game.props.filter(p => !near(p)).map(p => ({ depth: p.depth, kind: 'prop', value: p, travel: movement })),
      ...incoming.filter(a => !near(a.value)),
      ...game.enemies.map(e => ({ depth: e.depth, kind: 'enemy', value: e, travel: movement }))]
    // quem está mais longe da câmera é desenhado primeiro (conta também o quanto o trecho ainda vai avançar): robô na frente da caixa passa por cima, atrás passa por trás
    const away = a => PARK_VIEW.cameraHeight / (ground(a.depth) - PARK_VIEW.horizon) - a.travel
    actors.sort((a, b) => away(b) - away(a))
    function drawActorAt(actor) {
      const { x } = actor.value
      const y = ground(actor.depth)
      const point = sceneryActor(x, y, actor.travel)
      if (!point) return
      ctx.save()
      ctx.translate(point.x - x * point.scale, point.y - y * point.scale)
      ctx.scale(point.scale, point.scale)
      if (actor.kind === 'prop') drawProp(actor.value)
      else drawEnemy(actor.value, game.clock)
      ctx.restore()
    }
    for (const actor of actors) drawActorAt(actor)
    for (const e of game.enemies) {
      if (e.hp <= 0 || e.warn <= 0 || !e.target) continue
      const low = e.type === 'punk' && e.volleys % 2 === 1
      const color = low ? '#ffdf777c' : '#fe746793'
      ellipse(ctx, e.target.x, e.target.floor, 12 + e.warn * 4, 4, color)
      box(ctx, e.target.x - 1, e.target.floor - 3, 2, 5, low ? '#ffe183' : '#ffc6aa')
    }
    if (game.mode !== 'ready') drawHero(game.player, game)
    ctx.fillStyle = 'rgba(6, 8, 25, .20)'   // véu da noite sobre personagens e objetos; só a luz dos postes (abaixo) clareia
    ctx.fillRect(0, 0, WIDTH, HEIGHT)
    for (const l of lamps) {   // luz do poste e poça de luz no chão, do tamanho de cada poste
      const lamp = [{ x: l.x, y: l.y, intensidade: lampPower(l), escala: lampSize(l) }]
      drawLampLights(ctx, lamp, l.base - 14, game.clock, false)   // só a luz da lâmpada: sem poça de luz nem reflexo no chão
    }
    for (const b of game.bombs) {
      if (b.age < 0) continue
      const t = b.age / b.travel, radius = b.radius * (.38 + t * .62)
      line(ctx, b.x, b.y, b.x - (b.tx - b.sx) * .055, b.y - (b.ty - b.sy) * .055, '#f283657d', 2)
      ellipse(ctx, b.x, b.y, radius, radius * .68, '#ff6d5d')
      box(ctx, b.x - 1, b.y - 1, 2, 2, '#ffe7a4')
    }
    for (const f of game.fx) {
      ctx.globalAlpha = Math.min(1, f.ttl * 7)
      if (f.type === 'trace') { line(ctx, f.x, f.y, f.tx, f.ty, '#2a1018', 3.6); line(ctx, f.x, f.y, f.tx, f.ty, f.color, 2.2) }   // tiro grosso, com contorno
      else box(ctx, f.x, f.y, 2, 2, f.color)
    }
    ctx.globalAlpha = 1
    const boss = game.enemies.find(e => e.type === 'punk' && e.hp > 0)
    if (boss && showHud) {
      text(boss.hp > boss.maxHp / 2 ? 'ROBÔ COMANDANTE' : 'COMANDANTE · FÚRIA', 240, 29, 8)
      box(ctx, 171, 33, 138, 5, '#261627')
      box(ctx, 172, 34, 136 * boss.hp / boss.maxHp, 3, '#f36566')
    }
    if (game.mode === 'play') {
      if (!game.advance) {
        const color = game.boost > 0 ? '#94f2ff' : '#ffe9b0'
        for (const [x1, y1, x2, y2] of [[-9, 0, -4, 0], [4, 0, 9, 0], [0, -9, 0, -4], [0, 4, 0, 9]]) {
          line(ctx, aim.x + x1, aim.y + y1, aim.x + x2, aim.y + y2, '#180a20', 3)
          line(ctx, aim.x + x1, aim.y + y1, aim.x + x2, aim.y + y2, color, 1)
        }
        box(ctx, aim.x, aim.y, 1, 1, color)
      }
      if (showHud) {
        for (let i = 0; i < 3; i++) {
          ctx.globalAlpha = i < game.player.lives ? 1 : .22
          ctx.drawImage(images.medal, 8 + i * 13, 35, 10, 14)
        }
        ctx.globalAlpha = 1
        if (game.noticeTime > 0) text(game.notice, WIDTH / 2, 62, 12)
      }
      if (!game.advance && game.weapon === 'dispersora' && Math.hypot(aim.x - game.player.x, aim.y - game.player.y + 26) > weapons.dispersora.range + (game.boost > 0 ? 34 : 0))
        text('FORA DE ALCANCE', aim.x, Math.min(HEIGHT - 12, aim.y + 19), 6, '#ffb47f')
    }
  }
  return draw
}
