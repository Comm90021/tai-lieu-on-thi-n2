# Go ban dich cu (build/gemini) cua cac cau da bi sua noi dung (overrides_applied.txt),
# de lan dich sau lam lai dung cau do. Sao luu vao build/gemini/_bak_<nhan>/.
# Dung: py -I -X utf8 xoa_vi_cu.py [--nhan F] [--id n2-2011-12-m4-6 ...]
import argparse, glob, json, os, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = os.path.join(ROOT, 'build', 'gemini')


def jload(p):
    with open(p, encoding='utf-8') as f:
        return json.load(f)


def jsave(p, o):
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(o, f, ensure_ascii=False, indent=1)


ap = argparse.ArgumentParser()
ap.add_argument('--nhan', default='F')
ap.add_argument('--id', nargs='*', default=None, help='mac dinh: doc moi build/<ky>/overrides_applied.txt')
a = ap.parse_args()

ids = set(a.id or [])
if not a.id:
    for p in glob.glob(os.path.join(ROOT, 'build', '*', 'overrides_applied.txt')):
        ids |= {l.strip() for l in open(p, encoding='utf-8') if l.strip()}
bak = os.path.join(G, '_bak_' + a.nhan)
os.makedirs(bak, exist_ok=True)
n = 0
for exam_id in sorted({'-'.join(i.split('-')[:3]) for i in ids}):
    files = glob.glob(os.path.join(G, exam_id, 'm*.json')) + [os.path.join(G, exam_id + '.vi.json')]
    for p in files:
        if not os.path.exists(p):
            continue
        d = jload(p)
        hit = [k for k in d if k in ids]
        if not hit:
            continue
        rel = os.path.relpath(p, G).replace(os.sep, '__')
        if not os.path.exists(os.path.join(bak, rel)):
            shutil.copyfile(p, os.path.join(bak, rel))
        for k in hit:
            d.pop(k)
        jsave(p, d)
        n += len(hit)
        print(f'{os.path.relpath(p, G)}: go {len(hit)} muc')
print(f'xong: {len(ids)} id, go {n} muc (sao luu {bak})')
