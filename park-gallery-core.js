export const WIDTH = 480, HEIGHT = 270
export const ADVANCE_TIME = 2.15
export const DEATH_TIME = 1.35
export const PLAYER_ROLL_TIME = .48
export const ROBOT_ROLL_TIME = .62
export const PARK_VIEW = { horizon: 96, focalLength: 125, cameraHeight: 286, road: 3.25, sidewalk: 4.33 }
export const weapons = {
  carabina: { name: 'CARABINA', delay: .17, damage: 2, range: 275, spread: 1.3, pellets: 1 },
  dispersora: { name: 'DISPERSORA', delay: .52, damage: 1, range: 148, spread: 12, pellets: 5 }
}
const enemyTypes = {
  skater: { hp: 4, interval: 1.8, warning: .63, speed: 75, points: 160 },
  beat: { hp: 5, interval: 1.9, warning: .66, speed: 0, points: 200 },
  grafite: { hp: 7, interval: 1.65, warning: .55, speed: 32, points: 270 },
  blindado: { hp: 9, interval: 1.9, warning: .74, speed: 0, points: 350 },
  punk: { hp: 38, interval: 1.35, warning: .94, speed: 46, points: 1800 }
}
export const rooms = [
  { name: 'TRILHA DAS PALMEIRAS',
    props: [[104, .56, 'crate'], [351, .66, 'power'], [265, .18, 'stone']],
    waves: [
      [[0, 'beat', 143, .33], [.6, 'skater', 375, .77], [1.2, 'beat', 294, .52]],
      [[0, 'grafite', 311, .46], [.45, 'skater', 95, .75], [.9, 'beat', 202, .21], [1.35, 'blindado', 389, .63]]
    ] },
  { name: 'MARGEM DO LAGO',
    props: [[131, .70, 'crate'], [298, .45, 'crate'], [389, .61, 'life'], [88, .20, 'stone']],
    waves: [
      [[0, 'beat', 158, .35], [.5, 'grafite', 323, .61], [1.1, 'skater', 392, .80], [1.35, 'blindado', 225, .62]],
      [[0, 'blindado', 278, .35], [.5, 'grafite', 374, .46], [1, 'beat', 115, .22], [1.4, 'skater', 188, .81], [1.8, 'beat', 333, .63]]
    ] },
  { name: 'PONTE DAS LUMINÁRIAS',
    props: [[120, .62, 'crate'], [360, .50, 'crate'], [240, .28, 'stone'], [395, .70, 'life']],
    waves: [
      [[0, 'skater', 110, .74], [.5, 'grafite', 380, .50], [1, 'beat', 250, .30]],
      [[0, 'beat', 150, .40], [.4, 'blindado', 340, .60], [.9, 'skater', 400, .78], [1.4, 'grafite', 90, .48]],
      [[0, 'blindado', 230, .40], [.4, 'skater', 100, .80], [.8, 'skater', 390, .76], [1.3, 'beat', 165, .25], [1.7, 'grafite', 340, .55]]
    ] },
  { name: 'JARDIM DAS ESTÁTUAS',
    props: [[100, .60, 'crate'], [380, .66, 'power'], [250, .35, 'stone'], [170, .20, 'stone']],
    waves: [
      [[0, 'grafite', 120, .55], [.5, 'grafite', 360, .52], [1, 'skater', 240, .78]],
      [[0, 'blindado', 150, .35], [.4, 'blindado', 340, .38], [.9, 'beat', 245, .22], [1.4, 'skater', 100, .80]],
      [[0, 'grafite', 100, .50], [.4, 'skater', 400, .80], [.8, 'beat', 200, .30], [1.2, 'blindado', 300, .60], [1.7, 'grafite', 380, .46], [2.1, 'skater', 150, .76]]
    ] },
  { name: 'MIRANTE DO AREIÃO',
    props: [[113, .65, 'power'], [366, .70, 'crate'], [249, .31, 'stone']],
    waves: [
      [[0, 'blindado', 168, .37], [.45, 'grafite', 375, .55], [1.0, 'skater', 105, .79]],
      [[0, 'punk', 256, .61]]
    ] }
]

export const ground = depth => 119 + 79 * depth
const clamp = (value, lo, hi) => Math.max(lo, Math.min(hi, value))
const moveTowards = (value, target, distance) => value + clamp(target - value, -distance, distance)
const contains = ({ x, y, w, h }, px, py) => px >= x && px <= x + w && py >= y && py <= y + h
const lerp = (a, b, t) => a + (b - a) * t
const propSize = { stone: 33, crate: 29, power: 25, life: 23 }

function walkableSpan(depth, margin) {
  const { horizon, focalLength, cameraHeight, sidewalk } = PARK_VIEW
  const span = (ground(depth) - horizon) * focalLength * sidewalk / cameraHeight
  return Math.min(WIDTH / 2 - 26, span - margin)
}

export function enemyBox(e) {
  // perspectiva de verdade: o tamanho acompanha a distância do chão à linha do horizonte (fundo = pequeno, perto = grande)
  const scale = (ground(e.depth) - PARK_VIEW.horizon) / 72
  const height = (e.type === 'punk' ? 76 : e.type === 'skater' ? 61 : 66) * scale
  const width = (e.type === 'punk' ? 43 : 33) * scale
  return { x: e.x - width / 2, y: ground(e.depth) - height, h: height, w: width }
}

export function propBox(prop) {
  const size = prop.cover ? 72 : propSize[prop.type] * (.55 + prop.depth * .65)   // a caixa de cobertura é grande e quase quadrada (sprite da caixa)
  const height = size * (prop.cover ? 1.04 : .72)
  return { x: prop.x - size / 2, y: ground(prop.depth) - height, w: size, h: height }
}

function playerBox(p) {
  const h = p.roll > 0 ? 24 : p.duck ? 29 : 58   // o Operador maior na tela: caixa proporcional
  return { x: p.x - 13, y: p.y - h, w: 26, h }
}

const COVER_DEPTH = 1.45   // a caixa de cobertura fica sempre mais ao fundo que o Operador: ele se abriga na frente dela
const coverX = [112, null, 372, null, 232, null, 404, null, 76, null, 316, null]   // caixas de cobertura: uma onda sim, outra não (null = sem caixa)

export function createGallery({ carry = {}, sound = () => {}, onResult = () => {}, onEvent = () => {} } = {}) {
  const game = { mode: 'ready', room: 0, wave: 0, clock: 0, enemies: [], props: [], bombs: [], fx: [],
    score: Math.max(0, Number(carry.score) || 0), shots: 0, hits: 0, defeated: 0,
    notice: '', noticeTime: 0, weapon: 'carabina', boost: 0, streak: 0, advance: null, incoming: null,
    player: { x: 240, y: 256, vx: 0, face: 1, duck: false, roll: 0,
      rollDir: 1, inv: 0, rollCooldown: 0, fire: 0, stride: 0, lives: clamp(Number(carry.lives) || 3, 1, 3) }
  }
  let schedule = [], spawnIndex = 0, waveTime = 0
  let phaseChanged = false
  const aim = { x: 240, y: 140 }

  function notice(text, time = 1.5) { game.notice = text; game.noticeTime = time }

  function openRoom(index) {
    game.room = index
    game.wave = 0
    game.player.x = 240
    game.player.y = 256
    game.player.roll = game.player.stride = 0
    game.enemies.length = game.bombs.length = 0
    openWave()
    notice(rooms[index].name, 1.7)
  }

  // Os objetos do mapa são do trecho da alameda: cada onda tem os seus (os de longe, por revezamento, e caixas de cobertura perto do jogador).
  // Ao avançar, os de agora passam para trás da câmera e os do próximo trecho chegam de longe, sem aparecer do nada.
  function makeProps(roomIndex, wave) {
    const room = rooms[roomIndex], count = room.waves.length
    const make = (x, depth, type, extra = {}) => {
      const probe = { x, depth, type, ...extra }
      const half = walkableSpan(depth, propBox(probe).w / 2)
      return { ...probe, x: clamp(x, WIDTH / 2 - half, WIDTH / 2 + half),
        hp: extra.cover ? 8 : type === 'stone' ? Infinity : type === 'crate' ? 4 : 2 }
    }
    // de longe ficam só os itens de energia e vida (as caixas e pedras do mapa saíram: a única caixa agora é a de cobertura)
    const items = room.props.filter(([, , type]) => type === 'power' || type === 'life')
    const list = items.filter((_, i) => i % count === wave).map(([x, depth, type]) => make(x, depth, type))
    const global = rooms.slice(0, roomIndex).reduce((sum, r) => sum + r.waves.length, 0) + wave
    const x1 = coverX[global % coverX.length]
    if (x1 !== null) {
      list.push(make(x1, COVER_DEPTH, 'crate', { cover: true }))
      if (room.waves[wave].length >= 4) list.push(make(WIDTH - x1, COVER_DEPTH, 'crate', { cover: true }))
    }
    return list
  }

  // objetos do trecho k ondas à frente (1 = a próxima, 2 = a seguinte), ou null se a fase acaba antes
  function aheadProps(k) {
    let room = game.room, wave = game.wave
    for (let i = 0; i < k; i++) {
      wave++
      if (wave >= rooms[room].waves.length) { room++; wave = 0 }
      if (room >= rooms.length) return null
    }
    return makeProps(room, wave)
  }

  function openWave() {
    game.props = makeProps(game.room, game.wave)
    game.incoming = [aheadProps(1), aheadProps(2)]   // as caixas aparecem lá no fundo duas ondas antes e vêm se aproximando a cada avanço
    schedule = rooms[game.room].waves[game.wave]
    spawnIndex = 0
    waveTime = -1
    game.advance = null
  }

  function start(bossOnly = false) {
    openRoom(bossOnly ? rooms.length - 1 : 0)
    if (bossOnly) { game.wave = rooms[game.room].waves.length - 1; openWave() }
    game.mode = 'play'
  }

  function spawn([, type, x, depth]) {
    const cfg = enemyTypes[type]
    const half = walkableSpan(depth, enemyBox({ type, x, depth }).w / 2)
    x = clamp(x, WIDTH / 2 - half, WIDTH / 2 + half)
    game.enemies.push({ type, x, home: x, depth, hp: cfg.hp, maxHp: cfg.hp, age: 0,
      cool: .68 + depth * .4, warn: 0, warnDuration: 0, target: null, flash: 0, shotFlash: 0,
      dead: -1, volleys: 0, drift: x < WIDTH / 2 ? 1 : -1, maxDepth: Math.min(1, depth + .48),
      aimTime: 0, roll: null, dodgeCooldown: .55 + depth * .22 })
    onEvent('spawn', { enemy: game.enemies[game.enemies.length - 1] })   // o jogo põe o teleporte
  }

  function burst(x, y, color, count = 7) {
    for (let n = 0; n < count; n++) {
      const angle = Math.random() * Math.PI * 2, speed = 28 + Math.random() * 100
      game.fx.push({ type: 'spark', x, y, vx: Math.cos(angle) * speed, vy: Math.sin(angle) * speed,
        color, ttl: .18 + Math.random() * .25 })
    }
  }

  function hitAt(x, y, damage) {
    let target = null, targetDepth = -1, targetBox = null
    for (const prop of game.props) {
      if (prop.hp <= 0 || prop.depth < targetDepth) continue
      const box = propBox(prop)
      if (contains(box, x, y)) { target = prop; targetDepth = prop.depth; targetBox = box }
    }
    for (const e of game.enemies) {
      if (e.hp <= 0 || e.age < .5 || e.depth <= targetDepth) continue   // só dá para acertar depois do teleporte
      const box = enemyBox(e)
      if (e.roll && e.roll.elapsed > .13 && e.roll.elapsed < .51) {
        box.y += box.h * .40
        box.h *= .60
        box.x -= box.w * .12
        box.w *= 1.24
      }
      if (contains(box, x, y)) { target = e; targetDepth = e.depth; targetBox = box }
    }
    if (!target) { burst(x, y, '#9eb5c4', 2); return false }
    const armoured = target.type === 'blindado'
    const protectedBody = armoured && y > targetBox.y + targetBox.h * .30
    target.hp = Math.max(0, target.hp - (protectedBody ? Math.max(1, damage - 1) : damage))
    target.flash = .10
    burst(x, y, protectedBody || target.type === 'stone' ? '#bddcf3' : '#ffd18a')
    onEvent('hit', { x, y, target })
    if (target.type === 'stone') return false
    if (target.hp === 0) {
      if (enemyTypes[target.type]) {
        target.dead = 0
        game.defeated++
        game.streak++
        game.score += enemyTypes[target.type].points + Math.min(8, game.streak - 1) * 20
        sound(target.type === 'punk' ? 'boss' : 'break')
        onEvent('kill', { target })
      } else {
        burst(target.x, ground(target.depth) - 4, target.type === 'crate' ? '#c99158' : '#92efff', 14)
        if (target.cover) onEvent('crate', { target })   // a caixa de cobertura explode
        sound('break')
        if (target.type === 'power') { game.boost = 10; notice('SOBRECARGA · 10 S'); sound('power') }
        if (target.type === 'life') {
          game.player.lives = Math.min(3, game.player.lives + 1)
          notice('VIDA EXTRA')
          sound('power')
        }
        if (!target.cover) game.score += 65
      }
    }
    return true
  }

  function fire() {
    const p = game.player, cfg = weapons[game.weapon]
    const boost = game.boost > 0
    const muzzle = { x: p.x + p.face * (p.duck ? 17 : 31), y: p.y - (p.duck ? 19 : 83) }   // ponta do cano na folha operador-disparo
    p.fire = cfg.delay * (boost ? .59 : 1)
    p.flash = .09
    game.shots++
    sound(game.weapon)
    let hit = false
    for (let i = 0; i < cfg.pellets; i++) {
      const spread = i === 0 && cfg.pellets > 1 ? 0 : cfg.spread
      const x = aim.x + (Math.random() * 2 - 1) * spread, y = aim.y + (Math.random() * 2 - 1) * spread
      const distance = Math.hypot(x - muzzle.x, y - muzzle.y)
      const range = cfg.range + (boost ? 34 : 0)
      const length = Math.min(1, range / Math.max(1, distance))
      const endX = lerp(muzzle.x, x, length), endY = lerp(muzzle.y, y, length)
      game.fx.push({ type: 'trace', ...muzzle, tx: endX, ty: endY, color: boost ? '#82e8ff' : '#ffcc76', ttl: .11 })
      if (distance <= range) hit = hitAt(x, y, cfg.damage + (boost ? 1 : 0)) || hit
      else burst(endX, endY, '#b67a6a', 2)
    }
    if (hit) { game.hits++; game.score += 5 }
    else game.streak = 0
  }

  function stepPlayer(dt, input) {
    const p = game.player
    p.fire -= dt
    p.flash = Math.max(0, (p.flash || 0) - dt)
    p.inv -= dt
    p.rollCooldown -= dt
    p.roll = Math.max(0, p.roll - dt)
    const dir = input.move
    // a arma aponta sempre para o centro da tela: na metade esquerda para a direita e na metade direita para a esquerda
    // Atirando, se a mira passa para o lado oposto ao da arma, ele vira para o lado da mira; ao parar de atirar volta à regra do meio da tela
    if (!p.roll) {
      if (input.fire && Math.abs(aim.x - p.x) > 8) p.face = aim.x > p.x ? 1 : -1
      else if (Math.abs(p.x - WIDTH / 2) > 3) p.face = p.x < WIDTH / 2 ? 1 : -1
    }
    if (input.roll && p.rollCooldown <= 0) {
      p.roll = PLAYER_ROLL_TIME; p.rollCooldown = .85; p.rollDir = Math.sign(dir) || p.face
      p.inv = Math.max(p.inv, .33)
      burst(p.x, p.y, '#92747f', 6)
    }
    p.duck = input.duck && !p.roll
    const before = p.x
    const shooting = input.fire && p.roll <= 0   // atirando: o personagem fica parado e o cursor move a mira; para andar, solte o tiro
    const desired = p.roll > 0 ? p.rollDir * 176 : shooting ? 0 : dir * (p.duck ? 53 : 142)
    p.vx = moveTowards(p.vx, desired, dt * 970)
    p.x = clamp(p.x + p.vx * dt, 22, WIDTH - 22)
    if (!p.roll && !shooting) p.y = moveTowards(p.y, input.forward ? 238 : 256, dt * 62)
    p.stride += Math.abs(p.x - before)
    if (input.swap && !p.roll) {
      game.weapon = game.weapon === 'carabina' ? 'dispersora' : 'carabina'
      p.fire = Math.max(p.fire, .15)
      sound('switch')
    }
    if (input.fire && p.fire <= 0 && p.roll <= 0) fire()
  }

  function emitShots(e) {
    const box = enemyBox(e), rage = e.type === 'punk' && e.hp <= e.maxHp / 2
    e.shotFlash = .24
    const offsets = e.type === 'punk' ? (rage ? [-62, -30, 0, 30, 62] : [-30, 0, 30])
      : e.type === 'grafite' ? [-12, 12] : [0]
    for (const [index, offset] of offsets.entries()) {
      const targetX = clamp(e.target.x + offset, 18, WIDTH - 18)
      game.bombs.push({ sx: e.x, sy: box.y + box.h * .39, x: e.x, y: box.y + box.h * .39,
        tx: targetX, ty: e.target.y, floor: e.target.floor, depth: e.depth, age: -.08 * index,
        travel: e.type === 'punk' ? .62 : .83, radius: e.type === 'punk' ? 5 : 4 })
    }
    sound('enemy')
  }

  function stepRobotRoll(e, dt) {
    const roll = e.roll
    roll.elapsed += dt
    const t = Math.min(1, roll.elapsed / ROBOT_ROLL_TIME)
    e.x = lerp(roll.from, roll.to, t * t * (3 - 2 * t))
    if (t === 1) e.roll = null
  }

  function tryRobotRoll(e, dt, left, right) {
    const target = enemyBox(e)
    const aimedAt = contains({ x: target.x - 5, y: target.y - 4, w: target.w + 10, h: target.h + 8 }, aim.x, aim.y)
    e.aimTime = aimedAt ? e.aimTime + dt : 0
    if (e.dodgeCooldown > 0 || e.aimTime < .22 || e.shotFlash > 0) return false

    let direction = Math.sign(e.x - aim.x) || (e.x - left > right - e.x ? -1 : 1)
    if ((direction < 0 ? e.x - left : right - e.x) < 24) direction *= -1
    const to = clamp(e.x + direction * (e.type === 'blindado' ? 32 : 44), left, right)
    if (Math.abs(to - e.x) < 16) return false
    e.roll = { elapsed: 0, from: e.x, to, direction }
    e.aimTime = 0
    e.dodgeCooldown = 3.4 + e.depth
    e.cool = Math.max(.25, e.cool)
    return true
  }

  function stepEnemies(dt) {
    for (const e of game.enemies) {
      e.age += dt
      e.flash = Math.max(0, e.flash - dt)
      e.shotFlash = Math.max(0, e.shotFlash - dt)
      if (e.hp <= 0) { e.dead += dt; continue }
      e.dodgeCooldown -= dt
      if (e.roll) { stepRobotRoll(e, dt); continue }
      const cfg = enemyTypes[e.type], rage = e.type === 'punk' && e.hp <= e.maxHp / 2
      if (rage && !phaseChanged) { phaseChanged = true; notice('COMANDANTE · RAJADA EM LEQUE', 2.1); sound('boss') }
      if (e.age < .45) continue
      if (e.warn > 0) {
        e.aimTime = 0
        e.warn -= dt
        if (e.warn <= 0) { emitShots(e); e.cool = cfg.interval * (rage ? .64 : 1); e.volleys++ }
        continue
      }
      const span = e.type === 'skater' ? 95 : e.type === 'punk' ? 76 : 46
      const half = walkableSpan(e.depth, enemyBox(e).w / 2)
      const left = Math.max(WIDTH / 2 - half, e.home - span)
      const right = Math.min(WIDTH / 2 + half, e.home + span)
      if (tryRobotRoll(e, dt, left, right)) continue
      if (cfg.speed) {
        e.x += e.drift * cfg.speed * (rage ? 1.35 : 1) * dt
        if (e.x < left) { e.x = left; e.drift = 1 }
        if (e.x > right) { e.x = right; e.drift = -1 }
        // quem anda vai se aproximando aos poucos (mais devagar quanto mais perto já está)
        e.depth = Math.min(e.maxDepth, e.depth + dt * (.03 + (1 - e.depth) * .08))
      }
      e.cool -= dt
      if (e.cool <= 0) {
        const p = game.player
        const low = e.type === 'punk' && e.volleys % 2 === 1
        e.warn = e.warnDuration = cfg.warning * (rage ? .76 : 1)
        e.target = { x: p.x, y: p.y - (low ? 8 : 27), floor: p.y }
      }
    }
  }

  function stepBombs(dt) {
    const p = game.player
    for (let i = game.bombs.length - 1; i >= 0; i--) {
      const b = game.bombs[i]
      b.age += dt
      if (b.age < 0) continue
      const t = clamp(b.age / b.travel, 0, 1)
      b.x = lerp(b.sx, b.tx, t); b.y = lerp(b.sy, b.ty, t)
      const depth = lerp(b.depth, (b.floor - ground(0)) / 79, t)
      // Caixa de cobertura (perto): protege quem está agachado atrás dela, na linha do tiro, e vai se desgastando. As de longe seguram o tiro que passa por elas.
      const shield = game.props.find(prop => prop.hp > 0 &&
        (prop.cover ? t > .78 && p.duck && !p.roll && Math.abs(b.x - prop.x) < propBox(prop).w / 2 + 3
          : Math.abs(prop.depth - depth) < .07 && contains(propBox(prop), b.x, b.y)))
      if (shield) {
        if (shield.cover) { shield.hp--; shield.flash = .12; if (shield.hp <= 0) { burst(shield.x, ground(shield.depth) - 20, '#e8903a', 14); sound('break'); onEvent('crate', { target: shield }) } }
        burst(b.x, b.y, shield.cover ? '#d9a06f' : '#f5a57e', shield.cover ? 6 : 7)
        game.bombs.splice(i, 1)
        continue
      }
      const box = playerBox(p)
      const nearDepth = Math.abs(ground(depth) - p.y) < 10
      if (nearDepth && p.inv <= 0 && p.lives > 0 && contains(box, b.x, b.y)) {
        p.lives--; p.inv = 1.1; p.hurt = .3; game.streak = 0
        burst(b.x, b.y, '#ff797a', 11); sound('hurt')
        game.bombs.splice(i, 1)
        if (p.lives <= 0) {
          p.dead = true
          game.mode = 'dying'; game.deathTime = DEATH_TIME
          return
        }
      } else if (t >= 1) {
        burst(b.tx, b.ty, '#f0ad7b', 4)
        game.bombs.splice(i, 1)
      }
    }
  }

  function stepEffects(dt) {
    for (const prop of game.props) if (prop.flash > 0) prop.flash = Math.max(0, prop.flash - dt)
    for (let i = game.fx.length - 1; i >= 0; i--) {
      const fx = game.fx[i]
      fx.ttl -= dt
      if (fx.ttl <= 0) game.fx.splice(i, 1)
      else if (fx.type === 'spark') { fx.x += fx.vx * dt; fx.y += fx.vy * dt; fx.vy += 150 * dt }
    }
  }

  function startAdvance() {
    const p = game.player
    game.bombs.length = 0
    game.advance = { elapsed: 0, progress: 0, x: p.x, y: p.y }
    p.roll = p.vx = p.flash = p.fire = 0
    p.duck = false
    notice('AVANÇANDO', ADVANCE_TIME - .30)
    game.score += 100
  }

  function stepAdvance(dt) {
    const advance = game.advance
    const p = game.player
    for (const enemy of game.enemies) enemy.dead += dt
    advance.elapsed += dt
    // Dá tempo para a explosão aparecer antes da corrida e abranda na chegada.
    const progress = clamp((advance.elapsed - .42) / (ADVANCE_TIME - .42), 0, 1)
    advance.progress = progress * progress * (3 - 2 * progress)
    const t = advance.progress
    p.x = lerp(advance.x, WIDTH / 2, t)
    p.y = lerp(advance.y, 256, t) - 7 * Math.sin(Math.PI * t)
    p.inv -= dt
    p.rollCooldown -= dt
    if (progress > 0) p.stride += dt * 137
    if (progress < 1) return

    game.enemies.length = 0
    if (game.wave + 1 < rooms[game.room].waves.length) {
      p.x = clamp(p.x, 22, WIDTH - 22)
      p.y = 256
      game.wave++; openWave(); notice('NOVA ONDA', 1.25)
    } else if (game.room + 1 < rooms.length) {
      openRoom(game.room + 1)
    } else {
      const accuracy = game.shots ? game.hits / game.shots : 0
      game.score += Math.round(accuracy * 1000) + p.lives * 150
      game.mode = 'win'; game.advance = null; sound('win'); onResult(true, game)
      return
    }
  }

  function step(dt, input) {
    if (game.mode === 'dying') {
      game.deathTime -= dt
      stepEffects(dt)
      if (game.deathTime <= 0) { game.mode = 'over'; onResult(false, game) }
      return
    }
    if (game.mode !== 'play') return
    game.clock += dt
    game.noticeTime -= dt
    game.boost = Math.max(0, game.boost - dt)
    game.player.hurt = Math.max(0, (game.player.hurt || 0) - dt)
    if (!game.advance) stepPlayer(dt, input)
    stepEffects(dt)
    if (game.advance) { stepAdvance(dt); return }
    waveTime += dt
    while (spawnIndex < schedule.length && waveTime >= schedule[spawnIndex][0]) spawn(schedule[spawnIndex++])
    stepEnemies(dt)
    stepBombs(dt)
    if (game.mode === 'play' && spawnIndex === schedule.length && game.enemies.every(e => e.hp <= 0)) startAdvance()
  }

  // A mira usa apenas a tela. A direção e a posição do personagem são tratadas separadamente.
  function setAim(x, y) { aim.x = clamp(x, 6, WIDTH - 6); aim.y = clamp(y, 6, HEIGHT - 6) }
  return { game, aim, setAim, start, step }
}
