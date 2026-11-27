"use strict";

const data = window.MEO;
const find = id => document.getElementById(id);
const percent = value => value == null ? "—" : (value * 100).toLocaleString("vi-VN", { maximumFractionDigits: 1 }) + "%";
const tips = {
  VI_TRI_1: ["Khoanh ô 1", "Luôn chọn phương án ở vị trí 1."],
  VI_TRI_2: ["Khoanh ô 2", "Luôn chọn phương án ở vị trí 2."],
  VI_TRI_3: ["Khoanh ô 3", "Luôn chọn phương án ở vị trí 3."],
  VI_TRI_4: ["Khoanh ô 4", "Luôn chọn phương án ở vị trí 4, khi có ô 4."],
  IT_NHAT_MONDAI: ["Ô ít gặp trong cùng mondai", "Đếm đáp án đúng của các câu khác trong cùng nhóm câu của kỳ và chọn ô ít gặp nhất."],
  IT_NHAT_PHAN: ["Ô ít gặp trong cả phần", "Đếm đáp án đúng của các câu khác trong cùng phần của kỳ và chọn ô ít gặp nhất."],
  KHAC_CAU_TRUOC: ["Né ô của câu trước", "Trong cùng mondai, loại vị trí đúng của câu liền trước rồi chọn đều trong các ô còn lại."],
  DAI_NHAT: ["Phương án dài nhất", "Chọn phương án có nhiều ký tự nhất sau khi bỏ thẻ và khoảng trắng."],
  NGAN_NHAT: ["Phương án ngắn nhất", "Chọn phương án có ít ký tự nhất sau khi bỏ thẻ và khoảng trắng."],
  TRUNG_TAM: ["Phương án giống các ô khác nhất", "Chọn phương án có điểm giống trung bình với các phương án khác cao nhất theo SequenceMatcher."],
  KHAC_BIET: ["Phương án khác các ô khác nhất", "Chọn phương án có điểm giống trung bình với các phương án khác thấp nhất theo SequenceMatcher."],
  LOAI_TUYET_DOI: ["Loại từ tuyệt đối", "Loại phương án chứa các từ trong danh sách như 必ず, 絶対, だけ, rồi chọn đều trong phần còn lại. Nếu tất cả đều chứa, giữ cả nhóm."],
  LAP_NHIEU: ["Lặp ngữ cảnh nhiều nhất", "Chọn phương án có tỷ lệ cặp ký tự liền nhau xuất hiện trong ngữ cảnh cao nhất."],
  LAP_IT: ["Lặp ngữ cảnh ít nhất", "Chọn phương án có tỷ lệ cặp ký tự liền nhau xuất hiện trong ngữ cảnh thấp nhất."],
  N4_IT_LAP_LOI_MO: ["Lặp lời mở ít nhất", "Ở N4, chọn phương án có tỷ lệ cặp ký tự xuất hiện trong lời mở thấp nhất."],
  N4_LAP_NHIEU_LOI_MO: ["Lặp lời mở nhiều nhất", "Ở N4, chọn phương án có tỷ lệ cặp ký tự xuất hiện trong lời mở cao nhất."],
  "IT_NHAT_MONDAI+TRUNG_TAM": ["Ô ít gặp trong mondai, ưu tiên phương án giống nhất", "Trong các ô ít gặp nhất của mondai, chọn phương án có độ giống trung bình cao nhất."],
  "LOAI_TUYET_DOI+IT_NHAT_MONDAI": ["Loại từ tuyệt đối, chọn ô ít gặp trong mondai", "Sau khi loại từ tuyệt đối, chọn ô ít gặp nhất trong các ô còn lại."],
  "LAP_IT+IT_NHAT_MONDAI": ["Lặp ít, ưu tiên ô ít gặp trong mondai", "Trong các phương án lặp ngữ cảnh ít nhất, chọn ô ít gặp nhất trong mondai."],
};

function element(tag, value, css) {
  const node = document.createElement(tag);
  if (value != null) node.textContent = value;
  if (css) node.className = css;
  return node;
}

function kindLabel(code, meta) {
  const label = element("div", null, "kind");
  if (meta.ja) {
    const japanese = element("span", meta.ja, "ja");
    japanese.lang = "ja";
    label.append(code + " ", japanese, element("div", meta.vi, "muted"));
  } else {
    label.append(meta.vi);
  }
  return label;
}

function addRow(body, kind, values, css) {
  const row = element("tr", null, css);
  const name = element("th");
  name.scope = "row";
  name.append(kind);
  row.append(name);
  row.append(...values.map((value, index) => element("td", value, index ? "num" : "")));
  body.append(row);
}

const kinds = Object.entries(data.dang);
const allRows = [];
for (const [code, meta] of kinds) {
  const list = Object.entries(meta.meo);
  const top = list.filter(([, row]) => row.dang_tin).sort((a, b) => b[1].hon - a[1].hon)[0];
  const values = top ? [tips[top[0]][0], percent(top[1].dung) + " vs " + percent(top[1].ngau_nhien),
    percent(top[1].dung_dau), percent(top[1].dung_sau)] : ["Không có mẹo nào hơn ngẫu nhiên", "—", "—", "—"];
  addRow(find("summary"), kindLabel(code, meta), values);
  for (const [tip, row] of list) allRows.push({ code, meta, tip, ...row });
  for (const [id, row] of Object.entries(meta.bo_sung)) {
    const name = id === "trung_cau_truoc" ? "Cùng ô đúng với câu trước" : "Phương án chứa từ tuyệt đối là đáp án đúng";
    addRow(find("diagnostics"), kindLabel(code, meta), [name, row.n, percent(row.dung) + " vs " + percent(row.ngau_nhien)]);
  }
  if (!meta.phan_bo) continue;
  const { dem, p } = meta.phan_bo;
  const total = dem.reduce((sum, n) => sum + n, 0);
  const chart = element("article", null, "histogram");
  const title = element("h3");
  title.append(kindLabel(code, meta));
  chart.append(title);
  dem.forEach((count, i) => {
    const bar = element("div", null, "bar");
    const track = element("div", null, "track");
    const fill = element("span");
    fill.style.width = count / total * 100 + "%";
    track.append(fill);
    bar.title = percent(count / total);
    bar.append(element("span", i + 1), track, element("span", String(count), "count"));
    chart.append(bar);
  });
  chart.append(element("div", "p = " + p.toPrecision(3).replace(".", ","), "small muted"));
  find("positions").append(chart);
}

let descending = true;
function renderDetails() {
  const source = find("source").value;
  const trusted = find("trusted").checked;
  const rows = allRows.filter(row => (!source || row.meta.nguon === source) && (!trusted || row.dang_tin));
  rows.sort((a, b) => (descending ? b.hon - a.hon : a.hon - b.hon));
  const body = find("details");
  body.replaceChildren();
  for (const row of rows) {
    const delta = (row.hon > 0 ? "+" : "") + (row.hon * 100).toLocaleString("vi-VN", { maximumFractionDigits: 2 });
    addRow(body, kindLabel(row.code, row.meta), [tips[row.tip][0], row.n, percent(row.dung),
      percent(row.ngau_nhien), delta, row.ci95 ? row.ci95.map(percent).join(" – ") : "—",
      percent(row.dung_dau), percent(row.dung_sau)],
    row.dang_tin ? "positive" : row.hon < 0 ? "negative" : "");
  }
  find("result-count").textContent = rows.length + " kết quả";
  find("delta-head").setAttribute("aria-sort", descending ? "descending" : "ascending");
  find("sort").textContent = "Hơn (đpt) " + (descending ? "↓" : "↑");
}

find("source").addEventListener("change", renderDetails);
find("trusted").addEventListener("change", renderDetails);
find("sort").addEventListener("click", () => {
  descending = !descending;
  renderDetails();
});
renderDetails();

for (const [name, description] of Object.values(tips)) {
  find("glossary").append(element("dt", name), element("dd", description));
}
find("sample").textContent = `${data.so_ky.doc} kỳ đọc · ${data.so_ky.nghe} kỳ nghe · ${data.so_cau.doc.toLocaleString("vi-VN")} câu đọc · ${data.so_cau.nghe.toLocaleString("vi-VN")} câu nghe`;
const opening = data.dang.N4.meo.N4_IT_LAP_LOI_MO;
find("coverage").textContent = `N4 có ${data.n4_thieu_loi_mo} câu thiếu lời mở theo quy tắc chọn dòng đầu khác nhãn ナ. Mẹo lặp lời mở tính trên ${opening?.n ?? 0} câu đủ dữ liệu. Câu có phương án hình hoặc trống được tính cho các mẹo vị trí.`;

const root = document.documentElement;
try {
  const theme = localStorage.getItem("n2meo:theme");
  if (theme === "light" || theme === "dark") root.dataset.theme = theme;
} catch {}
find("theme").addEventListener("click", () => {
  const dark = root.dataset.theme ? root.dataset.theme === "dark" : matchMedia("(prefers-color-scheme: dark)").matches;
  root.dataset.theme = dark ? "light" : "dark";
  try { localStorage.setItem("n2meo:theme", root.dataset.theme); } catch {}
});
