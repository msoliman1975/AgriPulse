"""Build the bilingual Olive Index & Phenology Calendar (AgriPulse indices x olive phenology).

Usage: python3 idx_build.py OUTPUT.html
Reuses the manual's style, script and source list; references are numbered by first citation.
"""
import html
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sources import SOURCES as MANUAL_SOURCES  # noqa: E402
from idx_sources import IDX_SOURCES  # noqa: E402
import idx_content  # noqa: E402

SOURCES = {**MANUAL_SOURCES, **IDX_SOURCES}
B = idx_content.B
VERSION = "1.2"
DATE = {"ar": "ديسمبر 2026", "en": "December 2026"}

CSS = open(os.path.join(HERE, "style.css"), encoding="utf-8").read()
CSS = (CSS.replace("--palm:#2A6440", "--palm:#4F6B22").replace("--palm-soft:#E3EEE4", "--palm-soft:#E8EEDB")
          .replace("--date:#8A5526", "--date:#8A6A0E").replace("--date-soft:#F3E7D8", "--date-soft:#F5EDD3")
          .replace("--palm:#7DC393", "--palm:#A9C46E").replace("--palm-soft:#1F3226", "--palm-soft:#27311A")
          .replace("--date:#E0A868", "--date:#D9B54A").replace("--date-soft:#33271B", "--date-soft:#332B14"))
CSS += """
:root{--ph0:#E9E4D6;--ph1:#E6EFD8;--ph2:#F4E9F2;--ph3:#D8EBD7;--ph4:#C9E3C9;--ph5:#F0E2B8;--ph6:#EDCFA4;--ph7:#E3B98C;--ph8:#E4E0D4;--up:#DCEFE0;--dn:#F5DCD4;--fl:#EEF0EA}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--ph0:#2B2A24;--ph1:#26301F;--ph2:#33263A;--ph3:#21321F;--ph4:#1D3620;--ph5:#3A331B;--ph6:#3D2E1C;--ph7:#45301E;--ph8:#2A2924;--up:#1F3A27;--dn:#43231D;--fl:#232A24}}
:root[data-theme="dark"]{--ph0:#2B2A24;--ph1:#26301F;--ph2:#33263A;--ph3:#21321F;--ph4:#1D3620;--ph5:#3A331B;--ph6:#3D2E1C;--ph7:#45301E;--ph8:#2A2924;--up:#1F3A27;--dn:#43231D;--fl:#232A24}
table.mx{min-width:1180px;table-layout:fixed;font-size:13px}
table.mx thead th:first-child{width:190px}table.mx thead th:nth-last-child(2){width:96px}table.mx thead th:last-child{width:104px}
table.mx th.rh{text-align:start;background:var(--surface);color:var(--ink);font-weight:600;font-size:13px;white-space:normal;overflow-wrap:anywhere}
table.mx td{text-align:center;padding:6px 4px;border-inline-start:1px solid var(--line);line-height:1.4}
table.mx td.k-ph0{background:var(--ph0)}table.mx td.k-ph1{background:var(--ph1)}table.mx td.k-ph2{background:var(--ph2)}table.mx td.k-ph3{background:var(--ph3)}
table.mx td.k-ph4{background:var(--ph4)}table.mx td.k-ph5{background:var(--ph5)}table.mx td.k-ph6{background:var(--ph6)}table.mx td.k-ph7{background:var(--ph7)}table.mx td.k-ph8{background:var(--ph8)}
table.mx td.up{background:var(--up)}table.mx td.dn{background:var(--dn)}table.mx td.fl{background:var(--fl)}
table.mx .rm{display:block;margin-top:3px;font-weight:400}
.num{direction:ltr;unicode-bidi:isolate;display:inline-block;font-variant-numeric:tabular-nums;white-space:nowrap}
table.bands td{text-align:center}table.bands td:first-child,table.bands td:nth-child(2){text-align:start}
table.bands td.na{color:var(--muted);background:var(--bg)}
"""
JS = open(os.path.join(HERE, "script.js"), encoding="utf-8").read().replace("medjool-lang", "olive-idx-lang")

ORDER = []
def _note(keys):
    for k in keys:
        if k not in SOURCES:
            raise KeyError(f"unknown source key: {k}")
        if k not in ORDER:
            ORDER.append(k)
for b in B:
    if b[0] == "facts":
        for r in b[1]: _note(r[2])
    elif b[0] in ("table", "matrix"):
        for r in b[3]: _note(r[-2])
NUM = {k: i + 1 for i, k in enumerate(ORDER)}

import re as _re
_AR = _re.compile(r"[\u0600-\u06FF]")
def e(s):
    t = html.escape(str(s), quote=True)
    return t.replace("\u2066", '<span dir="ltr" class="num">').replace("\u2069", "</span>")
def td_dir(v):
    return "" if _AR.search(str(v)) else ' dir="ltr"'

L = {
 "ar": dict(conf={"H": "عالية", "M": "متوسطة", "L": "منخفضة", "I": "استنتاج خبير"}, no="م", info="المعلومة", src="المصدر", cf="درجة الثقة",
            toc="جدول المحتويات", refs_h="14. المراجع (مع الروابط التشعبية)", none="—"),
 "en": dict(conf={"H": "High", "M": "Medium", "L": "Low", "I": "Expert inference"}, no="No.", info="Information", src="Source", cf="Confidence",
            toc="Table of Contents", refs_h="14. References (with hyperlinks)", none="—"),
}

def badge(lang, c):
    return f'<span class="conf conf-{c}">{L[lang]["conf"][c]}</span>'

def cites(lang, keys):
    if not keys:
        return L[lang]["none"]
    return " ".join(f'<a class="cite" href="{e(SOURCES[k][1])}" target="_blank" rel="noopener" title="{e(SOURCES[k][0])}">[{NUM[k]}]</a>' for k in keys)

def cell(v):
    """'@X' renders a badge; strings that look numeric get the LTR number wrapper."""
    return v

def render(lang):
    T = L[lang]; idx = 0 if lang == "ar" else 1
    toc, body, open_sec = [], [], False
    for b in B:
        k = b[0]
        if k == "h2":
            if open_sec: body.append("</section>")
            body.append(f'<section><h2 id="{lang}-{b[1]}">{e(b[2 + idx])}</h2>'); open_sec = True
            toc.append(f'<li class="l1"><a href="#{lang}-{b[1]}">{e(b[2 + idx])}</a></li>')
        elif k == "h3":
            body.append(f'<h3 id="{lang}-{b[1]}">{e(b[2 + idx])}</h3>')
            toc.append(f'<li class="l2"><a href="#{lang}-{b[1]}">{e(b[2 + idx])}</a></li>')
        elif k == "p":
            body.append(f"<p>{e(b[1 + idx])}</p>")
        elif k == "note":
            body.append(f'<p class="note">{e(b[1 + idx])}</p>')
        elif k == "facts":
            rows = "".join(f'<tr><td class="n">{i}</td><td>{e(r[idx])}</td><td class="c">{cites(lang, r[2])}</td><td class="c">{badge(lang, r[3])}</td></tr>'
                           for i, r in enumerate(b[1], 1))
            body.append(f'<div class="tw"><table class="facts"><thead><tr><th class="n">{T["no"]}</th><th>{T["info"]}</th><th>{T["src"]}</th><th>{T["cf"]}</th></tr></thead><tbody>{rows}</tbody></table></div>')
        elif k == "table":
            hdr, rows, cls = b[1 + idx], b[3], (b[4] if len(b) > 4 else "grid")
            has_src = any(r[2] or r[3] for r in rows)
            th = "".join(f"<th>{e(h)}</th>" for h in hdr) + (f'<th>{T["src"]}</th><th>{T["cf"]}</th>' if has_src else "")
            trs = []
            for car, cen, refs, c in rows:
                cells = ""
                for v in (car if lang == "ar" else cen):
                    v = str(v)
                    if v.startswith("@") and len(v) == 2:
                        cells += f'<td class="c">{badge(lang, v[1])}</td>'
                    elif v == "n/a":
                        cells += f'<td class="na">{"غير متاح" if lang == "ar" else "not available"}</td>'
                    else:
                        cells += f"<td{td_dir(v)}>{e(v)}</td>"
                if has_src:
                    cells += f'<td class="c">{cites(lang, refs)}</td><td class="c">{badge(lang, c) if c else T["none"]}</td>'
                trs.append(f"<tr>{cells}</tr>")
            body.append(f'<div class="tw"><table class="grid {cls}"><thead><tr>{th}</tr></thead><tbody>{"".join(trs)}</tbody></table></div>')
        elif k == "matrix":
            # ("matrix", head_ar, head_en, rows); row = (label_ar, label_en, cells, keys, conf); cell = (ar, en, cls, span)
            hdr, rows = b[1 + idx], b[3]
            th = "".join(f"<th>{e(h)}</th>" for h in hdr) + f'<th>{T["src"]}</th><th>{T["cf"]}</th>'
            trs = []
            for la, le, cells, keys, c in rows:
                tds = "".join(f'<td class="{cl}"{f" colspan={sp}" if sp > 1 else ""}{td_dir(ca if lang == "ar" else ce)}>{e(ca if lang == "ar" else ce)}</td>' for ca, ce, cl, sp in cells)
                trs.append(f'<tr><th class="rh" scope="row">{e(la if lang == "ar" else le)}</th>{tds}<td class="c">{cites(lang, keys)}</td><td class="c">{badge(lang, c) if c else T["none"]}</td></tr>')
            body.append(f'<div class="tw"><table class="grid mx"><thead><tr>{th}</tr></thead><tbody>{"".join(trs)}</tbody></table></div>')
        elif k == "gaps":
            body.append('<ol class="gaps">' + "".join(f"<li>{e(g[idx])}</li>" for g in b[1]) + "</ol>")
    if open_sec: body.append("</section>")
    toc.append(f'<li class="l1"><a href="#{lang}-refs">{T["refs_h"]}</a></li>')
    refs = "".join(f'<li id="{lang}-ref{NUM[k]}"><span class="rn">[{NUM[k]}]</span><span>{e(SOURCES[k][0])}<br><a href="{e(SOURCES[k][1])}" target="_blank" rel="noopener">{e(SOURCES[k][1])}</a></span></li>' for k in ORDER)
    body.append(f'<section><h2 id="{lang}-refs">{T["refs_h"]}</h2><ol class="refs" dir="ltr">{refs}</ol></section>')
    return toc, body

HERO = {
 "ar": (f"مرجع AgriPulse · الإصدار {VERSION} · {DATE['ar']}", "المؤشرات وأطوار فينولوجيا الزيتون",
        "العلاقة بين كل مؤشرات AgriPulse الزراعية والجوية وأطوار نمو الزيتون في مصر: نطاقات المؤشرات بدقة 10 م و3 م لكل حجم شجرة، والتقويم على مدار 12 شهرًا لكل الأصناف",
        [("المحصول", "زيتون (Olea europaea) — زيت، مائدة أخضر، مائدة أسود"), ("المؤشرات", "13 مؤشرًا من الأقمار الصناعية + 12 مؤشرًا جويًا"),
         ("الدقة المكانية", "10 م (Sentinel-2) · 3 م (PlanetScope) · 30 م حراري (لاندسات)"), ("المصادر", f"{len(ORDER)} مرجعًا مع روابط")], "درجة الثقة:"),
 "en": (f"AgriPulse reference · Version {VERSION} · {DATE['en']}", "Indices and Olive Phenology Stages",
        "How every AgriPulse agricultural and weather index relates to olive growth stages in Egypt: index bands at 10 m and 3 m for each tree size, and the 12-month calendar for all varieties",
        [("Crop", "Olive (Olea europaea) — oil, green table, black table"), ("Indices", "13 satellite indices + 12 weather indices"),
         ("Resolution", "10 m (Sentinel-2) · 3 m (PlanetScope) · 30 m thermal (Landsat)"), ("Sources", f"{len(ORDER)} linked references")], "Confidence:"),
}

def main(out):
    parts = []
    for lang in ("ar", "en"):
        eyebrow, h1, sub, fr, leg = HERO[lang]
        toc, body = render(lang)
        facts_row = "".join(f"<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>" for a, b in fr)
        legend = " ".join(badge(lang, c) for c in "HMLI")
        attrs = 'lang="ar" dir="rtl" data-lang="ar"' if lang == "ar" else 'lang="en" dir="ltr" data-lang="en" hidden'
        parts.append(f'<div class="lang" {attrs}><header class="hero"><p class="eyebrow">{e(eyebrow)}</p><h1>{e(h1)}</h1><p class="sub">{e(sub)}</p>'
                     f'<dl class="facts-row">{facts_row}</dl><p class="legend">{leg} {legend}</p></header>'
                     f'<div class="layout"><nav class="toc" aria-label="{L[lang]["toc"]}"><details open><summary>{L[lang]["toc"]}</summary><ol>{"".join(toc)}</ol></details></nav>'
                     f'<main>{"".join(body)}</main></div></div>')
    page = ('<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>Indices and Olive Phenology Stages</title><meta name="claude:search" content="Bilingual Arabic and English reference linking satellite and weather indices to olive growth stages. Tables give expected index bands for small, medium and large trees at 10 m and 3 m resolution, and colour-coded 12-month calendars by variety, index and weather threshold, with sources and confidence badges. Also called an olive remote-sensing phenology calendar or index band guide.">'
            '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
            '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;500;600&family=Readex+Pro:wght@500;600;700&display=swap">'
            f'<style>{CSS}</style></head><body>'
            '<div class="bar"><span class="brand">المؤشرات وأطوار فينولوجيا الزيتون · Indices and Olive Phenology Stages</span><div class="switch" role="group" aria-label="Language / اللغة">'
            '<button type="button" id="btn-ar" data-l="ar" aria-pressed="true">العربية</button><button type="button" id="btn-en" data-l="en" aria-pressed="false">English</button></div></div>'
            + "".join(parts) + f"<script>{JS}</script></body></html>")
    with open(out, "w", encoding="utf-8") as f:
        f.write(page)
    print(f"written {out}: {len(page)} chars, {len(ORDER)} references cited")

if __name__ == "__main__":
    main(sys.argv[1])
