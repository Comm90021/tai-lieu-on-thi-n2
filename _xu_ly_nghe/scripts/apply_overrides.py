import argparse
import copy
import json
from pathlib import Path

BUILD = Path(__file__).resolve().parents[1] / 'build'
PLACEHOLDER = 'lỗi OCR'


def apply(ky):
    src = BUILD / ky / 'overrides.json'
    if not src.is_file():
        return
    overrides = json.loads(src.read_text(encoding='utf-8-sig'))
    target = BUILD / 'items' / f'n2-{ky}.json'
    root = json.loads(target.read_text(encoding='utf-8-sig'))
    items = {item['id']: item for group in root['mondai'] for item in group['items']}
    unknown = set(overrides) - set(items)
    if unknown:
        raise ValueError(f'{ky}: unknown item IDs: {sorted(unknown)}')
    changed = []
    for ident, patch in overrides.items():
        item = items[ident]
        before = copy.deepcopy(item)
        for field, value in patch.items():
            if field == 'note':
                continue
            if field == 'options':
                if len(value) != len(item['options']):
                    raise ValueError(f'{ident}: wrong option count')
                for option, text in zip(item['options'], value):
                    if option['text'] != text:
                        option['text'] = text
                        option['vi'] = ''
            elif field == 'script':
                old = item['script']
                item['script'] = [dict(sp=t['sp'], ja=t['ja'], vi=(old[i].get('vi', '') if i < len(old) and old[i].get('sp') == t['sp'] and old[i].get('ja') == t['ja'] else '')) for i, t in enumerate(value)]
            elif field in ('question_ja', 'answer'):
                item[field] = value
            else:
                raise ValueError(f'{ident}: unsupported field {field}')
        texts = [item['question_ja']] + [o['text'] for o in item['options']] + [t['ja'] for t in item['script']]
        if all(t and PLACEHOLDER not in t for t in texts) and item['script']:
            item.pop('ocr_loi', None)
        if item != before:
            changed.append(ident)
    target.write_text(json.dumps(root, ensure_ascii=False, indent=2), encoding='utf-8')
    log = BUILD / ky / 'overrides_applied.txt'
    previous = log.read_text(encoding='utf-8-sig').splitlines() if log.exists() else []
    recorded = list(dict.fromkeys(previous + changed))
    log.write_text(''.join(x + '\n' for x in recorded), encoding='utf-8')
    print(f'{ky}: {len(changed)} changed')

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('ky', nargs='?')
    group.add_argument('--all', action='store_true')
    args = parser.parse_args()
    for ky in sorted(p.parent.name for p in BUILD.glob('*/overrides.json')) if args.all else [args.ky]:
        apply(ky)
