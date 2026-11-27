"""Build the print edition from the editorial Markdown and speaking exercises."""
from html import escape
from pathlib import Path
import re

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    KeepTogether, LongTable, PageBreak, Paragraph, SimpleDocTemplate, Spacer, TableStyle,
)
from reportlab.platypus.tableofcontents import TableOfContents


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "output" / "pdf" / "Sach Kaiwa Viet Nhat.pdf"
FONT_DIR = Path("C:/Windows/Fonts")
INK = colors.HexColor("#182425")
MUTED = colors.HexColor("#46585A")
TEAL = colors.HexColor("#115B52")
LINE = colors.HexColor("#D3DEDC")
WASH = colors.HexColor("#EDF4F1")
MARGIN = 21 * mm
WIDTH = A4[0] - 2 * MARGIN - 12

for alias, filename in (
    ("Body", "calibri.ttf"), ("BodyBold", "calibrib.ttf"),
    ("BodyItalic", "calibrii.ttf"), ("BodyBoldItalic", "calibriz.ttf"),
    ("Japanese", "meiryo.ttc"),
):
    pdfmetrics.registerFont(TTFont(alias, str(FONT_DIR / filename)))
pdfmetrics.registerFontFamily("Body", normal="Body", bold="BodyBold",
                              italic="BodyItalic", boldItalic="BodyBoldItalic")

BODY = ParagraphStyle("Body", fontName="Body", fontSize=11, leading=16,
                      textColor=INK, spaceAfter=5, allowWidows=False, allowOrphans=False)
TALK = ParagraphStyle("Talk", parent=BODY, fontSize=10.7, leading=17,
                      leftIndent=15, firstLineIndent=-15, spaceAfter=3.4)
NOTE = ParagraphStyle("Note", parent=BODY, fontSize=9.5, leading=13.5, textColor=MUTED)
TAG = ParagraphStyle("Tag", parent=NOTE, fontName="BodyBold", textColor=TEAL,
                     keepWithNext=True, spaceBefore=4, spaceAfter=3)
TITLE = ParagraphStyle("Title", parent=BODY, fontName="BodyBold", fontSize=42,
                       leading=47, spaceAfter=16)
SUBTITLE = ParagraphStyle("Subtitle", parent=BODY, fontSize=17, leading=25,
                          textColor=MUTED, spaceAfter=21)
PART = ParagraphStyle("Part", parent=TITLE, fontSize=28, leading=35,
                      keepWithNext=True, spaceBefore=6, spaceAfter=13)
H1 = ParagraphStyle("Chapter", parent=BODY, fontName="BodyBold", fontSize=22,
                    leading=29, spaceBefore=11, spaceAfter=8, keepWithNext=True)
H2 = ParagraphStyle("Lesson", parent=H1, fontSize=18, leading=24,
                    spaceBefore=15, spaceAfter=8)
H3 = ParagraphStyle("Heading", parent=BODY, fontName="BodyBold", fontSize=13,
                    leading=18, spaceBefore=9, spaceAfter=4, keepWithNext=True)
CELL = ParagraphStyle("Cell", parent=BODY, fontSize=9.6, leading=14.5, spaceAfter=0)
HEAD_CELL = ParagraphStyle("TableHeader", parent=CELL, fontName="BodyBold", textColor=TEAL)
STEP = ParagraphStyle("Practice", parent=BODY, leftIndent=13, firstLineIndent=-13)
KEY = ParagraphStyle("Key", parent=BODY, fontSize=10.6, leading=16, spaceAfter=1.5)

JP = re.compile(r"[\u2e80-\u2fff\u3000-\u30ff\u31f0-\u31ff\u3400-\u9fff"
                r"\uf900-\ufaff\uff01-\uffef]+")
INLINE = re.compile(r"\[([^\]\n]+)\]\((https?://[^)\s]+)\)|"
                    r"(\*\*[^*\n]+\*\*|\*[^*\n]+\*|\x60[^\x60\n]+\x60)")
BLOCK = re.compile(r"<details>\s*<summary>(.*?)</summary>(.*?)</details>", re.S)


def bare(text):
    """Escape text and switch font for Japanese glyphs."""
    text = text.replace("‑", "-").replace("\ufeff", "")
    pieces = []
    pos = 0
    for match in JP.finditer(text):
        pieces.append(escape(text[pos:match.start()], quote=False))
        pieces.append(f'<font name="Japanese">{escape(match[0], quote=False)}</font>')
        pos = match.end()
    pieces.append(escape(text[pos:], quote=False))
    return "".join(pieces)


def inline(text):
    pieces = []
    pos = 0
    for match in INLINE.finditer(text):
        pieces.append(bare(text[pos:match.start()]))
        if match[2]:
            pieces.append(f'<link href="{escape(match[2], quote=True)}" color="#115B52">'
                          f'{bare(match[1])}</link>')
        else:
            token = match[3]
            if token.startswith("**"):
                pieces.append(f"<b>{bare(token[2:-2])}</b>")
            elif token.startswith("*"):
                pieces.append(f"<i>{bare(token[1:-1])}</i>")
            else:
                pieces.append(bare(token[1:-1]))
        pos = match.end()
    pieces.append(bare(text[pos:]))
    return "".join(pieces)


def paragraph(text, style=BODY):
    return Paragraph(inline(text), style)


def heading(text, style, level=None, key=None, toc=None):
    result = paragraph(text, style)
    if level is not None:
        result.nav = (text, level, key, toc)
    return result


def jump(text, key):
    return Paragraph(f'<link href="#{key}" color="#115B52">{bare(text)}</link>', NOTE)


def make_table(rows):
    size = len(rows[0])
    fractions = {2: (.43, .57), 3: (.30, .30, .40)}.get(size, (1 / size,) * size)
    if size == 3 and rows[0][-1].startswith("Bài"):
        fractions = (.29, .56, .15)
    rendered = [[paragraph(value, HEAD_CELL if i == 0 else CELL) for value in row]
                for i, row in enumerate(rows)]
    table = LongTable(rendered, colWidths=[WIDTH * f for f in fractions],
                      repeatRows=1, hAlign="LEFT", splitByRow=True)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), WASH),
        ("LINEBELOW", (0, 0), (-1, 0), .65, LINE),
        ("LINEBELOW", (0, 1), (-1, -1), .35, LINE),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#FAFBFB")]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
    ]))
    table.spaceBefore = 2
    table.spaceAfter = 8
    return table


def markdown(text):
    """Read source paragraphs, headings, lists and tables."""
    text = BLOCK.sub(lambda m: f"\n**{m[1]}**\n\n{m[2].strip()}\n", text)
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        i += 1
        if not line or line == "---":
            continue
        if line.startswith("|"):
            rows = []
            while True:
                cells = [cell.strip() for cell in line.strip("|").split("|")]
                if not all(re.fullmatch(r":?-{2,}:?", cell) for cell in cells):
                    rows.append(cells)
                if i == len(lines) or not lines[i].lstrip().startswith("|"):
                    break
                line = lines[i].strip()
                i += 1
            if not rows or any(len(row) != len(rows[0]) for row in rows):
                raise ValueError(f"Invalid table: {rows[:1]}")
            yield make_table(rows)
            continue
        if line.startswith("#"):
            depth = len(line) - len(line.lstrip("#"))
            yield paragraph(line.lstrip("# "), H3 if depth <= 2 else TAG)
            continue
        is_list = bool(re.match(r"(?:\d+\. |[-*] )", line))
        style = TALK if re.match(r"\d+\. \*\*", line) else STEP if is_list else BODY
        line = re.sub(r"^[-*] ", "• ", line)
        if i < len(lines) and lines[i].strip().startswith("**Bạn tự nói"):
            line += "  " + lines[i].strip()
            i += 1
        yield paragraph(line, style)


def source(name):
    return (ROOT / name).read_text(encoding="utf-8-sig")


def extract_lesson(number):
    title, _, rest = source(f"bai/{number}.md").partition("\n")
    title = re.sub(r"^# (?:Bài )?(\d+)(?: · |\. )", r"Bài \1  ", title)
    keys = BLOCK.findall(rest)
    if len(keys) != 2:
        raise ValueError(f"Bài {number}: expected two sets of answers, got {len(keys)}")
    return title, BLOCK.sub("", rest).strip(), [body.strip() for _, body in keys]


def print_lesson(story, lesson, cues):
    title, content, _ = lesson
    number, role, a, _, b, _ = cues
    intro, delimiter, practice = content.partition("\n## Tự đáp")
    if not delimiter:
        raise ValueError(f"Bài {number} lacks self-response practice.")
    story.append(KeepTogether([
        heading(title, H2, 2, f"bai-{number}"),
        paragraph("Nói từ ý tiếng Việt", TAG), paragraph(role),
        paragraph(f"**{number}A.** {a}", STEP), paragraph(f"**{number}B.** {b}", STEP),
        jump("Đối chiếu sau khi nói", f"dap-{number}"),
    ]))
    story.extend(markdown(intro))
    story.append(paragraph("Tự đáp trong hội thoại", H3))
    exercises, _, notes = practice.partition("\n## Ghi chú bối cảnh")
    if not notes:
        exercises, _, notes = practice.partition("\n## Nguồn")
        notes = re.sub(r"^ bối cảnh", "", notes)
    for chunk in re.split(r"(?m)(?=^### [AB]\. )", exercises):
        block = list(markdown(chunk))
        if block:
            story.append(KeepTogether(block))
    if notes:
        story.append(paragraph("Ghi chú bối cảnh", H3))
        story.extend(markdown(notes))
    story.append(jump(f"Xem đáp án bài {number}", f"dap-{number}"))


class Book(SimpleDocTemplate):
    def afterFlowable(self, flowable):
        if not getattr(flowable, "nav", None):
            return
        title, level, key, toc = flowable.nav
        self.canv.bookmarkPage(key)
        self.canv.addOutlineEntry(title, key, level, closed=(level > 0))
        if toc is not None:
            self.notify("TOCEntry", (toc, inline(title), self.page, key))


def draw_page(canvas, document):
    if document.page == 1:
        return
    canvas.saveState()
    canvas.setStrokeColor(LINE)
    canvas.line(MARGIN, 16 * mm, A4[0] - MARGIN, 16 * mm)
    canvas.setFont("Body", 9)
    canvas.setFillColor(MUTED)
    canvas.drawString(MARGIN, 10.8 * mm, "Kaiwa tiếng Nhật cho người Việt")
    canvas.drawRightString(A4[0] - MARGIN, 10.8 * mm, str(document.page))
    canvas.restoreState()


def build():
    cue_rows = [line.split("|") for line in source("BAI_TAP_VIET_NHAT.txt").splitlines() if line.strip()]
    expected = [f"{i:02d}" for i in range(1, 101)]
    if any(len(row) != 6 or not all(row) for row in cue_rows):
        raise ValueError("Each speaking exercise must have six complete fields.")
    if [row[0] for row in cue_rows] != expected:
        raise ValueError("Expected one exercise pair for each lesson, in order.")
    if any(not JP.search(row[3]) or not JP.search(row[5]) for row in cue_rows):
        raise ValueError("Every speaking exercise requires two Japanese answers.")
    cues = {row[0]: row for row in cue_rows}
    lessons = {number: extract_lesson(number) for number in expected}
    topics = re.findall(r"^\| (\d\d)\. ([^|]+?) \|", source("KE_HOACH_KAIWA.md"), flags=re.M)
    if len(topics) != 20:
        raise ValueError(f"Expected 20 topics, got {len(topics)}")
    foundation = source("NEN_TANG_VA_LUYEN_CHUYEN_NGU.md")
    marker = "# Tra nhanh văn hóa và tác phong"
    _, _, supplement = source("PHAN_LUYEN_VA_TRA_CUU.md").partition(marker)

    toc = TableOfContents()
    toc.dotsMinLevel = 0
    toc.levelStyles = [
        ParagraphStyle("TOCPart", parent=BODY, fontName="BodyBold", fontSize=12,
                       leading=18, spaceBefore=7, rightIndent=20),
        ParagraphStyle("TOCTopic", parent=BODY, fontSize=10.3, leading=14,
                       leftIndent=14, rightIndent=20, spaceAfter=1),
    ]
    story = [
        Spacer(1, 43 * mm),
        paragraph("TÀI LIỆU LUYỆN NÓI NỘI BỘ", TAG),
        Paragraph("Kaiwa tiếng Nhật<br/>cho người Việt", TITLE),
        paragraph("Từ ý tiếng Việt đến câu Nhật nói được trong đời sống và công việc", SUBTITLE),
        paragraph("Dành cho người học có vốn từ tương đương N2–N1, kể cả khi chưa sống ở Nhật."),
        Spacer(1, 8 * mm),
        paragraph("20 chủ đề  ·  100 bài kaiwa  ·  200 lượt Việt → Nhật", NOTE),
        PageBreak(), heading("Mục lục", PART, 0, "muc-luc"),
        paragraph("Chọn mục trong PDF để tới phần cần đọc. Đáp án theo mã bài ở cuối sách."),
        toc, PageBreak(),
        heading("Bắt đầu luyện", PART, 0, "bat-dau", 0),
        paragraph("Nếu trong đầu đã có ý tiếng Việt mà miệng chưa bật được câu Nhật, mở Phần II, mục 10. Sau đó chọn một bài theo việc bạn cần nói. Đọc vai và ý A, nói thành tiếng, rồi xử lý ý B trước khi mở đáp án ở cuối sách."),
        jump("Tới Phần II Từ ý tiếng Việt đến câu Nhật", "nen-2"),
        paragraph("Phần I giúp tìm và sửa chỗ bị kẹt. Phần III đưa các cách nói vào cuộc gặp, bữa ăn, buổi phỏng vấn, cuộc họp và cuộc gọi với khách. Mỗi bài có hai lượt chuyển ý, hội thoại mẫu, năm mẫu câu ở hai bối cảnh và bốn lượt tự đáp trong thoại."),
        paragraph("Khi luyện theo cặp, người đối thoại chỉ đưa điều kiện B sau khi nghe câu A. Khi luyện một mình, thu âm cả hai lượt. Lần nói lại, lấy một việc thật của mình để thay dữ kiện."),
    ]
    parts = [p for p in re.split(r"(?m)(?=^# Phần )", foundation.strip()) if p]
    for part_number, part in enumerate(parts, 1):
        header, _, rest = part.partition("\n")
        story.append(heading(header.removeprefix("# "), PART, 0, f"nen-{part_number}", 0))
        sections = [s.strip() for s in re.split(r"(?m)(?=^## )", rest) if s.strip()]
        for section_index, section in enumerate(sections, 1):
            title, _, body = section.partition("\n")
            story.append(heading(title.removeprefix("## "), H1, 1, f"nen-{part_number}-{section_index}", 1))
            story.extend(markdown(body))
        story.append(PageBreak())

    story.append(heading("Phần III Luyện nói trong 100 tình huống", PART, 0, "tinh-huong", 0))
    story.append(paragraph("Nói từ ý đã cho, rồi đổi vai và tập tự đáp. Giữ nghĩa, quan hệ và hành động trong cảnh khi dùng câu khác."))
    for topic, label in topics:
        start = (int(topic) - 1) * 5
        story.append(heading(f"{topic}  {label}", H1, 1, f"chu-de-{topic}", 1))
        for number in expected[start:start + 5]:
            print_lesson(story, lessons[number], cues[number])
        story.append(PageBreak())

    story.append(heading("Phần IV Tác phong Kính ngữ và Mô phỏng", PART, 0, "tra-cuu", 0))
    chapters = [c.strip() for c in re.split(r"(?m)(?=^# )", marker + supplement) if c.strip()]
    for index, chapter in enumerate(chapters, 1):
        title, _, body = chapter.partition("\n")
        story.append(heading(title.removeprefix("# "), H1, 1, f"tra-cuu-{index}", 1))
        story.extend(markdown(body))

    story.extend([
        PageBreak(), heading("Đáp án theo bài", PART, 0, "dap-an", 0),
        paragraph("Mỗi lời đáp là một cách nói. Khi so lại, kiểm xem câu của bạn giữ đủ ý, phù hợp với vai và giúp người nghe biết bước tiếp theo chưa."),
    ])
    for number in expected:
        _, _, _, answer_a, _, answer_b = cues[number]
        title, _, answers = lessons[number]
        group = [
            heading(title, H3, 1, f"dap-{number}"),
            paragraph("Việt → Nhật", TAG), paragraph(f"**{number}A.** {answer_a}", KEY),
            paragraph(f"**{number}B.** {answer_b}", KEY),
        ]
        for letter, answer in zip("AB", answers):
            group.extend([paragraph(f"Tự đáp trong thoại {letter}", TAG), *markdown(answer)])
        group.append(jump(f"Về bài {number}", f"bai-{number}"))
        story.append(KeepTogether(group))
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    document = Book(str(OUTPUT), pagesize=A4, leftMargin=MARGIN, rightMargin=MARGIN,
                    topMargin=19 * mm, bottomMargin=20 * mm,
                    title="Kaiwa tiếng Nhật cho người Việt", author="Tài liệu luyện nói nội bộ")
    document.multiBuild(story, onFirstPage=draw_page, onLaterPages=draw_page)
    print(f"{OUTPUT}\n{document.page} pages, {len(lessons)} lessons, {len(cue_rows) * 2} Vietnamese cues.")


if __name__ == "__main__":
    build()
