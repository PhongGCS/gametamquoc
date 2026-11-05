#!/usr/bin/env python3
"""Chuẩn hoá âm lượng + chuyển .ogg cho SFX / nhạc nền (cần ffmpeg).

  python3 tools/process-audio.py            # xử lý tất cả
  python3 tools/process-audio.py sfx|music  # chỉ một nhóm

SFX : cắt khoảng lặng đầu/cuối, fade 5 ms / 30 ms, đưa về ≈ -16 LUFS (trần -1.5 dBTP).
Nhạc: bỏ đoạn fade/lặng cuối (model hay tự kết bài), rồi nối vòng (crossfade đuôi → đầu XFADE giây để lặp liền), đưa về ≈ -20 LUFS.
Nguồn mp3 gốc giữ ở art/audio/source/, kết quả ra client/assets/audio/{sfx,music}/*.mp3 + *.ogg.
Ghi art/audio/source/_processed.json (thời lượng, độ to đo được).
"""
import json, math, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'art/audio/source')
DST = os.path.join(ROOT, 'client/assets/audio')
XFADE = 4.0
NO_TRIM = {'horse_gallop'}  # âm lặp: không cắt đuôi


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def duration(path):
    r = run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path])
    return float(r.stdout.strip())


def measure(path):
    """Trả về (integrated LUFS, true peak dB) qua loudnorm pass 1.
    Clip ngắn (< 3 s) được lặp 4 lần khi đo để đủ khối 400 ms của EBU R128 (độ to không đổi)."""
    loop = ['-stream_loop', '3'] if duration(path) < 3 else []
    r = run(['ffmpeg', '-hide_banner', '-nostats', *loop, '-i', path, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'])
    m = re.search(r'\{[^{}]*"input_i"[^{}]*\}', r.stderr, re.S)
    j = json.loads(m.group(0))
    return float(j['input_i']), float(j['input_tp'])


def peak(path):
    r = run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'volumedetect', '-f', 'null', '-'])
    m = re.search(r'max_volume:\s*(-?[\d.]+) dB', r.stderr)
    return float(m.group(1)) if m else 0.0


def effective_end(path, win=0.5):
    """Thời điểm kết thúc phần nhạc đầy đủ (bỏ đoạn fade/lặng ở cuối mà model hay tự thêm)."""
    r = run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af',
             f'aresample=44100,asetnsamples={int(44100 * win)},astats=metadata=1:reset=1,'
             'ametadata=print:key=lavfi.astats.Overall.RMS_level', '-f', 'null', '-'])
    lv = [float(x) if x not in ('-inf', 'inf') else -120.0 for x in re.findall(r'RMS_level=(-?[\w.]+)', r.stderr)]
    ref = sorted(lv[-60:-20])[len(lv[-60:-20]) // 2]  # trung vị khoảng 10–30 s cuối
    end = len(lv)
    while end > 0 and lv[end - 1] < ref - 6:
        end -= 1
    return end * win


def encode(wav, base, mp3_rate):
    run(['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', '-i', wav, '-c:a', 'libmp3lame', '-b:a', mp3_rate, base + '.mp3'])
    run(['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', '-i', wav, '-c:a', 'libvorbis', '-q:a', '5', base + '.ogg'])


def gain_to(tmp_in, target, out_wav):
    i, tp = measure(tmp_in)
    if math.isinf(i) or i < -70:  # quá ngắn/nhỏ để đo LUFS → chuẩn theo đỉnh
        g = -3.0 - peak(tmp_in)
        mode = 'peak'
    else:
        g = target - i
        mode = 'lufs'
    af = f'volume={g:.2f}dB,alimiter=limit=0.84:attack=1:release=50:level=disabled'
    run(['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', '-i', tmp_in, '-af', af, '-ar', '44100', out_wav])
    oi, otp = measure(out_wav)
    return {'in_lufs': round(i, 1), 'gain_db': round(g, 2), 'mode': mode, 'out_lufs': round(oi, 1), 'out_tp': round(otp, 1)}


def do_sfx(report):
    os.makedirs(f'{DST}/sfx', exist_ok=True)
    for f in sorted(os.listdir(f'{SRC}/sfx')):
        if not f.endswith('.mp3'):
            continue
        name = f[:-4]
        src = f'{SRC}/sfx/{f}'
        tmp = f'/tmp/_sfx_{name}.wav'
        if name in NO_TRIM:
            af = 'afade=t=in:d=0.005'
        else:
            af = ('silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.005,'
                  'areverse,silenceremove=start_periods=1:start_threshold=-55dB:start_silence=0.02,areverse,'
                  'afade=t=in:d=0.005')
        run(['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', '-i', src, '-af', af, tmp])
        d = duration(tmp)
        if name not in NO_TRIM:
            tmp2 = tmp + '.f.wav'
            run(['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', '-i', tmp, '-af', f'afade=t=out:st={max(0, d - 0.03):.3f}:d=0.03', tmp2])
            os.replace(tmp2, tmp)
        out_wav = tmp + '.n.wav'
        info = gain_to(tmp, -16.0, out_wav)
        encode(out_wav, f'{DST}/sfx/{name}', '128k')
        info.update(src_duration=round(duration(src), 2), duration=round(duration(f'{DST}/sfx/{name}.ogg'), 2))
        report['sfx'][name] = info
        for p in (tmp, out_wav):
            os.remove(p)
        print('sfx', name, info)


def do_music(report):
    os.makedirs(f'{DST}/music', exist_ok=True)
    for f in sorted(os.listdir(f'{SRC}/music')):
        if not f.endswith('.mp3'):
            continue
        name = f[:-4]
        src = f'{SRC}/music/{f}'
        full = duration(src)
        L = effective_end(src)
        X = XFADE
        tmp = f'/tmp/_mus_{name}.wav'
        # out = [tail*fadeout + head*fadein] (X s) + middle [X, L-X]  → độ dài L-X, lặp liền mạch
        fc = (f'[0:a]asplit=3[a][b][c];'
              f'[a]atrim=0:{X},asetpts=PTS-STARTPTS,afade=t=in:d={X}:curve=qsin[head];'
              f'[b]atrim={L - X}:{L},asetpts=PTS-STARTPTS,afade=t=out:d={X}:curve=qsin[tail];'
              f'[c]atrim={X}:{L - X},asetpts=PTS-STARTPTS[mid];'
              f'[head][tail]amix=inputs=2:normalize=0[join];'
              f'[join][mid]concat=n=2:v=0:a=1[out]')
        run(['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', '-i', src, '-filter_complex', fc, '-map', '[out]', tmp])
        out_wav = tmp + '.n.wav'
        info = gain_to(tmp, -20.0, out_wav)
        encode(out_wav, f'{DST}/music/{name}', '192k')
        info.update(src_duration=round(full, 2), cut_tail_at=round(L, 2), duration=round(duration(f'{DST}/music/{name}.ogg'), 2), loop_crossfade_s=X)
        report['music'][name] = info
        for p in (tmp, out_wav):
            os.remove(p)
        print('music', name, info)


if __name__ == '__main__':
    which = sys.argv[1:] or ['sfx', 'music']
    rp = f'{SRC}/_processed.json'
    report = json.load(open(rp)) if os.path.exists(rp) else {'sfx': {}, 'music': {}}
    if 'sfx' in which:
        do_sfx(report)
    if 'music' in which:
        do_music(report)
    json.dump(report, open(rp, 'w'), indent=2)
