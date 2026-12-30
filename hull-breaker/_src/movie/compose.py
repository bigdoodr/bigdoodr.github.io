#!/usr/bin/env python3
"""Turns a capture (capture.mjs) into a 1280x720 preview video with the web game's overlays and its sound.
compose.py <capture dir> <packs dir> <out.mp4> [title]
The overlays follow the web shell's drawing (shell.js: drawHUD, drawScene, drawCut): subtitles, the stamp, the letterbox,
the typed cards and the black screen. The sound is the scene's music cue, its voice lines and its sound effects."""
import json, math, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

cap, packs, out = sys.argv[1], sys.argv[2], sys.argv[3]
title = sys.argv[4] if len(sys.argv) > 4 else ''
hud = json.load(open(os.path.join(cap, 'hud.json')))
FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'fonts')
W, H, S = 1280, 720, 4
SILK = os.path.join(FONTS, 'Silkscreen-Regular.ttf')
fcache = {}
def font(px):
    px = max(8, int(round(px)))
    if px not in fcache: fcache[px] = ImageFont.truetype(SILK, px)
    return fcache[px]
INK, AMBER, BLOOD = (232, 237, 241), (255, 182, 39), (208, 20, 47)
SPK = {'MOSS': (255, 154, 60), 'DISPATCH': (143, 216, 255), 'BUCK': AMBER, 'RHEE': (127, 224, 176)}

def wrap(d, text, f, maxw):
    out = []
    for para in str(text).split('\n'):
        line = ''
        for w in para.split(' '):
            t = (line + ' ' + w) if line else w
            if d.textlength(t, font=f) > maxw and line: out.append(line); line = w
            else: line = t
        out.append(line)
    return out

def overlay(img, fr):
    d = ImageDraw.Draw(img, 'RGBA')
    # subtitles (drawHUD): bottom centre, speaker in its colour
    if fr['sub']:
        f = font(2.8 * H / 100); spk = (fr['subSpk'] or '') + ': '
        ls = wrap(d, spk + fr['sub'], f, W * 0.8 - H * 0.04); ls[0] = ls[0][len(spk):]
        lh = 2.8 * H / 100 * 1.15
        bw = min(W * 0.8, max(d.textlength(l, font=f) + (d.textlength(spk, font=f) if i == 0 else 0) for i, l in enumerate(ls)) + H * 0.04)
        bh = len(ls) * lh + H * 0.02
        bx, by = W / 2 - bw / 2, H - H * 0.16 - bh
        d.rectangle([bx, by, bx + bw, by + bh], fill=(0, 0, 0, 153))
        for i, l in enumerate(ls):
            ty = by + H * 0.01 + i * lh
            if i == 0:
                pw = d.textlength(spk, font=f); lw = pw + d.textlength(l, font=f); tx = bx + (bw - lw) / 2
                d.text((tx, ty), spk, font=f, fill=SPK.get(fr['subSpk'], (216, 160, 255))); d.text((tx + pw, ty), l, font=f, fill=INK)
            else:
                d.text((bx + bw / 2 - d.textlength(l, font=f) / 2, ty), l, font=f, fill=INK)
    # the stamp (drawScene): rotated, scaling in
    if fr['stamp']:
        k = min(1, fr['stampT'] * 6); sc = 1 + (1 - k) * 1.5; a = min(1, k * 1.2)
        fs = 16; f0 = font(fs * S); tw = d.textlength(fr['stamp'], font=f0) / S
        if tw > 200: fs = 16 * 200 / tw; tw = 200
        bw, bh = max(140, tw + 22), max(22, fs + 12)
        layer = Image.new('RGBA', (int(bw * S * 1.2) + 20, int(bh * S * 1.6) + 20), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer); cx, cy = layer.width / 2, layer.height / 2
        col = BLOOD + (int(255 * a),)
        ld.rectangle([cx - bw / 2 * S, cy - bh / 2 * S, cx + bw / 2 * S, cy + bh / 2 * S], outline=col, width=3 * S)
        ff = font(fs * S); ld.text((cx, cy), fr['stamp'], font=ff, fill=col, anchor='mm')
        layer = layer.resize((max(1, int(layer.width * sc)), max(1, int(layer.height * sc))), Image.BILINEAR).rotate(math.degrees(0.18), expand=True, resample=Image.BICUBIC)
        img.alpha_composite(layer, (int(160 * S - layer.width / 2), int(180 * 0.42 * S - layer.height / 2)))
        d = ImageDraw.Draw(img, 'RGBA')
    # drawCut: black, the typed card, the letterbox
    if fr['black']: d.rectangle([0, 0, W, H], fill=(0, 0, 0, 255))
    if fr['card']:
        f = font(2.8 * H / 100); shown = fr['card'][:int(fr['cardT'] * 42)]
        pad, lh, maxw = H * 0.03, 2.8 * H / 100 * 1.25, W * 0.7
        full = wrap(d, fr['card'], f, maxw - pad * 2); ls = wrap(d, shown or ' ', f, maxw - pad * 2)
        bw = max(d.textlength(l, font=f) for l in full) + pad * 2
        head = H * 0.034 if fr['spk'] else 0; bh = pad * 2 + head + len(full) * lh
        bx, by = W / 2 - bw / 2, H * (.5 + .24 * (min(1, fr['stampT'] * 6) if fr['stamp'] else 0)) - bh / 2   # clear of a stamp (Dec 30)
        if not fr['black']: d.rectangle([bx, by, bx + bw, by + bh], fill=(0, 0, 0, 178))
        if fr['spk']: d.text((bx + pad, by + pad), fr['spk'], font=font(2.2 * H / 100), fill=AMBER)
        for i, l in enumerate(ls): d.text((bx + pad, by + pad + head + i * lh), l, font=f, fill=INK)
    if fr['on']:
        d.rectangle([0, 0, W, H * 0.08], fill=(0, 0, 0, 255)); d.rectangle([0, H - H * 0.08, W, H], fill=(0, 0, 0, 255))
    if title:
        d.text((12, 10), title, font=font(14), fill=(139, 152, 165, 200))

frames = hud['frames']; n = len(frames); dur = n / 30
# the sound: music cue looped under everything, then each voice line and sound effect at its time
sfxmap = json.load(open(os.path.join(packs, 'core/sfx.json')))['sounds']
inputs, filters, k = [], [], 0
if hud.get('music'):
    m = hud['music']
    inputs += ['-f', 'f32le', '-ar', str(int(m['rate'])), '-ac', '2', '-stream_loop', '-1', '-i', os.path.join(cap, 'music.f32')]
    filters.append(f'[{k+1}:a]atrim=0:{dur:.2f},volume=0.55,aresample=44100[a{k}]'); k += 1
for e in hud['audio']:
    if e['t'] in ('voice', 'log'):
        p, g = os.path.join(packs, e['pack'], e['file']), 1.0
    elif e['t'] == 'sfx' and e['id'] in sfxmap:
        p, g = os.path.join(packs, 'core', sfxmap[e['id']]['file']), sfxmap[e['id']].get('gain', 0.5) * (e.get('vol') or 1)
    else:
        continue
    if not os.path.exists(p) or e['at'] > dur: continue
    inputs += ['-i', p]
    ms = int(e['at'] * 1000)
    filters.append(f'[{k+1}:a]aresample=44100,aformat=channel_layouts=stereo,volume={g:.3f},adelay={ms}|{ms}[a{k}]'); k += 1
vid_in = ['-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', '30', '-i', '-']
if k:
    mix = ''.join(f'[a{i}]' for i in range(k)) + f'amix=inputs={k}:normalize=0:duration=longest,atrim=0:{dur:.2f},alimiter=limit=0.95[aout]'
    fc = ';'.join(filters + [mix])
    cmd = ['ffmpeg', '-y', '-loglevel', 'error'] + vid_in + inputs + ['-filter_complex', fc, '-map', '0:v', '-map', '[aout]',
           '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', out]
else:
    cmd = ['ffmpeg', '-y', '-loglevel', 'error'] + vid_in + ['-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out]
enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
FB = 320 * 180 * 4
with open(os.path.join(cap, 'base.rgba'), 'rb') as fh:
    for fr in frames:
        raw = fh.read(FB)
        if len(raw) < FB: break
        img = Image.frombuffer('RGBA', (320, 180), raw, 'raw', 'RGBA', 0, 1).resize((W, H), Image.NEAREST).convert('RGBA')
        overlay(img, fr)
        enc.stdin.write(img.tobytes())
enc.stdin.close(); enc.wait()
print(out, f'{dur:.1f}s', 'ok' if enc.returncode == 0 else 'FAILED')
