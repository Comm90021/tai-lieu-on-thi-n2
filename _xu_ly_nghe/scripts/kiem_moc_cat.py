"""Kiem tra moc cat audio dau-cau bang whisper.cpp (chi kiem, khong sua audio/items).

Chay:  py -I -X utf8 kiem_moc_cat.py          (toan bo 32 ky)
       py -I -X utf8 kiem_moc_cat.py 2018-12   (mot ky)
       py -I -X utf8 kiem_moc_cat.py --thu    (thu 2 file cua 1 ky, khong ghi ket qua)
"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

BASE = Path(r'd:\N2\JLPT N2 - 32 đề web')
ITEMS = Path(r'd:\N2\_xu_ly_nghe\build\items')
OUT = Path(r'd:\N2\_xu_ly_nghe\build\kiem_moc')
WAV_ROOT = OUT / 'wav'
TSV = OUT / 'tong_hop.tsv'
WHISPER = Path(r'd:\N2\_cong_cu\whisper_I\bin\whisper-cli.exe')
MODEL = Path(r'd:\N2\_cong_cu\whisper_I\models\ggml-small.bin')
TOOLS = Path(r'd:\N2\_xu_ly_nghe\tools.json')

ORDER_FIRST = ['2018-12', '2016-12', '2016-07', '2012-12', '2013-12', '2015-07',
               '2020-12', '2014-12', '2013-07', '2011-07', '2018-07', '2019-12',
               '2014-07', '2010-12', '2011-12']

KANJI = {'一': 1, '二': 2, '三': 3, '四': 4, '五': 5, '六': 6, '七': 7, '八': 8, '九': 9}
HIRA_NUM = {'いち': 1, 'に': 2, 'さん': 3, 'よん': 4, 'ご': 5, 'ろく': 6, 'なな': 7,
            'はち': 8, 'きゅう': 9, 'じゅう': 10, 'じゅういち': 11, 'じゅうに': 12}


def ffmpeg_path():
    with open(TOOLS, encoding='utf-8-sig') as f:
        return json.load(f)['ffmpeg']


def list_ky():
    kys = []
    for p in ITEMS.iterdir():
        m = re.fullmatch(r'n2-(\d{4}-\d{2})\.json', p.name)
        if m:
            kys.append(m.group(1))
    rest = sorted((k for k in kys if k not in ORDER_FIRST), reverse=True)
    return [k for k in ORDER_FIRST if k in kys] + rest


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
    t = t.translate(str.maketrans('０１２３４５６７８９', '0123456789'))
    t = re.sub(r'\s+', '', t)
    t = re.sub(r'[一二三四五六七八九十]+(?=番)', lambda m: str(kanji_val(m.group(0))), t)
    t = re.sub(r'問題([一二三四五六])', lambda m: '問題' + str(KANJI.get(m.group(1), 6)), t)
    t = re.sub(r'(じゅういち|じゅうに|じゅう|いち|に|さん|よん|ご|ろく|なな|はち|きゅう)ばん',
               lambda m: f'{HIRA_NUM[m.group(1)]}番', t)
    return t


def check_item(t, k):
    """t = text da chuan hoa. Tra ve DUNG / SAI / KHONG_RO."""
    if any(int(j) != k for j in re.findall(r'(\d+)番', t)):
        return 'SAI'
    if '問題' in t or '例' in t:
        return 'SAI'
    if re.search(rf'(?<!\d){k}番', t[:20]):
        return 'DUNG'
    return 'KHONG_RO'


def check_intro(t, n):
    if re.match(r'^[^\d]{0,3}\d+番', t):
        return 'SAI'
    nums = re.findall(r'問題(\d)', t)
    if any(int(x) != n for x in nums):
        return 'SAI'
    if '問題' in t:
        return 'DUNG'
    return 'KHONG_RO'


def run_whisper(wavs, log_path):
    # -ac 320 (~6,4 s ngữ cảnh) + giải mã tham lam: clip chỉ 6 s, nhanh hơn ~4-5 lần so với mặc định 30 s
    cmd = [str(WHISPER), '-m', str(MODEL), '-l', 'ja', '-t', '2', '-ng', '-np', '-oj',
           '-ac', '320', '-bs', '1', '-bo', '1', '-nf']
    for w in wavs:
        cmd += ['-f', str(w)]
    with open(log_path, 'w', encoding='utf-8') as log:
        subprocess.run(cmd, check=True, stdout=log, stderr=subprocess.STDOUT)


def read_whisper_json(wav):
    jp = Path(str(wav) + '.json')
    if not jp.exists():
        jp = wav.with_suffix('.json')
    # whisper.cpp đôi khi cắt đôi ký tự UTF-8 giữa 2 token -> đọc bỏ qua byte lỗi
    with open(jp, encoding='utf-8', errors='replace') as f:
        data = json.load(f)
    return ''.join(seg.get('text', '') for seg in data.get('transcription', []))


def collect_files(ky):
    """Tra ve dict: duong_dan_tuong_doi_mp3 -> (expected_label, loai, n_hoac_k)."""
    with open(ITEMS / f'n2-{ky}.json', encoding='utf-8') as f:
        data = json.load(f)
    files = {}
    for md in data['mondai']:
        n = int(md['n'])
        if md.get('intro_audio'):
            files.setdefault(md['intro_audio'], (f'問題{n}(intro)', 'intro', n))
        for it in md['items']:
            k = int(str(it['no']).split('-')[0])
            files.setdefault(it['audio'], (f'{k}番', 'item', k))
    return files


def process_ky(ky, ffmpeg, thu=False):
    files = collect_files(ky)
    items = list(files.items())
    if thu:
        items = items[:2]
    wdir = WAV_ROOT / ky
    wdir.mkdir(parents=True, exist_ok=True)
    jobs, results = [], []
    for rel, info in items:
        src = BASE / rel
        if not src.exists():
            results.append({'file': rel, 'expected': info[0], 'text': '(thieu file)', 'ket_qua': 'KHONG_RO'})
            continue
        dst = wdir / (Path(rel).stem + '.wav')
        subprocess.run([ffmpeg, '-y', '-loglevel', 'error', '-i', str(src),
                        '-t', '6', '-ar', '16000', '-ac', '1', str(dst)], check=True)
        jobs.append((rel, dst, info))
    if not jobs:
        return results
    log_path = wdir / 'whisper.log'
    run_whisper([j[1] for j in jobs], log_path)
    if thu:
        for rel, dst, _ in jobs:
            print('WAV:', dst, '| JSON exists:', Path(str(dst) + '.json').exists(),
                  '| alt exists:', dst.with_suffix('.json').exists())
            print('TEXT raw:', read_whisper_json(dst))
            print('TEXT norm:', norm(read_whisper_json(dst)))
        return None
    for rel, dst, (expected, kind, num) in jobs:
        raw = read_whisper_json(dst)
        t = norm(raw)
        ket = check_intro(t, num) if kind == 'intro' else check_item(t, num)
        results.append({'file': rel, 'expected': expected, 'text': raw, 'ket_qua': ket})
    return results


def write_outputs(ky, results):
    with open(OUT / f'{ky}.json', 'w', encoding='utf-8') as f:
        json.dump({'ky': ky, 'files': results}, f, ensure_ascii=False, indent=2)
    new = not TSV.exists()
    with open(TSV, 'a', encoding='utf-8') as f:
        if new:
            f.write('ky\tfile\texpected\tket_qua\ttext\n')
        for r in results:
            text = r['text'].replace('\t', ' ').replace('\n', ' ').replace('\r', ' ')[:60]
            f.write(f"{ky}\t{r['file']}\t{r['expected']}\t{r['ket_qua']}\t{text}\n")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    WAV_ROOT.mkdir(parents=True, exist_ok=True)
    ffmpeg = ffmpeg_path()
    if '--thu' in sys.argv:
        process_ky('2018-12', ffmpeg, thu=True)
        return
    kys = list_ky()
    if len(sys.argv) > 1:
        if len(sys.argv) != 2 or sys.argv[1] not in kys:
            raise SystemExit("Cach dung: kiem_moc_cat.py [--thu | YYYY-MM]")
        kys = [sys.argv[1]]
    for ky in kys:
        if (OUT / f'{ky}.json').exists():
            print(ky, 'da co, bo qua', flush=True)
            continue
        print('Bat dau', ky, flush=True)
        results = process_ky(ky, ffmpeg)
        write_outputs(ky, results)
        shutil.rmtree(WAV_ROOT / ky, ignore_errors=True)
        ng = {k: sum(1 for r in results if r['ket_qua'] == k) for k in ('DUNG', 'SAI', 'KHONG_RO')}
        print('Xong', ky, ng, flush=True)


if __name__ == '__main__':
    main()
