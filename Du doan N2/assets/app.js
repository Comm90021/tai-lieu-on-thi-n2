/* app.js — dựng trang báo cáo dự đoán N2 từ window.DUDOAN (data.js). JS thuần, không thư viện ngoài. */
(function () {
  'use strict';

  var D = window.DUDOAN || {};
  var READ = '../JLPT%20N2%20-%2032%20%C4%91%E1%BB%81%20web/index.html#/de/';
  var LISTEN = D.listen_href || '../JLPT%20N2%20-%2032%20%C4%91%E1%BB%81%20web/index.html#/ky/';
  var MEO = '../Meo%20khoanh%20N2/index.html';

  /* ---------- tiện ích ---------- */
  function lsGet(k) { try { return window.localStorage.getItem(k); } catch (e) { return null; } }
  function lsSet(k, v) { try { window.localStorage.setItem(k, v); } catch (e) { /* bỏ qua */ } }

  function el(tag, props, kids) {
    var n = document.createElement(tag);
    props = props || {};
    Object.keys(props).forEach(function (k) {
      var v = props[k];
      if (v === undefined || v === null || v === false) return;
      if (k === 'cls') n.className = v;
      else if (k === 'text') n.textContent = v;
      else if (k === 'html') n.innerHTML = v;
      else if (k === 'style') Object.keys(v).forEach(function (s) { n.style[s] = v[s]; });
      else if (k === 'on') Object.keys(v).forEach(function (ev) { n.addEventListener(ev, v[ev]); });
      else if (k === 'attrs') Object.keys(v).forEach(function (a) { n.setAttribute(a, v[a]); });
      else n.setAttribute(k, v);
    });
    (kids || []).forEach(function (c) {
      if (c === null || c === undefined || c === false) return;
      n.appendChild(typeof c === 'string' ? document.createTextNode(c) : c);
    });
    return n;
  }

  function fmt(x, d) {
    if (x === null || x === undefined || x === '' || (typeof x === 'number' && isNaN(x))) return '–';
    if (typeof x !== 'number') x = Number(x);
    if (isNaN(x)) return '–';
    return x.toFixed(d === undefined ? 1 : d).replace('.', ',');
  }
  function pct(x, d) { return (x === null || x === undefined) ? '–' : fmt(x * 100, d === undefined ? 0 : d) + '%'; }
  function lbl(ky) {
    if (!ky) return '';
    var m = /^(\d{4})-(\d{2})$/.exec(ky);
    if (!m) return ky;
    return (+m[2]) + '/' + m[1];
  }
  function joinNo(x) { return Array.isArray(x) ? x.join(', ') : (x === null || x === undefined ? '' : String(x)); }
  function short(s, n) { s = s || ''; return s.length > n ? s.slice(0, n) + '…' : s; }

  /* Nhãn tiếng Việt cho mã. Mã không có trong bảng thì hiện nguyên. */
  var NHAN = {
    // tu_loai
    danh_tu: 'danh từ', danh_tu_suru: 'danh từ する', dong_tu: 'động từ', tinh_tu_i: 'tính từ い',
    tinh_tu_na: 'tính từ な', pho_tu: 'phó từ', tu_tuong_thanh: 'tượng thanh/hình', cum_tu: 'cụm từ',
    tien_to: 'tiền tố', hau_to: 'hậu tố', khac: 'khác',
    // nguon_goc
    kango: 'từ Hán', wago: 'thuần Nhật', gairaigo: 'katakana ngoại lai', hon_hop: 'lai',
    // kieu_doc
    on: 'âm on', kun: 'âm kun', dac_biet: 'đọc đặc biệt',
    // nhom (từ vựng + ngữ pháp)
    cong_viec_kinh_doanh: 'công việc–kinh doanh', hoc_tap_giao_duc: 'học tập–giáo dục',
    doi_song_sinh_hoat: 'đời sống', suc_khoe_co_the: 'sức khỏe–cơ thể', cam_xuc_tinh_cach: 'cảm xúc–tính cách',
    giao_tiep_ngon_ngu: 'giao tiếp–ngôn ngữ', xa_hoi_hanh_chinh: 'xã hội–hành chính',
    tu_nhien_moi_truong: 'tự nhiên–môi trường', khoa_hoc_ky_thuat: 'khoa học–kỹ thuật',
    van_hoa_giai_tri: 'văn hóa–giải trí', giao_thong_dia_diem: 'giao thông–địa điểm',
    hanh_dong_thao_tac: 'hành động–thao tác', trang_thai_tinh_chat: 'trạng thái–tính chất',
    muc_do_so_luong_thoi_gian: 'mức độ–số lượng–thời gian', truu_tuong_logic: 'trừu tượng–logic',
    thoi_diem_trinh_tu: 'thời điểm–trình tự', nguyen_nhan_ly_do: 'nguyên nhân', dieu_kien_gia_dinh: 'điều kiện–giả định',
    nhuong_bo_doi_lap: 'nhượng bộ–đối lập', muc_dich: 'mục đích', so_sanh_muc_do: 'so sánh–mức độ',
    gioi_han_pham_vi: 'giới hạn–phạm vi', them_vao_lien_quan: 'thêm vào–liên quan',
    quan_diem_danh_gia: 'quan điểm–đánh giá', ket_luan_ket_qua: 'kết luận–kết quả', kha_nang: 'khả năng',
    nghia_vu_cam_doan_khuyen: 'nghĩa vụ–cấm–khuyên', y_chi_du_dinh: 'ý chí–dự định',
    phong_doan_truyen_dat: 'phỏng đoán–truyền đạt', cam_xuc_nhan_manh: 'cảm xúc–nhấn mạnh',
    lien_ket_van_ban: 'liên kết văn bản', dinh_nghia_chu_de: 'định nghĩa–chủ đề',
    cach_thuc_phuong_tien: 'cách thức–phương tiện',
    // loai (ngữ pháp và từ vựng)
    mau_cau: 'mẫu câu', kinh_ngu: 'kính ngữ', tro_tu: 'trợ từ', lien_tu: 'liên từ', chi_thi: 'chỉ thị',
    the_dong_tu: 'thể động từ', tu_vung: 'từ vựng',
    // chuc_nang (nghe 問題4)
    nho_va: 'nhờ vả', xin_phep: 'xin phép', moi_ru_de_nghi: 'mời–đề nghị', xin_loi: 'xin lỗi',
    cam_on: 'cảm ơn', khen_ngoi: 'khen', phan_nan_trach: 'phàn nàn–trách', thong_bao_ke: 'thông báo–kể',
    hoi_y_kien: 'hỏi ý kiến', than_tho_cam_than: 'cảm thán–tiếc nuối', khuyen_canh_bao: 'khuyên–cảnh báo',
    xa_giao: 'xã giao', hoi_xac_nhan: 'hỏi–xác nhận',
    // loai_bh (bẫy 問題4)
    thanh_ngu: 'thành ngữ', khong: 'không có',
    // bay (bẫy 問題4)
    lap_tu: 'lặp từ', hieu_nguoc: 'hiểu ngược', sai_vai: 'nhầm vai', sai_thoi_diem: 'sai thời điểm', lac_de: 'lạc đề',
    // boi_canh (nghe)
    cong_ty: 'công ty', truong_hoc: 'trường học', cua_hang_dich_vu: 'cửa hàng–dịch vụ', nha: 'nhà',
    dien_thoai: 'điện thoại', truyen_thong: 'TV/radio/bài giảng', co_quan_cong: 'cơ quan công',
    su_kien_ngoai_troi: 'sự kiện–ngoài trời', giao_thong: 'giao thông',
    // quan_he (nghe)
    dong_nghiep: 'đồng nghiệp', cap_tren_cap_duoi: 'cấp trên–dưới', thay_tro: 'thầy–trò', ban_be: 'bạn bè',
    gia_dinh: 'gia đình', khach_nhan_vien: 'khách–nhân viên', nguoi_la: 'người lạ', mot_nguoi_noi: 'một người nói',
    // chu_de (nghe)
    cong_viec: 'công việc', hoc_tap_nghien_cuu: 'học tập–nghiên cứu', su_kien_chuan_bi: 'chuẩn bị sự kiện',
    mua_sam_dich_vu: 'mua sắm–dịch vụ', suc_khoe_the_thao: 'sức khỏe–thể thao', nha_o_sinh_hoat: 'nhà ở–sinh hoạt',
    du_lich_giai_tri: 'du lịch–giải trí', cong_nghe_san_pham: 'công nghệ–sản phẩm',
    xa_hoi_moi_truong: 'xã hội–môi trường', kinh_doanh_tiep_thi: 'kinh doanh–tiếp thị',
    van_hoa_nghe_thuat: 'văn hóa–nghệ thuật', thu_tuc_quy_dinh: 'thủ tục–quy định',
    quan_he_giao_tiep: 'quan hệ–giao tiếp',
    // loai_cau_hoi (nghe)
    lam_gi_truoc: 'làm gì trước', lam_gi_sau: 'làm gì sau', chon_mua_gi: 'chọn/mua cái nào', ly_do: 'lý do',
    van_de_kho_khan: 'vấn đề', dieu_quan_trong: 'điều quan trọng', y_kien_cam_nghi: 'ý kiến–cảm nghĩ',
    chu_de_noi_dung: 'chủ đề–nội dung', so_luong_thoi_gian: 'số lượng–thời gian',
    // the_loai (đọc hiểu)
    tieu_luan: 'tùy bút', giai_thich: 'giải thích', nghi_luan: 'nghị luận', thu_email: 'thư–email',
    thong_bao_huong_dan: 'thông báo–hướng dẫn', hoi_dap_tu_van: 'hỏi đáp–tư vấn', tu_su: 'kể chuyện',
    // chu_de (đọc hiểu)
    giao_duc_hoc_tap: 'giáo dục', ngon_ngu_giao_tiep: 'ngôn ngữ–giao tiếp', tam_ly_cam_xuc: 'tâm lý–cảm xúc',
    xa_hoi_van_hoa: 'xã hội–văn hóa', khoa_hoc_cong_nghe: 'khoa học–công nghệ',
    moi_truong_tu_nhien: 'môi trường–tự nhiên', suc_khoe_doi_song: 'sức khỏe–đời sống',
    nghe_thuat_sang_tao: 'nghệ thuật–sáng tạo', kinh_te_tieu_dung: 'kinh tế–tiêu dùng',
    quan_he_con_nguoi: 'quan hệ con người',
    // dang_hoi (đọc hiểu)
    y_kien_tac_gia: 'ý kiến tác giả', giai_thich_gach_chan: 'giải thích gạch chân', noi_dung_khop: 'nội dung khớp',
    so_sanh_AB: 'so sánh A–B', tim_thong_tin: 'tra thông tin', muc_dich_van_ban: 'mục đích văn bản',
    // kết luận / khác
    'true': 'có', 'false': 'không'
  };
  function nameVi(k, field) {
    if (field === 'kieu_doc' && k === 'hon_hop') return 'on+kun';
    if (k === true || k === 'true') return 'có';
    if (k === false || k === 'false') return 'không';
    return NHAN[k] || k;
  }
  var LOAI_KIND = { V: 'từ vựng', G: 'ngữ pháp', L4: 'biểu hiện 問題4' };
  var KL = {
    co_quy_luat: ['Có quy luật', 'ok'],
    khong_du_bang_chung: ['Không đủ bằng chứng', 'muted'],
    nguoc_lai: ['Ngược lại', 'bad']
  };
  function klChip(k) {
    var v = KL[k] || ['—', 'muted'];
    return el('span', { cls: 'tag ' + v[1], text: v[0] });
  }
  var STRAT = { S0: 'Ngẫu nhiên', S1: 'Ra nhiều nhất', S2: 'Ra gần đây', S3: 'Hay ra nhưng tránh kỳ gần',
    S4: 'Theo nhịp độ trễ', S5: 'Cùng mùa', S6: 'Từng là phương án nhiễu', S7: 'Từng xuất hiện trong bài',
    S8: 'Kết hợp' };
  function stratName(ma) {
    var p = ma.split('.');
    var base = STRAT[p[0]] || ma;
    return p.length > 1 ? base + ' (' + p.slice(1).join('.') + ')' : base;
  }
  var K_TEN = { V: 'Từ vựng (V)', G: 'Ngữ pháp (G)', L4: 'Biểu hiện 問題4 (L4)' };

  function paras(list) {
    return el('div', { cls: 'para' }, (list || []).map(function (p) {
      return el('p', { html: p });
    }));
  }

  /* headers: chuỗi hoặc {t, num, nw}. rows: {cls, title, cells: [...]}; ô: chuỗi/số, {html|text|cls|title}, {node} */
  function table(headers, rows, opt) {
    opt = opt || {};
    var thead = el('thead', null, [el('tr', null, headers.map(function (h) {
      var o = (typeof h === 'object') ? h : { t: h };
      return el('th', { cls: (o.num ? 'num ' : '') + (o.nw ? 'nw' : ''), text: o.t });
    }))]);
    var tbody = el('tbody', null, rows.map(function (r) {
      return el('tr', { cls: r.cls || '', title: r.title || undefined }, r.cells.map(function (c) {
        if (c instanceof Node) return el('td', null, [c]);
        if (c && typeof c === 'object' && c.node) return el('td', { cls: c.cls || '' }, [c.node]);
        if (c && typeof c === 'object') return el('td', { cls: c.cls || '', html: c.html, text: c.text, title: c.title });
        return el('td', null, [c === null || c === undefined ? '–' : String(c)]);
      }));
    }));
    return el('div', { cls: 'scroll' + (opt.wide ? ' wide' : '') }, [el('table', null, [thead, tbody])]);
  }

  /* ---------- từng mục ---------- */
  function secHeader() {
    var nx = D.nx || {};
    return el('div', { cls: 'hero' }, [
      el('h1', { text: nx.tieu_de || 'Dự đoán JLPT N2' }),
      el('p', { cls: 'lead', text: nx.phu_de || '' }),
      el('p', { cls: 'meta', text: 'Cập nhật ' + (nx.cap_nhat || '') + ' · 32 kỳ từ 7/2010 đến 7/2026' }),
      el('div', { cls: 'actions' }, [
        el('a', { cls: 'btn primary', href: READ + 'du-doan-chot/moji', text: '🎯 Làm đề dự đoán (đọc)' }),
        el('a', { cls: 'btn', href: LISTEN + 'du-doan-chot', text: '🎧 Nghe đề dự đoán' }),
        el('a', { cls: 'btn', href: MEO, text: '💡 Mẹo khoanh' })
      ])
    ]);
  }

  function secTomTat() {
    return el('ul', { cls: 'stack-list' }, (D.nx.tom_tat || []).map(function (t) { return el('li', { html: t }); }));
  }

  function secCachOn() { return paras((D.nx.muc || {}).cach_on); }

  /* Opus: Nghiên cứu & chứng minh — mỗi khối là HTML sinh từ số liệu tự tính */
  function secNghienCuu() {
    return el('div', { cls: 'nc' }, [el('p', { cls: 'muted', html: 'Phần này do Opus tự tính lại độc lập từ dữ liệu gốc (2.347 câu đọc, 986 câu nghe) + nhãn; mỗi kết luận kèm số liệu, so sánh với ngẫu nhiên và ví dụ thật.' })]
      .concat((D.nx.nghien_cuu || []).map(function (h) { return el('div', { cls: 'card nc-khoi', html: h }); })));
  }

  function deCard(du, dtt, mode, idx) {
    var rows = dtt ? (mode === 'doc' ? dtt.doc : dtt.nghe) : [];
    var counts = du.counts || {};
    var countStr;
    if (mode === 'doc') {
      countStr = 'Từ vựng ' + (counts.moji || 0) + ' · Ngữ pháp ' + (counts.bunpou || 0) + ' · Đọc hiểu ' + (counts.dokkai || 0);
    } else {
      countStr = 'Số câu theo mondai: ' + Object.keys(counts).sort().map(function (k) {
        return '問題' + k + ' ' + counts[k];
      }).join(' · ');
    }
    var head = el('div', { cls: 'row' }, [
      el('strong', { text: du.label }),
      idx === 0 ? el('span', { cls: 'tag ok', text: 'Đề chốt' }) : null
    ]);
    var body = [
      head,
      el('div', { cls: 'kpi', text: (du.total || rows.length) + ' câu' }),
      mode === 'doc' ? el('div', { cls: 'small-list', text: countStr }) : el('div', { cls: 'small-list' }, Object.keys(counts).sort().map(function (k, i) {
        return el('span', { cls: 'nw' }, [(i ? ' · ' : 'Số câu theo mondai: '), '問題' + k + ' ' + counts[k]]);
      })),
      el('p', { cls: 'small-list', text: du.ghi_chu || '' }),
      el('div', { cls: 'actions' }, [
        el('a', {
          cls: 'btn ' + (idx === 0 ? 'primary' : ''),
          href: mode === 'doc' ? READ + du.id + '/moji' : LISTEN + du.id,
          text: mode === 'doc' ? 'Làm đề này (đọc)' : 'Nghe đề này'
        })
      ])
    ];
    var trs = rows.map(function (r) {
      return { cells: [r.no, r.mondai, { html: '<span class="ja">' + (r.khoa || '—') + '</span>' }, NHAN[r.loai] || r.loai, r.nguon, { html: '<span class="small">' + (r.ly_do || '') + '</span>' }] };
    });
    body.push(el('details', { cls: 'fold' }, [
      el('summary', { text: 'Xem từng câu (' + rows.length + ')' }),
      el('div', { cls: 'fold-body' }, [table(['Câu', 'Mondai', 'Khóa', 'Loại', 'Nguồn', 'Lý do'], trs)])
    ]));
    return el('div', { cls: 'card' + (idx === 0 ? ' hl' : '') }, body);
  }

  function secDuDoan() {
    var wrap = el('div', null, []);
    wrap.appendChild(paras((D.nx.muc || {}).du_doan));
    var dtt = D.de_tom_tat || [];
    function findDtt(id) { for (var i = 0; i < dtt.length; i++) if (dtt[i].id === id) return dtt[i]; return null; }
    wrap.appendChild(el('h3', { text: 'Đề đọc (文字・語彙・文法・読解)' }));
    wrap.appendChild(el('div', { cls: 'grid cards' }, (D.du_doan || []).map(function (d, i) { return deCard(d, findDtt(d.id), 'doc', i); })));
    wrap.appendChild(el('h3', { text: 'Đề nghe (聴解)' }));
    wrap.appendChild(el('div', { cls: 'grid cards' }, (D.du_doan_nghe || []).map(function (d, i) { return deCard(d, findDtt(d.id), 'nghe', i); })));
    return wrap;
  }

  /* danh sách ôn: bảng gọn, 30 dòng mỗi lần */
  function secDanhSach() {
    var ds = D.danh_sach || {};
    var tabs = [['V', 'Từ vựng (top 150)'], ['G', 'Ngữ pháp (top 100)'], ['L4', 'Biểu hiện 問題4 (top 50)'], ['N', 'Nhiễu chưa ra (top 50)']];
    var PAGE = 30;
    var state = { tab: 'V', q: '', n: PAGE };
    var chipBox = el('div', { cls: 'tabs' });
    var search = el('input', { cls: 'search', type: 'search', placeholder: 'Tìm khóa, nghĩa…', attrs: { 'aria-label': 'Tìm trong danh sách' } });
    var counter = el('div', { cls: 'counter' });
    var box = el('div', null);
    var more = el('div', { cls: 'actions' });

    function source() { return state.tab === 'N' ? (ds.nhieu || []) : (ds[state.tab] || []); }
    function storeKey(it) { return 'n2dd:thuoc:' + (it.loai || 'x') + ':' + it.khoa; }
    function isThuoc(it) { return lsGet(storeKey(it)) === '1'; }

    function matched() {
      var q = state.q.trim().toLowerCase();
      return source().map(function (it, i) { return { it: it, rank: i + 1 }; }).filter(function (o) {
        if (!q) return true;
        var it = o.it;
        return [it.khoa, it.nghia, it.dien_thi, it.cach_doc].join(' ').toLowerCase().indexOf(q) >= 0;
      });
    }
    function updateCounter(shown, total) {
      var src = source(), done = 0;
      src.forEach(function (it) { if (isThuoc(it)) done++; });
      counter.textContent = 'Đã thuộc ' + done + '/' + src.length + ' · khớp ' + total + ' mục · đang hiện ' + shown;
    }

    function render() {
      box.innerHTML = '';
      more.innerHTML = '';
      var rows = matched();
      var visible = rows.slice(0, state.n);
      var trs = visible.map(function (o) {
        var it = o.it;
        var cb = el('input', { type: 'checkbox', attrs: { 'aria-label': 'đã thuộc ' + it.khoa } });
        cb.checked = isThuoc(it);
        cb.addEventListener('change', function () { lsSet(storeKey(it), cb.checked ? '1' : '0'); updateCounter(visible.length, rows.length); });
        var kys = (it.cac_ky || []).map(function (c) {
          return (typeof c === 'string') ? c : (lbl(c.ky) + (c.mondai ? ' (問題' + joinNo(c.mondai) + ')' : ''));
        });
        var keyText = state.tab === 'G' && it.dien_thi ? it.dien_thi : it.khoa;
        var title = kys.length ? 'Các kỳ: ' + kys.join(', ') : '';
        return {
          title: title,
          cells: [
            { text: String(o.rank), cls: 'num nw' },
            { html: '<span class="ja">' + keyText + '</span>', cls: 'nw' },
            { text: it.cach_doc || '', cls: 'ja' },
            { text: it.nghia || '' },
            { text: NHAN[it.loai] || it.loai || '' , cls: 'nw' },
            { text: it.so_lan !== undefined ? '×' + it.so_lan : '', cls: 'num nw' },
            { text: it.gan_nhat ? lbl(it.gan_nhat) : '', cls: 'nw' },
            { node: cb, cls: 'nw' }
          ]
        };
      });
      box.appendChild(table([{ t: 'Hạng', num: true, nw: true }, { t: 'Khóa', nw: true }, { t: 'Cách đọc', nw: true }, 'Nghĩa',
        { t: 'Loại', nw: true }, { t: '×', num: true, nw: true }, { t: 'Gần nhất', nw: true }, { t: 'Đã thuộc', nw: true }], trs));
      updateCounter(visible.length, rows.length);
      if (rows.length > state.n) {
        var b1 = el('button', { cls: 'btn', type: 'button', text: 'Xem thêm ' + PAGE, on: { click: function () { state.n += PAGE; render(); } } });
        var b2 = el('button', { cls: 'btn ghost', type: 'button', text: 'Hiện tất cả (' + rows.length + ')', on: { click: function () { state.n = rows.length; render(); } } });
        more.appendChild(b1); more.appendChild(b2);
      }
    }

    tabs.forEach(function (t) {
      var b = el('button', { cls: 'chip' + (t[0] === state.tab ? ' on' : ''), type: 'button', text: t[1], attrs: { 'aria-pressed': t[0] === state.tab ? 'true' : 'false' } });
      b.addEventListener('click', function () {
        state.tab = t[0]; state.n = PAGE;
        Array.prototype.forEach.call(chipBox.children, function (c) { c.classList.remove('on'); c.setAttribute('aria-pressed', 'false'); });
        b.classList.add('on'); b.setAttribute('aria-pressed', 'true');
        render();
      });
      chipBox.appendChild(b);
    });
    search.addEventListener('input', function () { state.q = search.value; state.n = PAGE; render(); });

    var th = D.nx && D.nx.theo_doi_l4_2025_07;
    var wrap = el('div', null, [
      el('p', { cls: 'note', text: 'Ô "Đã thuộc" lưu trên trình duyệt này. Rê chuột vào dòng để xem các kỳ đã hỏi. Thứ tự theo chiến lược cuối.' }),
      chipBox, search, counter, box, more
    ]);
    if (th) {
      wrap.appendChild(el('div', { cls: 'card', style: { marginTop: '18px' } }, [
        el('h3', { text: th.tieu_de }),
        table(['Biểu hiện', 'Nghĩa'], (th.muc || []).map(function (r) { return { cells: [{ html: '<span class="ja">' + r[0] + '</span>' }, r[1]] }; }))
      ]));
    }
    render();
    return wrap;
  }

  /* format */
  function secFormat() {
    var f = D.format || {};
    var dd = {};
    (f.diem_doi || []).forEach(function (x) { dd[x.t + '|' + x.mondai + '|' + x.nguon] = x; });
    function grid(mat, nMon, nguon, title) {
      var headers = ['Kỳ'].concat(Array.apply(null, Array(nMon)).map(function (_, k) { return { t: '問題' + (k + 1), num: true, nw: true }; }));
      var rows = D.de.map(function (d, t) {
        var cells = [{ text: d.label, cls: 'nw' }];
        for (var k = 0; k < nMon; k++) {
          var v = mat[t] ? mat[t][k] : null;
          var prev = t > 0 && mat[t - 1] ? mat[t - 1][k] : null;
          var nghi = dd[t + '|' + (k + 1) + '|' + nguon] && dd[t + '|' + (k + 1) + '|' + nguon].nghi_ban_phuc_dung_thieu_cau;
          var c = { text: (v === null || v === undefined ? '–' : v) + (nghi ? '*' : ''), cls: 'num heat' };
          if (nghi) { c.cls += ' nghi'; c.title = 'Nghi bản phục dựng thiếu câu'; }
          else if (t > 0 && prev !== v) c.cls += ' chg';
          cells.push(c);
        }
        return { cells: cells };
      });
      return el('div', null, [el('h3', { text: title }), table(headers, rows)]);
    }
    var wrap = el('div', null, [paras((D.nx.muc || {}).format)]);
    wrap.appendChild(grid(f.doc_so_cau || [], 14, 'doc', 'Đọc — số câu mỗi mondai (問題1–14)'));
    wrap.appendChild(grid(f.nghe_so_cau || [], 5, 'nghe', 'Nghe — số câu mỗi mondai (問題1–5)'));
    wrap.appendChild(el('p', { cls: 'note', text: 'Ô tô vàng nhạt: khác kỳ trước. Dấu * (đỏ): nghi bản phục dựng thiếu câu, không coi là đổi format.' }));
    return wrap;
  }

  /* lặp nguyên văn */
  function secLapLai() {
    var wrap = el('div', null, [paras((D.nx.muc || {}).lap_lai)]);
    var groups = [['doc_chinh_xac', 'Đọc — trùng chính xác'], ['doc_gan', 'Đọc — gần giống'],
      ['bai_doc', 'Bài đọc — gần giống'], ['nghe', 'Nghe — gần giống']];
    groups.forEach(function (g) {
      var list = (D.lap || {})[g[0]] || [];
      var rows = list.map(function (gr) {
        var m = gr.muc || [];
        var a = m[0] || {}, b = m[m.length - 1] || {};
        return { cells: [
          { text: lbl(a.ky), cls: 'nw' }, { text: lbl(b.ky), cls: 'nw' }, { text: '問題' + joinNo(a.mondai), cls: 'nw' },
          { text: joinNo(a.no) + ' → ' + joinNo(b.no), cls: 'nw' },
          { html: '<span class="ja">' + short(a.text, 60) + '</span>' }, { text: pct(gr.do_giong, 0), cls: 'num nw' },
          { text: (b.t !== undefined && a.t !== undefined) ? String(b.t - a.t) : '–', cls: 'num nw' }] };
      });
      wrap.appendChild(el('h3', { text: g[1] + ' (' + list.length + ')' }));
      wrap.appendChild(table([{ t: 'Kỳ cũ', nw: true }, { t: 'Kỳ mới', nw: true }, { t: 'Mondai', nw: true }, { t: 'Câu', nw: true },
        'Đoạn', { t: 'Độ giống', num: true, nw: true }, { t: 'Cách (kỳ)', num: true, nw: true }], rows));
    });
    return wrap;
  }

  /* quỹ tích */
  function barChart(K) {
    var tre = (D.qt[K] || {}).tre || [];
    var maxY = 0;
    tre.forEach(function (x) { maxY = Math.max(maxY, x.tb || 0, x.tb_null || 0); });
    maxY = maxY * 1.15 || 1;
    var bars = el('div', { cls: 'bars', attrs: { role: 'img', 'aria-label': 'Biểu đồ độ trễ ' + K } });
    var axis = el('div', { cls: 'bar-axis' });
    tre.forEach(function (x) {
      var cls = '';
      if (x.ket_luan === 'co_quy_luat') cls = 'ok';
      else if (x.ket_luan === 'nguoc_lai') cls = 'bad';
      else if (x.q !== null && x.q !== undefined && x.q < 0.1) cls = 'warn';
      var col = el('div', { cls: 'col', attrs: { title: 'Độ trễ ' + x.L + ' kỳ: TB ' + fmt(x.tb, 2) + ' · ngẫu nhiên ' + fmt(x.tb_null, 2) + ' · q ' + fmt(x.q, 3) } });
      col.appendChild(el('div', { cls: 'bar ' + cls, style: { height: Math.max(0.5, (x.tb || 0) / maxY * 100) + '%' } }));
      if (x.tb_null !== null && x.tb_null !== undefined) {
        col.appendChild(el('div', { cls: 'tick', style: { bottom: (x.tb_null / maxY * 100) + '%' } }));
      }
      bars.appendChild(col);
      axis.appendChild(el('span', { text: String(x.L) }));
    });
    return el('div', null, [bars, axis]);
  }

  function heatV() {
    var S = (D.qt.V || {}).S || [];
    var n = S.length;
    var maxOff = 1;
    for (var i = 0; i < n; i++) for (var j = 0; j < n; j++) if (i !== j) maxOff = Math.max(maxOff, S[i][j] || 0);
    var grid = el('div', { cls: 'heat-grid', style: { gridTemplateColumns: '44px repeat(' + n + ', 1fr)' } });
    grid.appendChild(el('div', null));
    for (var c = 0; c < n; c++) grid.appendChild(el('div', { cls: 'hh', text: c % 4 === 0 ? (D.de[c].label) : '' }));
    for (var r = 0; r < n; r++) {
      grid.appendChild(el('div', { cls: 'hl', text: r % 4 === 0 ? D.de[r].label : '' }));
      for (var cc = 0; cc < n; cc++) {
        var v = S[r][cc] || 0;
        var cell = el('div', { cls: 'hc', attrs: { title: D.de[r].label + ' – ' + D.de[cc].label + ': ' + v + ' khóa chung' } });
        if (r === cc) cell.style.opacity = 0.25;
        else cell.style.opacity = Math.max(0.04, v / maxOff);
        grid.appendChild(cell);
      }
    }
    return el('div', { cls: 'heat-wrap' }, [el('div', { cls: 'heat-inner' }, [grid])]);
  }

  function gtTable(prefix) {
    var rows = (D.qgt || []).filter(function (g) { return g.ma.indexOf(prefix) === 0; }).map(function (g) {
      return { cells: [{ text: g.ma, cls: 'nw' }, g.mo_ta || '', { text: fmt(g.quan_sat, 2), cls: 'num nw' }, { text: fmt(g.tb_null, 2), cls: 'num nw' },
        { text: fmt(g.q, 3), cls: 'num nw' }, { node: klChip(g.ket_luan) }] };
    });
    return rows.length ? table([{ t: 'Mã', nw: true }, 'Mô tả', { t: 'Quan sát', num: true, nw: true }, { t: 'TB ngẫu nhiên', num: true, nw: true },
      { t: 'q', num: true, nw: true }, 'Kết luận'], rows) : null;
  }

  function secQuyTich() {
    var nx = D.nx.muc || {};
    var wrap = el('div', null, [paras(nx.quy_tich)]);
    wrap.appendChild(el('h3', { text: 'Độ trễ lặp lại (cột: TB số khóa chung; vạch: TB ngẫu nhiên)' }));
    ['V', 'G', 'L4'].forEach(function (K) {
      wrap.appendChild(el('h4', { text: K_TEN[K] }));
      wrap.appendChild(barChart(K));
    });
    wrap.appendChild(el('div', { cls: 'legend' }, [
      el('span', null, [el('i', { cls: 'sw-ok' }), 'có quy luật']),
      el('span', null, [el('i', { cls: 'sw-warn' }), 'q < 0,1 nhưng chưa kiểm chứng']),
      el('span', null, [el('i', { cls: 'sw-bad' }), 'ngược lại']),
      el('span', null, [el('i', { cls: 'sw-muted' }), 'không đủ bằng chứng'])
    ]));
    wrap.appendChild(el('h3', { text: 'Bảng nhiệt: số khóa từ vựng chung giữa hai kỳ' }));
    wrap.appendChild(heatV());
    wrap.appendChild(el('p', { cls: 'note', text: 'Đậm hơn = nhiều khóa chung. Đường chéo (cùng kỳ) để nhạt.' }));
    wrap.appendChild(el('h3', { text: 'Giả thuyết quỹ tích chính' }));
    [['Q2', 'Tránh lặp gần'], ['Q4', 'Cùng mùa'], ['Q5', 'Chu kỳ đều'], ['Q8', 'Khóa từ trước mốc'], ['Q9', 'Khóa lặp trong bài đọc/nghe']].forEach(function (q) {
      ['V', 'G', 'L4'].forEach(function (K) {
        var t = gtTable(q[0] + '.' + K);
        if (!t) return;
        wrap.appendChild(el('h4', { text: q[0] + ' · ' + q[1] + ' · ' + K_TEN[K] }));
        wrap.appendChild(t);
      });
    });
    wrap.appendChild(el('h3', { text: 'Cặp kỳ giống nhất' }));
    ['V', 'L4'].forEach(function (K) {
      var rows = ((D.qt[K] || {}).cap_giong_nhat || []).map(function (p) {
        return { cells: [{ text: (D.de[p.i] || {}).label, cls: 'nw' }, { text: (D.de[p.j] || {}).label, cls: 'nw' }, { text: String(p.so_khoa), cls: 'num nw' }, { text: String(p.do_tre), cls: 'num nw' }] };
      });
      wrap.appendChild(el('h4', { text: K_TEN[K] }));
      wrap.appendChild(table([{ t: 'Kỳ', nw: true }, { t: 'Kỳ', nw: true }, { t: 'Số khóa chung', num: true, nw: true }, { t: 'Cách (lượt)', num: true, nw: true }], rows));
    });
    wrap.appendChild(el('h3', { text: 'Kho câu (ước lượng số khóa và độ phủ)' }));
    var kho = ['V', 'G', 'L4'].map(function (K) {
      var q = (D.qt[K] || {}).Q1 || {};
      return { cells: [K_TEN[K], { text: String(q.S_obs), cls: 'num nw' }, { text: String(q.N), cls: 'num nw' },
        { text: q.Chao1 === null || q.Chao1 === undefined ? '–' : fmt(q.Chao1, 0), cls: 'num nw' }, { text: pct(q.C, 1), cls: 'num nw' }] };
    });
    wrap.appendChild(table(['Nhóm', { t: 'Số khóa quan sát', num: true, nw: true }, { t: 'Tổng lượt khóa-kỳ', num: true, nw: true }, { t: 'Chao1', num: true, nw: true }, { t: 'Độ phủ Good–Turing', num: true, nw: true }], kho));
    return wrap;
  }

  /* thanh xếp chồng */
  function stackRow(label, dem, field) {
    var ents = Object.keys(dem || {}).map(function (k) { return [k, dem[k]]; }).filter(function (e) { return e[1] > 0; })
      .sort(function (a, b) { return b[1] - a[1]; });
    var total = ents.reduce(function (s, e) { return s + e[1]; }, 0);
    if (!total) return el('div', { cls: 'stackrow' }, [el('div', { cls: 'lbl', text: label }), el('div', { cls: 'muted', text: 'chưa có dữ liệu' })]);
    var top = ents.slice(0, 7);
    var rest = ents.slice(7).reduce(function (s, e) { return s + e[1]; }, 0);
    if (rest) top.push(['khác', rest]);
    var bar = el('div', { cls: 'stackbar' });
    var capText = [];
    top.forEach(function (e, i) {
      var name = e[0] === 'khác' ? 'khác' : nameVi(e[0], field);
      bar.appendChild(el('div', { cls: 'seg-' + Math.min(i, 7), style: { width: (e[1] / total * 100) + '%' }, attrs: { title: name + ': ' + e[1] + ' (' + pct(e[1] / total, 0) + ')' } }));
      capText.push(name + ' ' + e[1]);
    });
    return el('div', { cls: 'stackrow' }, [el('div', { cls: 'lbl', text: label }), bar, el('div', { cls: 'cap', text: capText.join(' · ') })]);
  }
  var MO_TA_KEY = {
    kanji_yomi: 'bẫy 漢字読み', hyoki: 'bẫy 表記', gokeisei: 'phụ tố 語形成', khac_am: 'khác âm',
    truong_am: 'trường âm', duc_trong: 'đục/trong', am_ngat: 'âm ngắt っ', chung_han: 'chung chữ Hán',
    tong: 'tổng', ti_le: 'tỉ lệ', phu_to: 'phụ tố', tien_to: 'tiền tố', hau_to: 'hậu tố',
    chua_phan_loai: 'chưa phân loại', khac: 'khác', top_khoa: 'khóa hay ra'
  };
  function flatten(v) {
    if (v === null || v === undefined) return '–';
    if (typeof v === 'number') return fmt(v, 2);
    if (typeof v === 'string') return v;
    if (typeof v === 'boolean') return v ? 'có' : 'không';
    if (Array.isArray(v)) return v.map(function (x) { return typeof x === 'object' ? (x.khoa || x.k || JSON.stringify(x)) : flatten(x); }).join(', ');
    return Object.keys(v).map(function (k) { return (MO_TA_KEY[k] || k) + ': ' + flatten(v[k]); }).join('; ');
  }

  function secPhanBo() {
    var bang = (D.phan_bo || {}).bang || {};
    var wrap = el('div', null, [paras((D.nx.muc || {}).phan_bo)]);
    wrap.appendChild(el('h3', { text: 'Nhóm từ theo mondai 1–6' }));
    [['tu_loai', 'Loại từ'], ['nguon_goc', 'Nguồn gốc'], ['kieu_doc', 'Kiểu đọc'], ['nhom', 'Nhóm nghĩa']].forEach(function (f) {
      var any = false;
      for (var n = 1; n <= 6; n++) if (bang['D' + n + '.' + f[0]]) any = true;
      if (!any) return;
      wrap.appendChild(el('h4', { text: f[1] }));
      for (var m = 1; m <= 6; m++) {
        var b = bang['D' + m + '.' + f[0]];
        if (b) wrap.appendChild(stackRow('問題' + m, b.dem, f[0]));
      }
    });
    var mo = (D.phan_bo || {}).mo_ta_tu_vung || {};
    wrap.appendChild(el('h3', { text: 'Bẫy và phụ tố (mô tả từ dữ liệu)' }));
    wrap.appendChild(el('div', { cls: 'small' }, Object.keys(mo).map(function (k) {
      return el('div', { cls: 'card', style: { marginBottom: '8px' } }, [el('strong', { text: MO_TA_KEY[k] || k }), el('div', { cls: 'small-list', text: flatten(mo[k]) })]);
    })));
    return wrap;
  }

  function secNguPhap() {
    var vt = D.vitri7 || { loai: [], bang: [] };
    var mx = 1;
    vt.bang.forEach(function (row) { row.forEach(function (v) { mx = Math.max(mx, v); }); });
    var headers = ['Vị trí'].concat(vt.loai.map(function (l) { return { t: NHAN[l] || l, num: true, nw: true }; }));
    var rows = vt.bang.map(function (row, i) {
      return { cells: [{ text: String(i + 1), cls: 'num nw' }].concat(row.map(function (v) {
        return { text: String(v), cls: 'num heat' };
      })) };
    });
    var tbl = table(headers, rows);
    var trs = tbl.querySelectorAll('tbody tr');
    trs.forEach(function (tr, i) {
      var tds = tr.querySelectorAll('td');
      vt.bang[i].forEach(function (v, k) {
        tds[k + 1].style.background = 'color-mix(in srgb, var(--c1) ' + Math.round(v / mx * 80) + '%, transparent)';
      });
    });
    var wrap = el('div', null, [paras((D.nx.muc || {}).ngu_phap)]);
    wrap.appendChild(el('h3', { text: '問題7: vị trí × loại điểm ngữ pháp (cộng 32 kỳ)' }));
    wrap.appendChild(tbl);
    var bang = (D.phan_bo || {}).bang || {};
    wrap.appendChild(el('h3', { text: '問題7–9: loại và nhóm điểm ngữ pháp' }));
    [7, 8, 9].forEach(function (m) {
      ['loai', 'nhom'].forEach(function (f) {
        var b = bang['D' + m + '.' + f];
        if (b) wrap.appendChild(stackRow('問題' + m + ' · ' + (f === 'loai' ? 'loại' : 'nhóm'), b.dem, f));
      });
    });
    return wrap;
  }

  function secDocHieu() {
    var bang = (D.phan_bo || {}).bang || {};
    var wrap = el('div', null, [paras((D.nx.muc || {}).doc_hieu)]);
    Object.keys(bang).filter(function (k) { return /^D(9|1[0-4])\.(the_loai|chu_de|dang_hoi)$/.test(k); }).sort().forEach(function (k) {
      var p = k.split('.');
      wrap.appendChild(stackRow('問題' + p[0].slice(1) + ' · ' + (p[1] === 'the_loai' ? 'thể loại' : p[1] === 'chu_de' ? 'chủ đề' : 'dạng hỏi'), bang[k].dem, p[1]));
    });
    return wrap;
  }

  function secNghe() {
    var bang = (D.phan_bo || {}).bang || {};
    var wrap = el('div', null, [paras((D.nx.muc || {}).nghe)]);
    Object.keys(bang).filter(function (k) {
      return /^N(1|2|3|5)\.(boi_canh|loai_cau_hoi|quan_he|chu_de)$/.test(k) || /^N4\.(chuc_nang|bay|loai_bh)$/.test(k);
    }).sort().forEach(function (k) {
      var p = k.split('.');
      var name = { boi_canh: 'bối cảnh', loai_cau_hoi: 'loại câu hỏi', quan_he: 'quan hệ', chu_de: 'chủ đề', chuc_nang: 'chức năng', bay: 'bẫy', loai_bh: 'loại bẫy' }[p[1]] || p[1];
      wrap.appendChild(stackRow('問題' + p[0].slice(1) + ' · ' + name, bang[k].dem, p[1]));
    });
    return wrap;
  }

  function secDapAn() {
    var rows = (D.dap_an || []).map(function (g) {
      return { cells: [{ text: g.ma, cls: 'nw' }, g.mo_ta, { text: fmt(g.quan_sat, 2), cls: 'num nw' }, { text: fmt(g.tb_null, 2), cls: 'num nw' },
        { text: fmt(g.q, 3), cls: 'num nw' }, { node: klChip(g.ket_luan) }] };
    });
    var wrap = el('div', null, [paras((D.nx.muc || {}).dap_an)]);
    wrap.appendChild(table([{ t: 'Mã', nw: true }, 'Mô tả', { t: 'Quan sát', num: true, nw: true }, { t: 'TB ngẫu nhiên', num: true, nw: true }, { t: 'q', num: true, nw: true }, 'Kết luận'], rows));
    return wrap;
  }

  function secKiemChung() {
    var kc = D.kiem_chung || {};
    var wrap = el('div', null, [paras((D.nx.muc || {}).kiem_chung)]);
    ['V', 'G', 'L4'].forEach(function (K) {
      var k = kc[K] || {};
      wrap.appendChild(el('h3', { text: K_TEN[K] + ' — chọn: ' + stratName(k.chien_luoc || '') }));
      var rows = (k.rows || []).map(function (r) {
        var thCi = r.th_ci ? ' [' + pct(r.th_ci[0], 1) + '–' + pct(r.th_ci[1], 1) + ']' : '';
        var glCi = r.gl_ci ? ' [' + pct(r.gl_ci[0], 1) + '–' + pct(r.gl_ci[1], 1) + ']' : '';
        return { cls: r.ma === k.chien_luoc ? 'best' : '', cells: [stratName(r.ma), pct(r.th_hit, 1) + thCi, pct(r.gl_hit, 1) + glCi, pct(r.gl_ngau_nhien, 1)] };
      });
      wrap.appendChild(table(['Chiến lược', 'Hit@4n thẩm định', 'Hit@4n giữ lại (95% CI)', 'Ngẫu nhiên'], rows));
    });
    var mp = kc.mo_phong || {};
    var names = { chon: 'Chọn tự động', S1: 'S1 (ra nhiều nhất)', ngau_nhien: 'Ngẫu nhiên' };
    var mrows = ['chon', 'S1', 'ngau_nhien'].map(function (nm) {
      var o = mp[nm] || {};
      function cell(sub, g) {
        var x = (o[sub] || {})[g] || {};
        return pct(x.ti_le, 1) + ' (' + (x.trung === undefined ? '–' : fmt(x.trung, 0)) + '/' + (x.tong === undefined ? '–' : x.tong) + ')';
      }
      return { cells: [names[nm], cell('chot', 'V'), cell('chot', 'G'), cell('ca_4', 'V'), cell('ca_4', 'G')] };
    });
    wrap.appendChild(el('h3', { text: 'Mô phỏng ghép đề (tỉ lệ khóa trúng)' }));
    wrap.appendChild(table(['Cách ghép', 'Đề chốt · V', 'Đề chốt · G', 'Cả 4 đề · V', 'Cả 4 đề · G'], mrows));
    var kt = kc.kiem_tra_ngau_nhien || {};
    wrap.appendChild(el('p', { cls: 'note', text: 'Kiểm tra ngẫu nhiên: ' + (kt.so_bo || '–') + ' bộ xáo trộn, ' + (kt.so_co_quy_luat || 0) + ' bộ báo có quy luật (tỉ lệ ' + pct(kt.ti_le, 1) + ').' }));
    return wrap;
  }

  function secGiaThuyet() {
    var list = D.gia_thuyet || [];
    var only = el('input', { type: 'checkbox' });
    var search = el('input', { cls: 'search', type: 'search', placeholder: 'Tìm mã hoặc mô tả…' });
    var box = el('div', null);
    function draw() {
      var q = search.value.trim().toLowerCase();
      var rows = list.filter(function (g) {
        if (only.checked && g.ket_luan !== 'co_quy_luat') return false;
        if (q && (g.ma + ' ' + (g.mo_ta || '')).toLowerCase().indexOf(q) < 0) return false;
        return true;
      }).map(function (g) {
        return { cells: [{ text: g.ma, cls: 'nw' }, g.mo_ta, { text: fmt(g.quan_sat, 3), cls: 'num nw' }, { text: fmt(g.tb_null, 3), cls: 'num nw' },
          { text: fmt(g.q, 3), cls: 'num nw' }, { node: klChip(g.ket_luan) }] };
      });
      box.innerHTML = '';
      box.appendChild(el('div', { cls: 'counter', text: rows.length + ' / ' + list.length + ' giả thuyết' }));
      box.appendChild(table([{ t: 'Mã', nw: true }, 'Mô tả', { t: 'Quan sát', num: true, nw: true }, { t: 'TB ngẫu nhiên', num: true, nw: true }, { t: 'q', num: true, nw: true }, 'Kết luận'], rows));
    }
    only.addEventListener('change', draw);
    search.addEventListener('input', draw);
    var wrap = el('div', null, [
      el('details', { cls: 'fold' }, [
        el('summary', { text: 'Mở toàn bộ giả thuyết (' + list.length + ')' }),
        el('div', { cls: 'fold-body' }, [
          el('label', { cls: 'small' }, [only, ' chỉ hiện có quy luật']),
          search, box
        ])
      ])
    ]);
    draw();
    return wrap;
  }

  /* ---------- lắp trang ---------- */
  var SECTIONS = [
    { id: 'tom-tat', title: 'Tóm tắt', build: secTomTat },
    { id: 'nghien-cuu', title: 'Nghiên cứu & chứng minh', build: secNghienCuu },
    { id: 'cach-on', title: 'Cách ôn 11 ngày', build: secCachOn },
    { id: 'de-du-doan', title: 'Đề dự đoán', build: secDuDoan },
    { id: 'danh-sach', title: 'Danh sách nên ôn', build: secDanhSach },
    { id: 'format', title: 'Format qua các năm', build: secFormat },
    { id: 'lap-lai', title: 'Câu lặp nguyên văn', build: secLapLai },
    { id: 'quy-tich', title: 'Quỹ tích lặp lại', build: secQuyTich },
    { id: 'phan-bo', title: 'Phân bố nhóm từ', build: secPhanBo },
    { id: 'ngu-phap', title: 'Ngữ pháp', build: secNguPhap },
    { id: 'doc-hieu', title: 'Đọc hiểu', build: secDocHieu },
    { id: 'nghe', title: 'Nghe', build: secNghe },
    { id: 'dap-an', title: 'Quỹ tích đáp án', build: secDapAn },
    { id: 'kiem-chung', title: 'Kiểm chứng dự đoán', build: secKiemChung },
    { id: 'gia-thuyet', title: 'Toàn bộ giả thuyết', build: secGiaThuyet }
  ];

  function render() {
    var main = document.getElementById('main');
    var toc = document.getElementById('toc');
    main.innerHTML = '';
    toc.innerHTML = '';
    main.appendChild(secHeader());
    SECTIONS.forEach(function (s) {
      var sec = el('section', { cls: 'sec', id: s.id }, [el('h2', { text: s.title })]);
      sec.appendChild(s.build());
      main.appendChild(sec);
      toc.appendChild(el('a', { href: '#' + s.id, text: s.title }));
    });
    main.appendChild(el('p', { cls: 'footer', text: 'Số liệu từ 32 kỳ thật. Kết quả là dự đoán thống kê, không phải đảm bảo ra đề.' }));
  }

  function initTheme() {
    var btn = document.getElementById('themeBtn');
    var saved = lsGet('n2dd:theme');
    if (saved === 'light' || saved === 'dark') document.documentElement.dataset.theme = saved;
    if (!btn) return;
    btn.addEventListener('click', function () {
      var cur = document.documentElement.dataset.theme;
      var dark = cur ? cur === 'dark' : (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches);
      var next = dark ? 'light' : 'dark';
      document.documentElement.dataset.theme = next;
      lsSet('n2dd:theme', next);
    });
  }

  function initPrint() {
    var saved = [];
    window.addEventListener('beforeprint', function () {
      saved = [];
      document.querySelectorAll('details').forEach(function (d) { saved.push(d.open); d.open = true; });
    });
    window.addEventListener('afterprint', function () {
      document.querySelectorAll('details').forEach(function (d, i) { d.open = !!saved[i]; });
    });
  }

  function start() {
    initTheme();
    initPrint();
    render();
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();
