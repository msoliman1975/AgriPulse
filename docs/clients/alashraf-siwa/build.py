"""Build the Al-Ashraf Farm (Siwa) olive analysis questionnaire. Usage: python3 build.py OUT.html"""
import html, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from questions import SECTIONS, VAR
e = lambda s: html.escape(str(s), quote=True)

def field(fid, typ):
    if typ == "t": return f'<input type="text" id="{fid}" data-k="{fid}">'
    if typ == "a": return f'<textarea id="{fid}" data-k="{fid}" rows="2"></textarea>'
    if typ == "d": return f'<input type="date" id="{fid}" data-k="{fid}">'
    if typ.startswith("n:"): return f'<span class="nu"><input type="number" inputmode="decimal" id="{fid}" data-k="{fid}"><span>{e(typ[2:])}</span></span>'
    if typ == "y": typ = "r:نعم|لا|غير متأكد"
    if typ[:2] in ("r:", "c:"):
        kind = "radio" if typ[0] == "r" else "checkbox"
        opts = typ[2:].split("|")
        return '<div class="ch">' + "".join(
            f'<label><input type="{kind}" name="{fid}" id="{fid}-{i}" data-k="{fid}-{i}" value="{e(o)}"><span>{e(o)}</span></label>' for i, o in enumerate(opts)) + "</div>"
    raise ValueError(typ)

def grid(sid, heads, nrows, first=None, kinds=None):
    th = "".join(f"<th>{e(h)}</th>" for h in heads)
    rows = []
    for r in range(nrows):
        tds = []
        for c, h in enumerate(heads):
            fid = f"{sid}-r{r}-c{c}"
            if c == 0 and first:
                tds.append(f'<th scope="row">{e(first[r])}</th>')
            elif kinds and kinds.get(c):
                opts = "".join(f"<option>{e(o)}</option>" for o in [""] + kinds[c].split("|"))
                tds.append(f'<td data-l="{e(h)}"><select id="{fid}" data-k="{fid}" aria-label="{e(h)}">{opts}</select></td>')
            else:
                tds.append(f'<td data-l="{e(h)}"><input type="text" id="{fid}" data-k="{fid}" aria-label="{e(h)}"></td>')
        rows.append("<tr>" + "".join(tds) + "</tr>")
    return f'<div class="scroll"><table class="grid stack"><thead><tr>{th}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'

def qlist(sid, qs, start=1):
    out = []
    for i, (q, why, typ) in enumerate(qs, start):
        fid = f"{sid}-q{i}"
        out.append(f'<li class="q"><div class="qh"><span class="qn">{i}</span><label class="qt" for="{fid}">{e(q)}</label></div>'
                   f'<p class="why"><b>لماذا نسأل:</b> {e(why)}</p>{field(fid, typ)}</li>')
    return '<ol class="qs">' + "".join(out) + "</ol>"

def special(sid, kind):
    if kind == "BLOCKS":
        return ('<p class="hint">سطر لكل قطعة. فئة الحجم: صغيرة أقل من 4 سنوات، متوسطة 4–10 سنوات، كبيرة أكثر من 10 سنوات.</p>'
                + grid(sid, ["رقم/اسم القطعة", "المساحة (فدان)", "الصنف", "سنة الزراعة", "المسافات (م × م)", "عدد الأشجار", "الإكثار", "نظام الري", "ملوحة ماء الري (dS/m)", "ارتفاع وقطر التاج (م)", "حمل هذا العام", "ملاحظات"], 10,
                       kinds={2: VAR, 6: "عقل|تطعيم|بذرة", 7: "تنقيط|تنقيط تحت سطحي|فقاعات|رشاشات|غمر", 10: "غزير|متوسط|ضعيف|لا يثمر بعد"})
                + qlist(sid, [("هل توجد أشجار ميتة أو فاقدة أو ضعيفة؟ نسبتها وأماكنها", "مقارنتها بالبقع الضعيفة في صور الأقمار الصناعية", "a"),
                              ("هل توجد قطع مزروعة حديثًا أو مخطط زراعتها؟", "متابعة الشتلات حتى بداية الإثمار", "a")]))
    if kind == "PHENO":
        heads = ["الصنف", "تفتح البراعم", "بداية التزهير (25%)", "التزهير الكامل (50%)", "نهاية التزهير", "تصلب النواة", "بداية التلون", "بداية الحصاد", "نهاية الحصاد"]
        return ('<p class="hint">اكتب الشهر والأسبوع تقريبًا (مثال: منتصف مارس). في وادي الفارغ امتد التزهير الكامل من 22 مارس إلى 7 مايو حسب الصنف والسنة.</p>'
                + grid(sid, heads, 8)
                + qlist(sid, [("هل تُسجل مواعيد الأطوار سنويًا؟", "تاريخ التزهير الكامل مرجع حساب موعد الحصاد (166–224 يومًا حسب الصنف)", "r:نعم بانتظام|أحيانًا|لا"),
                              ("هل يختلف موعد التزهير بين السنوات؟ بكم تقريبًا؟", "الفرق بين سنتين في الموقع نفسه بلغ 2–5 أسابيع في دراسة مصرية", "a"),
                              ("هل يُقاس العقد (عدد الثمار على الفرع) بعد التزهير؟", "قياس العقد بعد 21 و60 يومًا من التزهير الكامل", "y"),
                              ("كم يومًا من التزهير الكامل حتى الحصاد في كل صنف؟", "ضبط توقع موعد الحصاد لأصناف سيوة", "a")]))
    if kind == "PEST":
        pests = ["ذبابة ثمار الزيتون", "فراشة الزيتون", "دودة الياسمين", "بسيلا الزيتون (الحشرة القطنية)", "الحشرات القشرية", "حفار ساق التفاح", "خنفساء القلف", "الأكاروسات", "النيماتودا", "عين الطاووس", "السل البكتيري", "الذبول الفيرتيسيليومي", "أعفان الجذور", "أخرى"]
        return (grid(sid, ["الآفة / المرض", "موجودة؟", "الشدة", "الشهور التي تظهر فيها", "طريقة الرصد (مصائد، فحص)", "المكافحة والمنتج المستخدم", "نسبة الضرر أو الفقد"], len(pests), first=pests,
                     kinds={1: "نعم|لا|غير متأكد", 2: "منخفضة|متوسطة|عالية"})
                + qlist(sid, [("عدد مصائد ذبابة الزيتون ونوعها ومكانها ومعدل فحصها", "حدود الضرر الاقتصادي تُحسب بعدد الإناث في المصيدة أسبوعيًا", "a"),
                              ("هل يُرش الكاولين؟ من أي شهر وكل كم يومًا؟", "غشاء الكاولين يخفض قراءة NDVI فلا تُقرأ كإجهاد", "a"),
                              ("هل تُجمع الثمار المتساقطة بعد الحصاد؟", "الذبابة تقضي الشتاء في الثمار المتساقطة والتربة", "y"),
                              ("هل ظهر جفاف مفاجئ لأفرع أو أشجار كاملة؟ متى وأين؟", "علامة محتملة للذبول الفيرتيسيليومي", "a"),
                              ("من يحدد موعد الرش ونوع المبيد؟", "توجيه التنبيهات للشخص المناسب", "t")]))
    if kind == "HARVEST":
        years = ["2021", "2022", "2023", "2024", "2025"]
        return (grid(sid, ["الموسم", "الصنف / القطعة", "المحصول (طن/فدان)", "تاريخ بداية الجني", "تاريخ نهاية الجني", "نسبة الزيت %", "سنة حمل غزير أم ضعيف؟", "ملاحظات"], 5, first=years,
                     kinds={6: "غزير|متوسط|ضعيف"})
                + qlist(sid, [("طريقة الجني", "الضرب يضر الأفرع ويخفض الجودة", "c:يدوي|هزازات|أمشاط|عصي"),
                              ("كيف يُحدد موعد الجني لكل صنف؟", "استخدام مؤشر النضج (لون 100 ثمرة) يحسن القرار", "c:لون الثمرة|مؤشر النضج|طلب المشتري|خبرة|موعد ثابت"),
                              ("متوسط المحصول للشجرة لكل صنف وعمر", "مقارنة الأداء مع الأبحاث المصرية", "a"),
                              ("نسبة الفقد في الحصاد والنقل (تساقط، كدمات، تأخير)", "مصدر ربح يمكن استرجاعه", "a")]))
    if kind == "DOCS":
        items = ["ملف حدود المزرعة والقطع (KML أو خريطة)", "تحليل مياه لكل بئر", "تحليل تربة لكل قطعة", "آخر تحليل أوراق", "سجل المحصول لآخر 5 مواسم", "سجلات الري", "سجلات التسميد والرش", "الشهادة العضوية وقائمة المدخلات", "سجلات الطقس إن وجدت", "صور للأشجار والمشكلات الحالية"]
        lis = "".join(f'<li><label><input type="checkbox" id="{sid}-d{i}" data-k="{sid}-d{i}"><span>{e(x)}</span></label>'
                      f'<input type="text" id="{sid}-dn{i}" data-k="{sid}-dn{i}" placeholder="المسؤول وموعد التسليم" aria-label="المسؤول وموعد التسليم"></li>' for i, x in enumerate(items))
        return f'<ul class="docs">{lis}</ul>'
    if kind == "NEXT":
        return grid(sid, ["الإجراء", "المسؤول", "الموعد"], 6)

def section_html(n, sid, title, intro, body):
    inner = qlist(sid, body) if isinstance(body, list) else special(sid, body)
    return f'<section id="{sid}" data-sec="{sid}"><h2><span class="sn">{n}</span>{e(title)}</h2><p class="intro">{e(intro)}</p>{inner}</section>'

def main(out):
    secs = "".join(section_html(i, sid, t, intro, body) for i, (sid, t, intro, body) in enumerate(SECTIONS, 1))
    toc = "".join(f'<li><a href="#{sid}"><span class="sn">{i}</span><span class="tt">{e(t)}</span><span class="cnt" data-cnt="{sid}">0</span></a></li>' for i, (sid, t, _, _) in enumerate(SECTIONS, 1))
    nq = sum(len(b) for _, _, _, b in SECTIONS if isinstance(b, list))
    tpl = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "template.html"), encoding="utf-8").read()
    page = tpl.replace("{{TOC}}", toc).replace("{{SECTIONS}}", secs).replace("{{NSEC}}", str(len(SECTIONS))).replace("{{NQ}}", str(nq))
    open(out, "w", encoding="utf-8").write(page)
    print(f"written {out}: {len(page)} chars, {len(SECTIONS)} sections, {nq} listed questions + tables")

if __name__ == "__main__":
    main(sys.argv[1])
