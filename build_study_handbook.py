import os
import re
import json
import html

OUT_DIR = r"Cuoi_Ky"
DATA_PATH = os.path.join(OUT_DIR, "He_Thong_On_Thi_ISTQB", "questions_data.json")
MD_OUT = os.path.join(OUT_DIR, "BI_KIP_ON_THI_CAP_TOC_ISTQB_610_CAU.md")
HTML_OUT = os.path.join(OUT_DIR, "BI_KIP_ON_THI_CAP_TOC_ISTQB_610_CAU.html")

CHAPTER_TITLES = {
    1: "Chương 1: Nền Tảng Kiểm Thử (Fundamentals of Testing)",
    2: "Chương 2: Kiểm Thử Trong Vòng Đời Phần Mềm (Testing Throughout the SDLC)",
    3: "Chương 3: Kiểm Thử Tĩnh & Review (Static Testing)",
    4: "Chương 4: Kỹ Thuật Phân Tích & Thiết Kế Test (Test Analysis & Design)",
    5: "Chương 5: Quản Lý Hoạt Động Kiểm Thử (Managing the Test Activities)",
    6: "Chương 6: Công Cụ Hỗ Trợ Kiểm Thử (Test Tools)",
}

EXAM_SHORT = {
    "de_01": "Đề 01", "de_02": "Đề 02", "de_03": "Đề 03", "de_04": "Đề 04",
    "de_05": "Đề 05", "de_06": "Đề 06", "de_07": "Đề 07", "de_08": "Đề 08",
    "de_09": "Đề 09", "de_10": "Đề 10",
    "istqb_a": "ISTQB A", "istqb_a_add": "ISTQB A+", "istqb_b": "ISTQB B",
    "istqb_c": "ISTQB C", "istqb_d": "ISTQB D",
    "astqb_3": "ASTQB 3", "astqb_4": "ASTQB 4",
}

CORE_CHEAT_MD = """## PHẦN 1: CẨM NANG 10 PHÚT ĂN 80% ĐỀ (HỌC THUỘC TRƯỚC KHI XEM BẢNG)

### 1. Quy Tắc Loại Trừ Từ Khóa Bẫy (Thống kê thật trên 610 câu)
Khi thấy các từ tuyệt đối sau trong đáp án (trừ câu hỏi tìm phát biểu **FALSE / NOT**), **90–100% là bẫy → Gạch ngay**:
- `exhaustive` / `no defects` / `completely` / `obsolete` → **100% SAI**
- `always` (93% SAI) • `never` (92% SAI) • `only` / `restricted to` (90% SAI) • `guarantee` / `all possible` (76–80% SAI)

### 2. Năm Công Thức & Quy Tắc Tính Nhanh 3 Giây
1. **Three-Point Estimation**: $E = (a + 4m + b) / 6$ và độ lệch chuẩn $SD = (b - a) / 6$ *(a: lạc quan, m: khả dĩ nhất, b: bi quan)*.
2. **Decision Table**: $N$ điều kiện nhị phân (True/False) ⇒ tối đa $2^N$ cột (rules).
3. **Branch vs Statement Coverage**: `100% Branch ⇒ 100% Statement` *(ngược lại KHÔNG đúng)*. 1 lệnh `IF` đơn cần **2 test** để đạt 100% Branch.
4. **Equivalence Partitioning (EP)**: Mỗi phân vùng hợp lệ/không hợp lệ lấy **1 giá trị đại diện**.
5. **Boundary Value Analysis (BVA)**: **2-value BVA** = 2 điểm/biên (biên + sát biên ngoài); **3-value BVA** = 3 điểm/biên (biên - 1, biên, biên + 1).

### 3. Bảng 30 Cặp Keyword Xương Sống Xuyên Suốt 6 Chương
| Chủ đề hỏi trong Đề | Chốt ngay Keyword cốt lõi |
| :--- | :--- |
| **Testing vs Debugging** | Testing = **find failures/defects**; Debugging = **find root cause & fix** |
| **Error → Defect → Failure** | Human **mistake/error** → **defect/bug/fault** (code) → **failure** (khi chạy) |
| **QA vs QC (Testing)** | **QA** = **process**-oriented, preventive; **QC** = **product**-oriented, corrective |
| **7 Testing Principles** | *Wear out* → **update/new tests** • *Absence-of-defects* → **meet user needs** • *Cluster* → **small number of modules** • *Early* → **shift-left** |
| **Test Activities** | Plan (**objectives**) → Analysis (**WHAT / test conditions**) → Design (**HOW / test cases**) → Impl (**testware/scripts**) → Exec (**run & compare**) → Completion (**lessons learned / archive**) |
| **Whole Team Approach** | **Anyone with skills**, **shared responsibility for quality** *(KHÔNG dùng khi cần độc lập cao như safety-critical)* |
| **TDD / ATDD / BDD** | **TDD**: unit test trước → code → refactor • **ATDD**: từ acceptance criteria • **BDD**: **Given / When / Then** |
| **Shift-Left & DevOps** | Shift-Left = test **sớm hơn** • DevOps = **fast feedback / CI/CD**, rủi ro **maintain pipeline** *(manual KHÔNG mất)* |
| **Confirmation vs Regression** | **Confirmation** = check **lỗi đã fix chưa**; **Regression** = check **side effects (tác dụng phụ)** |
| **Maintenance Testing** | Trigger: **modification / migration / retirement** (archiving, restore). Luôn đi kèm **Impact Analysis** |
| **Static vs Dynamic** | **Static** = **không chạy code** (tìm trực tiếp **defects**, rẻ/sớm); **Dynamic** = chạy code (tìm **failures**) |
| **4 Review Types** | **Informal** (buddy) • **Walkthrough** (**led by author**) • **Technical** (experts) • **Inspection** (**most formal**, checklist, metrics, Author ≠ Moderator) |
| **Review Roles** | **Author** (viết & fix) • **Moderator** (điều phối, ≠ Author) • **Scribe** (ghi biên bản) • **Manager** (nguồn lực) |
| **Review Techniques** | Ad hoc • Checklist-based • Scenario • **Perspective-based (PBR)** (**hiệu quả nhất**) |
| **Black / White / Experience** | **Black-box** = specification/req • **White-box** = code/structure • **Experience** = intuition/knowledge |
| **Experience-based** | **Error guessing** (fault attack) • **Exploratory** (đồng thời + **test charter / session-based**) • **Checklist** (**list**, cập nhật định kỳ) |
| **3 C's & INVEST** | **Card, Conversation, Confirmation** (Confirmation = **Acceptance Criteria**) |
| **Entry vs Exit Criteria** | **Entry (DoR)** = điều kiện **BẮT ĐẦU** (env, data); **Exit (DoD)** = điều kiện **KẾT THÚC** (coverage, defect density, budget) |
| **Estimation** | *Metrics*: **Ratios, Extrapolation** • *Expert*: **Wideband Delphi, Planning Poker** (**consensus**) • **Three-Point** |
| **Test Pyramid & Quadrants** | Đáy nhiều **Unit** (nhanh/rẻ) → API → đỉnh ít UI/E2E • Q1 Unit, Q2 Functional, Q3 Exploratory, Q4 Perf/Sec |
| **Product vs Project Risk** | **Product** = chất lượng PM (crash, sai logic, chậm); **Project** = quản lý (trễ tiến độ, thiếu người, môi trường). **Risk = Likelihood × Impact** |
| **Configuration Management** | **Version control**, **uniquely identified**, **baseline**, **reproducibility** |
| **Defect Report** | **Expected vs actual**, **steps to reproduce**, **software version**, severity & priority |
| **Test Tools & Pilot Project** | **Pilot project** = đánh giá **fit with existing processes** • Automation rủi ro: **unrealistic expectations, maintenance, vendor support** |
"""


def short_text(s, limit=115):
    s = re.sub(r"\s+", " ", s or "").strip()
    if len(s) <= limit:
        return s
    return s[: limit - 1].rstrip() + "…"


def build_documents():
    with open(DATA_PATH, encoding="utf-8") as f:
        all_q = json.load(f)

    # Exclude the 6 exact duplicates so Thắng only studies 604 unique questions (with note on 565 core vs 45 bonus)
    unique_qs = [q for q in all_q if not q.get("is_duplicate")]

    # Group by chapter -> sort by LO then exam_id
    by_chapter = {ch: [] for ch in range(1, 7)}
    for q in unique_qs:
        ch = q.get("chapter") or 1
        by_chapter[ch].append(q)

    for ch in by_chapter:
        by_chapter[ch].sort(key=lambda q: (q.get("lo") or "FL-9", q["exam_id"], q["id"]))

    # =========================================================================
    # 1. GENERATE MARKDOWN HANDBOOK
    # =========================================================================
    md_lines = [
        "# ⚡ BÍ KÍP ÔN THI CẤP TỐC ISTQB CTFL v4.0 — CHỐT ĐÁP ÁN 1 DÒNG CHO TẤT CẢ 604 CÂU ĐỘC LẬP",
        "",
        "> **Tài liệu tối ưu học thuộc nhanh** được tổng hợp tự động từ toàn bộ 16 bộ đề PDF (565 câu chuẩn thầy đưa + 45 câu bổ sung v4.0, đã lọc bỏ 6 câu trùng lặp).",
        "> **Cách dùng siêu tốc:** Học thuộc **Phần 1 (10 phút)** để nắm bản chất 80% đề → Lướt **Phần 2** theo từng chương: chỉ cần nhớ cặp **`[Keyword Đề]` → `[Keyword Đáp Án]`** (đã kiểm duyệt 99.8% không xung đột trên cả 610 câu)!",
        "",
        CORE_CHEAT_MD,
        "",
        "---",
        "",
        "## PHẦN 2: BẢNG CHỐT ĐÁP ÁN 1 DÒNG CHO TOÀN BỘ 604 CÂU (GOM THEO 6 CHƯƠNG)",
        "",
    ]

    for ch in range(1, 7):
        qs = by_chapter[ch]
        md_lines.append(f"### {CHAPTER_TITLES[ch]} ({len(qs)} câu)")
        md_lines.append("")
        md_lines.append("| # | Nguồn / LO | Đề hỏi (Keyword + Tóm tắt) | Chốt Đáp án (Keyword 100% độc nhất → Nghĩa ngắn) |")
        md_lines.append("| :-: | :--- | :--- | :--- |")
        for idx, q in enumerate(qs, 1):
            src = f"{EXAM_SHORT.get(q['exam_id'], q['exam_id'])} • {q['q_num'].replace('Question ', 'Q').replace('Câu bổ sung ', 'BS')}"
            if q.get("lo"):
                src += f" (`{q['lo']}`)"
            if q.get("images"):
                src += " 📊"
            skw = " + ".join(f"**`{k}`**" for k in q.get("kw_stem", []))
            akw = " & ".join(f"**`{k}`**" for k in q.get("kw_answer", []))
            stem_short = short_text(q.get("stem_vi") or q["stem"], 95)
            corr_opts_vi = " | ".join(
                f"**{o['key'].upper()}**: {short_text(o.get('text_vi') or o['text'], 85)}"
                for o in q["options"]
                if o["key"] in q["correct"]
            )
            col_q = f"{skw}<br>_{stem_short}_"
            col_a = f"{akw}<br>{corr_opts_vi}"
            # Escape pipe chars for Markdown table
            col_q = col_q.replace("|", "\\|")
            col_a = col_a.replace("|", "\\|")
            md_lines.append(f"| {idx} | {src} | {col_q} | {col_a} |")
        md_lines.append("")

    with open(MD_OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(md_lines))

    # =========================================================================
    # 2. GENERATE PRINTABLE / MOBILE-FRIENDLY HTML HANDBOOK (Ctrl+P -> PDF)
    # =========================================================================
    sections_html = []
    for ch in range(1, 7):
        qs = by_chapter[ch]
        rows = []
        for idx, q in enumerate(qs, 1):
            src = f"{EXAM_SHORT.get(q['exam_id'], q['exam_id'])} · {q['q_num'].replace('Question ', 'Q').replace('Câu bổ sung ', 'BS')}"
            lo_badge = f"<span class='lo-tag'>{html.escape(q['lo'])}</span>" if q.get("lo") else ""
            fig_badge = " <span class='fig-tag' title='Câu có hình/bảng'>📊</span>" if q.get("images") else ""
            bonus_badge = " <span class='bs-tag'>BS</span>" if q.get("is_bonus") else ""

            skw_html = " + ".join(f"<span class='kw-s'>{html.escape(k)}</span>" for k in q.get("kw_stem", []))
            akw_html = " &amp; ".join(f"<span class='kw-a'>{html.escape(k)}</span>" for k in q.get("kw_answer", []))

            stem_vi = short_text(q.get("stem_vi") or q["stem"], 110)
            corr_vi = " / ".join(
                f"<strong>{o['key'].upper()})</strong> {html.escape(short_text(o.get('text_vi') or o['text'], 100))}"
                for o in q["options"]
                if o["key"] in q["correct"]
            )
            search_blob = html.escape(
                f"{src} {q.get('lo','')} {' '.join(q.get('kw_stem',[]))} {' '.join(q.get('kw_answer',[]))} {q['stem']} {q.get('stem_vi','')} {corr_vi}".lower()
            )
            rows.append(
                f"<tr class='q-row' data-ch='{ch}' data-bonus='{1 if q.get('is_bonus') else 0}' data-search=\"{search_blob}\">"
                f"<td class='col-idx mono'>{idx}</td>"
                f"<td class='col-src'><div class='src-main'>{html.escape(src)}{fig_badge}{bonus_badge}</div>{lo_badge}</td>"
                f"<td class='col-q'><div class='kw-line'>{skw_html}</div><div class='sub-vi'>{html.escape(stem_vi)}</div></td>"
                f"<td class='col-a'><div class='kw-line'>{akw_html}</div><div class='sub-vi ans-vi'>{corr_vi}</div></td>"
                f"</tr>"
            )
        sections_html.append(
            f"<section class='ch-section' data-ch='{ch}'>"
            f"<h2 class='ch-heading'>{html.escape(CHAPTER_TITLES[ch])} <span class='ch-cnt mono'>({len(qs)} câu)</span></h2>"
            f"<table class='hk-table'>"
            f"<thead><tr><th>#</th><th>Nguồn / LO</th><th>Đề hỏi (Keyword + Ý chính)</th><th>Chốt Đáp án (Keyword 100% + Nghĩa)</th></tr></thead>"
            f"<tbody>{''.join(rows)}</tbody>"
            f"</table>"
            f"</section>"
        )

    html_doc = f"""<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Bí Kíp Ôn Thi Cấp Tốc ISTQB CTFL v4.0 — 604 Câu Chốt Nhanh</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;600&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
  <style>
    :root {{
      --bg: #F7F6F2;
      --surface: #FFFFFF;
      --subtle: #F1EFE9;
      --text: #161615;
      --muted: #5A5955;
      --border: #E2DFD7;
      --brand: #C84B31;
      --green: #15803D;
      --green-bg: #F0FDF4;
      --green-bd: #86EFAC;
      --orange-bg: #FFF7ED;
      --orange-tx: #9A3412;
      --red: #B91C1C;
      --red-bg: #FEF2F2;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: 'Plus Jakarta Sans', -apple-system, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.5;
      padding: 24px 20px 60px;
    }}
    .mono {{ font-family: 'JetBrains Mono', monospace; }}
    .wrap {{ max-width: 1120px; margin: 0 auto; }}
    .hero {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 24px 28px;
      margin-bottom: 18px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 16px;
    }}
    .hero h1 {{ font-size: 20px; font-weight: 700; letter-spacing: -0.02em; }}
    .hero p {{ font-size: 13px; color: var(--muted); margin-top: 4px; }}
    .btn {{
      border: 1px solid var(--border);
      background: var(--surface);
      color: var(--text);
      padding: 8px 14px;
      border-radius: 8px;
      font-family: inherit;
      font-size: 12.5px;
      font-weight: 600;
      cursor: pointer;
    }}
    .btn.primary {{ background: #18181B; color: #fff; border-color: #18181B; }}
    .cheat-box {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 20px 24px;
      margin-bottom: 18px;
    }}
    .cheat-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
      gap: 12px;
      margin-top: 12px;
    }}
    .card-mini {{
      background: var(--subtle);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 12px 14px;
      font-size: 12.8px;
    }}
    .card-mini.trap {{ background: var(--red-bg); border-color: #FCA5A5; }}
    .card-mini h3 {{ font-size: 12.5px; text-transform: uppercase; letter-spacing: 0.04em; margin-bottom: 6px; }}
    .toolbar {{
      position: sticky;
      top: 0;
      z-index: 20;
      background: rgba(247, 246, 242, 0.94);
      backdrop-filter: blur(6px);
      padding: 10px 0;
      margin-bottom: 14px;
      display: flex;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;
      border-bottom: 1px solid var(--border);
    }}
    .search-in {{
      flex: 1;
      min-width: 220px;
      padding: 7px 12px;
      border: 1px solid var(--border);
      border-radius: 8px;
      font-family: inherit;
      font-size: 13px;
      background: var(--surface);
      outline: none;
    }}
    .chip {{
      border: 1px solid var(--border);
      background: var(--surface);
      padding: 5px 11px;
      border-radius: 99px;
      font-size: 12px;
      font-weight: 600;
      cursor: pointer;
      color: var(--muted);
    }}
    .chip.active {{ background: #18181B; color: #fff; border-color: #18181B; }}
    .ch-section {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 18px 20px;
      margin-bottom: 18px;
    }}
    .ch-heading {{
      font-size: 15.5px;
      font-weight: 700;
      margin-bottom: 12px;
      padding-bottom: 8px;
      border-bottom: 2px solid #18181B;
    }}
    .ch-cnt {{ font-size: 12.5px; color: var(--muted); font-weight: 500; }}
    .hk-table {{ width: 100%; border-collapse: collapse; font-size: 12.8px; }}
    .hk-table th {{
      text-align: left;
      font-size: 10.5px;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--muted);
      padding: 7px 8px;
      background: var(--subtle);
      border-bottom: 1px solid var(--border);
    }}
    .hk-table td {{
      padding: 8px;
      border-bottom: 1px solid var(--border);
      vertical-align: top;
    }}
    .col-idx {{ width: 34px; color: var(--muted); text-align: center; font-size: 11.5px; }}
    .col-src {{ width: 130px; font-size: 11.5px; }}
    .src-main {{ font-weight: 600; color: var(--text); }}
    .lo-tag {{
      display: inline-block;
      margin-top: 3px;
      font-family: 'JetBrains Mono', monospace;
      font-size: 10px;
      padding: 1px 5px;
      border-radius: 4px;
      background: var(--subtle);
      color: var(--muted);
    }}
    .bs-tag {{
      font-size: 9.5px;
      background: #FEF3C7;
      color: #92400E;
      padding: 1px 4px;
      border-radius: 3px;
      font-weight: 700;
    }}
    .col-q {{ width: 42%; }}
    .col-a {{ width: 42%; }}
    .kw-line {{ display: flex; flex-wrap: wrap; gap: 4px; align-items: center; margin-bottom: 4px; }}
    .kw-s {{
      background: var(--orange-bg);
      color: var(--orange-tx);
      font-weight: 700;
      padding: 1px 6px;
      border-radius: 4px;
      font-size: 12px;
      border: 1px solid #FDBA74;
    }}
    .kw-a {{
      background: var(--green-bg);
      color: var(--green);
      font-weight: 700;
      padding: 1px 6px;
      border-radius: 4px;
      font-size: 12px;
      border: 1px solid var(--green-bd);
    }}
    .sub-vi {{ font-size: 12px; color: var(--muted); line-height: 1.45; }}
    .ans-vi {{ color: #1F2937; }}
    .hide-vi .sub-vi {{ display: none; }}
    @media (max-width: 768px) {{
      body {{ padding: 12px 10px 48px; }}
      .hero {{ padding: 16px; gap: 12px; }}
      .hero h1 {{ font-size: 16.5px; }}
      .cheat-box {{ padding: 14px 16px; }}
      .ch-section {{ padding: 14px 12px; }}
      .toolbar {{ gap: 6px; padding: 8px 0; }}
      .hk-table thead {{ display: none; }}
      .hk-table, .hk-table tbody, .hk-table tr, .hk-table td {{ display: block; width: 100%; }}
      .hk-table tr {{
        background: var(--subtle);
        border: 1px solid var(--border);
        border-radius: 10px;
        padding: 10px 12px;
        margin-bottom: 10px;
      }}
      .hk-table td {{ padding: 3px 0; border: none; width: 100% !important; text-align: left !important; }}
      .col-idx {{ display: none !important; }}
      .col-src {{
        display: flex !important;
        align-items: center;
        justify-content: space-between;
        padding-bottom: 6px !important;
        margin-bottom: 6px;
        border-bottom: 1px dashed var(--border) !important;
      }}
      .col-a {{ margin-top: 6px; padding-top: 6px !important; border-top: 1px solid var(--border) !important; }}
    }}
    @media print {{
      body {{ background: #fff; padding: 0; font-size: 10.5px; }}
      .toolbar, .no-print {{ display: none !important; }}
      .hero, .cheat-box, .ch-section {{ border: none; padding: 6px 0; margin-bottom: 10px; }}
      .hk-table td, .hk-table th {{ padding: 4px 6px; }}
      tr {{ page-break-inside: avoid; }}
    }}
  </style>
</head>
<body>
  <div class="wrap">
    <div class="hero">
      <div>
        <h1>⚡ Bí Kíp Ôn Thi Cấp Tốc ISTQB CTFL v4.0 — Chốt Đáp Án 1 Dòng (604 Câu Độc Lập)</h1>
        <p>Gom toàn bộ 16 bộ đề PDF theo 6 Chương · Tích hợp cặp Keyword 99.8% không xung đột · Bấm <strong>In / Lưu PDF</strong> để mang đi học mọi lúc</p>
      </div>
      <div class="no-print" style="display:flex; gap:8px;">
        <button class="btn" id="toggleCompactBtn" onclick="toggleCompact()">⚡ Chế độ Siêu Gọn (Chỉ hiện Keyword)</button>
        <button class="btn primary" onclick="window.print()">🖨 In / Lưu thành PDF</button>
      </div>
    </div>

    <div class="cheat-box">
      <div style="font-size:14px; font-weight:700;">PHẦN 1 — CẨM NANG 10 PHÚT ĂN 80% ĐỀ (HỌC TRƯỚC KHI LƯỚT BẢNG)</div>
      <div class="cheat-grid">
        <div class="card-mini trap">
          <h3 style="color:var(--red);">🚨 Từ Khóa Bẫy (Thấy là gạch)</h3>
          <div><strong>100% SAI:</strong> <code>exhaustive</code>, <code>no defects</code>, <code>completely</code>, <code>obsolete</code></div>
          <div><strong>90–93% SAI:</strong> <code>always</code>, <code>never</code>, <code>only</code>, <code>restricted to</code></div>
          <div><strong>76–80% SAI:</strong> <code>guarantee</code>, <code>all possible</code></div>
        </div>
        <div class="card-mini">
          <h3>📐 4 Công Thức Tính Nhanh 3 Giây</h3>
          <div>• <strong>Three-Point:</strong> <code>E = (a + 4m + b)/6</code>, <code>SD = (b - a)/6</code></div>
          <div>• <strong>Decision Table:</strong> N điều kiện nhị phân ⇒ <code>2^N</code> cột</div>
          <div>• <strong>Coverage:</strong> <code>100% Branch ⇒ 100% Statement</code> (1 IF = 2 test)</div>
          <div>• <strong>BVA:</strong> 2-value = 2 điểm/biên; 3-value = 3 điểm/biên</div>
        </div>
        <div class="card-mini">
          <h3>🎯 Cặp Khái Niệm Hay Hỏi Nhất</h3>
          <div>• <strong>QA</strong> (process) vs <strong>QC</strong> (product) · <strong>Testing</strong> (find) vs <strong>Debugging</strong> (fix)</div>
          <div>• <strong>Confirmation</strong> (check fix) vs <strong>Regression</strong> (side effects)</div>
          <div>• <strong>Product Risk</strong> (lỗi PM) vs <strong>Project Risk</strong> (tiến độ/người)</div>
          <div>• <strong>3 C's:</strong> Card, Conversation, Confirmation (= Acceptance Criteria)</div>
        </div>
      </div>
    </div>

    <div class="toolbar no-print">
      <input type="text" class="search-in" id="searchIn" placeholder="Tìm nhanh từ khóa (VD: checklist, boundary, walkthrough, FL-4.2)..." oninput="applyFilter()" />
      <button class="chip active" onclick="setCh('all', this)">Tất cả (604)</button>
      <button class="chip" onclick="setCh('1', this)">Ch.1</button>
      <button class="chip" onclick="setCh('2', this)">Ch.2</button>
      <button class="chip" onclick="setCh('3', this)">Ch.3</button>
      <button class="chip" onclick="setCh('4', this)">Ch.4</button>
      <button class="chip" onclick="setCh('5', this)">Ch.5</button>
      <button class="chip" onclick="setCh('6', this)">Ch.6</button>
      <label style="font-size:12px; display:flex; align-items:center; gap:5px; margin-left:4px; cursor:pointer;">
        <input type="checkbox" id="coreOnlyChk" onchange="applyFilter()" /> Chỉ 565 câu chính
      </label>
    </div>

    {''.join(sections_html)}
  </div>

  <script>
    let activeCh = 'all';
    function setCh(ch, btn) {{
      activeCh = ch;
      document.querySelectorAll('.toolbar .chip').forEach(b => b.classList.remove('active'));
      if (btn) btn.classList.add('active');
      applyFilter();
    }}
    function toggleCompact() {{
      document.body.classList.toggle('hide-vi');
      const isCompact = document.body.classList.contains('hide-vi');
      document.getElementById('toggleCompactBtn').textContent = isCompact
        ? '📖 Hiện đầy đủ nghĩa TV'
        : '⚡ Chế độ Siêu Gọn (Chỉ hiện Keyword)';
    }}
    function applyFilter() {{
      const q = document.getElementById('searchIn').value.toLowerCase().trim();
      const coreOnly = document.getElementById('coreOnlyChk').checked;
      document.querySelectorAll('.ch-section').forEach(sec => {{
        const ch = sec.dataset.ch;
        let visibleRows = 0;
        sec.querySelectorAll('.q-row').forEach(tr => {{
          const matchCh = (activeCh === 'all' || ch === activeCh);
          const matchCore = (!coreOnly || tr.dataset.bonus === '0');
          const matchQ = (!q || tr.dataset.search.includes(q));
          const show = matchCh && matchCore && matchQ;
          tr.style.display = show ? '' : 'none';
          if (show) visibleRows++;
        }});
        sec.style.display = visibleRows > 0 ? '' : 'none';
      }});
    }}
  </script>
</body>
</html>"""

    with open(HTML_OUT, "w", encoding="utf-8") as f:
        f.write(html_doc)

    print(f"Created Markdown handbook: {MD_OUT} ({len(unique_qs)} unique questions)")
    print(f"Created Printable HTML/PDF handbook: {HTML_OUT}")


if __name__ == "__main__":
    build_documents()
