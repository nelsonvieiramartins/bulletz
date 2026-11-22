// Fase 3 · perímetro noturno do Parque Areião, Goiânia.
// O traçado usa o mesmo formato de plataformas, movers e ondas da Fase 2.

// A calçada vai aproximadamente de y=232 até o fim do quadro; personagens caminham pelo meio dessa faixa.
const groundY = 251
// Inimigos da Fase 3: o skatista investe de skate e golpeia com o taco; o Mano Beat (jaqueta verde) e o Mano Grafite (moletom roxo) correm,
// miram e atiram rajadas, e saltam para a frente; o Punk é o chefe. Todos pisam só na calçada (não há plataformas).
const SK = (x) => ({ x, type: 'skater', y: groundY })
const BT = (x) => ({ x, type: 'beat', y: groundY })
const GF = (x) => ({ x, type: 'grafite', y: groundY })

// Folhas (uma linha de quadros): w x h = célula, n = quadros, scale = tamanho no jogo. O Edu em pé tem ~71 unidades de altura: o Beat, o
// Grafite e o skatista (com o skate) ficam com a mesma altura (~70) e o Punk, o chefe, 1,2x maior (~85). A folha do Punk tem 125 px de
// altura, a do skatista 128 e as do Beat e do Grafite 256. Os pés ficam na base da célula, no meio dela.
export const sprites3 = {
  punkParado:   { file: 'punk-parado.png',     w: 81,  h: 125, n: 4, scale: .68 },
  punkAtirar:   { file: 'punk-atirar.png',     w: 81,  h: 125, n: 8, scale: .68 },
  punkAgachar:  { file: 'punk-agachar.png',    w: 81,  h: 125, n: 8, scale: .68 },
  punkCorrer:   { file: 'punk-correr.png',     w: 81,  h: 125, n: 8, scale: .68 },
  punkPulo:     { file: 'punk-pulo.png',       w: 81,  h: 125, n: 8, scale: .68 },
  skateAndar:   { file: 'skatista-andar.png',  w: 128, h: 128, n: 8, scale: .56 },
  skateAtacar:  { file: 'skatista-atacar.png', w: 128, h: 128, n: 8, scale: .56 },
  beatMirar:    { file: 'beat-mirar.png',      w: 188, h: 256, n: 8, scale: .275 },
  beatCorrer:   { file: 'beat-correr.png',     w: 250, h: 240, n: 8, scale: .30 },   // arte nova (correr-v2): célula 250 x 240, pés na base; ~69 de altura como o Edu
  beatAndar:    { file: 'beat-andar.png',      w: 344, h: 384, n: 5, scale: .195, anchorY: 368 },
  beatPulo:     { file: 'beat-pulo.png',       w: 188, h: 256, n: 8, scale: .275 },
  grafiteMirar: { file: 'grafite-mirar.png',   w: 192, h: 256, n: 8, scale: .275 },
  grafiteCorrer:{ file: 'grafite-correr.png',  w: 192, h: 256, n: 8, scale: .275 },
  grafitePulo:  { file: 'grafite-pulo.png',    w: 192, h: 256, n: 8, scale: .275 }
}

export const fase3 = {
  title: 'PARQUE AREIÃO · NOITE',
  eyebrow: 'PAUSA · FASE 3',
  victory: 'PERÍMETRO DO AREIÃO LIBERTADO',
  groundY,
  goal: 6870,
  bossArena: 6460,
  // Centros das lâmpadas em coordenadas das artes de 2172 × 724.
  lamps: {
    tile: [[282, 405, .88], [1086, 407, .92], [1889, 407, .86]],
    gate: [[303, 425, .88], [1087, 430, .90], [1487, 405, 1], [1994, 406, 1]]
  },
  zones: [
    [1810, 'TRILHA DO LAGO'],
    [3980, 'PONTE E MIRANTE'],
    [5230, 'VILA AMBIENTAL']
  ],
  platforms: [
    // Calçada contínua ao longo de todo o percurso: sem buracos no chão e sem plataformas flutuantes.
    [0, groundY, 7000, true]
  ],
  movers: [],
  checkpoints: [1450, 3460, 5350],
  pickupSpots: [[2700, 214], [4535, 214], [6050, 214]],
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
    BT(260), BT(610), SK(720), BT(1080),
    GF(1390), SK(1500),
    // Trilha sombreada e margem do lago
    BT(1710), GF(1900), SK(2050),
    BT(2260), GF(2510), BT(2760),
    SK(2890), GF(3200), BT(3430), SK(3590),
    // Mirante entre as copas do Cerrado
    BT(3860), GF(4170), GF(4310),
    SK(4550), BT(4680), GF(4900), GF(5070),
    // Vila Ambiental e clareira da arena final
    BT(5350), SK(5580), GF(5770),
    GF(6040), BT(6200), GF(6370), SK(6420)
  ]
}
