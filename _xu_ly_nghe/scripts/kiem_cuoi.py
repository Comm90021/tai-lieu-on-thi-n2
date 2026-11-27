"""Cong kiem chot cuoi cho tung ky (chi doc; chi ghi build\\kiem_cuoi\\<ky>.json).

Chay:  py -I -X utf8 kiem_cuoi.py 2018-12 [2016-12 ...]
       py -I -X utf8 kiem_cuoi.py --all       (bang 32 ky: DAT / LOI n / CHUA KIEM; chi chay ky da co kiem_moc)
Ma thoat 0 khi moi ky duoc kiem deu DAT.
"""
import difflib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

NG = Path(r'd:\N2\_xu_ly_nghe')
BASE = Path(r'd:\N2\JLPT N2 - 32 đề web')
ITEMS = NG / 'build' / 'items'
BUILD = NG / 'build'
KMOC = BUILD / 'kiem_moc'
OUT = BUILD / 'kiem_cuoi'
RAW = NG / 'raw'
WHISPER = Path(r'd:\N2\_cong_cu\whisper_I\bin\whisper-cli.exe')
MODEL = Path(r'd:\N2\_cong_cu\whisper_I\models\ggml-small.bin')
TOOLS = NG / 'tools.json'

with open(TOOLS, encoding='utf-8-sig') as _f:
    _T = json.load(_f)
FFMPEG, FFPROBE = _T['ffmpeg'], _T['ffprobe']

KANJI = {'一': 1, '二': 2, '三': 3, '四': 4, '五': 5, '六': 6, '七': 7, '八': 8, '九': 9}
HIRA_NUM = {'いち': 1, 'に': 2, 'さん': 3, 'よん': 4, 'ご': 5, 'ろく': 6, 'なな': 7,
            'はち': 8, 'きゅう': 9, 'じゅう': 10, 'じゅういち': 11, 'じゅうに': 12}


def kanji_val(s):
    total, cur = 0, 0
    for ch in s:
        if ch == '十':
            total += (cur or 1) * 10
            cur = 0
        else:
            cur = KANJI[ch]
    return total + cur


def norm(t):
    """Chuan hoa giong kiem_moc_cat.norm, roi bo dau cau/khoang trang."""
    t = t.translate(str.maketrans('０１２３４５６７８９', '0123456789'))
    t = re.sub(r'\s+', '', t)
    t = re.sub(r'[一二三四五六七八九十]+(?=番)', lambda m: str(kanji_val(m.group(0))), t)
    t = re.sub(r'問題([一二三四五六])', lambda m: '問題' + str(KANJI.get(m.group(1), 6)), t)
    t = re.sub(r'(じゅういち|じゅうに|じゅう|いち|に|さん|よん|ご|ろく|なな|はち|きゅう)ばん',
               lambda m: f'{HIRA_NUM[m.group(1)]}番', t)
    return t


def clean(t):
    t = norm(t)
    t = re.sub(r'^[^\d]{0,3}\d+番', '', t)       # bo "k番" dau cau (script khong co)
    return re.sub(r'[\W_]+', '', t)               # bo dau cau


def sim(text, ref):
    if not text or not ref:
        return 0.0
    L = int(len(text) * 1.3) + 3
    a = difflib.SequenceMatcher(None, text, ref[:L]).ratio()
    b = difflib.SequenceMatcher(None, text, ref).ratio()
    return max(a, b)


def probe_dur(p):
    try:
        r = subprocess.run([FFPROBE, '-v', 'error', '-show_entries', 'format=duration',
                            '-of', 'default=nw=1:nk=1', str(p)],
                           capture_output=True, text=True)
        return float(r.stdout.strip())
    except Exception:
        return None


def max_volume(raw, a, length):
    r = subprocess.run([FFMPEG, '-hide_banner', '-ss', f'{a:.3f}', '-t', f'{length:.3f}', '-i', str(raw),
                        '-af', 'volumedetect', '-f', 'null', '-'],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    m = re.search(r'max_volume:\s*(-?[\d.]+|-inf)\s*dB', r.stderr)
    if not m:
        return None
    return float('-inf') if m.group(1) == '-inf' else float(m.group(1))


# Haiku 25/11: đuôi sau câu cuối được coi là lời kết thúc bài thi / kênh, chỉ cảnh báo
DA_NGHE_TAY = {"2019-07": "đuôi = 聴解試験を終わります + lời chào kênh, nghe whisper 25/11"}
LOI_KET_RE = re.compile(r'(聴解|試験|テスト).{0,12}(終わり|終了)|これで.{0,6}(終わり|終了)')
TU_NGOAI_DE = ('チャンネル', '登録', '動画', 'ご視聴', 'YouTube', '字幕')


def whisper_tail(raw, start, length=20.0):
    """Haiku 25/11: chép 20 s đầu của đuôi (sau câu cuối) bằng whisper; trả text."""
    wdir = OUT / 'wav_tmp' / 'tail'
    wdir.mkdir(parents=True, exist_ok=True)
    wav = wdir / 'tail.wav'
    subprocess.run([FFMPEG, '-y', '-loglevel', 'error', '-ss', f'{start:.3f}', '-t', f'{length:.3f}',
                    '-i', str(raw), '-ar', '16000', '-ac', '1', str(wav)], check=True)
    with open(wdir / 'whisper.log', 'w', encoding='utf-8') as log:
        subprocess.run([str(WHISPER), '-m', str(MODEL), '-l', 'ja', '-t', '2', '-ng', '-np', '-oj', '-f', str(wav)],
                       check=True, stdout=log, stderr=subprocess.STDOUT)
    jp = Path(str(wav) + '.json')
    if not jp.exists():
        jp = wav.with_suffix('.json')
    with open(jp, encoding='utf-8', errors='replace') as f:
        d = json.load(f)
    shutil.rmtree(wdir, ignore_errors=True)
    return ''.join(s.get('text', '') for s in d.get('transcription', []))


def find_raw(ky):
    d = RAW / ky
    if not d.is_dir():
        return None
    c = sorted(d.glob('*.mp3'), key=lambda p: p.stat().st_size, reverse=True)
    return c[0] if c else None


def list_ky():
    out = []
    for p in ITEMS.iterdir():
        m = re.fullmatch(r'n2-(\d{4}-\d{2})\.json', p.name)
        if m:
            out.append(m.group(1))
    return sorted(out)


def script_head(it, n=2):
    return ''.join(s.get('ja', '') for s in it.get('script', [])[:n])


def whisper_clips(ky, rels):
    """Gom moi clip vao MOT lan goi whisper; tra dict rel -> text."""
    if not rels:
        return {}
    wdir = OUT / 'wav_tmp' / ky
    wdir.mkdir(parents=True, exist_ok=True)
    wavs = {}
    for rel in rels:
        src = BASE / rel
        if not src.exists():
            continue
        dst = wdir / (Path(rel).stem + '.wav')
        subprocess.run([FFMPEG, '-y', '-loglevel', 'error', '-i', str(src), '-t', '12',
                        '-ar', '16000', '-ac', '1', str(dst)], check=True)
        wavs[rel] = dst
    res = {}
    if wavs:
        cmd = [str(WHISPER), '-m', str(MODEL), '-l', 'ja', '-t', '2', '-ng', '-np', '-oj',
               '-ac', '640', '-bs', '1', '-bo', '1', '-nf']
        for w in wavs.values():
            cmd += ['-f', str(w)]
        with open(wdir / 'whisper.log', 'w', encoding='utf-8') as log:
            subprocess.run(cmd, check=True, stdout=log, stderr=subprocess.STDOUT)
        for rel, w in wavs.items():
            jp = Path(str(w) + '.json')
            if not jp.exists():
                jp = w.with_suffix('.json')
            with open(jp, encoding='utf-8', errors='replace') as f:
                d = json.load(f)
            res[rel] = ''.join(s.get('text', '') for s in d.get('transcription', []))
    shutil.rmtree(wdir, ignore_errors=True)
    return res


def kiem_ky(ky):
    errs, warns = [], []
    info = {'ky': ky}
    data = json.load(open(ITEMS / f'n2-{ky}.json', encoding='utf-8'))
    segp = BUILD / ky / 'segments.json'
    if not segp.exists():
        return {'ky': ky, 'ket_qua': 'LOI', 'loi': [f'thieu {segp}'], 'canh_bao': []}
    seg = json.load(open(segp, encoding='utf-8'))
    segs = seg['segments']
    segmap = {s['file']: s for s in segs}

    # ---- 1. Du file
    entries = []        # (rel, kind, n, item/mondai) cho moi file duy nhat, theo thu tu
    seen = set()
    flat_items = []     # cac cau duy nhat (theo audio) theo thu tu
    for md in data['mondai']:
        n = int(md['n'])
        ia = md.get('intro_audio')
        if ia:
            if ia not in seen:
                seen.add(ia)
                entries.append((ia, 'intro', n, md))
        else:
            errs.append(f'mondai {n}: thieu intro_audio')
        audios = []
        for it in md['items']:
            a = it['audio']
            if a not in audios:
                audios.append(a)
            if a not in seen:
                seen.add(a)
                entries.append((a, 'item', n, it))
                flat_items.append(it)
        nseg = len({s['file'] for s in segs if re.fullmatch(rf'm{n}-\d+\.mp3', s['file'])})
        if len(audios) != nseg:
            errs.append(f'mondai {n}: items co {len(audios)} file cau, segments co {nseg}')
        for a in audios:
            if Path(a).name not in segmap:
                errs.append(f'{a}: khong co trong segments.json')
    for rel, kind, n, obj in entries:
        p = BASE / rel
        if not p.exists():
            errs.append(f'{rel}: thieu file')
            continue
        d = probe_dur(p)
        if d is None or d <= 0.5:
            errs.append(f'{rel}: do dai {d} s (<= 0,5)')
            continue
        s = segmap.get(Path(rel).name)
        if s and abs(s['dur'] - d) > 0.3:
            errs.append(f'{rel}: dai {d:.2f}s khac segments.json {s["dur"]:.2f}s')
        if kind == 'item' and abs(obj.get('dur', d) - d) > 0.3:
            errs.append(f'{rel}: items.dur={obj.get("dur")} khac file thuc {d:.2f}s')

    # ---- 2. Ket qua dau-file con moi
    status = {}         # rel -> DUNG / SAI / KHONG_RO / DAT_W / TAY
    km = KMOC / f'{ky}.json'
    kmoc = None
    if not km.exists():
        errs.append('chua co kiem_moc/<ky>.json (chua kiem dau-file)')
    else:
        mp3s = list((BASE / 'audio' / ky).glob('m*.mp3'))
        newest = max((p.stat().st_mtime for p in mp3s), default=0)
        if km.stat().st_mtime < newest:
            errs.append('chua kiem lai sau khi cat (kiem_moc cu hon mp3)')
        kmoc = json.load(open(km, encoding='utf-8'))
        kf = {r['file']: r for r in kmoc['files']}
        for rel, kind, n, obj in entries:
            r = kf.get(rel)
            if not r:
                errs.append(f'{rel}: khong co trong kiem_moc')
                continue
            status[rel] = r['ket_qua']
            # Opus 25/11: "3番の携帯電話"/"1番の電子辞書" là tên phương án, không phải lời đọc số câu
            # -> không tin DUNG, đưa sang bước gỡ KHONG_RO (so 12 s với script)
            if r['ket_qua'] == 'DUNG' and kind != 'intro':
                fm = re.search(r'(\d+)\s*番\s*(の)?', norm(r.get('text') or ''))
                if fm and fm.group(2):
                    status[rel] = 'KHONG_RO'
            if r['ket_qua'] == 'SAI':
                # Opus 25/11: kiem_moc coi mọi "問題" là SAI, kể cả từ thường như 「環境問題」.
                # File câu chỉ nghe ra đúng số kỳ vọng và "問題" không kèm số -> đạt (cảnh báo).
                tn = norm(r.get('text') or '')
                k_exp = str(obj.get('no', '')).split('-')[0] if kind != 'intro' else None
                # số đầu tiên nghe được (whisper hay lặp đoạn: "4番 大学の24番…" -> lấy "4")
                first_num = re.search(r'(\d+)番', tn)
                if (k_exp and first_num and first_num.group(1) == k_exp
                        and not re.search(r'問題\s*\d', re.sub(r'\d+番', '', tn)) and '例' not in tn):
                    status[rel] = 'DUNG'
                    warns.append(f'canh bao: {rel}: kiem_moc bao SAI vi chu "問題" trong noi dung ("{r["text"][:30]}"), so cau dung {k_exp}番 -> dat')
                else:
                    errs.append(f'{rel}: dau-file SAI, whisper nghe "{r["text"]}" (ky vong {r["expected"]})')

    # ---- 3. Go KHONG_RO
    kr = [rel for rel, st in status.items() if st == 'KHONG_RO']
    pending_intro = []
    if kr:
        texts = whisper_clips(ky, kr)
        ent = {e[0]: e for e in entries}
        for rel in kr:
            _, kind, n, obj = ent[rel]
            t = texts.get(rel)
            if t is None:
                errs.append(f'{rel}: KHONG_RO, khong chay duoc whisper (thieu file)')
                status[rel] = 'TAY'
                continue
            ct = clean(t)
            if kind == 'intro':
                md = obj
                first = next((it for it in md['items']), None)
                s_in = sim(ct, clean(md.get('instr_ja', '')))
                s_it = sim(ct, clean(script_head(first))) if first else 0
                if '問題' in norm(t) or s_in > s_it:
                    status[rel] = 'DAT_W'
                else:
                    # Opus 25/11: intro nằm giữa câu cuối mondai trước và câu 1 mondai này; nếu đầu câu 1
                    # đã xác nhận đúng và đoạn liền mạch (mục 4) thì intro không thể chứa nhầm câu nào
                    # (bản thu cũ: intro chỉ là lời mở đầu/nhạc hoặc 1 s giữ chỗ). Quyết sau vòng lặp.
                    status[rel] = 'INTRO_CHO'
                    pending_intro.append((rel, md, t, s_in, s_it))
            else:
                idx = flat_items.index(obj)
                sa = sim(ct, clean(script_head(obj)))
                sb = 0.0
                for j in (idx - 1, idx + 1):
                    if 0 <= j < len(flat_items):
                        sb = max(sb, sim(ct, clean(script_head(flat_items[j]))))
                # Opus 25/11: 12 s nghe ra đúng và chỉ đúng số câu kỳ vọng ("では、始めます。1番…") -> đạt
                k_exp = str(obj.get('no', '')).split('-')[0]
                nums = set(re.findall(r'(\d+)番', norm(t)))
                # Haiku 25/11: 問題5 có câu 2 câu hỏi mở đầu 「まず話を聞いてください。それから2つの質問を…」
                # -> đó là lời đọc số câu hợp lệ, không phải lỗi
                if n == 5 and re.search(r'まず話を聞いて|それから(2|二|ふた)つの質問|質問1|質問2', norm(t)):
                    status[rel] = 'DAT_W'
                    warns.append(f'canh bao: {rel}: 問題5 mo dau 2 cau hoi ("{t[:30]}") -> chap nhan')
                elif nums == {k_exp}:
                    status[rel] = 'DAT_W'
                    warns.append(f'canh bao: {rel}: 12s nghe ra "{k_exp}番" (whisper="{t[:30]}")')
                elif sa >= 0.35 and sa - sb >= 0.1:
                    status[rel] = 'DAT_W'
                else:
                    status[rel] = 'TAY'
                    errs.append(f'{rel}: can nghe tay, whisper12s="{t}" sim_dung={sa:.2f} sim_lan_can={sb:.2f}')

    for rel, md, t, s_in, s_it in pending_intro:
        first = next((it for it in md['items']), None)
        rel1 = first.get('audio') if first else None
        if rel1 and status.get(rel1) in ('DUNG', 'DAT_W'):
            status[rel] = 'DAT_W'
            warns.append(f'canh bao: {rel}: intro khong ro loi (whisper="{t[:40]}"), cau 1 ke tiep da xac nhan dung -> chap nhan')
        else:
            status[rel] = 'TAY'
            errs.append(f'{rel}: can nghe tay (intro), whisper12s="{t}" sim_instr={s_in:.2f} sim_cau1={s_it:.2f}')

    # ---- 4. Lien mach
    raw = find_raw(ky)
    ss = sorted(segs, key=lambda s: s['start'])
    if raw is None:
        errs.append('thieu raw mp3, khong kiem duoc lien mach')
    else:
        prev_end, prev_name = 0.0, '(dau)'
        pairs = [(s['file'], s) for s in ss]
        for name, s in pairs:
            gap = s['start'] - prev_end
            if gap < -0.5:
                errs.append(f'chong lan {-gap:.2f}s giua {prev_name} va {name}')
            elif gap > 1.0:
                mv = max_volume(raw, prev_end, gap)
                if mv is None:
                    errs.append(f'khong do duoc am luong khoang ho {prev_end:.1f}-{s["start"]:.1f}s ({prev_name} -> {name})')
                elif mv >= -30:
                    errs.append(f'mat doan co tieng: ho {gap:.1f}s ({prev_end:.1f}-{s["start"]:.1f}s) giua {prev_name} va {name}, max_volume={mv:.1f} dB')
            prev_end, prev_name = s['end'], name
        tail = seg.get('source_duration', 0) - prev_end
        if tail > 1.0:
            mv = max_volume(raw, prev_end, tail)
            if mv is not None and mv >= -30:
                # sau câu cuối cùng chỉ còn chuông/lời kết thúc bài thi; ngắn thì chỉ cảnh báo (Opus 25/11)
                # vd 2024-12: 29 s = lời nhà xuất bản + 「これで聴解試験を終わります」 (đã nghe kiểm)
                # Haiku 25/11: đuôi là 「聴解試験を終わります」 + lời chào kênh YouTube -> cảnh báo, không lỗi.
                # Có hằng số DA_NGHE_TAY thì bỏ qua whisper; không thì chép 20 s đầu của đuôi và so luật.
                tail_txt = ''
                if ky in DA_NGHE_TAY:
                    tail_txt = DA_NGHE_TAY[ky]
                    la_ket = True
                else:
                    try:
                        tail_txt = whisper_tail(raw, prev_end)
                    except Exception as e:
                        tail_txt = f'(loi whisper: {e})'
                    tc = re.sub(r'\s+', '', tail_txt)
                    la_ket = bool(LOI_KET_RE.search(tc) or any(w in tail_txt for w in TU_NGOAI_DE))
                if la_ket:
                    warns.append(f'canh bao: mat doan co tieng cuoi file {tail:.1f}s sau {prev_name} la loi ket thuc thi/kenh (whisper="{tail_txt[:40]}"), max_volume={mv:.1f} dB')
                else:
                    (warns if tail <= 45 else errs).append(
                        ('canh bao: ' if tail <= 45 else '') +
                        f'mat doan co tieng cuoi file: {tail:.1f}s sau {prev_name}, max_volume={mv:.1f} dB, whisper="{tail_txt[:40]}"')

    # ---- 5. Ty le chu/giay
    ok_st = {'DUNG', 'DAT_W'}
    for i, it in enumerate(flat_items):
        chars = sum(len(s.get('ja', '')) for s in it.get('script', []))
        # gom 3-1/3-2 dung chung audio: tinh tren tat ca script cung audio
        same = [x for x in flat_items if x['audio'] == it['audio']]
        chars = sum(len(s.get('ja', '')) for x in same for s in x.get('script', []))
        dur = it.get('dur', 0) - it.get('answer_gap', 0)
        if dur <= 0:
            errs.append(f'{it["audio"]}: dur - answer_gap <= 0')
            continue
        rate = chars / dur
        if not (1.6 <= rate <= 7.5):
            nxt = flat_items[i + 1]['audio'] if i + 1 < len(flat_items) else None
            good = status.get(it['audio']) in ok_st and (nxt is None or status.get(nxt) in ok_st)
            msg = f'{it["audio"]}: {rate:.2f} chu/giay ({chars} chu / {dur:.1f}s) ngoai [1,6; 7,5]'
            (warns if good else errs).append(('canh bao: ' if good else '') + msg)

    return {'ky': ky, 'ket_qua': 'DAT' if not errs else 'LOI', 'loi': errs, 'canh_bao': warns}


def main():
    args = sys.argv[1:]
    OUT.mkdir(parents=True, exist_ok=True)
    allky = list_ky()
    table = {}
    if '--all' in args:
        kys = allky
    else:
        kys = [a for a in args if not a.startswith('--')]
        for k in kys:
            if k not in allky:
                raise SystemExit(f'Ky la: {k}')
    for ky in kys:
        if not (KMOC / f'{ky}.json').exists() and '--all' in args:
            table[ky] = 'CHUA KIEM'
            continue
        res = kiem_ky(ky)
        with open(OUT / f'{ky}.json', 'w', encoding='utf-8') as f:
            json.dump(res, f, ensure_ascii=False, indent=2)
        table[ky] = 'DAT' if res['ket_qua'] == 'DAT' else f'LOI {len(res["loi"])}'
        print(f'{ky}: {table[ky]} (canh bao {len(res["canh_bao"])})', flush=True)
        for e in res['loi']:
            print('   -', e)
    if '--all' in args:
        print('\n=== BANG 32 KY ===')
        for ky in kys:
            print(f'{ky}  {table[ky]}')
    bad = [k for k, v in table.items() if v != 'DAT']
    sys.exit(0 if not bad else 1)


if __name__ == '__main__':
    main()
