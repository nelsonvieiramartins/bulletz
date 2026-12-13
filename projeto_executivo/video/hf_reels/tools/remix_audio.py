# Rebuilds the film's soundtrack with a different music bed, without re-rendering the picture.
# Reads every <audio> clip in index.html (start, duration, volume, fades), swaps the music source,
# mixes with ffmpeg and muxes onto an existing render.
#   python3 -I tools/remix_audio.py <music file> <render.mp4> <out.mp4> [--offset S]
import re, subprocess, sys, html
PRJ = sys.argv[0].rsplit('/tools/', 1)[0] if '/tools/' in sys.argv[0] else '.'
music, video, out = sys.argv[1], sys.argv[2], sys.argv[3]
offset = float(sys.argv[sys.argv.index('--offset') + 1]) if '--offset' in sys.argv else 0.0
idx = open(f'{PRJ}/index.html', encoding='utf-8').read()
clips = []
for tag in re.findall(r'<audio[^>]*>', idx):
    a = dict(re.findall(r'([\w-]+)="([^"]*)"', tag))
    clips.append(dict(id=a['id'], src=html.unescape(a['src']), start=float(a['data-start']), dur=float(a['data-duration']),
                      vol=float(a.get('data-volume', 1)), fout=float(a.get('data-fade-out', 0))))
total = max(c['start'] + c['dur'] for c in clips)
probe = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', music],
                             capture_output=True, text=True).stdout)
inputs, filters = [], []
for i, c in enumerate(clips):
    if c['id'] == 'music':
        avail = probe - offset
        tempo = '' if avail >= c['dur'] else f',atempo={avail / c["dur"]:.5f}'   # gentle stretch only if short
        inputs += ['-ss', f'{offset:.3f}', '-i', music]
        f = f'[{i}:a]aresample=48000,aformat=channel_layouts=stereo{tempo},atrim=0:{c["dur"]:.3f},afade=t=in:d=0.4,' \
            f'afade=t=out:st={c["dur"] - 3.0:.3f}:d=3.0,volume={c["vol"]}'
    else:
        inputs += ['-i', f'{PRJ}/{c["src"]}']
        f = f'[{i}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{c["dur"]:.3f},volume={c["vol"]}'
    ms = int(round(c['start'] * 1000))
    filters.append(f'{f},adelay={ms}|{ms}[a{i}]')
mix = ''.join(f'[a{i}]' for i in range(len(clips))) + f'amix=inputs={len(clips)}:normalize=0:duration=longest,' \
      f'atrim=0:{total:.3f},loudnorm=I=-14:TP=-1.5[mix]'
cmd = ['ffmpeg', '-v', 'error', '-y'] + inputs + ['-i', video, '-filter_complex', ';'.join(filters + [mix]),
       '-map', f'{len(clips)}:v', '-map', '[mix]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', out]
subprocess.run(cmd, check=True)
print('remix ok', out, f'{total:.2f}s', len(clips), 'clips')
