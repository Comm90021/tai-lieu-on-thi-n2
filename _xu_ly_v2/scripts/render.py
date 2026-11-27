# -*- coding: utf-8 -*-
"""Render JLPT N2 detailed-solution JSON (build/final) to Markdown + DOCX.

Usage (Python 3.14):
  py -I -X utf8 render.py --ids n2-2026-07[,n2-2026-08]
  py -I -X utf8 render.py --all
Options: --src DIR (default build/final), --out DIR (default output folder).
--all also generates the combined Word document.

Always (re)writes "Mục lục.md" listing every *.json found in --src.
Unknown fields are ignored; missing fields degrade gracefully (warnings to stderr).
"""
import argparse
import json
import re
import sys
from itertools import groupby
from pathlib import Path
from urllib.parse import quote

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

SRC_DEFAULT = Path(r"d:\N2\_xu_ly_v2\build\final")
OUT_DEFAULT = Path(r"d:\N2\Tai lieu cu\JLPT N2 - 32 đề giải chi tiết v2")
SOURCE = "Super Shiken"
SECTION_VI = {"moji": "Chữ và từ vựng", "bunpou": "Ngữ pháp", "dokkai": "Đọc hiểu"}
CIRC = {1: "①", 2: "②", 3: "③", 4: "④"}
GREEN = "1B5E20"
RED = "8B1A1A"
GREY = "404040"
BLUE = "234D75"
COLLECTION_TITLE = "JLPT N2 - 32 đề giải chi tiết"
ID_RE = re.compile(r"n2-(\d{4})-(\d{2})")
_warned = set()
_failures = []


def warn(key, msg):
    if key in _warned:
        return
    _warned.add(key)
    print("WARN: " + msg, file=sys.stderr)


def circ(n):
    try:
        return CIRC.get(int(n), str(n))
    except (TypeError, ValueError, OverflowError):
        return str(n)


def as_text(v):
    if v is None:
        return ""
    if isinstance(v, list):
        return "; ".join(as_text(x) for x in v if as_text(x))
    return str(v).strip()


def line_runs(s, *, keep_spaces=False):
    """Split text into lines; each line is a list of (text, underlined) runs.
    Only <u>...</u> is kept as formatting; every other tag is dropped."""
    s = re.sub(r"<(?!/?u\s*>)[^>]*>", "", s if keep_spaces else as_text(s))
    result = []
    for line in s.split("\n"):
        runs, pos = [], 0
        for m in re.finditer(r"<u>(.*?)</u>", line, flags=re.S):
            if m.start() > pos:
                runs.append((line[pos:m.start()], False))
            runs.append((m.group(1), True))
            pos = m.end()
        if pos < len(line):
            runs.append((line[pos:], False))
        cleaned = []
        for t, u in runs:
            t = re.sub(r"</?u\s*>", "", t)
            if t:
                cleaned.append((t, u))
        result.append(cleaned)
    return result


def md_inline(s):
    return "<br>".join(
        "".join(("<u>%s</u>" % t) if u else t for t, u in line) for line in line_runs(s)
    )


def clean_passage_lines(ja):
    lines = [l.strip() for l in as_text(ja).split("\n")]
    while lines and lines[-1] in ("", "読解.", "読解"):
        lines.pop()
    return [l for l in lines if l]


def passage_vi_paras(p):
    full = p.get("full")
    if isinstance(full, list) and full:
        return [as_text(x) for x in full if as_text(x)]
    s = p.get("s")
    if isinstance(s, list):
        return [as_text(x.get("vi")) for x in s if isinstance(x, dict) and as_text(x.get("vi"))]
    return []


def fmt_vocab_item(x):
    if isinstance(x, dict):
        return " — ".join(as_text(v) for v in x.values() if as_text(v))
    return as_text(x)


def section_title(s):
    key = as_text(s.get("key"))
    return "%s · %s" % (as_text(s.get("label")), SECTION_VI.get(key, key))


def mondai_title(mo):
    return "問題 %s · %s · %s" % (as_text(mo.get("n")), as_text(mo.get("ja")), as_text(mo.get("kind")))


def year_month(data, fallback_id):
    try:
        y, m = int(data.get("y")), int(data.get("m"))
        if y > 0 and 1 <= m <= 12:
            return y, m
    except (TypeError, ValueError, OverflowError):
        pass
    match = ID_RE.fullmatch(fallback_id)
    return tuple(map(int, match.groups())) if match else (0, 0)


def records(value):
    if isinstance(value, list):
        return [item for item in value if isinstance(item, dict)]
    return []


def passage_ir(p, *, word=False):
    if isinstance(p, str):
        p = {"ja": p}
    ir = [("label", "Bài đọc (tiếng Nhật)")]
    for line in clean_passage_lines(p.get("ja")):
        ir.append(("pjp", line))
    vi = passage_vi_paras(p)
    if word and not vi:
        vi = as_text(p.get("full") or p.get("vi") or p.get("dich")).splitlines()
    if vi:
        ir.append(("label", "Bản dịch tiếng Việt"))
        for line in vi:
            ir.append(("pvi", line))
    v = p.get("v")
    if v:
        ir.append(("label", "Từ vựng"))
        items = v if isinstance(v, list) else [v]
        for x in items:
            ir.append(("vocab", fmt_vocab_item(x)))
    if p.get("key"):
        ir.append(("kv", "Ghi chú bài đọc", as_text(p.get("key")), False))
    return ir


def build_ir(data, fallback_id, *, word=False):
    """Intermediate representation shared by the md and docx renderers."""
    ir = []
    sections = records(data.get("sections"))
    passages = data.get("passages")
    if not isinstance(passages, dict):
        passages = {}
    shown = set()
    count = question_count(data)
    y, m = year_month(data, fallback_id)
    title = "Đề JLPT N2 tháng %02d/%d" % (m, y) if y else as_text(data.get("title")) or fallback_id

    ir.append(("h", 1, title))
    ir.append(("meta", "%d câu · Nguồn: %s" % (count, SOURCE)))
    if not word:
        ir.append(("h", 2, "Mục lục của đề"))
        for s in sections:
            ir.append(("toc", 0, section_title(s)))
            for mo in records(s.get("mondai")):
                ir.append(("toc", 1, "%s (%d câu)" % (mondai_title(mo), len(records(mo.get("qs"))))))

    question_index = 0
    for s in sections:
        ir.append(("h", 2, section_title(s)))
        for mo in records(s.get("mondai")):
            ir.append(("h", 3, mondai_title(mo)))
            if as_text(mo.get("instr")):
                ir.append(("instr", as_text(mo.get("instr"))))
            for q in records(mo.get("qs")):
                question_index += 1
                no = q.get("no")
                if word and not as_text(no):
                    no = question_index
                pid = q.get("passage")
                if pid not in (None, "") and str(pid) not in shown:
                    p = passages.get(str(pid))
                    if not isinstance(p, (dict, str)):
                        warn("pid%s" % pid, "passage %s không có trong JSON (vd. câu %s); bỏ qua bài đọc" % (pid, no))
                    else:
                        shown.add(str(pid))
                        ir.extend(passage_ir(p, word=word))

                ir.append(("qhead", no, as_text(q.get("cau_hoi"))))
                vi = as_text(q.get("vi"))
                if word and not vi:
                    vi = as_text(q.get("dich"))
                if vi:
                    ir.append(("vi", vi))

                dap = q.get("dap_an")
                web_only = word and q.get("chua_phan_tich") is True
                for idx, o in enumerate(records(q.get("phuong_an"))):
                    so = o.get("so", idx + 1)
                    if dap is not None:
                        try:
                            ok = int(so) == int(dap)
                        except (TypeError, ValueError, OverflowError):
                            ok = bool(o.get("dung"))
                    else:
                        ok = bool(o.get("dung"))
                    if "dung" in o and bool(o.get("dung")) != ok:
                        warn("dung%s" % no, "câu %s: cờ dung của phương án %s không khớp dap_an" % (no, so))
                    ir.append(("opt", circ(so), as_text(o.get("text")), as_text(o.get("nghia")),
                               ok, "" if web_only else as_text(o.get("ly_do"))))

                if web_only:
                    if as_text(q.get("exp_web")):
                        ir.append(("kv", "Lời giải của web", as_text(q.get("exp_web")), False))
                    ir.append(("hr",))
                    continue

                order = q.get("thu_tu")
                if order:
                    order_text = " → ".join(circ(x) for x in order) if isinstance(order, list) else as_text(order)
                    ir.append(("kv", "Thứ tự đúng", order_text, False))
                if as_text(q.get("cau_dung")):
                    ir.append(("kv", "Câu hoàn chỉnh", as_text(q.get("cau_dung")), False))
                if as_text(q.get("can_cu")):
                    ir.append(("kv", "Căn cứ trong bài", as_text(q.get("can_cu")), False))
                if as_text(q.get("ghi_nho")):
                    ir.append(("kv", "Ghi nhớ", as_text(q.get("ghi_nho")), False))
                if as_text(q.get("exp_web")):
                    ir.append(("kv", "Lời giải của web", as_text(q.get("exp_web")), False))
                if as_text(q.get("nghi_van")):
                    ir.append(("kv", "⚠ Nghi vấn", as_text(q.get("nghi_van")), True))
                ir.append(("hr",))
    return ir, title, count


def question_count(data):
    return sum(len(records(mo.get("qs"))) for s in records(data.get("sections"))
               for mo in records(s.get("mondai")))


# ---------------- Markdown ----------------

def render_md(ir):
    blocks = []
    for it in ir:
        k = it[0]
        if k == "h":
            blocks.append(("p", "#" * it[1] + " " + it[2]))
        elif k == "meta":
            blocks.append(("p", "*" + it[1] + "*"))
        elif k == "toc":
            blocks.append(("list", "  " * it[1] + "- " + it[2]))
        elif k == "instr":
            blocks.append(("p", md_inline(it[1])))
        elif k == "qhead":
            blocks.append(("p", "**Câu %s.** %s" % (it[1], md_inline(it[2]))))
        elif k == "vi":
            blocks.append(("p", "*" + md_inline(it[1]) + "*"))
        elif k == "opt":
            _, c, text, nghia, ok, ly = it
            body = md_inline(text)
            if ok:
                body = "**" + body + "**"
            head = "- %s %s" % (c, body) + (" — " + nghia if nghia else "")
            fb = ("✓ Đúng: " if ok else "✗ Sai: ") + ly
            blocks.append(("list", head + "\n  - " + fb))
        elif k == "kv":
            blocks.append(("p", "**%s:** %s" % (it[1], md_inline(it[2]))))
        elif k == "label":
            blocks.append(("p", "**%s**" % it[1]))
        elif k == "pjp":
            blocks.append(("p", md_inline(it[1])))
        elif k == "pvi":
            blocks.append(("quote", "> " + md_inline(it[1])))
        elif k == "vocab":
            blocks.append(("list", "- " + md_inline(it[1])))
        elif k == "hr":
            blocks.append(("hr", "---"))
    out, prev = [], None
    for kind, text in blocks:
        if prev is not None:
            if kind == prev == "list":
                sep = "\n"
            elif kind == prev == "quote":
                sep = "\n>\n"
            else:
                sep = "\n\n"
            out.append(sep)
        out.append(text)
        prev = kind
    return "".join(out) + "\n"


# ---------------- DOCX ----------------

def fix_fonts(rpr, ascii_font, ea_font):
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts")
        rpr.insert(0, rf)
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        rf.attrib.pop(qn(a), None)
    for a in ("w:ascii", "w:hAnsi", "w:cs"):
        rf.set(qn(a), ascii_font)
    rf.set(qn("w:eastAsia"), ea_font)


def shade_cell(cell, fill):
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    cell._tc.get_or_add_tcPr().append(shd)


def add_text(p, text, size=None, bold=False, italic=False, color=None):
    text = re.sub(r"<(/?)u\s*>", r"<\1u>", text, flags=re.I)
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff\ufffe\uffff]", "", text)
    for li, line in enumerate(line_runs(text, keep_spaces=True)):
        if li:
            p.add_run().add_break()
        for t, u in line:
            r = p.add_run(t)
            if bold:
                r.bold = True
            if italic:
                r.italic = True
            if u:
                r.underline = True
            if size:
                r.font.size = Pt(size)
            if color:
                r.font.color.rgb = RGBColor.from_string(color)


def new_docx(title):
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    sec.left_margin = sec.right_margin = sec.top_margin = sec.bottom_margin = Cm(2)

    dd = doc.styles.element.find(qn("w:docDefaults"))
    if dd is not None and dd.find(qn("w:rPrDefault")) is not None:
        rpr_def = dd.find(qn("w:rPrDefault")).find(qn("w:rPr"))
        if rpr_def is not None:
            fix_fonts(rpr_def, "Calibri", "Yu Gothic")
    normal = doc.styles["Normal"]
    normal.font.size = Pt(10.5)
    fix_fonts(normal.element.get_or_add_rPr(), "Calibri", "Yu Gothic")
    normal.paragraph_format.space_after = Pt(3)
    normal.paragraph_format.line_spacing = 1.12
    normal.font.color.rgb = RGBColor.from_string("202830")
    for lvl in (1, 2, 3):
        style = doc.styles["Heading %d" % lvl]
        fix_fonts(style.element.get_or_add_rPr(), "Calibri", "Yu Gothic")
        style.font.size = Pt({1: 21, 2: 15, 3: 12}[lvl])
        style.font.color.rgb = RGBColor.from_string(BLUE)
        style.font.bold = True
        style.paragraph_format.space_before = Pt(10 if lvl > 1 else 0)
        style.paragraph_format.space_after = Pt(4)
        style.paragraph_format.keep_with_next = True
        style.paragraph_format.keep_together = True
    cover = doc.styles["Title"]
    fix_fonts(cover.element.get_or_add_rPr(), "Calibri", "Yu Gothic")
    cover.font.color.rgb = RGBColor.from_string("161C22")
    cover.font.bold = True
    cover._element.get_or_add_pPr().remove_all("w:pBdr")
    doc.core_properties.title = title
    return doc


def layout_table(doc, rows, widths):
    # These widths already span the A4 text area. Avoid searching the growing
    # document for its section properties each time a table is added.
    table = doc._body.add_table(rows, len(widths), Cm(sum(widths)))
    table.autofit = False
    for column, width in zip(table.columns, widths):
        column.width = Cm(width)
    for row in table.rows:
        for cell, width in zip(row.cells, widths):
            cell.width = Cm(width)
            cell.paragraphs[0].paragraph_format.space_after = Pt(0)

    margins = OxmlElement("w:tblCellMar")
    for side, width in (("top", 55), ("left", 120), ("bottom", 55), ("right", 120)):
        margin = OxmlElement("w:" + side)
        margin.set(qn("w:w"), str(width))
        margin.set(qn("w:type"), "dxa")
        margins.append(margin)
    table._tbl.tblPr.insert_element_before(margins, "w:tblLook")
    return table


def add_options(doc, options):
    table = layout_table(doc, len(options), (7.5, 9.5))
    for i, (row, (_, marker, text, meaning, correct, reason)) in enumerate(zip(table.rows, options)):
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        left, right = row.cells
        color = GREEN if correct else None
        if correct:
            for cell in (left, right):
                shade_cell(cell, "E6F4EA")
        p, feedback = left.paragraphs[0], right.paragraphs[0]
        for paragraph in (p, feedback):
            paragraph.paragraph_format.keep_with_next = i < len(options) - 1
            paragraph.paragraph_format.line_spacing = 1.08
        add_text(p, marker + "  ", bold=correct, color=color)
        add_text(p, text, bold=correct, color=color)
        if meaning:
            if text:
                p.add_run().add_break()
            add_text(p, meaning, size=10, bold=correct, color=color or GREY)
        add_text(feedback, "✓" if correct else "✗", bold=True, color=GREEN if correct else RED)
        if reason:
            add_text(feedback, "  " + reason, bold=correct, color=color or GREY)


def add_passage(doc, lines):
    cell = layout_table(doc, 1, (17,)).cell(0, 0)
    shade_cell(cell, "F0F2F4")
    for i, (_, line) in enumerate(lines):
        p = cell.paragraphs[0] if i == 0 else cell.add_paragraph()
        add_text(p, line)


def add_toc(doc, *, new_page=False, levels="1-3"):
    p = doc.add_paragraph()
    p.paragraph_format.page_break_before = new_page
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_before = Pt(8)
    add_text(p, "Mục lục", size=18, bold=True, color=BLUE)

    p = doc.add_paragraph()
    for kind in ("begin", "instruction", "separate", "result", "end"):
        if kind == "result":
            add_text(p, "Cập nhật mục lục trong Word để xem số trang.", italic=True, color=GREY)
            continue
        run = p.add_run()
        if kind == "instruction":
            field = OxmlElement("w:instrText")
            field.set(qn("xml:space"), "preserve")
            field.text = ' TOC \\o "' + levels + '" \\h \\z '
        else:
            field = OxmlElement("w:fldChar")
            field.set(qn("w:fldCharType"), kind)
            if kind == "begin":
                field.set(qn("w:dirty"), "true")
        run._r.append(field)
    settings = doc.settings.element
    if settings.find(qn("w:updateFields")) is None:
        update = OxmlElement("w:updateFields")
        update.set(qn("w:val"), "true")
        settings.insert_element_before(update, "w:hdrShapeDefaults", "w:footnotePr", "w:endnotePr", "w:compat")


def append_exam(doc, ir, *, new_page=False, local_toc=False):
    offset = 0
    for k, group in groupby(ir, key=lambda item: item[0]):
        items = list(group)
        if k == "opt":
            add_options(doc, items)
        elif k == "pjp":
            add_passage(doc, items)
        else:
            for idx, it in enumerate(items, offset):
                following = ir[idx + 1][0] if idx + 1 < len(ir) else None
                add_exam_paragraph(doc, it, following, new_page)
                if k == "meta" and local_toc:
                    add_toc(doc, levels="2-3")
        offset += len(items)


def add_exam_paragraph(doc, it, following, new_page):
    k = it[0]
    if k == "h":
        p = doc.add_heading(level=it[1])
        if it[1] == 1 and new_page:
            p.paragraph_format.page_break_before = True
        add_text(p, it[2])
    elif k == "meta":
        p = doc.add_paragraph()
        add_text(p, it[1], size=10, italic=True, color=GREY)
    elif k == "instr":
        p = doc.add_paragraph()
        p.paragraph_format.keep_with_next = True
        add_text(p, it[1], color=GREY)
    elif k == "qhead":
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.keep_together = True
        p.paragraph_format.keep_with_next = following in ("vi", "opt", "kv")
        add_text(p, "Câu %s.  " % it[1], bold=True, color=BLUE)
        add_text(p, it[2])
    elif k == "vi":
        p = doc.add_paragraph()
        p.paragraph_format.keep_with_next = following == "opt"
        add_text(p, it[1], italic=True, color=GREY)
    elif k == "kv":
        p = doc.add_paragraph()
        if it[1] != "Ghi chú bài đọc":
            p.paragraph_format.left_indent = Cm(0.2)
        add_text(p, it[1] + ": ", bold=True, color=RED if it[3] else BLUE)
        add_text(p, it[2])
    elif k == "label":
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.keep_with_next = True
        add_text(p, it[1], bold=True, color=BLUE)
    elif k == "pvi":
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.3)
        add_text(p, it[1], size=10, color=GREY)
    elif k == "vocab":
        p = doc.add_paragraph(style="List Bullet")
        add_text(p, it[1], size=10)


def render_docx(ir, title, path):
    doc = new_docx(title)
    append_exam(doc, ir, local_toc=True)
    doc.save(str(path))


def render_collection(exams, path):
    doc = new_docx(COLLECTION_TITLE)
    p = doc.add_paragraph(style="Title")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(150)
    p.paragraph_format.space_after = Pt(12)
    add_text(p, "JLPT N2", size=44, bold=True)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_text(p, "Đáp án và giải chi tiết", size=25, bold=True, color=BLUE)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(14)
    add_text(p, "%d đề · %d câu" % (len(exams), sum(count for _, _, count in exams)), size=12, color=GREY)
    add_toc(doc, new_page=True)
    # Both documents use the same styles and numbering. Build each text-only
    # exam in a small body so insertions stay fast as the collection grows.
    staging = new_docx(COLLECTION_TITLE)
    anchor = doc.element.body.sectPr
    for ir, _, _ in exams:
        append_exam(staging, ir, new_page=True)
        for element in list(staging.element.body):
            if element.tag != qn("w:sectPr"):
                anchor.addprevious(element)
    doc.save(str(path))


# ---------------- Index ----------------

def render_index(rows):
    total_q = sum(r[3] for r in rows)
    lines = [
        "# Mục lục — JLPT N2 giải chi tiết",
        "",
        "Tổng: %d đề, %d câu. Nguồn: %s." % (len(rows), total_q, SOURCE),
        "",
        "| Đề | Số câu | Tệp |",
        "| --- | ---: | --- |",
    ]
    for doc_id, y, m, count in rows:
        base = output_name(doc_id, y, m)
        date = "Tháng %02d/%d" % (m, y) if y else doc_id
        lines.append("| %s | %d | [%s.md](%s) |" % (date, count, base, quote(base + ".md")))
    return "\n".join(lines) + "\n"


# ---------------- Main ----------------

def output_name(doc_id, y, m):
    return "N2 %d-%02d" % (y, m) if y else doc_id


def main():
    ap = argparse.ArgumentParser(description="Render JLPT N2 solutions to md + docx")
    ap.add_argument("--ids", help="comma-separated ids, e.g. n2-2026-07")
    ap.add_argument("--all", action="store_true", help="render every JSON and the combined Word document")
    ap.add_argument("--src", default=str(SRC_DEFAULT))
    ap.add_argument("--out", default=str(OUT_DEFAULT))
    a = ap.parse_args()
    if not a.ids and not a.all:
        ap.error("need --ids or --all")

    src, out = Path(a.src), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    sources = {}
    index_rows = []
    for f in sorted(src.glob("*.json")):
        try:
            with open(f, encoding="utf-8-sig") as fh:
                data = json.load(fh)
            if not isinstance(data, dict):
                raise ValueError("JSON phải là một đối tượng")
        except (OSError, ValueError) as e:
            warn("load" + f.name, "không đọc được %s: %s" % (f.name, e))
            if a.all:
                _failures.append(f.stem)
            continue
        sources[f.stem] = data
        y, m = year_month(data, f.stem)
        index_rows.append((f.stem, y, m, question_count(data)))
    index_rows.sort(key=lambda r: (r[1], r[2]))

    wanted = list(sources) if a.all else [x.strip() for x in a.ids.split(",") if x.strip()]
    word_exams = {}
    for doc_id in wanted:
        if doc_id not in sources:
            warn("missing" + doc_id, "không có dữ liệu hợp lệ cho %s" % doc_id)
            _failures.append(doc_id)
            continue
        data = sources[doc_id]
        ir, _, nq = build_ir(data, doc_id)
        word_ir, title, _ = word_exams[doc_id] = build_ir(data, doc_id, word=True)
        y, m = year_month(data, doc_id)
        base = output_name(doc_id, y, m)
        md_path = out / (base + ".md")
        docx_path = out / (base + ".docx")
        with open(md_path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(render_md(ir))
        try:
            render_docx(word_ir, title, docx_path)
        except PermissionError:
            warn("perm" + doc_id, "không ghi được %s (đang mở trong Word?)" % docx_path)
            _failures.append(doc_id)
            continue
        print("OK %s: %d câu -> %s | %s" % (doc_id, nq, md_path, docx_path))

    if a.all:
        collection_path = out / (COLLECTION_TITLE + ".docx")
        try:
            render_collection([word_exams[row[0]] for row in reversed(index_rows)], collection_path)
        except PermissionError:
            warn("perm-collection", "không ghi được %s" % collection_path)
            _failures.append(COLLECTION_TITLE)
        else:
            print("Tổng hợp: %s (%d đề)" % (collection_path, len(word_exams)))

    with open(out / "Mục lục.md", "w", encoding="utf-8", newline="\n") as fh:
        fh.write(render_index(index_rows))
    print("Mục lục: %s (%d đề trong %s)" % (out / "Mục lục.md", len(index_rows), src))
    if _failures:
        sys.exit(1)


if __name__ == "__main__":
    main()
