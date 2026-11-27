import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

MAX_Q = 13
MAX_PROMPT = 18500  # chừa chỗ cho thông báo lỗi khi gọi lại (giới hạn cứng 20.000)

HEAD = """Bạn là giáo viên tiếng Nhật luyện thi JLPT N2, đang viết lời giải chi tiết cho người Việt tự học (họ chỉ ĐỌC để hiểu, không thể hỏi lại).
Nhiệm vụ: với từng câu bên dưới, phân tích đúng/sai của TỪNG phương án bằng tiếng Việt.

QUY TẮC BẮT BUỘC
- KHÔNG dùng công cụ, KHÔNG đọc/ghi file, KHÔNG tìm kiếm. Chỉ trả lời bằng văn bản.
- ĐÁP ÁN CHÍNH THỨC là cuối cùng, tuyệt đối không được cãi. Nếu thật sự nghi ngờ đáp án thì VẪN giải thích theo đáp án chính thức và thêm trường "nghi_van" (chuỗi, nêu nghi vấn ngắn).
- Bản dịch/lời giải của web chỉ để tham khảo (có thể sơ sài); bạn viết lời giải đầy đủ hơn, nhưng không mâu thuẫn đáp án.
- Mỗi câu có đúng 4 phần tử trong "pa" (so = 1..4, đúng thứ tự phương án đề cho). Đúng một phần tử có "dung": true (phương án là đáp án chính thức), ba phần tử còn lại "dung": false.
- "ly_do": 1-3 câu tiếng Việt, ngắn gọn, đúng trọng tâm: vì sao đúng / vì sao sai. Mọi từ tiếng Nhật có chữ Hán trong "ly_do" phải ghi kèm cách đọc hiragana trong ngoặc full-width, ví dụ 濃い（こい）.
- "nghia": nghĩa tiếng Việt ngắn của phương án (với câu đọc/kanji: nghĩa/cách đọc của phương án; với câu đọc hiểu: tóm tắt ý phương án bằng tiếng Việt).

ĐẦU RA: DUY NHẤT một đối tượng JSON hợp lệ, không markdown, không ```, không lời dẫn, theo mẫu:
{"q":[{"no":N,"pa":[{"so":1,"nghia":"...","dung":false,"ly_do":"..."},{"so":2,...},{"so":3,...},{"so":4,...}],"thu_tu":[...],"cau_dung":"...","can_cu":"...","ghi_nho":"..."}]}
Trường tùy chọn theo dạng câu:
- "thu_tu": CHỈ câu sắp xếp ★: mảng 4 số phương án theo thứ tự đúng của 4 ô TỪ TRÁI SANG PHẢI trong câu hoàn chỉnh. LƯU Ý: vị trí ký hiệu ★ in trong đề số hoá có thể bị in sai ô; ô ★ thật là ô chứa ĐÁP ÁN CHÍNH THỨC. Hãy xác định thứ tự đúng của 4 phương án theo ngữ pháp. Trong "ly_do" chỉ gọi vị trí là "ô ★" hoặc theo thứ tự trong câu hoàn chỉnh (ô thứ 1/2/3/4); TUYỆT ĐỐI không nhắc chuyện đề in sai vị trí ★ và không dùng "nghi_van" cho chuyện vị trí ★.
- "cau_dung": chỉ câu điền chỗ trống / ★ / 文章の文法: câu tiếng Nhật hoàn chỉnh sau khi điền đáp án đúng.
- "can_cu": chỉ câu đọc hiểu và 文章の文法: câu tiếng Nhật trích NGUYÊN VĂN từ bài làm căn cứ.
- "ghi_nho": mọi câu: 1 dòng, từ/ngữ pháp cần nhớ, kèm cách đọc hiragana.
- "nghi_van": chỉ khi thật sự nghi ngờ chính ĐÁP ÁN là sai (không dùng cho vị trí ★).
- "dich": bản dịch tiếng Việt của câu đề (câu ★/文章の文法 thì dịch câu hoàn chỉnh). CHỈ bắt buộc với câu có ghi chú "WEB CHƯA CÓ BẢN DỊCH" bên dưới; các câu khác không cần.
Phải trả lời đủ TẤT CẢ các câu có trong đề bên dưới, mỗi câu đúng 1 lần, theo thứ tự.

HƯỚNG DẪN THEO DẠNG BÀI
- 漢字読み: phương án sai là cách đọc của chữ Hán nào (hoặc từ nào), hoặc bẫy trường âm / âm đục / âm ngắt (っ) / đọc on-kun nhầm.
- 表記: chữ Hán ở mỗi phương án có nghĩa gì, vì sao không phải từ cần viết (nhầm chữ gần âm/gần hình, nghĩa khác).
- 語形成: ghép phương án với từ cho trước ra từ gì (có tồn tại không, nghĩa gì), vì sao không ghép được hoặc không hợp nghĩa.
- 文脈規定 / 言い換え類義: nghĩa từng phương án, vì sao không hợp ngữ cảnh / collocation / không gần nghĩa từ gạch chân.
- 用法: với mỗi phương án (một câu dùng từ cho trước), nói câu đó dùng từ đúng hay sai; nếu sai thì từ nào mới tự nhiên.
- 文法形式: nghĩa và cách nối của từng mẫu ngữ pháp, vì sao không hợp với câu.
- ★ (sắp xếp): thứ tự đúng, câu hoàn chỉnh, mẫu ngữ pháp then chốt, vì sao các cách xếp khác sai.
- 文章の文法: dựa vào mạch văn quanh chỗ trống; chỉ rõ câu/từ làm căn cứ.
- 内容理解 / 統合理解 / 主張理解: nêu căn cứ trong bài; mỗi phương án nhiễu sai ở đâu (trái với bài / bài không nói đến / đánh tráo chi tiết / suy diễn quá mức). Với 統合理解 phân biệt rõ ý của A và B.
- 情報検索: đối chiếu từng điều kiện trong bảng/thông báo với từng phương án, chỉ ra điều kiện bị vi phạm.

"""


def fmt_q(q, m, ans_text=True):
    L = [f"--- Câu {q['no']} ---"]
    s = q['s'].strip()
    L.append(f"Câu đề: {s}" if s else "Câu đề: (trống - xem chỗ trống đánh số trong bài)")
    for i, c in enumerate(q['c'], 1):
        L.append(f"  {i}. {c}")
    L.append(f"ĐÁP ÁN CHÍNH THỨC: {q['a']} ({q['c'][q['a'] - 1]})")
    if q.get('vi'): L.append(f"Web dịch câu hỏi: {q['vi']}")
    else: L.append('WEB CHƯA CÓ BẢN DỊCH câu đề: BẮT BUỘC thêm trường "dich" cho câu này.')
    if q.get('exp'): L.append(f"Web lời giải ngắn: {q['exp']}")
    if q.get('cv'): L.append("Web dịch phương án: " + ' | '.join(f"{i}. {x}" for i, x in enumerate(q['cv'], 1)))
    return '\n'.join(L)


def fmt_passage(pid, p):
    L = [f"=== BÀI ĐỌC (mã {pid}) tiếng Nhật ===", p['ja'].strip()]
    if p.get('full'):
        L += ["--- Bản dịch tiếng Việt của web ---", '\n'.join(p['full'])]
    if p.get('key') and p.get('s'):
        ks = []
        for i in p['key']:
            if isinstance(i, int) and 0 <= i < len(p['s']):
                ks.append(p['s'][i].get('ja', ''))
        if ks:
            L += ["--- Câu then chốt (gợi ý của web) ---"] + [f"* {k}" for k in ks]
    return '\n'.join(L)


def build_prompt(merged, mondais, errnote=None):
    parts = [HEAD, f"ĐỀ: {merged['title']} ({merged['id']})\n"]
    seen = set()
    for m in mondais:
        parts.append(f"##### Mondai {m['n']}: {m['ja']} / {m['kind']}\nLời dẫn: {m['instr']}")
        for q in m['qs']:
            pid = q.get('p')
            if pid is not None and str(pid) in merged['passages'] and str(pid) not in seen:
                seen.add(str(pid))
                parts.append(fmt_passage(pid, merged['passages'][str(pid)]))
            parts.append(fmt_q(q, m))
    parts.append("\nBây giờ hãy trả về DUY NHẤT JSON như đã nêu.")
    t = '\n'.join(parts)
    if errnote:
        t += "\n\nLẦN TRẢ LỜI TRƯỚC BỊ LỖI KIỂM TRA:\n" + errnote[:1200] + "\nHãy trả lại JSON ĐẦY ĐỦ và đã sửa các lỗi trên (vẫn chỉ JSON)."
    return t


def make_chunks(merged):
    chunks = []
    for sec in merged['sections']:
        cur = []
        for m in sec['mondai']:
            trial = cur + [m]
            nq = sum(len(x['qs']) for x in trial)
            if cur and (nq > MAX_Q or len(build_prompt(merged, trial)) > MAX_PROMPT):
                chunks.append((sec, cur)); cur = [m]
            else:
                cur = trial
        if cur: chunks.append((sec, cur))
    return chunks


def chunk_one(eid):
    merged = load(os.path.join(BUILD, 'merged', eid + '.json'))
    res = []
    for k, (sec, ms) in enumerate(make_chunks(merged), 1):
        qs = []
        for m in ms:
            for q in m['qs']:
                sp, nb = (None, 0)
                if is_star(m):
                    sp, nb = star_pos(q['s'])
                qs.append({'no': q['no'], 'a': q['a'], 'n_c': len(q['c']), 'mondai': m['n'],
                           'star': is_star(m), 'star_pos': sp, 'blanks': nb,
                           'need_dich': not q.get('vi'),
                           # đề cũ (<2016): vị trí ★ trong text số hóa không đáng tin -> chỉ cảnh báo
                           'star_strict': bool(merged.get('y') and merged['y'] >= 2016)})
        prompt = build_prompt(merged, ms)
        data = {'id': eid, 'k': k, 'section': sec['key'], 'mondai': [m['n'] for m in ms], 'qs': qs,
                'prompt_len': len(prompt)}
        name = f'{eid}__{k}'
        save(os.path.join(BUILD, 'chunks', name + '.json'), data)
        with open(os.path.join(BUILD, 'chunks', name + '.prompt.txt'), 'w', encoding='utf-8', newline='\n') as f:
            f.write(prompt)
        res.append(data)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ids', nargs='*')
    ap.add_argument('--all', action='store_true')
    a = ap.parse_args()
    ids = [i for i, _ in n2_ids()] if a.all or not a.ids else a.ids
    for eid in ids:
        r = chunk_one(eid)
        print(eid, len(r), 'chunks', [(c['section'], c['mondai'], len(c['qs']), c['prompt_len']) for c in r])


if __name__ == '__main__':
    main()
