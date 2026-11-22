import { WIDTH, HEIGHT, createGallery, rooms, weapons } from './park-gallery-core.js?v=24'
import { createGalleryRenderer } from './park-gallery-render.js?v=25'

const select = id => document.getElementById(id)
const canvas = select('gallery-game')
const overlay = select('gallery-overlay')
const title = select('gallery-title')
const detail = select('gallery-detail')
const action = select('gallery-action')
const hud = select('gallery-hud')
const touch = select('gallery-touch')
const params = new URLSearchParams(location.search)
const keys = new Set(), touchInput = new Set(), presses = new Set()
let pointer = null, tapFire = false, padBefore = []
let renderer, run, ready = false
let carry = {}
if (params.get('origem') === 'portao') {
  try {
    carry = JSON.parse(sessionStorage.getItem('bulletz.galleryCarry') || '{}') || {}
    sessionStorage.removeItem('bulletz.galleryCarry')
  } catch {}
}
const sounds = {
  carabina: ['assets/tiro-blaster.wav', .32], dispersora: ['assets/sfx/laser_blaster.wav', .42],
  switch: ['assets/sfx/ui_select.wav', .24], break: ['assets/sfx/explosion_crunch.wav', .28],
  power: ['assets/sfx/powerup_rise.wav', .44],
  hurt: ['assets/sfx/hit_hurt.wav', .42], enemy: ['assets/sfx/laser_pew.wav', .16],
  boss: ['assets/sfx/explosion_big.wav', .38], win: ['assets/sfx/jingle_victory.wav', .45]
}
const audio = new Map()
function sound(name) {
  if (!audio.has(name)) {
    const [path, volume] = sounds[name]
    const pool = Array.from({ length: name === 'enemy' || name === 'carabina' ? 3 : 2 }, () => {
      const voice = new Audio(path)
      voice.volume = volume
      return voice
    })
    audio.set(name, pool)
  }
  const pool = audio.get(name)
  const voice = pool.find(item => item.paused || item.ended) || pool[0]
  try { voice.currentTime = 0; voice.play().catch(() => {}) } catch {}
}

function showScreen(heading, message, button) {
  title.textContent = heading
  detail.textContent = message
  action.textContent = button
  overlay.hidden = false
  hud.hidden = touch.hidden = true
}

function setGameVisible() {
  overlay.hidden = true
  hud.hidden = false
  touch.hidden = !matchMedia('(pointer: coarse)').matches && navigator.maxTouchPoints === 0
}

function newRun() {
  run = createGallery({
    carry,
    sound,
    onResult: (won, game) => {
      const accuracy = game.shots ? Math.round(100 * game.hits / game.shots) : 0
      showScreen(won ? 'AREIÃO LIBERTADO' : 'FIM DE JOGO',
        `${game.score.toLocaleString('pt-BR')} pontos · ${game.defeated} inimigos · ${accuracy}% de precisão`,
        won ? 'Jogar de novo' : 'Tentar de novo')
    }
  })
}

function confirm() {
  if (!ready || run.game.mode === 'play' || run.game.mode === 'dying') return
  resetInput()
  if (run.game.mode === 'pause') run.game.mode = 'play'
  else {
    newRun()
    run.start(params.has('boss'))
  }
  setGameVisible()
  sound('switch')
}

function pause() {
  if (!ready || run.game.mode !== 'play') return
  run.game.mode = 'pause'
  resetInput()
  showScreen('JOGO EM PAUSA', rooms[run.game.room].name, 'Continuar')
}

function resetInput() {
  pointer = null
  tapFire = false
  keys.clear()
  presses.clear()
  touchInput.clear()
}

const handledKeys = new Set(['KeyA', 'KeyD', 'KeyW', 'KeyS', 'Space', 'ShiftLeft', 'ShiftRight', 'KeyG', 'KeyQ',
  'ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown', 'Escape'])
window.addEventListener('keydown', event => {
  if (handledKeys.has(event.code)) event.preventDefault()
  if (event.code === 'Escape' && !event.repeat) {
    if (run?.game.mode === 'pause') confirm()
    else pause()
    return
  }
  if (event.code === 'Enter' && !event.repeat && document.activeElement?.tagName !== 'A') {
    event.preventDefault()
    confirm()
    return
  }
  if (!keys.has(event.code)) presses.add(event.code)
  keys.add(event.code)
})
window.addEventListener('keyup', event => keys.delete(event.code))
window.addEventListener('blur', resetInput)
document.addEventListener('visibilitychange', () => { if (document.hidden) pause() })
action.addEventListener('click', confirm)
select('gallery-pause').addEventListener('click', pause)

function aimAt(event) {
  const rect = canvas.getBoundingClientRect()
  if (rect.width > 0 && rect.height > 0)
    run.setAim((event.clientX - rect.left) * WIDTH / rect.width, (event.clientY - rect.top) * HEIGHT / rect.height)
}
canvas.addEventListener('pointermove', event => {
  if (run?.game.mode === 'play' && (event.pointerType === 'mouse' || pointer === event.pointerId)) aimAt(event)
})
canvas.addEventListener('pointerdown', event => {
  if (run?.game.mode !== 'play' || (event.pointerType === 'mouse' && event.button !== 0) || pointer !== null) return
  canvas.setPointerCapture(event.pointerId)
  pointer = event.pointerId
  tapFire = true
  aimAt(event)
})
for (const name of ['pointerup', 'pointercancel', 'lostpointercapture'])
  canvas.addEventListener(name, event => { if (event.pointerId === pointer) pointer = null })

for (const button of touch.querySelectorAll('button')) {
  const command = button.dataset.input
  button.addEventListener('pointerdown', event => {
    button.setPointerCapture(event.pointerId)
    touchInput.add(command)
    presses.add(command)
  })
  for (const name of ['pointerup', 'pointercancel', 'lostpointercapture'])
    button.addEventListener(name, () => touchInput.delete(command))
}

const axis = value => Math.abs(value || 0) < .20 ? 0 : value
function readInput(dt) {
  const wasPlaying = run.game.mode === 'play'
  const pad = Array.from(navigator.getGamepads?.() || []).find(Boolean)
  const pressed = index => Boolean(pad?.buttons[index]?.pressed)
  const edge = index => pressed(index) && !padBefore[index]
  if (edge(9)) {
    if (run.game.mode === 'pause') confirm()
    else pause()
  } else if (edge(0) && ['ready', 'win', 'over'].includes(run.game.mode)) confirm()
  const left = keys.has('KeyA') || touchInput.has('left') || pressed(14)
  const right = keys.has('KeyD') || touchInput.has('right') || pressed(15)
  const dx = Number(keys.has('ArrowRight')) - Number(keys.has('ArrowLeft')) || axis(pad?.axes[2])
  const dy = Number(keys.has('ArrowDown')) - Number(keys.has('ArrowUp')) || axis(pad?.axes[3])
  if (run.game.mode === 'play' && (dx || dy)) run.setAim(run.aim.x + dx * 212 * dt, run.aim.y + dy * 212 * dt)
  const input = {
    move: Number(right) - Number(left) || axis(pad?.axes[0]),
    forward: keys.has('KeyW') || pressed(12) || axis(pad?.axes[1]) < -.4,
    duck: keys.has('KeyS') || touchInput.has('duck') || pressed(13) || axis(pad?.axes[1]) > .4,
    roll: presses.has('Space') || presses.has('ShiftLeft') || presses.has('ShiftRight') || presses.has('roll') || wasPlaying && (edge(0) || edge(1)),
    swap: presses.has('KeyQ') || presses.has('swap') || edge(3),
    fire: pointer !== null || tapFire || keys.has('KeyG') || pressed(2) || pressed(7)
  }
  padBefore = Array.from({ length: 16 }, (_, i) => pressed(i))
  tapFire = false
  presses.clear()
  return input
}

function setText(id, value) {
  const node = select(id)
  if (node.textContent !== value) node.textContent = value
}
function updateHud() {
  if (hud.hidden) return
  const game = run.game, room = rooms[game.room]
  setText('gallery-room', room.name)
  setText('gallery-wave', `ÁREA ${game.room + 1}/${rooms.length} · ONDA ${game.wave + 1}/${room.waves.length}`)
  setText('gallery-score', `${String(game.score).padStart(6, '0')} PTS`)
  setText('gallery-weapon', weapons[game.weapon].name + (game.boost > 0 ? ` · ⚡ ${Math.ceil(game.boost)}s` : ''))
}

let previous = 0
function frame(now) {
  const dt = previous ? Math.min((now - previous) / 1000, 1 / 30) : 0
  previous = now
  const input = readInput(dt)
  // Dois passos curtos mantêm os projéteis e a esquiva estáveis durante quedas pontuais de FPS.
  run.step(dt / 2, input)
  run.step(dt / 2, { ...input, roll: false, swap: false })
  renderer(run.game, run.aim)
  updateHud()
  requestAnimationFrame(frame)
}

try {
  renderer = await createGalleryRenderer(canvas)
  newRun()
  ready = true
  action.disabled = false
  showScreen('INTERIOR DO AREIÃO', 'Abra caminho pela trilha, pelo lago e pelo mirante.', 'Entrar no parque')
  requestAnimationFrame(frame)
} catch (error) {
  console.error('Não foi possível carregar a Fase 3.1.', error)
  showScreen('FASE INDISPONÍVEL', 'Atualize a página para carregar a arte do parque.', 'Entrar no parque')
}
