// Fase 3.1 · perímetro noturno do Parque Areião, Goiânia.
// O traçado usa o mesmo formato de plataformas, movers e ondas da Fase 2.

// A calçada vai aproximadamente de y=232 até o fim do quadro; personagens caminham pelo meio dessa faixa.
const groundY = 251
const P = (x, min, max, y = groundY) => ({ x, type: 'patrol', min, max, y })
const E = (x, min, max, y = groundY) => ({ x, type: 'elite', min, max, y })
const D = (x, y = 156) => ({ x, type: 'drone', y })
const H = (x, y = 136) => ({ x, type: 'heavyDrone', y })

export const fase3 = {
  title: 'PARQUE AREIÃO · NOITE',
  eyebrow: 'PAUSA · FASE 3.1',
  victory: 'PERÍMETRO DO AREIÃO LIBERTADO',
  groundY,
  goal: 6870,
  bossArena: 6460,
  zones: [
    [1810, 'TRILHA DO LAGO'],
    [3980, 'PONTE E MIRANTE'],
    [5230, 'VILA AMBIENTAL']
  ],
  platforms: [
    // Calçada contínua ao longo de todo o percurso: sem buracos no chão.
    [0, groundY, 7000, true],
    // Passarelas elevadas opcionais acima da calçada contínua.
    [2110, 192, 78], [2225, 166, 84], [2345, 192, 76],
    [2500, 176, 120], [2655, 150, 94], [2780, 176, 120],
    // Trilha alta entre as copas e o mirante
    // Mirante entre as copas do Cerrado.
    [3650, 190, 96], [3778, 160, 100], [3910, 132, 110],
    [4140, 178, 112], [4288, 150, 92], [4420, 124, 104],
    // Vila Ambiental e clareira final.
    // Vila Ambiental e clareira final
    [5485, 184, 108], [5625, 158, 110], [5785, 185, 120],
    [5960, 166, 92], [6088, 142, 100]
  ],
  movers: [
    { x: 840, y: 196, w: 56, ax: 78, ay: 0, period: 3.2, phase: 0 },
    { x: 2960, y: 188, w: 64, ax: 0, ay: 34, period: 2.8, phase: .6 },
    { x: 4540, y: 188, w: 62, ax: 86, ay: 0, period: 3.4, phase: 1.5 },
    { x: 6130, y: 186, w: 56, ax: 0, ay: 30, period: 2.6, phase: 0 }
  ],
  checkpoints: [1450, 3460, 5350],
  pickupSpots: [[2700, 134], [4535, 110], [6050, 122]],
  powerUpSpots: [[1840, 196], [4970, 205]],
  // Picapes da Fase 2.1, estacionadas na faixa dianteira abaixo da calçada.
  // A arte é desenhada por cima dos personagens para criar a passagem por trás dos carros.
  parkedCars: [
    { sheet: 'car09', x: 620, flip: false },
    { sheet: 'car08', x: 1580, flip: true },
    { sheet: 'car11', x: 2630, flip: false },
    { sheet: 'car09', x: 3700, flip: true },
    { sheet: 'car08', x: 4790, flip: false },
    { sheet: 'car11', x: 5840, flip: true }
  ],
  enemySpawns: [
    // Entrada e academia ao ar livre
    P(260, 180, 430), P(610, 540, 730), D(720, 150), P(1080, 970, 1280, 174),
    E(1390, 1320, 1510), D(1500, 142),
    // Trilha sombreada e margem do lago
    P(1710, 1600, 2010), E(1900, 1810, 2050), D(2050, 142),
    P(2260, 2180, 2410, 166), H(2510, 130), P(2760, 2700, 2860, 176),
    D(2890, 148), E(3200, 3120, 3390), P(3430, 3360, 3610), D(3590, 136),
    // Mirante entre as copas do Cerrado
    P(3860, 3785, 3970, 160), E(4170, 4100, 4240, 178), H(4310, 118),
    D(4550, 132), P(4680, 4600, 4860), E(4900, 4810, 5050), H(5070, 126),
    // Vila Ambiental e clareira da arena final
    P(5350, 5290, 5500), D(5580, 142), E(5770, 5700, 5920, 158),
    H(6040, 120), P(6200, 6120, 6380), E(6370, 6290, 6460), D(6420, 132)
  ]
}
