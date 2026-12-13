# Builds the music bed from "Lines of Sight" (supplied by the client), starting at 0:20,
# locked to the film's 110 BPM beat grid.
#   python3 -I tools/music_los.py <total seconds> <out.wav> [segments as JSON]
# The track runs at ~106 BPM: it is sped up (pitch kept) so its beats land on the film's
# beats, and two bar-aligned repeats are spliced in so that
#   - the track's breakdown ends (re-entry) exactly on "PISO SUPERIOR" (film beat 181)
#   - the soft outro starts with the closing scenes (film beat ~285).
import json, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'assets', 'audio', 'opcoes', 'lines_of_sight.mp3')
BEATS = os.path.join(HERE, '..', 'assets', 'audio', 'opcoes', 'lines_of_sight_beats.json')
FILM_BEAT = 60 / 110

total, out = float(sys.argv[1]), sys.argv[2]
bt = np.array(json.load(open(BEATS)))
a, b = np.polyfit(np.arange(30, 280), bt[30:280], 1)      # steady grid: period a, phase b
t = lambda k: a * k + b
# (from beat, to beat) of the original track, played in this order
SEG = [(33, 86), (42, 86), (86, 210), (202, 210), (210, 300)]
if len(sys.argv) > 3: SEG = [tuple(x) for x in json.loads(sys.argv[3])]
speed = a / FILM_BEAT
parts, labels = [], []
for i, (k0, k1) in enumerate(SEG):
    end = f':end={t(k1):.4f}' if i < len(SEG) - 1 else ''
    parts.append(f'[0:a]atrim=start={t(k0):.4f}{end},asetpts=PTS-STARTPTS[p{i}]')
    labels.append(f'[p{i}]')
chain = labels[0]
for i in range(1, len(labels)):
    parts.append(f'{chain}{labels[i]}acrossfade=d=0.012:c1=tri:c2=tri[x{i}]')
    chain = f'[x{i}]'
parts.append(f'{chain}atempo={speed:.6f},atrim=0:{total:.3f},afade=t=in:d=0.05,afade=t=out:st={total - 3:.3f}:d=3,'
             f'aresample=48000[o]')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', SRC, '-filter_complex', ';'.join(parts), '-map', '[o]', '-ac', '2', out], check=True)
print('music ok', out, f'speed {speed:.4f}', f'track bpm {60 / a:.2f}')
