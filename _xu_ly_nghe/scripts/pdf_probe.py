import sys

from pypdf import PdfReader

KEY = "聴解"


def main(path, key=KEY, show_key_pages=0, show_head_pages=None):
    reader = PdfReader(path)
    n = len(reader.pages)
    print(f"FILE: {path}")
    print(f"So trang: {n}")
    texts = {}

    def get(i):
        if i not in texts:
            try:
                texts[i] = reader.pages[i].extract_text() or ""
            except Exception as e:  # noqa
                texts[i] = f"<<loi extract: {e}>>"
        return texts[i]

    idx = sorted(set(list(range(min(5, n))) + list(range(max(0, n - 3), n))))
    for i in idx:
        t = get(i)
        chars = len("".join(t.split()))
        print(f"\n--- Trang {i + 1}: {chars} ky tu (khong tinh khoang trang)")
        lines = [ln for ln in t.splitlines() if ln.strip()][:12]
        for ln in lines:
            print("   |", ln)

    if key:
        hits = [i for i in range(n) if key in get(i)]
        print(f"\nTrang co '{key}': {[h + 1 for h in hits]}")
        if show_key_pages:
            for i in hits[:show_key_pages]:
                print(f"\n===== TEXT TRANG {i + 1} (day du) =====")
                print(get(i))

    total = sum(len("".join(get(i).split())) for i in range(n))
    print(f"\nTONG ky tu tat ca trang: {total}")
    return 0


if __name__ == "__main__":
    args = sys.argv[1:]
    path = args[0]
    show = 0
    if "--show" in args:
        show = int(args[args.index("--show") + 1])
    key = KEY
    if "--key" in args:
        key = args[args.index("--key") + 1]
    if "--nokey" in args:
        key = None
    sys.exit(main(path, key=key, show_key_pages=show))
