# Generates the HyperFrames project for the Jardins Lisboa rental ad.
#   python3 -I hfgen.py assets   -> photos, hologram clips, music, sfx variants
#   python3 -I hfgen.py html     -> index.html + compositions/*.html
import sys, os, math, json, re, subprocess, shutil
import numpy as np, cv2
SCR = os.path.dirname(os.path.abspath(__file__))
PRJ = '/home/user/bulletz/projeto_executivo/video/hf'
FPS = 30; BPM = 110; FPB = FPS * 60 / BPM
W, H = 1080, 1920
def bt(i):  # time of beat i, from its index, rounded to a frame
    return round(i * FPB) / FPS
HALF0, YOFF = 21.0, -12.0
def holo(focus=(), label=None, spin=0):
    return ('holo', dict(focus=focus, label=label, spin=spin))
# ---------------- storyboard (beats) ----------------
SC = [
 dict(id='s01', k='JARDINS LISBOA · GOIÂNIA', t='Mais que uma *casa*.', s='Um estilo de vida.', enter='hook',
      shots=[('fach_03', 5)], out='whip'),
 dict(id='s02', k='CASA PARA LOCAÇÃO', t='R$ *8.000*/mês', s=None, chips=['Sem fiador', 'Pronta para morar'], enter='line',
      shots=[('fach_02', 6)], out='whip'),
 dict(id='s03', k='CONDOMÍNIO FECHADO', t='Jardins *Lisboa*', s='Condomínio da FGR em Goiânia', enter='ink', logo=True,
      shots=[('placa', 6)], out='swap'),
 dict(id='s04', k='VANTAGENS DO CONDOMÍNIO', t='CHECK', s=None, enter='check', logo=True, big=True,
      items=['Segurança 24 horas', 'Lago para pesca esportiva', 'Piscina coletiva', 'Áreas verdes e convivência', 'Academia completa', 'Quadras de futebol', 'Quadras de tênis e beach tênis', 'Shopping na porta'],
      shots=[('aerial', 10)], out='cut'),
 # drone descent (client video): grows out of the aerial card, lands on the facade, then the 3D tour starts
 dict(id='s04b', t='DRONE', enter='drone', shots=[('drone', 8)], out='cut'),
 dict(id='s05', k='TOUR 3D DA CASA', t='COUNTER', s='290 m² construídos', enter='glitch',
      shots=[(holo(spin=40), 8)], out='swap'),
 # ---------- piso inferior
 dict(id='s06', k='PISO INFERIOR', t='Garagem *coberta*', s='Entrada em pedra portuguesa', enter='word',
      shots=[(holo(('T:Garagem', 'T:Entrada'), 'GARAGEM'), 4), ('int_19', 5), ('fach_01', 5)], out='swap'),
 dict(id='s07', k='PISO INFERIOR', t='Sala ampla e *integrada*', s='Pé-direito duplo · luz natural', enter='ink',
      shots=[(holo(('T:Sala', 'T:Hall', 'T:Escada', 'T:Lavabo'), 'SALA'), 4), ('int_18', 5), ('int_15', 4), ('jantar_01', 5), ('lavabo_01', 4)], out='swap'),
 dict(id='s08', k='PISO INFERIOR', t='Cozinha com armários *completos*', s='Ilha em granito', enter='line',
      shots=[(holo(('T:Cozinha',), 'COZINHA'), 4), ('coz_02', 4), ('coz_01', 4), ('coz_03', 4)], out='swap'),
 dict(id='s09', k='PISO INFERIOR', t='Varanda *gourmet*', s='Com churrasqueira', enter='word',
      shots=[(holo(('T:Varanda',), 'VARANDA GOURMET'), 4), ('gou_02', 5), ('gou_03', 4), ('gou_01', 4)], out='swap'),
 dict(id='s10', k='LAZER PRIVATIVO', t='Piscina *privativa*', s='Com spa', enter='ink',
      shots=[(holo(('Piscina',), 'PISCINA'), 4), ('ext_03', 5), ('ext_07', 4), ('ext_11', 4), ('ext_02', 4)], out='swap'),
 dict(id='s11', k='ÁREA EXTERNA', t='Pergolado e *jardim*', s='Deck e paisagismo', enter='line',
      shots=[(holo(('Pergolado',), 'PERGOLADO'), 4), ('ext_08', 5), ('ext_10', 5), ('ext_06', 4), ('ext_09', 4)], out='swap'),
 dict(id='s12', k='PISO INFERIOR', t='*Lavanderia*', s='Com armários e tanque', enter='word',
      shots=[(holo(('T:Área de Serviço',), 'LAVANDERIA'), 4), ('lav_01', 5)], out='swap'),
 dict(id='s13', k='PISO INFERIOR', t='*Depósito*', s='Espaço extra para guardar', enter='ink',
      shots=[(holo(('T:Depósito',), 'DEPÓSITO'), 4), ('dep_01', 4)], out='swap'),
 dict(id='s14', k='PISO INFERIOR', t='Banheiros *externos*', s=None, enter='line',
      shots=[(holo(('T:Banho',), 'BANHEIROS'), 4), ('ban_01', 5)], out='swap'),
 # ---------- piso superior
 dict(id='s15', k='PISO SUPERIOR', t='*3* suítes + home office', s='Todas as suítes com banheiro', enter='word',
      shots=[(holo(('S:Suíte 1', 'S:Suíte 2', 'S:Suíte 3', 'S:Sala Íntima'), 'PISO SUPERIOR'), 5)], out='swap'),
 dict(id='s16', k='PISO SUPERIOR', t='Sala Home *Office*', s='Com painel e prateleiras', enter='ink',
      shots=[(holo(('S:Sala Íntima',), 'SALA HOME OFFICE'), 4), ('off_02', 4), ('off_01', 4)], out='swap'),
 dict(id='s17', k='SUÍTE MASTER', t='Quarto com *varanda*', s=None, enter='line',
      shots=[(holo(('S:Suíte 1', 'S:Varanda'), 'SUÍTE MASTER'), 4), ('int_10', 4), ('int_12', 4)], out='swap'),
 dict(id='s18', k='SUÍTE MASTER', t='*Closet*', s='Com armários e gaveteiros', enter='word',
      shots=[(holo(('S:Closet',), 'CLOSET'), 3), ('int_16', 4), ('int_02', 4), ('int_01', 4)], out='swap'),
 dict(id='s19', k='SUÍTE MASTER', t='Banheira de *hidromassagem*', s='Box de vidro e bancada dupla', enter='ink',
      shots=[(holo(('S:Banho 1',), 'BANHO MASTER'), 3), ('mb_02', 5), ('mb_01', 4), ('mb_03', 4), ('int_05', 4), ('int_08', 4)], out='swap'),
 dict(id='s20', k='SUÍTE 1', t='Quarto com *banheiro*', s='Box de vidro', enter='line',
      shots=[(holo(('S:Suíte 2', 'S:Banho 2'), 'SUÍTE 1'), 4), ('s1_quarto', 5), ('s1_banho', 4)], out='swap'),
 dict(id='s21', k='SUÍTE 2', t='Quarto com *armários*', s='Banheiro com banheira', enter='word',
      shots=[(holo(('S:Suíte 3', 'S:Banho 3'), 'SUÍTE 2'), 4), ('int_09', 4), ('int_14', 4), ('int_17', 4), ('s2b_01', 4), ('s2b_03', 4)], out='swap'),
 dict(id='s22', k='TUDO PRONTO PARA MORAR', t='CHECK', s=None, enter='check',
      items=['3 suítes + home office', 'Piscina privativa e aquecida', 'Aquecimento solar de chuveiros e torneiras', 'Varanda gourmet com churrasqueira', 'Garagem coberta'],
      shots=[(holo(spin=60), 8)], out='flood'),
 dict(id='s23', t='END', enter='end', shots=[('end', 14)], out='end'),
]
b = 0
for s in SC:
    s['b0'] = b; s['t0'] = bt(b)
    cur = b; s['sh'] = []
    for src, nb in s['shots']:
        s['sh'].append(dict(src=src, b0=cur, t0=bt(cur) - s['t0'], t1=bt(cur + nb) - s['t0'], gt0=bt(cur), gt1=bt(cur + nb)))
        cur += nb
    b = cur; s['b1'] = b; s['dur'] = bt(b) - s['t0']
TOTAL = bt(b); NBEATS = b
# hologram angle runs on film time minus the drone insert, so cached hologram frames stay valid
_after = False
for s in SC:
    for sh in s['sh']: sh['phi_t0'] = sh['gt0'] - (bt(8) if _after else 0.0)
    if s['id'] == 's04b': _after = True
for s in SC:
    for i, sh in enumerate(s['sh']):
        sh['id'] = f"{s['id']}-{i}"
def is_holo(sh): return isinstance(sh['src'], tuple)
def holo_kw(sh, tl):
    p = sh['src'][1]; d = sh['gt1'] - sh['gt0']; e = lambda x: 1 - (1 - min(1, max(0, x))) ** 3
    return dict(phi_deg=18 + 1.0 * (sh['phi_t0'] + tl) + p['spin'] * tl / d, focus=p['focus'],
                k=e(tl / 0.9) if p['focus'] else 0.0, scan=(tl * 0.8) % 1.0, label=p['label'],
                yoff=YOFF, half0=HALF0, kmax=0.5)
# ---------------- assets ----------------
def job(a):
    fn, kw = a
    if os.path.exists(fn): return
    sys.path.insert(0, SCR); os.chdir(SCR)
    import holoscene
    holoscene.render(fn + '.raw.png', **kw)
    im = cv2.imread(fn + '.raw.png').astype(np.float32) / 255
    sm = cv2.resize(im, (W // 4, H // 4)); br = sm * np.clip((sm.max(2, keepdims=True) - 0.35) / 0.65, 0, 1)
    bl = cv2.GaussianBlur(br, (0, 0), 3) * 0.6 + cv2.GaussianBlur(br, (0, 0), 12) * 0.5
    im = im + cv2.resize(bl, (W, H)); im[::3] *= 0.88
    cv2.imwrite(fn, np.clip(im * 255, 0, 255).astype(np.uint8)); os.remove(fn + '.raw.png')
def assets():
    os.chdir(SCR)
    A = PRJ + '/assets'
    for d in ('photos', 'holo', 'audio'): os.makedirs(f'{A}/{d}', exist_ok=True)
    # photos: real files, resized to 1920 px on the long side (no grading)
    names = sorted({sh['src'] for s in SC for sh in s['sh'] if isinstance(sh['src'], str) and sh['src'] not in ('aerial', 'end', 'placa', 'drone')} | {'fach_03'})
    for n in names:
        im = cv2.imread(f'photos/{n}.jpg'); h, w = im.shape[:2]; s = min(1.0, 2160 / max(h, w))
        cv2.imwrite(f'{A}/photos/{n}.jpg', cv2.resize(im, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 90])
    shutil.copy('photos/aer_01.jpg', f'{A}/photos/aerial.jpg')
    shutil.copy('photos/cond_placa.jpg', f'{A}/photos/placa.jpg')
    shutil.copy('logo_jl.png', f'{A}/photos/logo.png')
    p_ = cv2.imread('photos/cond_placa.jpg'); k_ = max(W / p_.shape[1], H / p_.shape[0]); p_ = cv2.resize(p_, (int(p_.shape[1] * k_) + 1, int(p_.shape[0] * k_) + 1))
    x_ = (p_.shape[1] - W) // 2; y_ = (p_.shape[0] - H) // 2
    cv2.imwrite(f'{A}/photos/placa_bg.jpg', cv2.GaussianBlur(p_[y_:y_ + H, x_:x_ + W], (0, 0), 40))
    # pre-blurred backdrops (blur baked into the file, not a CSS filter)
    a = cv2.imread('photos/aer_01.jpg'); a = cv2.resize(a, (int(1920 * a.shape[1] / a.shape[0]), 1920)); x = (a.shape[1] - W) // 2
    cv2.imwrite(f'{A}/photos/aerial_bg.jpg', cv2.GaussianBlur(a[:, x:x + W], (0, 0), 40))
    e = cv2.imread('photos/fach_03.jpg'); s_ = 1920 / e.shape[0]; e = cv2.resize(e, (int(e.shape[1] * s_), 1920)); x = (e.shape[1] - W) // 2
    cv2.imwrite(f'{A}/photos/end_bg.jpg', cv2.GaussianBlur(e[:, x:x + W], (0, 0), 30))
    # hologram clips
    os.makedirs('out/hf', exist_ok=True); jobs = []; iris = {}
    sys.path.insert(0, SCR); import holoscene
    for s in SC:
        for i, sh in enumerate(s['sh']):
            if not is_holo(sh): continue
            n = round((sh['gt1'] - sh['gt0']) * FPS)
            for f in range(n): jobs.append((f"out/hf/{sh['id']}_{f:04d}.png", holo_kw(sh, f / FPS)))
            if sh['src'][1]['focus']:
                kw = holo_kw(sh, (n - 1) / FPS)
                iris[sh['id']] = holoscene.screenpt(kw['phi_deg'], kw['focus'], kw['k'], HALF0, YOFF)
    from multiprocessing import Pool
    with Pool(4) as p:
        for k, _ in enumerate(p.imap_unordered(job, jobs, chunksize=4)):
            if k % 150 == 0: print('holo', k, len(jobs), flush=True)
    for s in SC:
        for sh in s['sh']:
            if is_holo(sh):
                subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', str(FPS), '-i', f"out/hf/{sh['id']}_%04d.png",
                                '-c:v', 'libx264', '-crf', '16', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-g', '15',
                                f"{A}/holo/{sh['id']}.mp4"], check=True)
    json.dump(iris, open(f'{A}/holo/iris.json', 'w'))
    # music: original 110 BPM track cut to the film's bar count
    # music: client track 'Lines of Sight' from 0:20, beat-locked to the film (tools/music_los.py)
    subprocess.run(['python3', '-I', f'{PRJ}/tools/music_los.py', f'{TOTAL:.3f}', f'{A}/audio/music.wav'], check=True)
    drone_assets(A)
    # whoosh / pop takes (pitch variants so repeats do not sound identical)
    sfx = PRJ + '/.media/audio/sfx'
    for name, src, rate in [('whoosh_a', 'sfx_003', 1.0), ('whoosh_b', 'sfx_003', 0.86), ('whoosh_c', 'sfx_003', 1.14),
                            ('pop_a', 'sfx_004', 1.0), ('pop_b', 'sfx_004', 1.12), ('glitch', 'sfx_006', 1.0),
                            ('impact', 'sfx_005', 1.0), ('riser', 'sfx_010', 1.0)]:
        af = f'asetrate=48000*{rate},aresample=48000' if rate != 1.0 else 'anull'
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'{sfx}/{src}.mp3', '-af', af, '-ar', '48000', f'{A}/audio/{name}.wav'], check=True)
    print('assets ok', TOTAL)
# ---------------- html ----------------
GOLD = '#D5C09B'; GREEN = '#192A24'; BEIGE = '#F5F0E8'
def title_html(sid, t):
    words = t.split(' '); out = []
    for j, w in enumerate(words):
        acc = w.startswith('*')
        w2 = re.sub(r'\*([^*]+)\*', r'<em>\1</em>', w)
        out.append(f'<span class="w" id="{sid}-w{j}">{w2}</span>')
    return ' '.join(out), len(words)
PHOTO_DIM = {}
def pdim(n):
    if n not in PHOTO_DIM:
        im = cv2.imread(f'{PRJ}/assets/photos/{n}.jpg'); PHOTO_DIM[n] = im.shape[1], im.shape[0]
    return PHOTO_DIM[n]
def scene_html(s, iris):
    sid = s['id']; d = s['dur']; L = []; JS = []
    a = JS.append
    if s['t'] == 'END': return end_html(s)
    if s['t'] == 'DRONE': return drone_html(s)
    # ---- shots
    for i, sh in enumerate(s['sh']):
        z = i + 1; st = sh['t0']; en = sh['t1']
        prev = s['sh'][i - 1] if i else None
        iris_in = prev is not None and is_holo(prev) and not is_holo(sh)
        if iris_in: st = max(0.0, st - 0.3)   # photo opens over the hologram's last frames
        xfade = prev is not None and not is_holo(prev) and not is_holo(sh)
        if xfade: st = max(0.0, st - 0.6)     # slow dissolve between photos
        dur = en - st
        if is_holo(sh):
            L.append(f'<video id="{sh["id"]}" class="clip holo" muted playsinline src="assets/holo/{sh["id"]}.mp4" '
                     f'data-start="{st:.3f}" data-duration="{dur:.3f}" data-track-index="1" style="z-index:{z}"></video>')
            continue
        src = sh['src']
        if src == 'placa':
            L.append(f'<div id="{sh["id"]}" class="clip shot" data-start="{st:.3f}" data-duration="{dur:.3f}" data-track-index="1" style="z-index:{z}">'
                     f'<img class="bgfill" src="assets/photos/placa_bg.jpg" alt="">'
                     f'<div class="plc" id="{sh["id"]}-card"><img src="assets/photos/placa.jpg" alt="Entrada do Jardins Lisboa"></div></div>')
            a(f'tl.fromTo("#{sh["id"]}-card",{{scale:1.1,opacity:0}},{{scale:1,opacity:1,duration:0.7,ease:"expo.out"}},{st:.3f});')
            a(f'tl.fromTo("#{sh["id"]}-card img",{{scale:1}},{{scale:1.1,duration:{dur:.3f},ease:"none"}},{st:.3f});')
            continue
        if src == 'aerial':
            L.append(f'<div id="{sh["id"]}" class="clip shot" data-start="{st:.3f}" data-duration="{dur:.3f}" data-track-index="1" style="z-index:{z}">'
                     f'<img class="bgfill" src="assets/photos/aerial_bg.jpg" alt="">'
                     f'<div class="aer" id="{sh["id"]}-card"><img src="assets/photos/aerial.jpg" alt="Vista aérea da casa"></div>'
                     f'<div class="aerlab" id="{sh["id"]}-lab">VISTA AÉREA DA CASA</div></div>')
            a(f'tl.fromTo("#{sh["id"]}-card",{{scale:1.12,opacity:0}},{{scale:1,opacity:1,duration:0.6,ease:"expo.out"}},{st:.3f});')
            a(f'tl.fromTo("#{sh["id"]}-card img",{{scale:1,transformOrigin:"47% 50%"}},{{scale:1.16,duration:{dur:.3f},ease:"sine.inOut"}},{st:.3f});')
            a(f'tl.fromTo("#{sh["id"]}-lab",{{opacity:0}},{{opacity:1,duration:0.3,ease:"power2.out"}},{st + 0.35:.3f});')
            continue
        w, h = pdim(src); land = w / h > 1.2
        if land:
            iw = round(1920 * w / h); L.append(
                f'<div id="{sh["id"]}" class="clip shot" data-start="{st:.3f}" data-duration="{dur:.3f}" data-track-index="1" style="z-index:{z}">'
                f'<div class="kbw" id="{sh["id"]}-kbw"><div class="kb" id="{sh["id"]}-kb" style="width:{iw}px"><img src="assets/photos/{src}.jpg" alt=""></div></div></div>')
            rng = iw - W; x0, x1 = -0.12 * rng, -0.88 * rng
            if i % 2: x0, x1 = x1, x0
            a(f'tl.fromTo("#{sh["id"]}-kb",{{x:{x0:.0f}}},{{x:{x1:.0f},duration:{dur:.3f},ease:"power1.inOut"}},{st:.3f});')
        else:
            L.append(f'<div id="{sh["id"]}" class="clip shot" data-start="{st:.3f}" data-duration="{dur:.3f}" data-track-index="1" style="z-index:{z}">'
                     f'<div class="kbw" id="{sh["id"]}-kbw"><div class="kb" id="{sh["id"]}-kb" style="width:{W}px"><img src="assets/photos/{src}.jpg" alt=""></div></div></div>')
            dx = 30 if i % 2 else -30
            z0, z1 = (1.0, 1.09) if i % 2 == 0 else (1.09, 1.0)
            a(f'tl.fromTo("#{sh["id"]}-kb",{{scale:{z0},x:0}},{{scale:{z1},x:{dx},duration:{dur:.3f},ease:"sine.inOut"}},{st:.3f});')
        if iris_in:
            px, py = iris[prev['id']]
            a(f'tl.fromTo("#{sh["id"]}",{{clipPath:"circle(0px at {px:.0f}px {py:.0f}px)"}},'
              f'{{clipPath:"circle(2300px at {px:.0f}px {py:.0f}px)",duration:0.3,ease:"power2.in"}},{st:.3f});')
        elif xfade:   # slow dissolve between photos
            a(f'tl.fromTo("#{sh["id"]}",{{opacity:0}},{{opacity:1,duration:0.6,ease:"sine.inOut"}},{st:.3f});')
    # photos need their whip wrapper even when unused
    # ---- shade + text
    holo_first = is_holo(s['sh'][0])
    L.append(f'<div id="{sid}-shade" class="shade"></div>')
    T = []
    if s['t'] == 'CHECK':
        T.append(f'<div class="kick" id="{sid}-k"><i id="{sid}-kl"></i><span>{s["k"]}</span></div>')
        for j, it in enumerate(s['items']):
            T.append(f'<div class="item" id="{sid}-i{j}"><b class="tick" id="{sid}-t{j}">✓</b><span>{it}</span></div>')
    else:
        T.append(f'<div class="kick" id="{sid}-k"><i id="{sid}-kl"></i><span>{s["k"]}</span></div>')
        if s['t'] == 'COUNTER':
            T.append(f'<h1 class="title" id="{sid}-t"><em id="{sid}-num">400</em> m² de terreno</h1>')
            nw = 0
        else:
            th, nw = title_html(sid, s['t']); T.append(f'<h1 class="title" id="{sid}-t">{th}</h1>')
        if s.get('s'): T.append(f'<p class="sub" id="{sid}-s">{s["s"]}</p>')
        if s.get('chips'):
            T.append('<div class="chips">' + ''.join(f'<span class="chip" id="{sid}-c{j}">{c}</span>' for j, c in enumerate(s['chips'])) + '</div>')
    L.append(f'<div class="txt{" big" if s.get("big") else ""}" id="{sid}-txt" data-layout-allow-caption-zone>' + ''.join(T) + '</div>')
    if s.get('logo'):
        L.append(f'<div class="logo" id="{sid}-logo" data-layout-allow-caption-zone><img src="assets/photos/logo.png" alt="Logo Jardins Lisboa"></div>')
        a(f'tl.fromTo("#{sid}-logo",{{opacity:0,y:20}},{{opacity:1,y:0,duration:0.5,ease:"expo.out"}},0.3);')
    # ---- text motion (entrances vary by scene)
    e = s['enter']; t0 = 0.0 if e == 'hook' else 0.12
    if e != 'hook':
        a(f'tl.fromTo("#{sid}-kl",{{scaleX:0}},{{scaleX:1,duration:0.4,ease:"expo.out"}},{t0:.3f});')
        a(f'tl.fromTo("#{sid}-k span",{{opacity:0,x:-14}},{{opacity:1,x:0,duration:0.35,ease:"expo.out"}},{t0 + 0.05:.3f});')
    tt = t0 + 0.2
    if s['t'] == 'CHECK':
        for j in range(len(s['items'])):
            at = bt(s['b0'] + (0.6 + j * 1.05 if len(s['items']) > 6 else 1 + j * 1.5)) - s['t0']
            a(f'tl.fromTo("#{sid}-t{j}",{{scale:0.2,opacity:0}},{{scale:1,opacity:1,duration:0.4,ease:"back.out(1.6)"}},{at:.3f});')
            a(f'tl.fromTo("#{sid}-i{j} span",{{opacity:0,filter:"blur(6px)"}},{{opacity:1,filter:"blur(0px)",duration:0.18,ease:"power4.out"}},{at + 0.06:.3f});')
    elif s['t'] == 'COUNTER':
        a(f'tl.fromTo("#{sid}-t",{{opacity:0,filter:"blur(8px)"}},{{opacity:1,filter:"blur(0px)",duration:0.18,ease:"power4.out"}},{tt:.3f});')
        a(f'const cnt={{v:0}}; tl.fromTo(cnt,{{v:0}},{{v:400,duration:1.6,ease:"expo.out",onUpdate:()=>{{document.querySelector("#{sid}-num").textContent=Math.round(cnt.v);}}}},{tt:.3f});')
    elif e in ('word', 'glitch', 'hook'):
        if e == 'hook':
            pass   # frame 0 already shows the line: it is the thumbnail
        else:
            for j in range(nw):
                a(f'tl.fromTo("#{sid}-w{j}",{{opacity:0,filter:"blur(6px)"}},{{opacity:1,filter:"blur(0px)",duration:0.13,ease:"power4.out"}},{tt + j * 0.08:.3f});')
    elif e == 'ink':
        for j in range(nw):
            a(f'tl.fromTo("#{sid}-w{j}",{{color:"rgba(255,255,255,0.22)"}},{{color:"#ffffff",duration:0.2,ease:"power2.out"}},{tt + j * 0.09:.3f});')
    elif e == 'line':
        a(f'tl.fromTo("#{sid}-t",{{opacity:0,filter:"blur(8px)"}},{{opacity:1,filter:"blur(0px)",duration:0.18,ease:"power4.out"}},{tt:.3f});')
    if s.get('s'):
        st_ = bt(s['b0'] + 2) - s['t0'] if e == 'hook' else tt + 0.35
        a(f'tl.fromTo("#{sid}-s",{{opacity:0,y:16}},{{opacity:1,y:0,duration:0.45,ease:"expo.out"}},{st_:.3f});')
    if s.get('chips'):
        for j in range(len(s['chips'])):
            at = bt(s['b0'] + 2 + j * 1.5) - s['t0']
            a(f'tl.fromTo("#{sid}-c{j}",{{scale:0.4,opacity:0}},{{scale:1,opacity:1,duration:0.4,ease:"back.out(1.7)"}},{at:.3f});')
    # text exit: one clean blur-out, shorter than the entrance
    if s['out'] not in ('flood',):
        a(f'tl.to("#{sid}-txt",{{opacity:0,filter:"blur(6px)",duration:0.16,ease:"power2.in"}},{d - 0.2:.3f});')
    # ---- scene transitions
    if e == 'glitch':
        L.append(f'<div class="gl" id="{sid}-gl">' + ''.join(f'<i id="{sid}-g{j}" style="top:{y}px;height:{hh}px"></i>' for j, (y, hh) in enumerate([(310, 40), (520, 18), (760, 70), (980, 24), (1190, 50), (1500, 30)])) + '</div>')
        a(f'tl.fromTo("#{sid}-stage",{{x:-36}},{{x:0,duration:0.3,ease:"steps(6)"}},0);')
        for j in range(6):
            a(f'tl.fromTo("#{sid}-g{j}",{{opacity:0.9,x:{(-1) ** j * 120}}},{{opacity:0,x:0,duration:0.3,ease:"steps(5)"}},0);')
    if s['out'] == 'whip':
        a(f'tl.to("#{sid}-stage",{{x:-340,duration:0.15,ease:"power3.in"}},{d - 0.15:.3f});')
    if s['out'] == 'swap':
        a(f'tl.to("#{sid}-stage",{{opacity:0,duration:0.15,ease:"power2.in"}},{d - 0.15:.3f});')
    if s['out'] == 'flood':
        L.append(f'<div class="flood" id="{sid}-flood"></div>')
        a(f'tl.fromTo("#{sid}-flood",{{yPercent:100}},{{yPercent:0,duration:0.42,ease:"power2.inOut"}},{d - 0.45:.3f});')
    prev_out = SC[SC.index(s) - 1]['out'] if SC.index(s) else None
    if prev_out == 'whip':
        a(f'tl.fromTo("#{sid}-stage",{{x:340}},{{x:0,duration:0.22,ease:"expo.out"}},0);')
    if prev_out == 'swap':
        a(f'tl.fromTo("#{sid}-stage",{{opacity:0}},{{opacity:1,duration:0.15,ease:"power2.out"}},0);')
    body = f'<div class="stage" id="{sid}-stage">' + ''.join(x for x in L if 'class="shade"' not in x and 'class="txt' not in x and 'class="logo"' not in x and 'class="gl"' not in x and 'class="flood"' not in x) + '</div>' + \
        ''.join(x for x in L if 'class="shade"' in x or 'class="txt' in x or 'class="logo"' in x or 'class="gl"' in x or 'class="flood"' in x)
    return wrap(sid, d, body, '\n    '.join(JS), holo_first)
CSS = f'''
    #root {{ position:absolute; inset:0; overflow:hidden; background:#04101a; font-family:"Montserrat"; }}
    .shade {{ z-index:10; }} .txt {{ z-index:11; }}
    .txt.big {{ top:880px; height:610px; gap:10px; }} .txt.big ~ .logo {{ top:1525px; }} .txt.big .item {{ font-size:40px; gap:20px; }} .txt.big .tick {{ width:52px; height:52px; font-size:30px; }} .txt.big .kick {{ font-size:32px; }} .logo {{ z-index:11; position:absolute; left:120px; top:1672px; width:150px; height:148px; background:#fff; border-radius:14px; padding:6px; box-sizing:border-box; box-shadow:0 6px 24px rgba(0,0,0,0.35); }} .logo img {{ width:100%; height:100%; object-fit:contain; display:block; }}
    .plc {{ position:absolute; left:220px; top:430px; width:640px; height:880px; overflow:hidden; outline:5px solid {GOLD}; outline-offset:6px; }} .plc img {{ width:100%; height:100%; object-fit:cover; display:block; }} .gl {{ z-index:12; }} .flood {{ z-index:13; }}
    .stage {{ position:absolute; inset:0; z-index:0; }}
    .holo {{ position:absolute; left:0; top:0; width:1080px; height:1920px; object-fit:cover; }}
    .shot {{ position:absolute; inset:0; overflow:hidden; }}
    .kbw {{ position:absolute; inset:0; }}
    .kb {{ position:absolute; left:0; top:0; height:1920px; transform-origin:50% 45%; }}
    .kb img {{ width:100%; height:100%; object-fit:cover; display:block; }}
    .bgfill {{ position:absolute; inset:0; width:1080px; height:1920px; object-fit:cover; opacity:0.55; }}
    .aer {{ position:absolute; left:120px; top:420px; width:768px; height:380px; overflow:hidden; outline:5px solid {GOLD}; outline-offset:6px; }}
    .aer img {{ width:100%; height:100%; object-fit:cover; display:block; }}
    .aerlab {{ position:absolute; left:120px; top:818px; color:#fff; font:600 28px "Montserrat"; letter-spacing:0.18em; }}
    .shade {{ position:absolute; inset:0; pointer-events:none;
      background: linear-gradient(180deg, rgba(25,42,36,0.82) 0px, rgba(25,42,36,0.66) 330px, rgba(25,42,36,0.4) 450px, rgba(25,42,36,0) 600px, rgba(25,42,36,0) 1290px, rgba(25,42,36,0.62) 1430px, rgba(25,42,36,0.62) 1640px, rgba(25,42,36,0.3) 1800px, rgba(25,42,36,0.15) 1920px); }}
    .txt {{ position:absolute; left:120px; top:1340px; width:780px; height:300px; display:flex; flex-direction:column; justify-content:flex-end; gap:10px; }}
    .kick {{ display:flex; align-items:center; gap:14px; color:{GOLD}; font:600 28px "Montserrat"; letter-spacing:0.16em; text-shadow:0 2px 10px rgba(0,0,0,0.5); }}
    .kick i {{ display:block; width:56px; height:4px; background:{GOLD}; transform-origin:0 50%; }}
    .title {{ color:#fff; font:700 64px/1.04 "Playfair Display"; letter-spacing:-0.01em; margin:0; text-shadow:0 3px 18px rgba(0,0,0,0.45); }}
    .title em {{ color:{GOLD}; font-style:normal; }}
    .w {{ display:inline-block; }}
    .sub {{ color:{BEIGE}; font:500 28px/1.25 "Montserrat"; margin:0; text-shadow:0 2px 10px rgba(0,0,0,0.5); }}
    .chips {{ display:flex; gap:16px; flex-wrap:wrap; }}
    .chip {{ display:inline-block; padding:10px 20px; border-radius:40px; background:{GOLD}; color:{GREEN}; font:700 28px "Montserrat"; }}
    .item {{ display:flex; align-items:center; gap:18px; color:#fff; font:600 30px "Montserrat"; text-shadow:0 2px 10px rgba(0,0,0,0.5); }}
    .item span {{ display:block; }}
    .tick {{ display:flex; align-items:center; justify-content:center; width:40px; height:40px; border-radius:50%; background:{GOLD}; color:{GREEN}; font:700 24px "Montserrat"; }}
    .gl {{ position:absolute; inset:0; pointer-events:none; mix-blend-mode:screen; }}
    .gl i {{ position:absolute; left:0; width:1080px; background:linear-gradient(90deg,#00e5ff,#ff3df0); opacity:0; }}
    .flood {{ position:absolute; inset:0; background:{GREEN}; }}
'''
def wrap(sid, d, body, js, holo_first=False, css_extra=''):
    return f'''<template>
  <style>{CSS}{css_extra}
  </style>
  <div id="root" data-composition-id="{sid}" data-width="{W}" data-height="{H}">
    {body}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {js}
    window.__timelines["{sid}"] = tl;
  </script>
</template>
'''
DRONE_SRC = '/root/.claude/uploads/b79036a3-d7a4-585a-90dc-9eeeb74e3db5/70a5cc01-gemini_generated_video.mp4'
def drone_assets(A):
    # speed ramp: the 10 s descent plays in one scene, fastest up high and easing onto the facade
    # (source time v from out time u, both 0..1: v = 1.4u - 0.4u^2, i.e. ~3.2x at the start, ~1.4x at the end)
    sc = [s_ for s_ in SC if s_['t'] == 'DRONE'][0]; D = sc['dur']
    os.makedirs(f'{A}/video', exist_ok=True)
    src = f'{A}/video/drone_src.mp4'
    if not os.path.exists(src): shutil.copy(DRONE_SRC, src)
    S = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout)
    ramp = f"setpts='(1.4-sqrt(max(0\\,1.96-1.6*T/{S:.4f})))/0.8*{D:.4f}/TB',fps={FPS},trim=duration={D:.4f}"
    enc = ['-an', '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-g', '15']
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vf', f'{ramp},scale=1280:720,unsharp=5:5:0.4'] + enc + [f'{A}/video/drone.mp4'], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vf', f'{ramp},scale=-2:1920,crop=1080:1920,gblur=sigma=36,eq=brightness=-0.06'] + enc + [f'{A}/video/drone_bg.mp4'], check=True)
DRONE_CSS = '''
    .dbg { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; }
    .dshade { position:absolute; inset:0; background:linear-gradient(180deg, rgba(25,42,36,0.75) 0px, rgba(25,42,36,0.25) 520px, rgba(25,42,36,0.25) 1400px, rgba(25,42,36,0.7) 1920px); }
    .dbox { position:absolute; left:0; top:640px; width:1080px; height:608px; overflow:hidden; box-shadow:0 18px 60px rgba(0,0,0,0.45); }
    .dcard { position:absolute; left:120px; top:420px; width:768px; height:380px; outline:5px solid GOLDC; outline-offset:6px; z-index:3; }
    .dbox video { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; }'''
def drone_html(s):
    sid = s['id']; d = s['dur']
    body = (f'<img class="dbg" src="assets/photos/aerial_bg.jpg" alt="">'
            f'<video id="{sid}-bg" class="clip dbg" muted playsinline src="assets/video/drone_bg.mp4" data-start="0" data-duration="{d:.3f}" data-track-index="1"></video>'
            f'<div class="dshade"></div>'
            f'<div class="dcard" id="{sid}-card"></div>'
            f'<div class="dbox" id="{sid}-box"><video id="{sid}-v" class="clip" muted playsinline src="assets/video/drone.mp4" data-start="0" data-duration="{d:.3f}" data-track-index="2"></video></div>')
    js = [
        # the card the aerial photo sat in opens into a full-width frame: the frame is laid out at its final
        # size and starts scaled/clipped onto the card (transforms + clip-path only, sub-pixel smooth)
        f'tl.fromTo("#{sid}-box",{{x:-36,y:-334,scale:0.7111,clipPath:"inset(36.6px 0px 36.6px 0px)"}},'
        f'{{x:0,y:0,scale:1,clipPath:"inset(0px 0px 0px 0px)",duration:0.75,ease:"expo.inOut"}},0);',
        f'tl.fromTo("#{sid}-card",{{opacity:1}},{{opacity:0,duration:0.3,ease:"power2.out"}},0);',
        f'tl.fromTo("#{sid}-bg",{{opacity:0}},{{opacity:1,duration:0.5,ease:"power2.out"}},0.1);',
        # slow push-in on the frame while the drone lands
        f'tl.fromTo("#{sid}-v",{{scale:1}},{{scale:1.06,duration:{d - 0.75:.3f},ease:"sine.inOut"}},0.75);',
    ]
    return wrap(sid, d, body, '\n    '.join(js), css_extra=DRONE_CSS.replace('GOLDC', GOLD))
def end_html(s):
    sid = s['id']; d = s['dur']; JS = []; a = JS.append
    rel = lambda k: bt(s['b0'] + k) - s['t0']
    body = f'''<img class="endbg" src="assets/photos/end_bg.jpg" alt="">
    <div class="endtint"></div>
    <div class="end" id="{sid}-end">
      <div class="ek" id="{sid}-k">JARDINS LISBOA · GOIÂNIA</div>
      <h1 class="et" id="{sid}-t"><span class="w" id="{sid}-w0">Casa</span> <span class="w" id="{sid}-w1">pronta</span> <span class="w" id="{sid}-w2">para</span> <span class="w" id="{sid}-w3">morar</span></h1>
      <p class="ed" id="{sid}-d1">290 m² construídos · 400 m² de terreno</p>
      <p class="ed" id="{sid}-d2">3 suítes · piscina · área gourmet</p>
      <div class="price" id="{sid}-p"><b>R$ 8.000</b><span>/mês</span></div>
      <p class="ef" id="{sid}-f1">Sem fiador</p>
      <p class="ec" id="{sid}-f2">Opção de caução de 2 aluguéis <em>(R$ 16.000,00)</em></p>
      <div class="cta" id="{sid}-cta">AGENDE SUA VISITA</div>
    </div>'''
    a(f'tl.fromTo("#{sid}-k",{{opacity:0,x:-20}},{{opacity:1,x:0,duration:0.5,ease:"expo.out"}},{rel(0) + 0.05:.3f});')
    for j in range(4):
        a(f'tl.fromTo("#{sid}-w{j}",{{opacity:0,filter:"blur(6px)"}},{{opacity:1,filter:"blur(0px)",duration:0.13,ease:"power4.out"}},{rel(1) + j * 0.08:.3f});')
    a(f'tl.fromTo("#{sid}-d1",{{opacity:0,y:14}},{{opacity:1,y:0,duration:0.4,ease:"expo.out"}},{rel(2):.3f});')
    a(f'tl.fromTo("#{sid}-d2",{{opacity:0,y:14}},{{opacity:1,y:0,duration:0.4,ease:"expo.out"}},{rel(2.5):.3f});')
    a(f'tl.fromTo("#{sid}-p",{{opacity:0,scale:1.12,filter:"blur(10px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:0.5,ease:"expo.out"}},{rel(4):.3f});')
    a(f'tl.fromTo("#{sid}-f1",{{opacity:0,x:-24}},{{opacity:1,x:0,duration:0.4,ease:"expo.out"}},{rel(6):.3f});')
    a(f'tl.fromTo("#{sid}-f2",{{opacity:0,x:-24}},{{opacity:1,x:0,duration:0.4,ease:"expo.out"}},{rel(6.5):.3f});')
    a(f'tl.fromTo("#{sid}-cta",{{opacity:0,scale:0.85}},{{opacity:1,scale:1,duration:0.5,ease:"back.out(1.5)"}},{rel(8):.3f});')
    a(f'tl.to("#{sid}-end",{{opacity:0,duration:0.5,ease:"power2.in"}},{d - 0.55:.3f});')
    css = CSS + f'''
    .endbg {{ position:absolute; inset:0; width:1080px; height:1920px; object-fit:cover; }}
    .endtint {{ position:absolute; inset:0; background:rgba(25,42,36,0.8); }}
    .end {{ position:absolute; left:120px; top:320px; width:660px; display:flex; flex-direction:column; gap:10px; }}
    .ek {{ color:{GOLD}; font:600 28px "Montserrat"; letter-spacing:0.18em; }}
    .et {{ color:#fff; font:700 76px/1.05 "Playfair Display"; margin:6px 0 10px; }}
    .ed {{ color:{BEIGE}; font:500 30px/1.3 "Montserrat"; margin:0; }}
    .price {{ display:flex; align-items:baseline; gap:14px; margin-top:26px; transform-origin:0 70%; }}
    .price b {{ color:{GOLD}; font:700 124px/1 "Playfair Display"; }}
    .price span {{ color:#fff; font:500 40px "Montserrat"; }}
    .ef {{ color:#fff; font:700 46px "Montserrat"; margin:24px 0 0; }}
    .ec {{ color:{BEIGE}; font:500 30px/1.3 "Montserrat"; margin:0; }}
    .ec em {{ display:block; color:{GOLD}; font-style:normal; }}
    .cta {{ margin-top:40px; width:660px; height:108px; display:flex; align-items:center; justify-content:center; background:{GOLD}; color:{GREEN}; font:700 38px "Montserrat"; letter-spacing:0.08em; border-radius:6px; }}
'''
    return f'''<template>
  <style>{css}
  </style>
  <div id="root" data-composition-id="{sid}" data-width="{W}" data-height="{H}">
    {body}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join("    " + x for x in JS)}
    window.__timelines["{sid}"] = tl;
  </script>
</template>
'''
def brand_html(t_end):
    # persistent brand + a chip that says what kind of picture is on screen
    chips = []; ci = 0; JS = []
    for s in SC[:-1]:
        for sh in s['sh']:
            lab = 'TOUR 3D' if is_holo(sh) else 'LOCAÇÃO'
            if chips and chips[-1][0] == lab: chips[-1][2] = sh['gt1']
            else: chips.append([lab, sh['gt0'], sh['gt1']])
    H_ = []
    for j, (lab, a, b_) in enumerate(chips):
        cls = 'chip3d' if lab == 'TOUR 3D' else 'chipl'
        H_.append(f'<div id="br-c{j}" class="clip {cls}" data-start="{a:.3f}" data-duration="{b_ - a:.3f}" data-track-index="1"><span id="br-c{j}s">{lab}</span></div>')
        if j: JS.append(f'tl.fromTo("#br-c{j}s",{{opacity:0}},{{opacity:1,duration:0.2,ease:"power2.out"}},{a:.3f});')
    return f'''<template>
  <style>
    #root {{ position:absolute; inset:0; pointer-events:none; }}
    #br-name {{ position:absolute; left:120px; top:300px; color:#fff; font:700 40px "Playfair Display"; }}
    #br-city {{ position:absolute; left:122px; top:352px; color:{GOLD}; font:600 28px "Montserrat"; letter-spacing:0.16em; text-shadow:0 2px 10px rgba(0,0,0,0.6); }}
    .chip3d, .chipl {{ position:absolute; right:192px; top:304px; height:52px; padding:0 22px; display:flex; align-items:center; font:700 28px "Montserrat"; letter-spacing:0.12em; border-radius:4px; }}
    .chip3d {{ border:2px solid {GOLD}; color:{GOLD}; }}
    .chipl {{ background:{GOLD}; color:{GREEN}; }}
  </style>
  <div id="root" data-composition-id="brand" data-width="{W}" data-height="{H}">
    <div id="br-name">Jardins Lisboa</div>
    <div id="br-city">GOIÂNIA · GO</div>
    {chr(10).join("    " + x for x in H_)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join("    " + x for x in JS)}
    window.__timelines["brand"] = tl;
  </script>
</template>
'''
def sfx_plan():
    # (file, time of the picture event, transient offset in file, volume)
    ev = []; wh = ['whoosh_a', 'whoosh_b', 'whoosh_c']; wi = 0; pp = ['pop_a', 'pop_b']; pi = 0
    for si, s in enumerate(SC):
        T0 = s['t0']
        if si and SC[si - 1]['out'] == 'whip':
            ev.append((wh[wi % 3], T0, 0.065, 0.55)); wi += 1
        for i, sh in enumerate(s['sh']):
            if i and not is_holo(sh) and not is_holo(s['sh'][i - 1]):
                ev.append((wh[wi % 3], T0 + sh['t0'], 0.065, 0.45)); wi += 1
        if s['enter'] == 'glitch': ev.append(('glitch', T0, 0.095, 0.5))
        if s['enter'] == 'drone': ev.append(('whoosh_b', T0 + 0.05, 0.065, 0.5))
        for j in range(len(s.get('chips', []))):
            ev.append((pp[pi % 2], bt(s['b0'] + 2 + j * 1.5), 0.11, 0.7)); pi += 1
        if s['t'] == 'CHECK':
            for j in range(len(s['items'])):
                ev.append((pp[pi % 2], bt(s['b0'] + (0.6 + j * 1.05 if len(s['items']) > 6 else 1 + j * 1.5)), 0.11, 0.55)); pi += 1
        if s['t'] == 'END':
            tp = bt(s['b0'] + 4)
            ev.append(('riser', tp, 10.03, 0.35)); ev.append(('impact', tp, 0.045, 0.85))
    return ev
def html():
    os.makedirs(PRJ + '/compositions', exist_ok=True)
    iris = json.load(open(PRJ + '/assets/holo/iris.json'))
    for s in SC:
        open(f"{PRJ}/compositions/{s['id']}.html", 'w').write(scene_html(s, iris))
    t_end = SC[-1]['t0']
    open(f'{PRJ}/compositions/brand.html', 'w').write(brand_html(t_end))
    hosts = []
    for s in SC:
        hosts.append(f'<div id="{s["id"]}" data-composition-id="{s["id"]}" data-composition-src="compositions/{s["id"]}.html" '
                     f'data-start="{s["t0"]:.3f}" data-duration="{s["dur"]:.3f}" data-track-index="1" data-track-kind="graphics" '
                     f'data-width="{W}" data-height="{H}" style="z-index:1"></div>')
    hosts.append(f'<div id="brand" data-composition-id="brand" data-composition-src="compositions/brand.html" data-start="0" '
                 f'data-duration="{t_end:.3f}" data-track-index="2" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:5"></div>')
    au = [f'<audio id="music" class="clip" src="assets/audio/music.wav" data-start="0" data-duration="{TOTAL:.3f}" data-track-index="3" data-volume="0.55" data-fade-out="1.5"></audio>']
    lanes = []  # keep overlapping effects on separate lanes
    for j, (f, t, off, vol) in enumerate(sfx_plan()):
        st = t + 1 / FPS - off
        dur = {'whoosh_a': 0.57, 'whoosh_b': 0.61, 'whoosh_c': 0.5, 'pop_a': 0.72, 'pop_b': 0.65, 'glitch': 2.6, 'impact': 2.1, 'riser': 10.03}[f]
        ln = next((k for k, e in enumerate(lanes) if e <= st), None)
        if ln is None: lanes.append(0); ln = len(lanes) - 1
        lanes[ln] = st + dur
        au.append(f'<audio id="fx{j:02d}" class="clip" src="assets/audio/{f}.wav" data-start="{st:.3f}" data-duration="{dur:.3f}" data-track-index="{4 + ln}" data-volume="{vol}"></audio>')
    idx = f'''<!doctype html>
<html lang="pt-BR">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="assets/vendor/gsap.min.js"></script>
    <style>
      * {{ margin:0; padding:0; box-sizing:border-box; }}
      html, body {{ margin:0; width:{W}px; height:{H}px; overflow:hidden; background:#04101a; }}
      #root {{ position:relative; width:100%; height:100%; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL:.3f}" data-width="{W}" data-height="{H}" data-motion-blur="on">
      {chr(10).join("      " + h for h in hosts)}
      {chr(10).join("      " + x for x in au)}
    </div>
    <script>
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
'''
    open(f'{PRJ}/index.html', 'w').write(idx)
    print('html ok', TOTAL, NBEATS)
if __name__ == '__main__':
    {'assets': assets, 'html': html}[sys.argv[1]]()
