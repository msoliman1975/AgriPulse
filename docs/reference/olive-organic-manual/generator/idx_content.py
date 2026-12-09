"""Content of the Olive Index & Phenology Calendar.

Confidence: H/M/L as in the manual, plus I = expert inference (allowed and labelled, as in the
Medjool calendar). Bands are calculated with the two-end-member mixing equation, with the
arithmetic exposed in the tables.
"""
B = []
def h2(i, ar, en): B.append(("h2", i, ar, en))
def h3(i, ar, en): B.append(("h3", i, ar, en))
def p(ar, en): B.append(("p", ar, en))
def note(ar, en): B.append(("note", ar, en))
def facts(rows): B.append(("facts", rows))
def table(har, hen, rows, cls="grid"): B.append(("table", har, hen, rows, cls))
def matrix(har, hen, rows): B.append(("matrix", har, hen, rows))
def gaps(items): B.append(("gaps", items))

MON_AR = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]
MON_EN = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
MHEAD_AR = ["الشهر"] + MON_AR
MHEAD_EN = ["Month"] + MON_EN

PH = [  # nine operating phases of the manual (index 0-8)
 ("1 · السكون والتقليم", "1 · Rest and pruning"),
 ("2 · تفتح البراعم", "2 · Bud break"),
 ("3 · التزهير", "3 · Flowering"),
 ("4 · العقد", "4 · Fruit set"),
 ("5 · تصلّب النواة", "5 · Pit hardening"),
 ("6 · نمو الثمرة والزيت", "6 · Fruit growth and oil"),
 ("7 · النضج", "7 · Maturation"),
 ("8 · الحصاد", "8 · Harvest"),
 ("9 · ما بعد الحصاد", "9 · Post-harvest"),
]

def ph_cells(seq):
    """seq: list of 12 phase indexes -> merged matrix cells."""
    out, i = [], 0
    while i < 12:
        j = i
        while j + 1 < 12 and seq[j + 1] == seq[i]:
            j += 1
        a, en = PH[seq[i]]
        out.append((a, en, f"k-ph{seq[i]}", j - i + 1))
        i = j + 1
    return out

def m(vals, cls=None):
    """12 plain cells; vals = list of (ar, en) or str."""
    out = []
    for k, v in enumerate(vals):
        ar, en = (v, v) if isinstance(v, str) else v
        c = cls[k] if cls else ""
        out.append((ar, en, c, 1))
    return out

UP, DN, FL = ("↗ يرتفع", "↗ rising"), ("↘ ينخفض", "↘ falling"), ("→ ثابت", "→ flat")
def trend(seq):
    """seq of 'u','d','f' -> cells with colours."""
    mp = {"u": (UP, "up"), "d": (DN, "dn"), "f": (FL, "fl")}
    return [(mp[s][0][0], mp[s][0][1], mp[s][1], 1) for s in seq]

# ===================================================================== 1
h2("s1", "1. النطاق وأهم النتائج", "1. Scope and Key Findings")
h3("s1-0", "1.1 نطاق الوثيقة", "1.1 Scope of this document")
table(["البند", "التفاصيل"], ["Item", "Details"], [
 (["النطاق", "نطاقات قيم مؤشرات AgriPulse (الأقمار الصناعية والطقس) للزيتون في مصر حسب طور النمو وحجم الشجرة ودقة الصورة، مع تقويم 12 شهرًا لكل صنف"], ["Scope", "Value bands of AgriPulse indices (satellite and weather) for olive in Egypt by growth stage, tree size and image resolution, with a 12-month calendar for each variety"], ["ap_idx", "ap_wx"], "H"),
 (["الأبعاد", "13 مؤشرًا من الأقمار الصناعية × 3 أحجام × دقتان (10 م و3 م) × 9 مراحل × 12 شهرًا × 13 صنفًا ونوعًا؛ و12 مؤشرًا جويًا × 9 مراحل × 12 شهرًا"], ["Dimensions", "13 satellite indices × 3 sizes × 2 resolutions (10 m and 3 m) × 9 stages × 12 months × 13 varieties and types; and 12 weather indices × 9 stages × 12 months"], [], None),
 (["أهم ما يجب معرفته", "لا توجد دراسة تقيس هذه المؤشرات للزيتون حسب الحجم والطور في مصر؛ النطاقات محسوبة بمعادلة خلط منشورة وقيم أطراف مقاسة على الزيتون حيث توفرت، ومتحقق منها بقياسات من مصر وإيطاليا وإيبيريا. التحقق الحقلي مطلوب قبل أي قرار فني أو استثماري حاسم."], ["Most important to know", "No study measures these indices on olive by size and stage in Egypt; the bands are calculated with a published mixing equation and end-member values measured on olive where available, and checked against measurements from Egypt, Italy and Iberia. Field checking is required before any critical technical or investment decision."], ["gutman", "egs2", "sicilyfc"], "I"),
 (["المرجع المقابل", "ملف مؤشرات المجدول (3 م) وتقويم مؤشرات المجدول في AgriPulse: نفس البنية، مع إضافة دقة 10 م والتقويم الشهري والمؤشرات الجوية"], ["Counterpart", "The Medjool index workbook (3 m) and Medjool index calendar in AgriPulse: same structure, adding 10 m resolution, the monthly calendar and the weather indices"], ["ap_medj_bands", "ap_medj_cal"], "H"),
 (["الإصدار", "1.2 — ديسمبر 2026"], ["Version", "1.2 — December 2026"], [], None),
])
h3("s1-1", "1.2 أهم النتائج", "1.2 Key findings")

facts([
 ("يقرأ AgriPulse اليوم 13 مؤشرًا من الأقمار الصناعية: عشرة من Sentinel-2 (NDVI وNDWI وEVI وSAVI وNDRE وGNDVI وNDMI وBSI وMSI وMSAVI) وثلاثة حرارية من لاندسات (LST وCWSI وSMI)، و12 مؤشرًا جويًا، إضافة إلى الوحدات الحرارية اليومية بدرجتي أساس 10 و15 °م.",
  "AgriPulse reads 13 satellite indices today: ten from Sentinel-2 (NDVI, NDWI, EVI, SAVI, NDRE, GNDVI, NDMI, BSI, MSI, MSAVI) and three thermal ones from Landsat (LST, CWSI, SMI), plus 12 weather indices and daily growing degree days at 10 °C and 15 °C base.", ["ap_idx", "ap_wx", "ap_der"], "H"),
 ("الزيتون مسجل في كتالوج المحاصيل بمؤشرين (NDVI وNDRE) فقط، دون أطوار نمو أو فئات حجم أو نطاقات أو أشجار قرار؛ هذا التقرير أول مرجع للنطاقات والتقويم.",
  "Olive is in the crop catalogue with two indices (NDVI and NDRE) only, without growth stages, size classes, bands or decision trees; this report is the first reference for bands and calendar.", ["ap_crop"], "H"),
 ("لا توجد دراسة منشورة تعطي قيم المؤشرات للزيتون حسب حجم الشجرة والشهر في مصر؛ النطاقات هنا محسوبة بمعادلة الخلط الخطي بين التربة والتاج (Gutman وIgnatov 1998) مع قيم أطراف وتغطية من مصادر واستنتاج خبير، وموسومة كذلك.",
  "No published study gives olive index values by tree size and month in Egypt; the bands here are calculated with the linear soil–canopy mixing equation (Gutman and Ignatov 1998) using end-member and cover values from sources and expert inference, and are labelled as such.", ["gutman", "ap_medj_bands"], "I"),
 ("الفرق بين الدقتين: متوسط القطعة بدقة 3 م يساوي تقريبًا متوسطها بدقة 10 م لأن الخلط خطي؛ ما تضيفه دقة 3 م هو بكسل التاج نفسه، حيث تقترب القيمة من قيمة التاج النقي في الأشجار المتوسطة والكبيرة.",
  "The difference between resolutions: a block mean at 3 m is about equal to the block mean at 10 m because mixing is linear; what 3 m adds is the crown pixel itself, where the value approaches the pure-canopy value on medium and large trees.", ["gutman", "xiao"], "I"),
 ("PlanetScope (3 م) لا يحمل نطاقات الأشعة تحت الحمراء القصيرة ولا الحرارية، فلا يمكن حساب NDMI وMSI وBSI وLST وCWSI وSMI منه؛ أما NDWI في AgriPulse فهو صيغة McFeeters (أخضر وقريب الأحمر) فيُحسب بدقة 3 م.",
  "PlanetScope (3 m) has no short-wave infrared or thermal bands, so NDMI, MSI, BSI, LST, CWSI and SMI cannot be computed from it; AgriPulse's NDWI is the McFeeters form (green and NIR), so it is computable at 3 m.", ["planet", "ap_idx"], "H"),
 ("الزيتون شجرة مستديمة الخضرة: التغير الموسمي في مؤشرات الحيوية صغير؛ أكبر التغيرات تأتي من التقليم الشتوي (يناير–منتصف فبراير)، والنمو الخضري (أسرعه مايو، ويتوقف سبتمبر–نوفمبر)، والإجهاد المائي والحراري صيفًا، والحشائش بين الصفوف، ورش الكاولين من يونيو.",
  "Olive is evergreen: the seasonal change in vigour indices is small; the largest changes come from winter pruning (January–mid-February), shoot growth (fastest in May, stopped September–November), summer water and heat stress, weeds between rows, and kaolin sprays from June.", ["gddegypt", "haifaguide", "alikaolin", "olive_manual"], "I"),
 ("التحقق بالقياس: في مصر (الرجوة، البحيرة) قرأ بستان بيكوال عمره 7 سنوات بمسافة 5 × 6.5 م متوسط NDVI من Sentinel-2 بين 0.24 و0.30، داخل نطاق الأشجار المتوسطة بدقة 10 م في هذا التقرير (0.22–0.38)؛ وقرأ بستان سياجي في إيطاليا 0.28–0.41 صيفًا.",
  "Check against measurements: in Egypt (Regwa, El-Beheira) a seven-year-old Picual orchard at 5 × 6.5 m read Sentinel-2 NDVI 0.24–0.30 on average, inside this report's 10 m medium band (0.22–0.38); a hedgerow orchard in Italy read 0.28–0.41 in summer.", ["egs2", "cantini"], "H"),
 ("القاعدة العملية: قارن كل قطعة بسجلها في الأسابيع نفسها من السنة ومع طور الزيتون والعمليات الحقلية؛ يحسب AgriPulse الاتجاه على 30 يومًا ويعدّ التغير داخل ±0.02 «ثابتًا».",
  "Practical rule: compare each block with its own record for the same weeks of the year, against the olive stage and field operations; AgriPulse computes the trend over 30 days and calls a change within ±0.02 'stable'.", ["ap_trend"], "H"),
])

# ===================================================================== 2
h2("s2", "2. المنهجية ودرجة الثقة", "2. Method and Confidence")
h3("s2-1", "2.1 درجة الثقة", "2.1 Confidence levels")
table(["المستوى", "التعريف"], ["Level", "Definition"], [
 (["@H", "كود AgriPulse، أو دراسة محكّمة عن الزيتون في مصر، أو تعريف رسمي، قُرئ من النص الكامل."], ["@H", "AgriPulse code, a peer-reviewed study on olive in Egypt, or an official definition, read from the full text."], [], None),
 (["@M", "دراسة محكّمة عن الزيتون من بلد آخر، أو مصدر عام موثوق."], ["@M", "Peer-reviewed study on olive from another country, or a reliable general source."], [], None),
 (["@L", "مصدر قُرئ من مقتطف بحث فقط، أو رقم محسوب من أرقام مصادر بافتراضات معلنة."], ["@L", "A source read only from a search excerpt, or a number calculated from source numbers with stated assumptions."], [], None),
 (["@I", "استنتاج خبير: حكم المعدّ (زراعة الزيتون والاستشعار عن بعد) مبني على المصادر المذكورة بجانبه، وليس قياسًا منشورًا."], ["@I", "Expert inference: the compiler's judgement (olive agronomy and remote sensing) built on the sources cited beside it, not a published measurement."], [], None),
])
h3("s2-2", "2.2 كيف حُسبت النطاقات", "2.2 How the bands were calculated")
p("القيمة في البكسل خليط من تاج الزيتون والتربة بينهما. تفترض معادلة الخلط الخطي ذات الطرفين أن المؤشر = قيمة التربة + التغطية × (قيمة التاج − قيمة التربة)، وهي أساس اشتقاق نسبة الغطاء الأخضر من NDVI. حُددت قيمة التربة الرملية العارية وقيمة تاج الزيتون الكامل لكل مؤشر (الجدول 2.3)، وحُددت التغطية لكل حجم ودقة (الجدول 2.4)، ثم حُسب النطاق: الحد الأدنى بأقل تغطية والأعلى بأكبر تغطية، بقيم الأطراف المتوسطة. للمؤشرات المعكوسة (MSI وBSI وNDWI) يُعكس الترتيب تلقائيًا.",
  "A pixel value is a mix of olive crown and the soil between trees. The two-end-member linear mixing equation assumes index = soil value + cover × (canopy value − soil value); it is the basis of deriving green vegetation fraction from NDVI. A bare sandy-soil value and a full olive-canopy value were set for each index (Table 2.3), and cover was set for each size and resolution (Table 2.4); the band was then calculated: lower limit at the lowest cover and upper limit at the highest cover, using the mid end-member values. For inverse indices (MSI, BSI, NDWI) the order reverses automatically.")
facts([
 ("نموذج الطرفين (غطاء أخضر وتربة) معادلة خطية لنسبة الغطاء النباتي من NDVI؛ ويُفترض فيه أن آثار الخلط غير الخطي مهملة في معظم التطبيقات.", "The two-end-member model (green cover and soil) is a linear equation for vegetation fraction from NDVI; it assumes non-linear mixing effects are negligible in most applications.", ["gutman", "xiao"], "L"),
 ("في دراسة صقلية على ستة أصناف زيتون، أُخذت قيمة NDVI للتاج النقي والتربة النقية من قمتي المدرج التكراري ثنائي القمة، وحُسبت قيمة القطعة المختلطة منهما.", "In a Sicilian study on six olive cultivars, pure-canopy and pure-soil NDVI were taken from the two peaks of the bimodal histogram, and the mixed plot value was calculated from them.", ["sicilyfc"], "L"),
 ("استُخدمت معادلة Gutman وIgnatov نفسها لاشتقاق نسبة الغطاء النباتي من NDVI بدقة 10 م (Sentinel-2) في بستان زيتون تقليدي (5 × 5 م) بإيطاليا، وفُصلت قيم NDVI للأشجار والحشائش بالانحدار على تغطية التاج.", "The same Gutman–Ignatov equation was used to derive vegetation fraction from 10 m Sentinel-2 NDVI in a traditional olive grove (5 × 5 m) in Italy, and the NDVI of trees and grass was separated by regression on crown cover.", ["battista", "gutman"], "M"),
 ("تطبيق المعادلة نفسها على EVI وSAVI وMSAVI وGNDVI وNDRE وNDMI وMSI وBSI وNDWI تقريب؛ النسب الشريطية مثل MSI لا تختلط خطيًا تمامًا.", "Applying the same equation to EVI, SAVI, MSAVI, GNDVI, NDRE, NDMI, MSI, BSI and NDWI is an approximation; band ratios such as MSI do not mix exactly linearly.", ["xiao"], "I"),
])

# ---------------------------------------------------------------- end members and cover
# index: (name_ar, name_en, soil_lo, soil_hi, can_lo, can_hi, refs, at3m, polarity_ar, polarity_en)
EM = [
 ("NDVI", "NDVI", 0.10, 0.16, 0.70, 0.80, ["chouari", "sicilyfc", "ystem", "jaen"], True, "منخفض = سيئ", "low = bad", "L"),
 ("EVI", "EVI", 0.04, 0.10, 0.40, 0.55, ["ap_medj_bands"], True, "منخفض = سيئ", "low = bad", "I"),
 ("SAVI", "SAVI", 0.04, 0.10, 0.50, 0.65, ["huete", "iberia", "ap_medj_bands"], True, "منخفض = سيئ", "low = bad", "I"),
 ("MSAVI", "MSAVI", 0.02, 0.08, 0.50, 0.60, ["ystem"], True, "منخفض = سيئ", "low = bad", "L"),
 ("GNDVI", "GNDVI", 0.05, 0.15, 0.60, 0.68, ["ystem"], True, "منخفض = سيئ", "low = bad", "L"),
 ("NDRE", "NDRE", 0.02, 0.08, 0.20, 0.40, ["ystem", "jaen"], True, "منخفض = سيئ", "low = bad", "L"),
 ("NDWI", "NDWI", -0.20, -0.10, -0.72, -0.60, ["ap_idx"], True, "معكوس: أكثر سالبية = غطاء أكثر؛ موجب = ماء مكشوف", "inverse: more negative = more canopy; positive = open water", "I"),
 ("NDMI", "NDMI", -0.25, -0.10, 0.15, 0.30, ["gao", "iberia", "ap_medj_bands"], False, "منخفض = سيئ", "low = bad", "I"),
 ("MSI", "MSI", 1.30, 1.60, 0.50, 0.70, ["ap_idx", "ap_medj_bands"], False, "معكوس: مرتفع = سيئ", "inverse: high = bad", "I"),
 ("BSI", "BSI", 0.15, 0.30, -0.35, -0.20, ["ap_idx", "ap_medj_bands"], False, "معكوس: مرتفع = تربة مكشوفة أكثر", "inverse: high = more bare soil", "I"),
]
SIZES = [
 ("صغيرة (أقل من 4 سنوات، تاج أقل من 1.5–2 م)", "Small (under 4 years, crown under 1.5–2 m)", (0.05, 0.15), (0.10, 0.35)),
 ("متوسطة (4–10 سنوات، تاج 2–3.5 م)", "Medium (4–10 years, crown 2–3.5 m)", (0.15, 0.40), (0.40, 0.90)),
 ("كبيرة (أكثر من 10 سنوات، تاج أكبر من 3.5 م)", "Large (over 10 years, crown over 3.5 m)", (0.35, 0.60), (0.85, 1.00)),
]

def fmt(x):
    s = f"{x:.2f}"
    return s.replace("-", "−")

def band(em, f):
    s = (em[2] + em[3]) / 2
    c = (em[4] + em[5]) / 2
    a, b = s + f[0] * (c - s), s + f[1] * (c - s)
    lo, hi = min(a, b), max(a, b)
    return f"{fmt(lo)} – {fmt(hi)}"

h3("s2-3", "2.3 قيم الأطراف: تربة رملية عارية وتاج زيتون كامل", "2.3 End-member values: bare sandy soil and full olive canopy")
rows = []
for em in EM:
    rows.append(([em[0], f"{fmt(em[2])} – {fmt(em[3])}", f"{fmt(em[4])} – {fmt(em[5])}", em[8]],
                 [em[1], f"{fmt(em[2])} – {fmt(em[3])}", f"{fmt(em[4])} – {fmt(em[5])}", em[9]], em[6], em[10]))
table(["المؤشر", "تربة رملية عارية", "تاج زيتون كامل", "الاتجاه"], ["Index", "Bare sandy soil", "Full olive canopy", "Polarity"], rows, "bands")
facts([
 ("دراسة صقلية (طائرة مسيّرة، ستة أصناف): NDVI التاج النقي 0.72 والتربة الرملية الطميية النقية 0.16، ومتوسط القطعة 0.414 عند تغطية تاج نحو 42% (ظل 17% وتربة 41%)؛ ونسبة الغطاء 0.49 و0.45 (بيليتشي) و0.34 (كالاتينا) و0.25 (أربيكوينا)؛ واقترح باحثون قيمة ثابتة 0.05 للتربة عند غياب القياس.", "Sicilian study (drone, six cultivars): pure-canopy NDVI 0.72 and pure sandy-loam soil 0.16, with a subplot mean of 0.414 at about 42% canopy (17% shadow, 41% soil); fraction cover 0.49 and 0.45 (Belice), 0.34 (Calatina) and 0.25 (Arbequina); other authors proposed a fixed soil value of 0.05 when no measurement exists.", ["sicilyfc"], "M"),
 ("تحقق بالمعادلة: ⁦0.13 + 0.42 × (0.75 − 0.13) = 0.39⁩، قريب من المتوسط المقاس 0.414.", "Check with the equation: 0.13 + 0.42 × (0.75 − 0.13) = 0.39, close to the measured mean of 0.414.", ["sicilyfc", "gutman"], "L"),
 ("قيم تاج الزيتون (كالاتينا، طائرة مسيّرة، سبتمبر–أكتوبر): ري كامل NDVI 0.73–0.75، GNDVI 0.64–0.66، NDRE 0.20–0.23، MSAVI 0.52–0.55؛ إجهاد جفاف (−3.5 إلى −4 ميجاباسكال) NDVI 0.69–0.73، GNDVI 0.61–0.64، NDRE 0.19–0.21، MSAVI 0.50–0.51.", "Olive crown values (Calatina, drone, September–October): full irrigation NDVI 0.73–0.75, GNDVI 0.64–0.66, NDRE 0.20–0.23, MSAVI 0.52–0.55; drought stress (−3.5 to −4 MPa) NDVI 0.69–0.73, GNDVI 0.61–0.64, NDRE 0.19–0.21, MSAVI 0.50–0.51.", ["ystem"], "M"),
 ("NDVI لأشجار الزيتون تغير بين 0.55 و0.81 وNDRE بين 0.15 و0.62 بين حملات الرصد بالطائرة المسيّرة (جيان، إسبانيا).", "Olive-tree NDVI changed between 0.55 and 0.81 and NDRE between 0.15 and 0.62 between drone campaigns (Jaén, Spain).", ["jaen"], "M"),
 ("NDVI للتربة في واحة الأحساء 0.10–0.20 والكثبان 0.00–0.10، والغطاء النباتي السليم 0.30–0.90، وأكثف غطاء 0.70–0.80.", "NDVI in the Al-Ahsa oasis: soil 0.10–0.20, dunes 0.00–0.10, healthy vegetation 0.30–0.90, densest cover 0.70–0.80.", ["chouari"], "M"),
 ("قيم التاج لـNDVI وGNDVI وNDRE وMSAVI من قياسات الزيتون أعلاه؛ أما EVI وSAVI وNDWI وNDMI وMSI وBSI فمن مقاييس الفئات المنشورة كما في ملف مؤشرات المجدول، ومعدّلة لأوراق الزيتون الجلدية الفضية (استنتاج خبير).", "Canopy values for NDVI, GNDVI, NDRE and MSAVI come from the olive measurements above; EVI, SAVI, NDWI, NDMI, MSI and BSI come from each index's published class scale as in the Medjool workbook, adjusted for the olive's leathery silvery leaves (expert inference).", ["ap_medj_bands", "gao", "huete"], "I"),
])

h3("s2-4", "2.4 فئات حجم الشجرة والتغطية في البكسل", "2.4 Tree-size classes and cover in the pixel")
p("تتبع حدود الأعمار تقسيم AgriPulse للمانجو (أقل من 4، 4–8، أكثر من 8 سنوات)، مع مد الفئة المتوسطة إلى 10 سنوات لأن الزيتون من العقل يبدأ الإثمار بعد نحو 4 سنوات ويكتمل تاجه لاحقًا. تغطية متوسط القطعة = عدد الأشجار/هكتار × مساحة التاج ÷ 10000.",
  "Age limits follow the AgriPulse mango split (under 4, 4–8, over 8 years), with the medium class extended to 10 years because cutting-grown olive starts bearing after about four years and fills its crown later. Block-mean cover = trees per hectare × crown area ÷ 10,000.")
table(["الحجم", "تغطية متوسط القطعة (10 م و3 م)", "تغطية بكسل التاج (3 م)"], ["Size", "Block-mean cover (10 m and 3 m)", "Crown-pixel cover (3 m)"],
      [([s[0], f"{int(s[2][0]*100)}–{int(s[2][1]*100)}%", f"{int(s[3][0]*100)}–{int(s[3][1]*100)}%"],
        [s[1], f"{int(s[2][0]*100)}–{int(s[2][1]*100)}%", f"{int(s[3][0]*100)}–{int(s[3][1]*100)}%"], ["ap_mango", "ecolive", "plos26", "haifaguide"], "I") for s in SIZES])
facts([
 ("مسافات الزراعة: تقليدي 7–20 م (30–200 شجرة/هكتار)، مكثف 3–4 × 6–8 م (250–600)، فائق الكثافة 0.9–1.5 × 3–4 م (1655–2990).", "Planting systems: traditional 7–20 m (30–200 trees/ha), intensive 3–4 × 6–8 m (250–600), super-intensive 0.9–1.5 × 3–4 m (1,655–2,990).", ["haifaguide"], "M"),
 ("بستان فائق الكثافة عمره 6 سنوات في صقلية (2024 شجرة/هكتار، 3.8 × 1.3 م، عرض التاج 146 سم وارتفاع الشجرة 260 سم): مساحة مظللة 1.90 م² للشجرة وتغطية نحو 38% وتربة مكشوفة نحو 62%؛ والتحقق بالمعادلة: ⁦2024 × 1.90 ÷ 10000 = 38%⁩.", "A six-year-old super-high-density orchard in Sicily (2,024 trees/ha, 3.8 × 1.3 m, canopy width 146 cm, tree height 260 cm): 1.90 m² covered ground per tree and about 38% cover, about 62% bare soil; check with the equation: 2,024 × 1.90 ÷ 10,000 = 38%.", ["plos26"], "M"),
 ("متوسط عدد البكسلات لكل تاج زيتون: 1.8 في PlanetScope (3 م)، و0.17 في Sentinel-2 (10 م)، و0.02 في لاندسات 8 (30 م)؛ التاج لا يظهر منفردًا إلا بدقة أقل من 0.3 م، وبدقة 30 م يقع عدة أشجار في بكسل واحد.", "Mean pixel count per olive crown: 1.8 in PlanetScope (3 m), 0.17 in Sentinel-2 (10 m) and 0.02 in Landsat 8 (30 m); a crown is clearly seen alone only below 0.3 m, and at 30 m several trees fall in one pixel.", ["rsreview"], "M"),
 ("لهذا فإن «بكسل التاج» بدقة 3 م خليط أيضًا في الأشجار الصغيرة والمتوسطة (التاج يغطي نحو بكسلين)، ولا يقترب من قيمة التاج النقي إلا في الأشجار الكبيرة.", "So the 3 m 'crown pixel' is also mixed for small and medium trees (a crown covers about two pixels), and approaches the pure-canopy value only on large trees.", ["rsreview"], "I"),
 ("الأشجار الناتجة من العقل تثمر بعد نحو 4 سنوات.", "Cutting-grown trees bear fruit after about four years.", ["ecolive"], "M"),
 ("مثال حساب: 400 شجرة/هكتار بتاج قطره 3 م (7.1 م²) = ⁦400 × 7.1 ÷ 10000 = 28%⁩ تغطية؛ وبكسل 3 م (9 م²) متمركز على تاج قطره 3 م مغطى بنحو 79%.", "Worked example: 400 trees/ha with a 3 m crown (7.1 m²) = 400 × 7.1 ÷ 10,000 = 28% cover; a 3 m pixel (9 m²) centred on a 3 m crown is about 79% covered.", ["haifaguide"], "L"),
 ("في البساتين التقليدية الواسعة تكون التغطية أقل من نطاق الفئة؛ يُعدَّل النطاق بالمعادلة باستخدام التغطية الفعلية للقطعة.", "In wide traditional orchards cover is below the class range; adjust the band with the equation using the block's actual cover.", ["gutman"], "I"),
])

# ===================================================================== 3 inventory
h2("s3", "3. مؤشرات AgriPulse", "3. AgriPulse Indices")
h3("s3-1", "3.1 مؤشرات الأقمار الصناعية (13)", "3.1 Satellite indices (13)")
SAT = [
 ("NDVI", "(NIR − Red) / (NIR + Red)", "−1…1", "نعم", "Yes", "نعم", "Yes", "الحيوية وكثافة التاج؛ يتشبع عند التغطية العالية", "Vigour and crown density; saturates at high cover"),
 ("EVI", "2.5(NIR − Red)/(NIR + 6Red − 7.5Blue + 1)", "−1…1", "نعم", "Yes", "نعم", "Yes", "حيوية أقل تأثرًا بالجو والتربة", "Vigour, less affected by atmosphere and soil"),
 ("SAVI", "1.5(NIR − Red)/(NIR + Red + 0.5)", "−1…1", "نعم", "Yes", "نعم", "Yes", "للتيجان المفتوحة والأشجار الصغيرة", "For open canopies and young trees"),
 ("MSAVI", "(2NIR + 1 − √((2NIR + 1)² − 8(NIR − Red)))/2", "−1…1", "نعم", "Yes", "نعم", "Yes", "الأدق عند التغطية المنخفضة جدًا (الشتلات)", "Most accurate at very low cover (young trees)"),
 ("GNDVI", "(NIR − Green)/(NIR + Green)", "−1…1", "نعم", "Yes", "نعم", "Yes", "الكلوروفيل والنيتروجين", "Chlorophyll and nitrogen"),
 ("NDRE", "(NIR − RedEdge)/(NIR + RedEdge)", "−1…1", "نعم (20 م)", "Yes (20 m)", "نعم", "Yes", "الكلوروفيل والإجهاد المائي؛ يكشف عدم انتظام الري", "Chlorophyll and water stress; detects uneven irrigation"),
 ("NDWI", "(Green − NIR)/(Green + NIR) — McFeeters", "−1…1", "نعم", "Yes", "نعم", "Yes", "الماء المكشوف؛ سالب على النبات", "Open water; negative over vegetation"),
 ("NDMI", "(NIR − SWIR1)/(NIR + SWIR1)", "−1…1", "نعم (20 م)", "Yes (20 m)", "لا", "No", "ماء الأوراق", "Leaf water"),
 ("MSI", "SWIR1 / NIR", "0…3", "نعم (20 م)", "Yes (20 m)", "لا", "No", "إجهاد الرطوبة (مرتفع = سيئ)", "Moisture stress (high = bad)"),
 ("BSI", "((SWIR1 + Red) − (NIR + Blue)) / ((SWIR1 + Red) + (NIR + Blue))", "−1…1", "نعم (20 م)", "Yes (20 m)", "لا", "No", "التربة المكشوفة بين الأشجار", "Bare ground between trees"),
 ("LST", "LWIR11 − 273.15 (°م)", "0…60 °C", "لاندسات 30 م", "Landsat 30 m", "لا", "No", "حرارة السطح (تاج + تربة)", "Surface temperature (crown + soil)"),
 ("CWSI", "(LST − Tair) / (dT_dry − dT_wet)", "0…1", "لاندسات 30 م", "Landsat 30 m", "لا", "No", "إجهاد المحصول المائي (مرتفع = سيئ)", "Crop water stress (high = bad)"),
 ("SMI", "(LST_max − LST)/(LST_max − LST_min) عند NDVI متساوٍ", "0…1", "لاندسات 30 م", "Landsat 30 m", "لا", "No", "رطوبة التربة", "Soil moisture"),
]
table(["المؤشر", "الصيغة", "المدى", "10 م (Sentinel-2)", "3 م (PlanetScope)", "الاستخدام للزيتون"],
      ["Index", "Formula", "Range", "10 m (Sentinel-2)", "3 m (PlanetScope)", "Use for olive"],
      [([a, f, r, ya, pa, ua], [a, f.replace("عند NDVI متساوٍ", "at equal NDVI").replace("°م", "°C"), r, ye, pe, ue], ["ap_idx", "ap_cat", "planet"] + (["ystem"] if a in ("NDRE", "GNDVI", "NDVI") else []), "H")
       for a, f, r, ya, ye, pa, pe, ua, ue in SAT])
facts([
 ("CWSI في AgriPulse مبسط بحدود ثابتة من الأدبيات وغير معاير للمحاصيل المصرية؛ يُقرأ كإشارة نسبية عبر الزمن لا كحد مطلق.", "AgriPulse's CWSI is simplified with fixed literature bounds and not calibrated for Egyptian crops; read it as a relative signal over time, not an absolute threshold.", ["ap_idx"], "H"),
 ("في الزيتون (قرطبة)، CWSI المحسوب من صور حرارية بدقة 40 سم ارتبط بجهد ماء الأوراق (R² = 0.82) وبتوصيل المجموع الخضري (R² = 0.91)؛ وخط الأساس بلا إجهاد: ⁦Tc − Ta = −0.35 × VPD + 2.08⁩، أي أن فرق حرارة التاج عن الهواء في الزيتون جيد الري يتغير أقل من 1.5 درجة عبر مدى واسع من عجز ضغط البخار.", "In olive (Córdoba), CWSI from 40 cm thermal imagery correlated with leaf water potential (R² = 0.82) and canopy conductance (R² = 0.91); the non-water-stressed baseline was Tc − Ta = −0.35 × VPD + 2.08, so the canopy–air temperature difference of well-irrigated olive varies by less than 1.5 K over a wide range of vapour pressure deficit.", ["berni"], "M"),
 ("لأن خط أساس الزيتون صغير الميل، فإن حدودًا ثابتة لـCWSI مأخوذة من محاصيل أخرى قد لا تناسب الزيتون؛ ويحتاج CWSI بدقة لاندسات (30 م) فصل حرارة التاج عن التربة، وهو ما يتعذر عند تغطية منخفضة.", "Because the olive baseline has such a small slope, fixed CWSI bounds taken from other crops may not suit olive; and CWSI at Landsat resolution (30 m) needs crown temperature separated from soil, which is not possible at low cover.", ["berni", "ap_idx"], "I"),
 ("في الأدبيات، تنبأ CWSI في الزيتون بالمحتوى المائي النسبي وجهد ماء الساق والتوصيل الثغري (R² = 0.80 و0.61 و0.72).", "In the literature, olive CWSI predicted relative water content, stem water potential and stomatal conductance (R² = 0.80, 0.61 and 0.72).", ["rsreview"], "M"),
 ("NDVI وGNDVI وNDRE كانت أقوى المؤشرات ارتباطًا بجهد ماء الساق في الزيتون.", "NDVI, GNDVI and NDRE correlated most strongly with stem water potential in olive.", ["ystem"], "L"),
])

h3("s3-2", "3.2 المؤشرات الجوية (12) والإشارات المشتقة", "3.2 Weather indices (12) and derived signals")
WX = [
 ("temperature", "الحرارة العظمى والصغرى", "Max/min temperature", "°C"),
 ("radiation", "الإشعاع الشمسي", "Solar radiation", "W/m²"),
 ("wind", "سرعة واتجاه الرياح", "Wind speed and direction", "m/s, °"),
 ("humidity", "الرطوبة النسبية", "Relative humidity", "%"),
 ("rainfall", "كمية وكثافة المطر", "Rainfall amount and density", "mm"),
 ("evapotranspiration", "فقد الماء المرجعي ET₀", "Reference water loss ET₀", "mm"),
 ("evaporation_coeff", "جفاف التربة / العجز المائي", "Soil dry-down / water deficit", "mm"),
 ("rain_et_balance", "توازن المطر والنتح", "Rainfall ↔ ET balance", "mm"),
 ("leaf_wetness", "مدة بلل الأوراق", "Leaf wetness duration", "h"),
 ("frost_risk", "خطر الصقيع", "Frost risk", "0–100"),
 ("heat_stress", "الإجهاد الحراري (THI)", "Heat stress (THI)", "THI"),
 ("drought_spi", "الجفاف (SPI-90)", "Drought (SPI-90)", "σ"),
 ("gdd_base10 / gdd_base15", "الوحدات الحرارية اليومية بأساس 10 و15 °م (إشارة مشتقة)", "Daily growing degree days, base 10 and 15 °C (derived signal)", "°C·d"),
 ("gdd_cumulative_base10_season", "الوحدات الحرارية المتجمعة بأساس 10 منذ بداية السنة (إشارة مشتقة)", "Cumulative GDD base 10 since 1 January (derived signal)", "°C·d"),
 ("precip_mm_7d / 30d", "المطر المتجمع 7 و30 يومًا (إشارة مشتقة)", "Rolling rainfall 7 and 30 days (derived signal)", "mm"),
]
table(["الرمز", "المؤشر", "الوحدة"], ["Code", "Index", "Unit"],
      [([c, a, u], [c, en, u], ["ap_wx"] if not c.startswith(("gdd", "precip")) else ["ap_der"], "H") for c, a, en, u in WX])

h3("s3-3", "3.3 تعريف المؤشرات ومقاييس الفئات المنشورة", "3.3 Index definitions and published class scales")
table(["المؤشر", "ماذا يقيس", "مقياس الفئات المنشور"], ["Index", "What it shows", "Published class scale"], [
 (["NDVI", "كثافة الأوراق الخضراء وحيويتها", "أقل من 0.2 عارٍ؛ 0.2–0.5 متناثر/متوسط؛ أكثر من 0.5 كثيف؛ التربة 0.10–0.20 والكثبان 0.00–0.10"], ["NDVI", "Density and vigour of green leaves", "below 0.2 bare; 0.2–0.5 sparse/moderate; above 0.5 dense; soil 0.10–0.20, dunes 0.00–0.10"], ["usgs_ndvi", "chouari"], "M"),
 (["SAVI", "مثل NDVI مع تصحيح أثر التربة بين الأشجار", "أقل من 0.1 أرض عارية؛ 0.1–0.2 غطاء متناثر؛ 0.2–0.3 إجهاد مائي؛ أكثر من 0.3 غطاء سليم كثيف"], ["SAVI", "Like NDVI, corrected for soil between trees", "below 0.1 bare ground; 0.1–0.2 sparse cover; 0.2–0.3 water stress; above 0.3 healthy dense cover"], ["iberia", "huete"], "M"),
 (["NDMI", "ماء الأوراق", "−0.2 إلى 0: غطاء متوسط منخفض بإجهاد عالٍ أو غطاء منخفض بإجهاد منخفض؛ 0–0.2 غطاء متوسط بإجهاد عالٍ؛ 0.2–0.4 غطاء متوسط عالٍ؛ 0.4–0.6 غطاء عالٍ بلا إجهاد"], ["NDMI", "Leaf water", "−0.2 to 0: mid-low cover with high stress or low cover with low stress; 0–0.2 average cover with high stress; 0.2–0.4 mid-high cover; 0.4–0.6 high cover without stress"], ["iberia", "gao"], "M"),
 (["EVI", "حيوية أقل تأثرًا بالجو والتربة", "النبات السليم عمومًا 0.20–0.80"], ["EVI", "Vigour less affected by atmosphere and soil", "healthy vegetation generally 0.20–0.80"], ["ap_medj_bands"], "L"),
 (["MSAVI", "SAVI يحسب معامل التربة لكل بكسل", "الأدق عند التغطية المنخفضة جدًا؛ يقترب من SAVI وNDVI مع اكتمال الغطاء"], ["MSAVI", "SAVI with the soil factor solved per pixel", "most accurate at very low cover; converges toward SAVI and NDVI as cover closes"], ["ap_idx", "ap_medj_bands"], "L"),
 (["GNDVI", "الكلوروفيل (النطاق الأخضر)", "أقل من 0.3 ضعيف؛ 0.3–0.5 متوسط؛ أكثر من 0.5 كلوروفيل مرتفع"], ["GNDVI", "Chlorophyll (green band)", "below 0.3 weak; 0.3–0.5 moderate; above 0.5 high chlorophyll"], ["ap_medj_bands"], "L"),
 (["NDRE", "الكلوروفيل والتغذية (الحافة الحمراء)", "أقل من 0.2 نقص تغذية أو إجهاد؛ 0.2–0.4 متوسط؛ أكثر من 0.4 تغذية جيدة؛ تاج الزيتون المقاس 0.19–0.23 (مستشعر طائرة)، فالمقياس العام لا ينطبق مباشرة"], ["NDRE", "Chlorophyll and nutrition (red edge)", "below 0.2 nutrient shortage or stress; 0.2–0.4 moderate; above 0.4 good; measured olive crowns 0.19–0.23 (drone sensor), so the general scale does not apply directly"], ["ap_medj_bands", "ystem"], "L"),
 (["NDWI", "الماء المكشوف (صيغة McFeeters)", "موجب = ماء مكشوف؛ سالب فوق النبات والتربة"], ["NDWI", "Open water (McFeeters form)", "positive = open water; negative over vegetation and soil"], ["ap_idx"], "H"),
 (["MSI", "إجهاد الرطوبة (نسبة SWIR/NIR)", "معكوس: أقل من 0.4 رطوبة جيدة؛ 0.4–1.0 إجهاد متوسط؛ أكثر من 1.0 إجهاد عالٍ (التربة العارية مرتفعة)"], ["MSI", "Moisture stress (SWIR/NIR ratio)", "inverse: below 0.4 good moisture; 0.4–1.0 moderate stress; above 1.0 high stress (bare soil reads high)"], ["ap_idx", "ap_medj_bands"], "L"),
 (["BSI", "التربة المكشوفة", "موجب مرتفع = تربة مكشوفة كثيرة؛ منخفض أو سالب = غطاء جيد؛ حد التربة الشائع نحو 0.02"], ["BSI", "Exposed soil", "high positive = much bare soil; low or negative = good cover; common bare-soil threshold about 0.02"], ["ap_medj_bands"], "L"),
 (["LST", "حرارة السطح بالدرجات المئوية", "مدى الكتالوج 0–60 °م"], ["LST", "Surface temperature in °C", "catalogue range 0–60 °C"], ["ap_cat"], "H"),
 (["CWSI", "إجهاد المحصول المائي 0–1", "0 بلا إجهاد، 1 إجهاد كامل؛ في الزيتون 0.35–0.8 مع جهد ماء الساق −1.6 إلى −4.7 ميجاباسكال"], ["CWSI", "Crop water stress 0–1", "0 no stress, 1 full stress; in olive 0.35–0.8 with stem water potential −1.6 to −4.7 MPa"], ["berni", "ystem"], "M"),
 (["SMI", "رطوبة التربة 0–1", "0 جاف، 1 رطب"], ["SMI", "Soil moisture 0–1", "0 dry, 1 wet"], ["ap_cat"], "H"),
])
note("بساتين الزيتون مفتوحة التاج، فقيمها بدقة 10 م تقع عادة في الفئات الدنيا أو المتوسطة من هذه المقاييس العامة؛ لهذا تعتمد هذه الوثيقة نطاقات حسب الحجم (القسم 5) بدلًا من الفئات العامة.",
     "Olive orchards have open canopies, so their 10 m values usually fall in the lower or middle classes of these general scales; this is why this document uses size-based bands (Section 5) instead of the general classes.")

# ===================================================================== 4 phases and varieties
h2("s4", "4. أطوار الزيتون والتقويم حسب النوع والصنف", "4. Olive Phases and the Calendar by Type and Variety")
h3("s4-1", "4.1 المراحل التسع وأطوار BBCH", "4.1 The nine phases and BBCH stages")
table(["المرحلة", "أطوار BBCH", "ما يحدث في الشجرة", "التوقيت في مصر"], ["Phase", "BBCH", "What happens in the tree", "Timing in Egypt"], [
 ([PH[0][0], "00؛ 50", "نمو الأفرع أدنى ما يكون؛ تحفيز الأزهار بالبرودة؛ التقليم قبل منتصف فبراير", "ديسمبر–منتصف فبراير"], [PH[0][1], "00; 50", "Minimal shoot growth; flower induction by cold; pruning before mid-February", "December–mid-February"], ["haberman", "ucpheno", "haifaguide"], "M"),
 ([PH[1][0], "01–19؛ 51–59", "تفتح البراعم الورقية وانطلاق النورات؛ إجهاض المتاع قبل التزهير بـ8–10 أسابيع", "تفتح البراعم 1–25 مارس (وادي الفارغ)"], [PH[1][1], "01–19; 51–59", "Leaf buds open and inflorescences emerge; pistil abortion 8–10 weeks before bloom", "Bud break 1–25 March (Wadi El-Faregh)"], ["sanzcortes", "ucpheno", "gddegypt"], "H"),
 ([PH[2][0], "60–69", "تفتح الأزهار والتلقيح بالرياح والإخصاب", "التزهير الكامل 22 مارس–7 مايو حسب الصنف والسنة"], [PH[2][1], "60–69", "Flowers open; wind pollination and fertilisation", "Full bloom 22 March–7 May by variety and year"], ["gddegypt", "harvestdays", "haberman"], "H"),
 ([PH[3][0], "69–71", "تساقط 95–98% من المبايض خلال 5–7 أسابيع؛ أسرع نمو للأفرع مايو–يونيو", "مايو–منتصف يونيو"], [PH[3][1], "69–71", "95–98% of ovaries drop within 5–7 weeks; fastest shoot growth May–June", "May–mid-June"], ["manzdrop", "gddegypt"], "M"),
 ([PH[4][0], "75", "تخشب النواة؛ ثبات وزن الثمرة؛ أكثر الأطوار تحملًا للعجز المائي؛ بداية قابلية الإصابة بالذبابة", "منتصف يونيو–يوليو"], [PH[4][1], "75", "Stone lignifies; fruit weight steady; most deficit-tolerant stage; fly susceptibility starts", "Mid-June–July"], ["sanzcortes", "fruitgrowth", "ecolive"], "M"),
 ([PH[5][0], "75–79", "تمدد خلايا اللحم وتراكم الزيت (نحو 8 أسابيع)؛ الحرارة فوق 25 °م تقلل الزيت", "أغسطس–سبتمبر (زيت)"], [PH[5][1], "75–79", "Flesh cells expand and oil accumulates (about 8 weeks); heat above 25 °C reduces oil", "August–September (oil)"], ["fruitgrowth", "nagaty"], "M"),
 ([PH[6][0], "80–85", "تغير اللون؛ انخفاض الفينولات وارتفاع الحموضة", "سبتمبر–أكتوبر؛ المنزانيللو أبكر 15–30 يومًا"], [PH[6][1], "80–85", "Colour change; phenols fall, acidity rises", "September–October; Manzanillo 15–30 days earlier"], ["nagaty", "sanzcortes"], "H"),
 ([PH[7][0], "79 (أخضر)؛ 89 (زيت وأسود)", "الجني", "أخضر سبتمبر؛ أسود وزيت أكتوبر–نوفمبر"], [PH[7][1], "79 (green); 89 (oil, black)", "Picking", "Green September; black and oil October–November"], ["harvestdays", "iocot", "nagaty"], "H"),
 ([PH[8][0], "92 للثمار المتروكة", "توقف النمو الخضري سبتمبر–نوفمبر؛ تسميد ما بعد الحصاد", "نوفمبر–ديسمبر"], [PH[8][1], "92 for fruit left", "Shoot growth stopped September–November; post-harvest feeding", "November–December"], ["gddegypt", "haifaprog"], "M"),
])
h3("s4-2", "4.2 التقويم الشهري لكل نوع وصنف", "4.2 Monthly calendar for each type and variety")
OIL = [0, 1, 2, 2, 3, 3, 4, 5, 5, 6, 7, 8]
GREEN = [0, 1, 2, 2, 3, 3, 4, 5, 7, 8, 8, 8]
BLACK = [0, 1, 2, 2, 3, 3, 4, 5, 5, 7, 8, 8]
VAR = [
 ("نوع الزيت (عام)", "Oil type (general)", OIL, ["olive_manual"], "L"),
 ("كرونايكي", "Koroneiki", OIL, ["harvestdays", "nagaty"], "I"),
 ("بيكوال", "Picual", [0, 0, 1, 2, 3, 3, 4, 5, 5, 6, 7, 8], ["harvestdays", "nagaty"], "I"),
 ("كوراتينا، شملالي، أربيكوينا", "Coratina, Chemlali, Arbequina", OIL, ["harvestdays", "nagaty"], "I"),
 ("المراقي، وطيقن (سيوة)", "Maraki, Wateken (Siwa)", [0, 1, 2, 2, 3, 3, 4, 5, 5, 6, 7, 7], ["ioc2012"], "I"),
 ("نوع المائدة الأخضر (عام)", "Green table type (general)", GREEN, ["olive_manual"], "L"),
 ("عجيزي شامي، عجيزي عقصي", "Aggezi Shami, Aggezi Akse", GREEN, ["gddegypt", "ioc2012"], "I"),
 ("تفاحي", "Toffahi", [0, 1, 2, 2, 3, 3, 4, 6, 7, 8, 8, 8], ["ioc2012", "toffahi"], "I"),
 ("منزانيللو (أخضر)", "Manzanillo (green)", [0, 1, 2, 2, 3, 3, 4, 5, 7, 8, 8, 8], ["nagaty", "harvestdays"], "I"),
 ("نوع المائدة الأسود (عام)", "Black table type (general)", BLACK, ["olive_manual"], "L"),
 ("منزانيللو (أسود)", "Manzanillo (black)", [0, 1, 2, 2, 3, 3, 4, 5, 6, 7, 8, 8], ["nagaty"], "I"),
 ("حامض", "Hamed", BLACK, ["ioc2012"], "I"),
 ("كالاماتا", "Kalamata", [0, 1, 1, 2, 2, 3, 4, 5, 5, 6, 7, 8], ["gddegypt", "elsoda"], "I"),
]
matrix(MHEAD_AR, MHEAD_EN, [(a, en, ph_cells(seq), k, c) for a, en, seq, k, c in VAR])
facts([
 ("ترتيب التزهير على طريق القاهرة–الإسكندرية: الكرونايكي أبكرها (15–22 مارس) ثم الكوراتينا والمنزانيللو والأربيكوينا ثم البيكوال (29 مارس–7 أبريل)؛ وفي وادي الفارغ الكالاماتا آخرها والعجيزي البلدي أبكرها.", "Flowering order on the Cairo–Alexandria road: Koroneiki earliest (15–22 March), then Coratina, Manzanillo and Arbequina, then Picual (29 March–7 April); at Wadi El-Faregh Kalamata was last and Aggezi Balady first.", ["harvestdays", "gddegypt"], "H"),
 ("الحصاد الأمثل بعد التزهير الكامل: المنزانيللو 166–170 يومًا، البيكوال 184–192، الكوراتينا 193–199، الأربيكوينا 213–217، الكرونايكي 216–224.", "Optimum harvest after full bloom: Manzanillo 166–170 days, Picual 184–192, Coratina 193–199, Arbequina 213–217, Koroneiki 216–224.", ["harvestdays"], "H"),
 ("المراقي يُحصد نوفمبر–ديسمبر والوطيقن أكتوبر–ديسمبر؛ التفاحي مبكر الحمل والتزهير والحصاد.", "Maraki is harvested November–December and Wateken October–December; Toffahi is early in bearing, flowering and harvest.", ["ioc2012"], "H"),
 ("لا يوجد مصدر يفرّق قيم المؤشرات بين أصناف الزيتون؛ الأصناف تختلف في التوقيت فقط، فتُستخدم النطاقات نفسها لكل الأصناف مع تقويم الصنف. مساحة الورقة تختلف بين الأصناف (الدولتشي 9.3 سم² والمشن 4.7 سم²)، ولا يُعرف أثرها على القيم.", "No source separates index values between olive varieties; varieties differ only in timing, so the same bands apply to all varieties with the variety's calendar. Leaf area differs between varieties (Dulci 9.3 cm², Mission 4.7 cm²), and its effect on the values is unknown.", ["gddegypt", "ap_mango"], "I"),
])

h3("s4-3", "4.3 صفات الأصناف التي تؤثر على قراءة المؤشرات", "4.3 Variety traits that affect index readings")
table(["الصنف", "النوع", "الصفة الموثقة"], ["Variety", "Type", "Documented trait"], [
 (["كرونايكي", "زيت", "أعلى نسبة زيت وحجم تاج مع الكوراتينا تحت ري ملحي 5.3 ديسيسيمنز/م؛ أبكر تزهيرًا؛ حصاد 2–16 نوفمبر"], ["Koroneiki", "Oil", "Highest oil and canopy volume with Coratina under saline water 5.3 dS/m; earliest flowering; harvest 2–16 November"], ["assiut", "harvestdays", "nagaty"], "H"),
 (["كوراتينا", "زيت", "أعلى حجم تاج ونسبة زيت تحت الملوحة (وادي سنور)"], ["Coratina", "Oil", "Highest canopy volume and oil under salinity (Wadi Sanour)"], ["assiut"], "H"),
 (["بيكوال", "زيت/ثنائي", "NDVI من Sentinel-2 = 0.24–0.30 في عمر 7 سنوات بالبحيرة تحت ماء 7.01 ديسيسيمنز/م؛ آخر الأصناف تزهيرًا على طريق القاهرة–الإسكندرية"], ["Picual", "Oil/dual", "Sentinel-2 NDVI 0.24–0.30 at 7 years in El-Beheira under 7.01 dS/m water; last to flower on the Cairo–Alexandria road"], ["egs2", "harvestdays"], "H"),
 (["أربيكوينا", "زيت", "أصغر تاج وأقل محصول للشجرة في الأراضي المستصلحة الملحية؛ نسبة غطاء 0.25 في صقلية مقابل 0.45–0.49 لبيليتشي"], ["Arbequina", "Oil", "Smallest canopy and lowest yield per tree on saline reclaimed land; fraction cover 0.25 in Sicily against 0.45–0.49 for Belice"], ["assiut", "sicilyfc"], "M"),
 (["عجيزي شامي", "مائدة أخضر", "متحمل جدًا للإشعاع والجفاف؛ مساحة ورقة صغيرة 5.6 سم²"], ["Aggezi Shami", "Green table", "Very hardy to radiation and drought; small leaf area 5.6 cm²"], ["ioc2012", "gddegypt"], "H"),
 (["تفاحي", "مائدة أخضر", "مبكر التزهير والحصاد"], ["Toffahi", "Green table", "Early flowering and harvest"], ["ioc2012"], "H"),
 (["منزانيللو", "مائدة/ثنائي", "ينضج قبل الأصناف الأخرى بـ15–30 يومًا"], ["Manzanillo", "Table/dual", "Ripens 15–30 days before other cultivars"], ["nagaty"], "H"),
 (["حامض", "مائدة", "متحمل للجفاف والملوحة"], ["Hamed", "Table", "Drought- and salt-tolerant"], ["ioc2012"], "H"),
 (["وطيقن", "زيت (سيوة)", "ينخفض محصوله مع ملوحة مياه الآبار أكثر من الحامض"], ["Wateken", "Oil (Siwa)", "Yield falls with well-water salinity more than Hamed"], ["ioc2012", "siwa"], "H"),
 (["كالاماتا", "مائدة أسود", "آخر الأصناف تزهيرًا؛ مساحة ورقة كبيرة 8.8–9.2 سم²"], ["Kalamata", "Black table", "Latest to flower; large leaf area 8.8–9.2 cm²"], ["gddegypt", "elsoda"], "H"),
 (["دولتشي / مشن", "مائدة", "أكبر مساحة ورقة (9.3–9.9 سم²) / أصغرها (4.7–4.9 سم²)"], ["Dulci / Mission", "Table", "Largest leaf area (9.3–9.9 cm²) / smallest (4.7–4.9 cm²)"], ["gddegypt"], "H"),
])
facts([
 ("الأصناف ذات التاج الأصغر أو الأقل غطاء (مثل الأربيكوينا) تقع في النصف الأدنى من نطاق حجمها، وذات التاج الأكبر تحت الملوحة (كرونايكي، كوراتينا) في النصف الأعلى؛ والأصناف المتحملة للملوحة (حامض، عجيزي شامي) يُتوقع أن تنخفض قراءتها أقل من غيرها تحت الماء المالح.", "Varieties with smaller crowns or lower cover (such as Arbequina) sit in the lower half of their size band, and those with larger crowns under salinity (Koroneiki, Coratina) in the upper half; salt-tolerant varieties (Hamed, Aggezi Shami) are expected to drop less than others under saline water.", ["assiut", "sicilyfc", "ioc2012", "egs2"], "I"),
])

# ===================================================================== 5 bands
h2("s5", "5. نطاقات المؤشرات حسب حجم الشجرة ودقة الصورة", "5. Index Bands by Tree Size and Image Resolution")
p("لكل مؤشر ثلاثة نطاقات لكل حجم: متوسط القطعة بدقة 10 م (ما يقرؤه AgriPulse اليوم من Sentinel-2)، ومتوسط القطعة بدقة 3 م، وبكسل التاج بدقة 3 م (بكسل متمركز على تاج شجرة). النطاق هو المدى الطبيعي لشجرة سليمة مروية؛ القيمة خارج النطاق في الاتجاه السيئ تستحق الفحص. النطاقات ثابتة عبر الأطوار لأن الزيتون مستديم الخضرة ولا يوجد مصدر يفرّقها بين الأطوار؛ التغير الشهري المتوقع في القسم 6.",
  "Each index has three bands per size: block mean at 10 m (what AgriPulse reads today from Sentinel-2), block mean at 3 m, and the crown pixel at 3 m (a pixel centred on a tree crown). A band is the normal range for a healthy irrigated tree; a value outside it in the bad direction deserves a check. Bands are constant across stages because olive is evergreen and no source separates them by stage; the expected monthly change is in Section 6.")
h3("s5-1", "5.1 المؤشرات الضوئية", "5.1 Optical indices")
rows = []
for em in EM:
    for si, s in enumerate(SIZES):
        b10 = band(em, s[2]); b3c = band(em, s[3])
        c3c = b3c if em[7] else "n/a"
        c3b = b10 if em[7] else "n/a"
        rows.append(([em[0], s[0].split(" (")[0], b10, c3b, c3c], [em[1], s[1].split(" (")[0], b10, c3b, c3c], ["gutman"] + em[6], em[10]))
table(["المؤشر", "الحجم", "10 م — متوسط القطعة", "3 م — متوسط القطعة", "3 م — بكسل التاج"],
      ["Index", "Size", "10 m — block mean", "3 m — block mean", "3 m — crown pixel"], rows, "bands")
note("مثال الحساب (NDVI، شجرة متوسطة، 10 م): التربة 0.13 والتاج 0.75؛ الحد الأدنى ⁦0.13 + 0.15 × 0.62 = 0.22⁩، والأعلى ⁦0.13 + 0.40 × 0.62 = 0.38⁩. «غير متاح» = يحتاج نطاق SWIR الذي لا يحمله PlanetScope؛ يُقرأ بدقة 20 م من Sentinel-2.",
     "Worked example (NDVI, medium tree, 10 m): soil 0.13 and canopy 0.75; lower limit 0.13 + 0.15 × 0.62 = 0.22, upper 0.13 + 0.40 × 0.62 = 0.38. 'Not available' = needs the SWIR band PlanetScope lacks; read it at 20 m from Sentinel-2.")
facts([
 ("للمقارنة: دليل مؤشرات المانجو في AgriPulse بدقة 10 م: NDVI صغيرة 0.10–0.22، متوسطة 0.25–0.40، كبيرة 0.65–0.81؛ تاج المانجو أكثف من الزيتون فنطاق الكبيرة أعلى.", "For comparison, AgriPulse's mango index guide at 10 m: NDVI small 0.10–0.22, medium 0.25–0.40, large 0.65–0.81; the mango crown is denser than olive, so its large band is higher.", ["ap_mango"], "H"),
 ("مصر (الرجوة، البحيرة، 2022–2024): بيكوال عمره 7 سنوات، 5 × 6.5 م، أرض رملية طميية، ماء ري ملوحته 7.01 ديسيسيمنز/م: متوسط NDVI من Sentinel-2 = 0.30 ± 0.04 مع النقاطات المدمجة و0.24 ± 0.03 مع الفقاعات؛ وارتبط NDVI سلبيًا بمؤشر الملوحة (r = −0.405).", "Egypt (Regwa, El-Beheira, 2022–2024): seven-year-old Picual, 5 × 6.5 m, sandy loam, irrigation water 7.01 dS/m: mean Sentinel-2 NDVI 0.30 ± 0.04 with online drippers and 0.24 ± 0.03 with bubblers; NDVI correlated negatively with the salinity index (r = −0.405).", ["egs2"], "H"),
 ("بستان سياجي فائق الكثافة بإيطاليا (Sentinel-2، 10 م): متوسط NDVI 0.28–0.81 خلال سنتين؛ صيفًا 0.28–0.36 (متوسط 0.31) في 2020 بعد التطويش والتقليم الجانبي في فبراير 2020، و0.39–0.41 (متوسط 0.40) في 2021؛ ومؤشر مساحة الأوراق 2.17 و3.36 و4.38 للأشجار منخفضة ومتوسطة وعالية الحيوية.", "Super-intensive hedgerow orchard in Italy (Sentinel-2, 10 m): mean NDVI 0.28–0.81 over two years; in summer 0.28–0.36 (mean 0.31) in 2020 after topping and hedging in February 2020, and 0.39–0.41 (mean 0.40) in 2021; leaf area index 2.17, 3.36 and 4.38 for low-, medium- and high-vigour trees.", ["cantini"], "M"),
 ("بساتين تقليدية مطرية في إيبيريا (HLS، 30 م): SAVI بين 0.19 و0.34، وأعلاه في مارس (0.30) وأدناه في سبتمبر (0.24)؛ NDMI بين −0.125 و0.24، وموسميًا من −0.06 في يوليو إلى 0.12–0.14 في ديسمبر.", "Traditional rainfed orchards in Iberia (HLS, 30 m): SAVI 0.19–0.34, highest in March (0.30) and lowest in September (0.24); NDMI −0.125 to 0.24, seasonally from −0.06 in July to 0.12–0.14 in December.", ["iberia"], "M"),
 ("في بستان تقليدي بإيطاليا كان التغير الموسمي في الغطاء يعود كله تقريبًا إلى الحشائش التي تجف صيفًا، بينما بقي غطاء أشجار الزيتون مرتفعًا ثابتًا؛ جذور الحشائش في أول 0.2–0.3 م وجذور الزيتون حتى 0.8–1.0 م.", "In a traditional grove in Italy the seasonal change in cover was almost all due to grass drying in summer, while olive-tree cover stayed high and steady; grass roots occupy the first 0.2–0.3 m and olive roots reach 0.8–1.0 m.", ["battista"], "M"),
 ("التقليم الجائر (حتى 80% من التاج) في نهاية مارس خفّض قيم NDVI في الجزء المقلم من البستان نفسه.", "Heavy pruning (up to 80% of the crown) at the end of March lowered NDVI in the pruned part of the same grove.", ["battista"], "I"),
 ("في الشتاء والربيع قد ترفع الحشائش أو المحاصيل البينية بين الصفوف قيم الحيوية بدقة 10 م فوق النطاق دون علاقة بالأشجار؛ بكسل التاج بدقة 3 م لا يتأثر بذلك.", "In winter and spring, weeds or intercrops between rows can lift 10 m vigour values above the band with nothing to do with the trees; the 3 m crown pixel is not affected.", ["intercrop", "buonaurio", "cantini"], "I"),
])
h3("s5-2", "5.2 المؤشرات الحرارية (لاندسات 30 م)", "5.2 Thermal indices (Landsat 30 m)")
table(["المؤشر", "صغيرة", "متوسطة", "كبيرة", "ملاحظة"], ["Index", "Small", "Medium", "Large", "Note"], [
 (["CWSI (ري كامل)", "0.00–0.30", "0.00–0.30", "0.00–0.30", "مقياس 0 (بلا إجهاد) إلى 1؛ حد 0.30 مأخوذ من ملف المجدول بالقياس على محاصيل أخرى"],
  ["CWSI (full irrigation)", "0.00–0.30", "0.00–0.30", "0.00–0.30", "Scale 0 (no stress) to 1; the 0.30 limit is taken from the Medjool workbook by analogy with other crops"], ["ap_medj_bands", "ap_idx", "berni"], "I"),
 (["CWSI (ري ناقص منظم في تصلّب النواة)", "—", "0.30–0.50", "0.30–0.50", "تصلّب النواة أكثر الأطوار تحملًا للعجز؛ قراءة أعلى مقبولة إذا كان العجز مقصودًا"],
  ["CWSI (regulated deficit at pit hardening)", "—", "0.30–0.50", "0.30–0.50", "Pit hardening is the most deficit-tolerant stage; a higher reading is acceptable if the deficit is intended"], ["ecolive", "haifaguide"], "I"),
 (["SMI", "0.60–1.00", "0.60–1.00", "0.60–1.00", "مقياس 0 (جاف) إلى 1 (رطب)؛ في الري بالتنقيط للأشجار الصغيرة تبتل بقع حول النقاطات فقط فتنخفض قيمة القطعة"],
  ["SMI", "0.60–1.00", "0.60–1.00", "0.60–1.00", "Scale 0 (dry) to 1 (wet); with drip on young trees only spots around emitters are wet, so the block value reads lower"], ["ap_medj_bands", "ap_idx"], "I"),
 (["LST صيفًا (يونيو–أغسطس)", "45–60 °م", "40–52 °م", "35–45 °م", "قيمة القطعة خليط تاج ورمل ساخن؛ كلما زادت التغطية انخفضت"],
  ["LST summer (June–August)", "45–60 °C", "40–52 °C", "35–45 °C", "Block value mixes crown and hot sand; the higher the cover, the lower it reads"], ["ap_idx", "ap_cat"], "I"),
 (["LST شتاءً (ديسمبر–فبراير)", "20–30 °م", "18–27 °م", "15–24 °م", "—"],
  ["LST winter (December–February)", "20–30 °C", "18–27 °C", "15–24 °C", "—"], ["ap_idx"], "I"),
])
note("بدقة 3 م (PlanetScope) لا توجد نطاقات حرارية؛ تُقرأ المؤشرات الحرارية من لاندسات فقط.", "At 3 m (PlanetScope) there are no thermal bands; thermal indices are read from Landsat only.")

h3("s5-3", "5.3 النطاقات في كل مرحلة", "5.3 Bands in each stage")
p("النطاق العددي نفسه لكل المراحل (القسم 5.1)، لكن الموضع المتوقع للقراءة داخل النطاق يتغير مع المرحلة. «أدنى/أوسط/أعلى» = النصف الأدنى أو الوسط أو النصف الأعلى من النطاق العددي.",
  "The numeric band is the same in every stage (Section 5.1), but the expected position of the reading inside the band changes with the stage. 'Lower/middle/upper' = the lower half, middle or upper half of the numeric band.")
POS = {"lo": ("أدنى", "lower"), "mi": ("أوسط", "middle"), "hi": ("أعلى", "upper")}
STAGE_POS = {  # phase -> (vigour, ndmi, note_ar, note_en)
 0: ("lo", "hi", "بعد التقليم الشتوي تنخفض الحيوية؛ الحشائش ترفع قراءة 10 م", "Vigour drops after winter pruning; weeds lift the 10 m reading"),
 1: ("lo", "hi", "النمو الربيعي يبدأ؛ أوراق جديدة ترفع NDRE وGNDVI", "Spring growth starts; new leaves lift NDRE and GNDVI"),
 2: ("mi", "mi", "أثر الأزهار البيضاء صغير؛ رطوبة > 80% خطر على العقد", "White flowers have little effect; humidity > 80% threatens fruit set"),
 3: ("mi", "mi", "أسرع نمو للأفرع (مايو): الحيوية ترتفع داخل النطاق", "Fastest shoot growth (May): vigour rises within the band"),
 4: ("hi", "lo", "الكاولين من يونيو يخفض NDVI/GNDVI/NDRE ويرفع BSI؛ ري ناقص مقصود يرفع CWSI", "Kaolin from June lowers NDVI/GNDVI/NDRE and raises BSI; intended deficit raises CWSI"),
 5: ("hi", "lo", "أعلى ET₀؛ NDMI عند أدناه وCWSI في الذروة", "Highest ET₀; NDMI at its lowest and CWSI at its peak"),
 6: ("hi", "mi", "إيقاف الري قبل الحصاد في زيتون الزيت يرفع CWSI", "Stopping irrigation before harvest in oil olives raises CWSI"),
 7: ("hi", "mi", "انخفاض صغير ممكن بعد الجني", "A small drop is possible after picking"),
 8: ("mi", "hi", "النمو متوقف؛ الحشائش الشتوية تبدأ", "Growth stopped; winter weeds begin"),
}
INV = {"lo": "hi", "hi": "lo", "mi": "mi"}
for ph in range(9):
    vg, wm, na, ne = STAGE_POS[ph]
    h3(f"s5-3-{ph}", f"5.3.{ph+1} {PH[ph][0]}", f"5.3.{ph+1} {PH[ph][1]}")
    rows = []
    for em in EM:
        code = em[0]
        pos = vg if code in ("NDVI", "EVI", "SAVI", "MSAVI", "GNDVI", "NDRE") else INV[vg] if code in ("NDWI", "BSI") else wm if code == "NDMI" else INV[wm]
        b = [band(em, s[2]) for s in SIZES]
        c3 = " / ".join(band(em, s[3]) for s in SIZES) if em[7] else "n/a"
        rows.append(([code, b[0], b[1], b[2], c3, POS[pos][0]], [code, b[0], b[1], b[2], c3, POS[pos][1]], ["gutman"] + em[6], em[10]))
    th = ("ري كامل 0.00–0.30" if ph not in (4, 5, 6) else ("0.30–0.50 مع ري ناقص مقصود" if ph == 4 else "0.00–0.30؛ أعلى إذا أُوقف الري"))
    te = ("Full irrigation 0.00–0.30" if ph not in (4, 5, 6) else ("0.30–0.50 with intended deficit" if ph == 4 else "0.00–0.30; higher if irrigation stops"))
    season_ar = "شتاء" if ph in (0, 1, 8) else "صيف" if ph in (3, 4, 5) else "انتقالي"
    season_en = "winter" if ph in (0, 1, 8) else "summer" if ph in (3, 4, 5) else "transitional"
    rows.append((["CWSI", th, th, th, "n/a", "—"], ["CWSI", te, te, te, "n/a", "—"], ["ap_medj_bands", "ecolive", "haifaguide"], "I"))
    rows.append((["LST", f"نطاق ال{season_ar}", f"نطاق ال{season_ar}", f"نطاق ال{season_ar}", "n/a", "—"], ["LST", f"{season_en} band", f"{season_en} band", f"{season_en} band", "n/a", "—"], ["ap_idx"], "I"))
    rows.append((["SMI", "0.60–1.00", "0.60–1.00", "0.60–1.00", "n/a", "—"], ["SMI", "0.60–1.00", "0.60–1.00", "0.60–1.00", "n/a", "—"], ["ap_medj_bands"], "I"))
    table(["المؤشر", "صغيرة 10 م", "متوسطة 10 م", "كبيرة 10 م", "3 م بكسل التاج (ص / م / ك)", "الموضع المتوقع"],
          ["Index", "Small 10 m", "Medium 10 m", "Large 10 m", "3 m crown pixel (S / M / L)", "Expected position"], rows, "bands")
    note(na, ne)

# ===================================================================== 6 month by month
h2("s6", "6. التقويم الشهري لكل مؤشر (12 شهرًا × الأطوار × الأحجام)", "6. Month-by-Month Calendar of Each Index (12 months × stages × sizes)")
p("لكل مؤشر جدول: صف المراحل لنوع الزيت ونوع المائدة، ثم الاتجاه المتوقع لكل حجم شجرة شهرًا بشهر، ثم النطاق. الاتجاه استنتاج خبير مبني على توقيت النمو الخضري والتقليم والإجهاد الموثق في المصادر.",
  "Each index has a table: the phase row for the oil and table types, then the expected direction for each tree size month by month, then the band. The direction is expert inference built on the timing of shoot growth, pruning and stress documented in the sources.")
h3("s6-rates", "6.1 المعدلات بالأرقام شهرًا بشهر", "6.1 Rates in figures, month by month")
p("ثلاثة أنواع من الأرقام: من مصدر، ومحسوبة من أرقام مصادر (الحساب معروض)، ومتوقعة باستنتاج خبير. تُظهر أن التغير الموسمي في مؤشرات الحيوية لأشجار الزيتون الكبيرة أصغر غالبًا من حد ±0.02 في AgriPulse، بينما يكفي تغير NDMI في الخريف لقراءة «يرتفع».",
  "Three kinds of figures: from a source, calculated from source figures (arithmetic shown), and expected by expert inference. They show that the seasonal change in vigour indices of large olive trees is mostly smaller than AgriPulse's ±0.02 band, while the autumn NDMI change is enough to read 'rising'.")
matrix(MHEAD_AR, MHEAD_EN, [
 ("مراحل نوع الزيت", "Oil-type phases", ph_cells(OIL), ["olive_manual"], "L"),
 ("ماء زيتون الزيت، م³/هكتار/يوم (هايفا)", "Water, oil olives, m³/ha/day (Haifa)", m(["—", "—", "19.8", "25.6", "43.5", "43.5", "44.0", "38.0", "29.7", "14.0", "—", "—"]), ["haifaguide"], "M"),
 ("ماء زيتون المائدة، م³/هكتار/يوم (هايفا)", "Water, table olives, m³/ha/day (Haifa)", m(["—", "—", "17", "26", "26", "22", "20", "17", "11", "5", "—", "—"]), ["haifaguide"], "M"),
 ("تغير ماء زيتون الزيت عن الشهر السابق", "Change in oil-olive water from previous month", m(["—", "—", "—", "+5.8", "+17.9", "0", "+0.5", "−6.0", "−8.3", "−15.7", "—", "—"]), ["haifaguide"], "L"),
 ("الحرارة العظمى °م (البحيرة)", "Max temperature °C (El-Beheira)", m(["16.5–20.3", "18.8–19.0", "20.6–25.3", "28.9–30.5", "32.7–33.0", "36.8–37.0", "37.8–39.9", "37.9–38.9", "36.2–37.3", "30.3–31.6", "24.9–27.3", "19.0–22.8"]), ["egs2"], "H"),
 ("SAVI مرصود (إيبيريا) والتغير الشهري", "Observed SAVI (Iberia) and monthly change", m(["", "", "0.30", "", "", "", "", "", "0.24", "", "", ""]), ["iberia"], "M"),
 ("NDMI مرصود (إيبيريا)", "Observed NDMI (Iberia)", m(["", "", "", "", "", "", "−0.06", "", "", "", "", "0.12–0.14"]), ["iberia"], "M"),
])
facts([
 ("⁦SAVI: (0.24 − 0.30) ÷ 6 = −0.010⁩ شهريًا، أي داخل حد ±0.02 «ثابت» في معظم الأشهر.", "SAVI: (0.24 − 0.30) ÷ 6 months = −0.010 a month, i.e. inside the ±0.02 'stable' band in most months.", ["iberia", "ap_trend"], "L"),
 ("⁦NDMI: (0.13 − (−0.06)) ÷ 5 = +0.038⁩ شهريًا من يوليو إلى ديسمبر، فوق حد +0.02، فيُتوقع أن يقرأ «يرتفع» في الخريف.", "NDMI: (0.13 − (−0.06)) ÷ 5 months = +0.038 a month from July to December, above +0.02, so it is expected to read 'rising' in autumn.", ["iberia", "ap_trend"], "L"),
 ("الفرق بين أنظمة الري في البحيرة (⁦0.30 − 0.24 = 0.06⁩ في NDVI) أكبر من التغير الموسمي المتوقع، فالمقارنة بين القطع في التاريخ نفسه أقوى من الاتجاه الزمني لكشف مشكلات الري والملوحة.", "The difference between irrigation systems in El-Beheira (0.30 − 0.24 = 0.06 in NDVI) is larger than the expected seasonal change, so comparing blocks on the same date is stronger than the time trend for detecting irrigation and salinity problems.", ["egs2"], "L"),
 ("التعافي بعد التطويش في إيطاليا: متوسط NDVI الصيفي 0.31 في 2020 و0.40 في 2021 (+0.09 في سنة)، أي نحو +0.0075 شهريًا.", "Recovery after topping in Italy: summer NDVI mean 0.31 in 2020 and 0.40 in 2021 (+0.09 in a year), about +0.0075 a month.", ["cantini"], "L"),
 ("إجهاد الجفاف الشديد (−3.5 إلى −4 ميجاباسكال) خفّض NDVI التاج 0.02–0.04 فقط (⁦0.733 → 0.692⁩)؛ بتغطية 30% يعادل ذلك نحو 0.01 في متوسط بكسل 10 م، أي أقل من حد ±0.02؛ فالمؤشرات الحرارية وNDMI أنسب لكشف العطش من NDVI.", "Severe drought stress (−3.5 to −4 MPa) lowered crown NDVI by only 0.02–0.04 (⁦0.733 → 0.692⁩); at 30% cover that is about 0.01 in a 10 m pixel mean, below the ±0.02 band; thermal indices and NDMI are better than NDVI for detecting thirst.", ["ystem", "gutman"], "L"),
])
h3("s6-stage", "6.2 المعدلات طورًا بطور", "6.2 Rates stage by stage")
table(["المرحلة", "الماء (زيت) بداية ← نهاية، م³/هكتار/يوم", "اتجاه الحيوية المتوقع", "فرق NDVI المتوقع خلال 30 يومًا (كبيرة، 10 م)", "قراءة AgriPulse المتوقعة"],
      ["Stage", "Water (oil) start → end, m³/ha/day", "Expected vigour direction", "Expected 30-day NDVI delta (large, 10 m)", "Expected AgriPulse reading"], [
 ([PH[0][0], "—", "↘ بعد التقليم", "−0.02 أو أكثر بعد تقليم جائر", "ينخفض"], [PH[0][1], "—", "↘ after pruning", "−0.02 or more after heavy pruning", "falling"], ["haifaguide", "battista"], "I"),
 ([PH[1][0], "— ← 19.8", "↗", "حتى +0.02", "ثابت أو يرتفع"], [PH[1][1], "— → 19.8", "↗", "up to +0.02", "stable or rising"], ["haifaguide", "gddegypt"], "I"),
 ([PH[2][0], "19.8 ← 25.6", "↗", "+0.01 إلى +0.02", "ثابت أو يرتفع"], [PH[2][1], "19.8 → 25.6", "↗", "+0.01 to +0.02", "stable or rising"], ["haifaguide"], "I"),
 ([PH[3][0], "25.6 ← 43.5", "↗ الأسرع", "+0.02 إلى +0.03", "يرتفع"], [PH[3][1], "25.6 → 43.5", "↗ fastest", "+0.02 to +0.03", "rising"], ["haifaguide", "gddegypt"], "I"),
 ([PH[4][0], "43.5 ← 44.0", "→", "قريب من 0 (أو سالب بعد الكاولين)", "ثابت"], [PH[4][1], "43.5 → 44.0", "→", "near 0 (or negative after kaolin)", "stable"], ["haifaguide", "alikaolin"], "I"),
 ([PH[5][0], "44.0 ← 38.0", "→", "قريب من 0", "ثابت"], [PH[5][1], "44.0 → 38.0", "→", "near 0", "stable"], ["haifaguide"], "I"),
 ([PH[6][0], "38.0 ← 29.7", "→", "قريب من 0", "ثابت"], [PH[6][1], "38.0 → 29.7", "→", "near 0", "stable"], ["haifaguide"], "I"),
 ([PH[7][0], "29.7 ← 14.0", "→ أو ↘ قليلًا", "0 إلى −0.02", "ثابت"], [PH[7][1], "29.7 → 14.0", "→ or slightly ↘", "0 to −0.02", "stable"], ["haifaguide"], "I"),
 ([PH[8][0], "14.0 ← —", "→", "قريب من 0؛ الحشائش ترفعه", "ثابت أو يرتفع (حشائش)"], [PH[8][1], "14.0 → —", "→", "near 0; weeds lift it", "stable or rising (weeds)"], ["haifaguide", "battista"], "I"),
])

matrix(MHEAD_AR, MHEAD_EN, [
 ("معامل المحصول Kc للزيتون (الفاو-56، إسبانيا، تغطية 60%)", "Olive crop coefficient Kc (FAO-56, Spain, 60% cover)", m(["0.50", "0.50", "0.65", "0.60", "0.55", "0.50", "0.45", "0.45", "0.55", "0.60", "0.65", "0.50"]), ["fao56"], "M"),
 ("نمو الأفرع (وادي الفارغ)", "Shoot growth (Wadi El-Faregh)", m([("أدنى", "minimal")] * 4 + [("الأسرع", "fastest")] + [("مستمر", "continues")] * 3 + [("صفر", "zero")] * 3 + [("أدنى", "minimal")]), ["gddegypt", "ucpheno"], "H"),
 ("عمليات تؤثر على القراءة", "Operations that affect readings", m([("تقليم", "pruning"), ("تقليم حتى منتصفه", "pruning to mid-month"), ("حشائش", "weeds"), ("حشائش", "weeds"), ("عزيق/جفاف الحشائش", "tillage/weeds dry"), ("كاولين يبدأ", "kaolin starts"), ("كاولين", "kaolin"), ("كاولين", "kaolin"), ("كاولين", "kaolin"), ("حصاد (أخضر/أسود)", "harvest (table)"), ("حصاد (زيت)؛ نحاس", "harvest (oil); copper"), ("أمطار الساحل؛ حشائش", "coastal rain; weeds")]), ["haifaguide", "alikaolin", "maazrraty", "uccost"], "I"),
])
note("الكاولين يكوّن غشاءً أبيض على الأوراق يرفع الانعكاس المرئي؛ يُتوقع أن يخفض NDVI وGNDVI وNDRE ويرفع BSI بعد كل رشة (كل أسبوعين من يونيو)، فلا يُقرأ الانخفاض كإجهاد قبل مراجعة سجل الرش.",
     "Kaolin forms a white film on leaves that raises visible reflectance; NDVI, GNDVI and NDRE are expected to fall and BSI to rise after each spray (every two weeks from June), so do not read the fall as stress before checking the spray record.")

VIG = {"L": "dffuuufffffff"[:12], "M": "ffuuuuffffff", "S": "ffuuuuuuffff"}
VIG["L"] = "dfuuufffffff"
WAT = "fffdddffuuuf"     # NDMI large/medium
WATS = "fffddddduuuf"    # NDMI small
LSTD = "fuuuuuffdddf"
CW = "ffffuuffddff"
def inv(s): return s.replace("u", "x").replace("d", "u").replace("x", "d")

PHASE_ROWS = [("مراحل نوع الزيت", "Oil-type phases", ph_cells(OIL), ["olive_manual"], "L"),
              ("مراحل المائدة الأخضر", "Green-table phases", ph_cells(GREEN), ["olive_manual"], "L")]
SZ_AR = {"S": "صغيرة", "M": "متوسطة", "L": "كبيرة"}; SZ_EN = {"S": "Small", "M": "Medium", "L": "Large"}

def idx_table(code, ar, en, pats, refs, em=None, extra=None):
    h3(f"s6-{code.lower()}", f"6.{len([b for b in B if b[0]=='h3' and b[1].startswith('s6-')])+1} {code} — {ar}", f"6.{len([b for b in B if b[0]=='h3' and b[1].startswith('s6-')])+1} {code} — {en}")
    rows = list(PHASE_ROWS)
    for sz in ("L", "M", "S"):
        rows.append((f"الاتجاه — {SZ_AR[sz]}", f"Direction — {SZ_EN[sz]}", trend(pats[sz]), refs, "I"))
    if em is not None:
        for si, sz in enumerate(("S", "M", "L")):
            s = SIZES[si]
            b10 = band(em, s[2]); b3 = band(em, s[3]) if em[7] else ("غير متاح بدقة 3 م", "not available at 3 m")
            ar_t = f"10 م: {b10} · 3 م بكسل التاج: {b3 if isinstance(b3, str) else b3[0]}"
            en_t = f"10 m: {b10} · 3 m crown pixel: {b3 if isinstance(b3, str) else b3[1]}"
            rows.append((f"النطاق — {SZ_AR[sz]}", f"Band — {SZ_EN[sz]}", [(ar_t, en_t, "", 12)], ["gutman"] + em[6], em[10]))
    if extra:
        rows += extra
    matrix(MHEAD_AR, MHEAD_EN, rows)

EMD = {e[0]: e for e in EM}
VREF = ["gddegypt", "ucpheno", "haifaguide"]
def obs(vals):
    return [((v, v, "fl", 1) if v else ("", "", "", 1)) for v in vals]
OBS = {
 "SAVI": [("مرصود: بساتين مطرية تقليدية، إيبيريا (HLS 30 م)", "Observed: rainfed traditional orchards, Iberia (HLS 30 m)", obs(["", "", "0.30", "", "", "", "", "", "0.24", "", "", ""]), ["iberia"], "M")],
 "NDVI": [("مرصود: بيكوال 7 سنوات، البحيرة، مصر (متوسط الموسمين)", "Observed: 7-year Picual, El-Beheira, Egypt (two-season mean)", [("0.24–0.30 (حسب نظام الري)", "0.24–0.30 (by irrigation system)", "fl", 12)], ["egs2"], "H"),
          ("مرصود: بستان سياجي، إيطاليا، صيفًا", "Observed: hedgerow orchard, Italy, summer", obs(["", "", "", "", "", "", "0.28–0.41", "0.28–0.41", "0.28–0.41", "", "", ""]), ["cantini"], "M")],
}
for code, ar, en in [("NDVI", "الغطاء النباتي", "vegetation"), ("EVI", "الغطاء النباتي المحسّن", "enhanced vegetation"),
                     ("SAVI", "المعدّل للتربة", "soil-adjusted"), ("MSAVI", "المعدّل لأثر التربة", "modified soil-adjusted"),
                     ("GNDVI", "الأخضر", "green"), ("NDRE", "الحافة الحمراء", "red edge")]:
    idx_table(code, ar, en, VIG, VREF + (["alikaolin"] if code in ("NDVI", "GNDVI", "NDRE") else []), EMD[code], OBS.get(code))
idx_table("NDWI", "الماء (McFeeters)", "water (McFeeters)", {k: inv(v) for k, v in VIG.items()}, VREF, EMD["NDWI"])
idx_table("NDMI", "رطوبة الأوراق", "leaf moisture", {"L": WAT, "M": WAT, "S": WATS}, ["ecolive", "haifaguide", "iberia"], EMD["NDMI"],
          [("مرصود: بساتين مطرية تقليدية، إيبيريا (HLS 30 م، موسمي)", "Observed: rainfed traditional orchards, Iberia (HLS 30 m, seasonal)", obs(["", "", "", "", "", "", "−0.06", "", "", "", "", "0.12–0.14"]), ["iberia"], "M")])
idx_table("MSI", "إجهاد الرطوبة", "moisture stress", {"L": inv(WAT), "M": inv(WAT), "S": inv(WATS)}, ["ecolive", "haifaguide"], EMD["MSI"])
idx_table("BSI", "التربة العارية", "bare soil", {k: inv(v) for k, v in VIG.items()}, VREF + ["buonaurio"], EMD["BSI"])
idx_table("LST", "حرارة السطح", "land surface temperature", {"L": LSTD, "M": LSTD, "S": LSTD}, ["ap_idx"], None,
          [("النطاق", "Band", [("صيفًا: صغيرة 45–60، متوسطة 40–52، كبيرة 35–45 °م · شتاءً: 20–30 / 18–27 / 15–24 °م", "Summer: small 45–60, medium 40–52, large 35–45 °C · winter: 20–30 / 18–27 / 15–24 °C", "", 12)], ["ap_idx"], "I")])
idx_table("CWSI", "إجهاد المحصول المائي", "crop water stress", {"L": CW, "M": CW, "S": CW}, ["ecolive", "haifaguide", "berni"], None,
          [("النطاق", "Band", [("ري كامل 0.00–0.30 لكل الأحجام؛ ري ناقص مقصود في تصلّب النواة 0.30–0.50؛ زيتون الزيت قد يرتفع قبل الحصاد مع إيقاف الري", "Full irrigation 0.00–0.30 for all sizes; intended deficit at pit hardening 0.30–0.50; oil olives may rise before harvest when irrigation stops", "", 12)], ["ap_medj_bands", "haifaguide"], "I")])
idx_table("SMI", "رطوبة التربة", "soil moisture", {"L": inv(CW), "M": inv(CW), "S": inv(CW)}, ["ecolive", "ap_idx"], None,
          [("النطاق", "Band", [("0.60–1.00 لكل الأحجام", "0.60–1.00 for all sizes", "", 12)], ["ap_medj_bands"], "I")])

h3("s6-year", "6.16 السنة في لمحة", "6.16 The year at a glance")
LV = {"l": ("منخفض", "low", "dn"), "m": ("متوسط", "mid", "fl"), "h": ("مرتفع", "high", "up"), "p": ("ذروة", "peak", "up")}
def lv(s): return [(LV[x][0], LV[x][1], LV[x][2], 1) for x in s]
matrix(MHEAD_AR, MHEAD_EN, [
 ("مراحل نوع الزيت", "Oil-type phases", ph_cells(OIL), ["olive_manual"], "L"),
 ("الحيوية (NDVI، SAVI، MSAVI، EVI) — كبيرة", "Vigour (NDVI, SAVI, MSAVI, EVI) — large", lv("llmmhhhhhhhm"), ["gddegypt", "haifaguide", "iberia"], "I"),
 ("الحافة الحمراء والأخضر (NDRE، GNDVI)", "Red edge and green (NDRE, GNDVI)", lv("llmhhhhhhhmm"), ["gddegypt", "jaen"], "I"),
 ("ماء الأوراق NDMI", "Leaf water NDMI", lv("hhhmmllllmhp"), ["iberia", "ecolive"], "I"),
 ("MSI (معكوس)", "MSI (inverse)", lv("llllmhpphmll"), ["iberia", "ap_idx"], "I"),
 ("التربة العارية BSI (10 م)", "Bare soil BSI (10 m)", lv("lllmhhhhhmml"), ["battista", "alikaolin"], "I"),
 ("LST", "LST", lv("llmhhppphmll"), ["egs2", "ap_idx"], "I"),
 ("CWSI", "CWSI", lv("lllmhhpphmll"), ["haifaguide", "ecolive"], "I"),
 ("SMI", "SMI", lv("hhhmmlllmmhh"), ["ap_idx"], "I"),
])

# ===================================================================== 7 weather
h2("s7", "7. المؤشرات الجوية وأطوار الزيتون", "7. Weather Indices and Olive Stages")
h3("s7-1", "7.1 الحدود الحرجة لكل مؤشر جوي", "7.1 Critical thresholds for each weather index")
table(["المؤشر الجوي", "الطور", "الحد أو العلاقة"], ["Weather index", "Stage", "Threshold or relation"], [
 (["temperature", "السكون (تحفيز الأزهار)", "التزهير يحتاج برودة: 75 يومًا على الأقل تحت 15 °م قد تلزم؛ في نظام 28/22 °م لم تزهر الأشجار، وفي 16/10 °م أزهر 86% من البراعم"],
  ["temperature", "Rest (flower induction)", "Flowering needs cold: at least 75 days below 15 °C may be required; at 28/22 °C trees did not flower, at 16/10 °C 86% of buds flowered"], ["haberman"], "M"),
 (["temperature", "كل الأطوار", "الحرارة اللازمة: 10 °م لاستئناف النمو، 15 °م للبراعم الزهرية، 18 °م للتزهير والعقد، 20 °م حتى التلوّن، 15 °م للنضج، 5 °م للسكون"],
  ["temperature", "All stages", "Thermal needs: 10 °C to resume growth, 15 °C for flower buds, 18 °C for flowering and set, 20 °C to colour change, 15 °C to ripening, 5 °C to rest"], ["ecolive"], "M"),
 (["temperature", "التزهير", "الحرارة العالية نهارًا وليلًا (30/20 °م) تضعف إنبات حبوب اللقاح وتسبب موت الأزهار"],
  ["temperature", "Flowering", "High day and night temperatures (30/20 °C) impair pollen germination and cause flower death"], ["maniriho"], "M"),
 (["temperature", "نمو الثمرة وتراكم الزيت", "الحرارة فوق 25 °م تقلل وزن الثمرة والزيت"], ["temperature", "Fruit growth and oil", "Temperatures above 25 °C reduce fruit weight and oil"], ["fruitgrowth"], "M"),
 (["gdd_base15", "تفتح البراعم ← التزهير الكامل", "بأساس 15 °م من تفتح البراعم: 70–105 (2002) و113–169 (2003) حتى التزهير الكامل في ستة أصناف مائدة؛ تحسبه AgriPulse يوميًا، والمتجمع الحالي بأساس 10 من 1 يناير"],
  ["gdd_base15", "Bud break → full bloom", "Base 15 °C from bud break: 70–105 (2002) and 113–169 (2003) to full bloom in six table cultivars; AgriPulse computes it daily, while its current cumulative series is base 10 from 1 January"], ["gddegypt", "ap_der"], "H"),
 (["frost_risk", "السكون والبراعم", "البراعم تتضرر تحت −5 °م والأفرع الكبيرة تحت −10 °م؛ يحتاج الزيتون 150 يومًا خالية من الصقيع"],
  ["frost_risk", "Rest and buds", "Buds are damaged below −5 °C and large branches below −10 °C; olive needs 150 frost-free days"], ["haifaguide", "iraq"], "M"),
 (["humidity", "التزهير", "رطوبة أعلى من 80% تسبب سقوط الأزهار والإصابة بالحشرات المفرزة للعسلة؛ الأنسب 40–65%"],
  ["humidity", "Flowering", "Humidity above 80% causes flower drop and honeydew insects; 40–65% is best"], ["haifaguide"], "M"),
 (["humidity", "الشتاء–الربيع", "حوريات البسيلا أنشط عند رطوبة 67.6–69.4% وحرارة صغرى 13.3–13.9 °م وعظمى 25.3–26.3 °م"],
  ["humidity", "Winter–spring", "Psyllid nymphs most active at 67.6–69.4% humidity, minimum 13.3–13.9 °C and maximum 25.3–26.3 °C"], ["psyllid"], "H"),
 (["leaf_wetness", "الخريف–الربيع", "عين الطاووس: العدوى المثلى نحو 20 °م مع بلل قصير أو 15 °م مع بلل طويل؛ تتكون الجراثيم عند 5–25 °م"],
  ["leaf_wetness", "Autumn–spring", "Peacock spot: infection optimal at about 20 °C with short wetness or 15 °C with long wetness; spores form at 5–25 °C"], ["buonaurio"], "H"),
 (["rainfall", "التزهير", "المطر أثناء التزهير قد يقلل العقد"], ["rainfall", "Flowering", "Rain at flowering can reduce fruit set"], ["ecolive"], "M"),
 (["evapotranspiration / rain_et_balance", "تمايز البراعم ← العقد؛ نمو الثمرة", "الفترات الحرجة للماء؛ تصلّب النواة الأكثر تحملًا للعجز؛ الاحتياج = Kc × ET₀ مع Kc شهري 0.45–0.65"],
  ["evapotranspiration / rain_et_balance", "Bud differentiation → set; fruit growth", "Water-critical periods; pit hardening most deficit-tolerant; demand = Kc × ET₀ with monthly Kc 0.45–0.65"], ["ecolive", "haifaguide", "fao56"], "M"),
 (["drought_spi", "كل الأطوار", "في بساتين الزيتون الإيبيرية ارتبط SAVI وNDMI بمؤشر الجفاف بتأخر نحو شهرين"],
  ["drought_spi", "All stages", "In Iberian olive orchards SAVI and NDMI tracked the drought index with a lag of about two months"], ["iberia"], "L"),
 (["heat_stress (THI)", "كل الأطوار", "THI مأخوذ من علوم الإنتاج الحيواني؛ للزيتون تُستخدم حدود الحرارة أعلاه (25 °م للزيت و30/20 °م للتزهير) بدلًا منه"],
  ["heat_stress (THI)", "All stages", "THI comes from livestock science; for olive use the temperature limits above (25 °C for oil, 30/20 °C at flowering) instead"], ["ap_wx", "fruitgrowth", "maniriho"], "I"),
 (["wind", "التزهير", "الزيتون يُلقح بالرياح؛ الرياح الحارة الجافة وقت التزهير قد تجفف المياسم (استنتاج)"],
  ["wind", "Flowering", "Olive is wind-pollinated; hot dry winds at flowering may dry the stigmas (inference)"], ["haberman"], "I"),
 (["radiation", "تكوين الأزهار", "الأشجار القوية في ضوء كامل تعطي أزهارًا كاملة أكثر"], ["radiation", "Flower formation", "Vigorous trees in full sun produce more perfect flowers"], ["maniriho"], "M"),
 (["temperature (أدنى) + fly", "الصيف", "الحرارة العالية صيفًا تقتل بيض ذبابة الزيتون: نحو 50% عند دورة 18–35 °م ولا فقس عند 18–37.8 °م"],
  ["temperature (max) + fly", "Summer", "High summer heat kills olive-fly eggs: about 50% at an 18–35 °C cycle and no hatch at 18–37.8 °C"], ["heatfly"], "M"),
])
h3("s7-2", "7.2 التقويم الشهري للمؤشرات الجوية", "7.2 Monthly calendar of weather indices")
X, O = ("●", "●"), ("", "")
def mark(months): return [(X[0], X[1], "up", 1) if i in months else ("", "", "", 1) for i in range(12)]
matrix(MHEAD_AR, MHEAD_EN, [
 ("مراحل نوع الزيت", "Oil-type phases", ph_cells(OIL), ["olive_manual"], "L"),
 ("ساعات تحت 15 °م (تحفيز الأزهار)", "Hours below 15 °C (flower induction)", mark([0, 1, 10, 11]), ["haberman"], "M"),
 ("خطر الصقيع", "Frost risk", mark([0, 1, 11]), ["haifaguide"], "I"),
 ("gdd_base15 من تفتح البراعم", "gdd_base15 from bud break", mark([2, 3, 4]), ["gddegypt"], "H"),
 ("رطوبة > 80% ومطر وقت التزهير", "Humidity > 80% and rain at flowering", mark([2, 3, 4]), ["haifaguide", "ecolive"], "M"),
 ("حرارة 30/20 °م وقت التزهير", "30/20 °C heat at flowering", mark([3, 4]), ["maniriho"], "I"),
 ("ET₀ والعجز المائي (فترات حرجة)", "ET₀ and water deficit (critical periods)", mark([2, 3, 4, 5, 7, 8]), ["ecolive", "haifaguide"], "M"),
 ("حرارة > 25 °م (الزيت)", "Heat > 25 °C (oil)", mark([6, 7, 8]), ["fruitgrowth"], "I"),
 ("بلل الأوراق (عين الطاووس)", "Leaf wetness (peacock spot)", mark([0, 1, 2, 3, 9, 10, 11]), ["buonaurio"], "M"),
 ("SPI-90 (أثر متأخر شهرين)", "SPI-90 (two-month lagged effect)", mark(list(range(12))), ["iberia"], "L"),
])

h3("s7-3", "7.3 القيم الجوية الشهرية في بستان زيتون مصري (الرجوة، البحيرة، 2022–2024)", "7.3 Monthly weather values at an Egyptian olive orchard (Regwa, El-Beheira, 2022–2024)")
p("قيم شهرية لموسمي 2022–2023 و2023–2024 (المدى بين الموسمين) من بيانات ناسا اليومية المستخدمة في دراسة بستان البيكوال؛ المطر الشهري كان أقل من 1.2 مم/يوم في كل الأشهر. تُستخدم كمرجع لقراءة المؤشرات الجوية في AgriPulse لمناطق غرب الدلتا.",
  "Monthly values for the 2022–2023 and 2023–2024 seasons (range between seasons) from the daily NASA data used in the Picual orchard study; rainfall was below 1.2 mm/day in every month. Use them as a reference for reading AgriPulse weather indices in West Delta areas.")
matrix(MHEAD_AR, MHEAD_EN, [("مراحل نوع الزيت", "Oil-type phases", ph_cells(OIL), ["olive_manual"], "L")] + [
 ("الحرارة الصغرى °م", "Min temperature °C", m(['5.2–8.2', '6.3–6.5', '6.8–10.5', '12.5–12.7', '15.9–16.4', '20.3–20.7', '20.6–22.1', '22.0–22.5', '20.9–21.9', '17.5–18.9', '13.1–14.7', '8.8–11.2']), ["egs2"], "H"),
 ("الحرارة العظمى °م", "Max temperature °C", m(['16.5–20.3', '18.8–19.0', '20.6–25.3', '28.9–30.5', '32.7–33.0', '36.8–37.0', '37.8–39.9', '37.9–38.9', '36.2–37.3', '30.3–31.6', '24.9–27.3', '19.0–22.8']), ["egs2"], "H"),
 ("الرطوبة النسبية %", "Relative humidity %", m(['65.2–68.8', '62.7–67.7', '48.5–62.0', '48.2–49.2', '44.9', '43.0–45.6', '44.2–47.0', '47.4–49.1', '47.8–51.0', '58.8–59.5', '60.9–63.1', '64.7–69.6']), ["egs2"], "H"),
 ("سرعة الرياح م/ث", "Wind speed m/s", m(['2.2–2.5', '2.4–2.5', '2.9–3.0', '3.1–4.6', '3.3–5.4', '3.4–6.0', '3.3–5.6', '3.2–5.2', '3.1–4.8', '2.9–4.3', '2.3', '2.3–2.6']), ["egs2"], "H"),
 ("الإشعاع W/m²", "Radiation W/m²", m(['73.4', '92.3', '113.9', '132.9–138.2', '146.7–152.6', '154.8–161.0', '154.0–160.2', '141.3–147.0', '123.5–128.5', '100.2–104.3', '74.4–85.7', '85.7']), ["egs2"], "H"),
])
facts([
 ("الحرارة العظمى تجاوزت 25 °م من أبريل إلى أكتوبر (28.9–39.9 °م)، أي طوال نمو الثمرة وتراكم الزيت؛ والصغرى كانت 5.2–8.2 °م في يناير، فيتوفر جزء من البرودة اللازمة للتزهير.", "Maximum temperature exceeded 25 °C from April to October (28.9–39.9 °C), i.e. throughout fruit growth and oil accumulation; the minimum was 5.2–8.2 °C in January, giving part of the cold needed for flowering.", ["egs2", "fruitgrowth", "haberman"], "I"),
 ("الرطوبة النسبية وقت التزهير (مارس–أبريل) كانت 48–62%، أقل من حد 80% الذي يسبب سقوط الأزهار.", "Relative humidity at flowering (March–April) was 48–62%, below the 80% limit that causes flower drop.", ["egs2", "haifaguide"], "I"),
 ("الاحتياج المائي في الدراسة = ET₀ × Kc × Kr ÷ كفاءة الري، حيث Kr = التغطية + 0.15 × (1 − التغطية)؛ وهي الصيغة نفسها التي تربط حجم الشجرة بالمؤشرات الجوية.", "The study's water need = ET₀ × Kc × Kr ÷ irrigation efficiency, with Kr = cover + 0.15 × (1 − cover); the same formula links tree size to the weather indices.", ["egs2"], "H"),
])

# ===================================================================== 8 phase by phase
h2("s8", "8. طورًا بطور: ما يحدث وما يتوقع في المؤشرات", "8. Phase by Phase: What Happens and What the Indices Should Show")
PB = [
 (0, "نمو أدنى؛ تحفيز الأزهار بالبرودة؛ تقليم", "Minimal growth; cold-driven flower induction; pruning",
  "الحيوية منخفضة وتنخفض بعد التقليم؛ NDMI مرتفع؛ LST منخفض؛ الحشائش ترفع قراءة 10 م", "Vigour low and falls after pruning; NDMI high; LST low; weeds lift the 10 m reading",
  "ساعات تحت 15 °م؛ الصقيع؛ بلل الأوراق", "Hours below 15 °C; frost; leaf wetness",
  "انخفاض حاد بعد التقليم الجائر؛ شتاء دافئ = تزهير ضعيف متوقع", "Sharp drop after heavy pruning; warm winter = expect weak flowering", ["haberman", "haifaguide", "ucpheno"]),
 (1, "تفتح البراعم وانطلاق النورات والنمو الربيعي", "Bud break, inflorescence emergence, spring growth",
  "الحيوية تبدأ في الارتفاع؛ NDRE وGNDVI يرتفعان مع الأوراق الجديدة", "Vigour starts rising; NDRE and GNDVI rise with new leaves",
  "gdd_base15؛ ET₀؛ رطوبة البسيلا", "gdd_base15; ET₀; psyllid humidity",
  "عدم ارتفاع الحيوية في مارس: تحقق من الري والتغذية", "No vigour rise in March: check irrigation and nutrition", ["gddegypt", "ucpheno", "psyllid"]),
 (2, "التزهير والتلقيح بالرياح", "Flowering and wind pollination",
  "تغير صغير في الحيوية؛ الأزهار البيضاء الصغيرة أثرها محدود", "Small change in vigour; small white flowers have little effect",
  "رطوبة > 80%؛ مطر؛ حرارة 30/20 °م؛ رياح حارة", "Humidity > 80%; rain; 30/20 °C heat; hot wind",
  "ارتفاع CWSI أثناء التزهير خطر على العقد", "Rising CWSI during flowering threatens fruit set", ["haifaguide", "ecolive", "maniriho"]),
 (3, "تساقط الثمار وأسرع نمو للأفرع", "Fruit drop and fastest shoot growth",
  "أعلى ارتفاع للحيوية في السنة (مايو)؛ NDMI يبدأ في الانخفاض مع الحرارة", "Steepest vigour rise of the year (May); NDMI starts falling with heat",
  "ET₀ (فترة حرجة)", "ET₀ (critical period)",
  "ثبات أو انخفاض الحيوية في مايو أو ارتفاع CWSI: عجز مائي في فترة حرجة", "Flat or falling vigour in May, or rising CWSI: water deficit in a critical period", ["gddegypt", "manzdrop", "ecolive"]),
 (4, "تخشب النواة؛ ري ناقص ممكن", "Stone lignifies; deficit irrigation possible",
  "الحيوية مرتفعة ثابتة؛ CWSI قد يرتفع إذا طُبق ري ناقص مقصود؛ الكاولين يخفض NDVI", "Vigour high and flat; CWSI may rise under intended deficit; kaolin lowers NDVI",
  "ET₀؛ الحرارة العظمى (بيض الذبابة)", "ET₀; maximum temperature (fly eggs)",
  "CWSI فوق 0.50 أو انخفاض NDMI مستمر: العجز تجاوز المقصود", "CWSI above 0.50 or a steady NDMI fall: deficit beyond the intended level", ["ecolive", "haifaguide", "alikaolin", "heatfly"]),
 (5, "تمدد الثمرة وتراكم الزيت", "Fruit expansion and oil accumulation",
  "الحيوية ثابتة؛ NDMI عند أدناه؛ LST وCWSI في الذروة", "Vigour flat; NDMI at its lowest; LST and CWSI at peak",
  "حرارة > 25 °م؛ ET₀ (فترة حرجة)", "Heat > 25 °C; ET₀ (critical period)",
  "ارتفاع CWSI وانخفاض NDMI معًا: إجهاد يقلل الزيت والحجم", "CWSI rising with NDMI falling: stress that cuts oil and size", ["fruitgrowth", "nagaty", "haifaguide"]),
 (6, "تغير اللون وتراجع الفينولات", "Colour change and falling phenols",
  "الحيوية ثابتة؛ NDMI يتعافى مع انخفاض الحرارة", "Vigour flat; NDMI recovers as heat falls",
  "بلل الأوراق مع بداية الخريف", "Leaf wetness from early autumn",
  "ارتفاع CWSI في زيتون الزيت متوقع مع إيقاف الري قبل الحصاد", "A CWSI rise in oil olives is expected when irrigation stops before harvest", ["nagaty", "haifaguide", "buonaurio"]),
 (7, "الجني", "Picking",
  "انخفاض صغير ممكن بعد الجني وضرب الأفرع؛ الحمل الغزير يثبط النمو الخضري للسنة التالية", "A small drop is possible after picking and branch damage; a heavy crop suppresses next year's shoot growth",
  "مطر وبلل الأوراق (الساحل)", "Rain and leaf wetness (coast)",
  "قراءات منخفضة في أشجار سنة الحمل الغزير أمر متوقع", "Lower readings on heavy-crop trees are expected", ["ucpheno", "haifaguide"]),
 (8, "توقف النمو؛ تسميد ما بعد الحصاد؛ نحاس", "Growth stopped; post-harvest feeding; copper",
  "الحيوية ثابتة؛ الحشائش الشتوية ترفع قراءة 10 م؛ NDMI يرتفع", "Vigour flat; winter weeds lift the 10 m reading; NDMI rises",
  "ساعات تحت 15 °م تبدأ؛ بلل الأوراق؛ صقيع", "Hours below 15 °C start; leaf wetness; frost",
  "انخفاض في الشتاء مع ارتفاع LST: تحقق من الذبول الفيرتيسيليومي (يزداد من أواخر الخريف)", "A winter fall with rising LST: check Verticillium wilt (increases from late autumn)", ["gddegypt", "calderon", "haberman"]),
]
for i, wa, we, ia, ie, xa, xe, wta, wte, refs in PB:
    h3(f"s8-{i}", PH[i][0], PH[i][1])
    table(["البند", "المحتوى"], ["Aspect", "Content"], [
     (["ما يحدث", wa], ["What is happening", we], refs, "M"),
     (["سلوك المؤشرات المتوقع", ia], ["Expected index behaviour", ie], refs, "I"),
     (["المؤشرات الجوية المهمة", xa], ["Weather indices that matter", xe], refs, "M"),
     (["ما يجب مراقبته", wta], ["Watch for", wte], refs, "I"),
    ])

# ===================================================================== 9 trend reading
h2("s9", "9. قراءة الاتجاه في AgriPulse والمتابعة", "9. Reading Trends in AgriPulse and Monitoring")
facts([
 ("يحسب AgriPulse اتجاه كل مؤشر من متوسطات القطعة خلال آخر 30 يومًا: الميل بالمربعات الصغرى والفرق = الأخيرة − الأولى؛ الفرق داخل ±0.02 «ثابت»، وفوق +0.02 «يرتفع»، وتحت −0.02 «ينخفض».", "AgriPulse computes each index trend from block means over the last 30 days: least-squares slope and delta = last − first; a delta inside ±0.02 is 'stable', above +0.02 'rising', below −0.02 'falling'.", ["ap_trend"], "H"),
 ("الزيتون مستديم الخضرة، فمعظم الأشهر يجب أن تقرأ «ثابت» في الأشجار الكبيرة؛ الاستثناءات المتوقعة: انخفاض بعد التقليم (يناير–فبراير) وارتفاع الربيع (مارس–مايو).", "Olive is evergreen, so most months should read 'stable' on large trees; expected exceptions: a fall after pruning (January–February) and the spring rise (March–May).", ["gddegypt", "haifaguide", "ap_trend"], "I"),
 ("أصغر تغير يُعد حقيقيًا: لا توجد شجرة قرار للزيتون بعد؛ تستخدم أشجار المجدول −0.05 في الاتجاه السيئ، ويُقترح الحد نفسه للزيتون حتى تتوفر بيانات موسمين.", "Smallest change that counts as real: there is no olive decision tree yet; the Medjool trees use −0.05 in the bad direction, and the same limit is proposed for olive until two seasons of data exist.", ["ap_medj_cal"], "I"),
 ("فرق 30 يومًا أكبر من ±0.04 في NDVI أو SAVI أو NDRE يعادل ضعف التغير الموسمي المتوقع ويُستبعد أن يكون موسميًا؛ يُراجع الري والتقليم ورش الكاولين والحشائش.", "A 30-day delta beyond ±0.04 in NDVI, SAVI or NDRE is about twice the expected seasonal change and unlikely to be seasonal; check irrigation, pruning, kaolin sprays and weeds.", ["ap_medj_cal", "ap_trend"], "I"),
 ("للأشجار الصغيرة اقرأ MSAVI أو SAVI، وللمتوسطة SAVI، وللكبيرة NDVI، كما في شجرة قرار المانجو حسب الحجم.", "For small trees read MSAVI or SAVI, for medium SAVI, and for large NDVI, as in the mango size-based decision tree.", ["ap_mango"], "I"),
 ("أفضل مرجع على المدى الطويل هو سجل AgriPulse نفسه: موسمان إلى ثلاثة لكل قطعة يعطيان منحنى موسميًا خاصًا بها لكل مؤشر.", "The best long-term reference is AgriPulse's own record: two to three seasons per block give each block its own seasonal curve for each index.", ["ap_medj_cal"], "I"),
 ("ما يلزم إضافته في AgriPulse للزيتون: أطوار النمو التسعة، وفئات الحجم، وحالة الحمل (سنة حمل / سنة راحة)، ومتجمع الوحدات الحرارية بأساس 15 °م من تاريخ تفتح البراعم.", "What AgriPulse needs to add for olive: the nine growth stages, size classes, bearing status (ON / OFF year), and cumulative GDD at 15 °C base from the bud-break date.", ["ap_crop", "ap_der", "gddegypt"], "I"),
])

h3("s9-1", "9.1 قراءة أنماط الاتجاه", "9.1 Reading trend patterns")
table(["النمط", "السبب المرجح", "ما يُفحص"], ["Pattern", "Likely cause", "What to check"], [
 (["الحيوية ↘ في يناير–فبراير، وNDMI وLST ثابتان", "التقليم الشتوي", "سجل التقليم"], ["Vigour ↘ in January–February, NDMI and LST flat", "Winter pruning", "Pruning record"], ["haifaguide", "battista"], "I"),
 (["NDVI وGNDVI وNDRE ↘ فجأة من يونيو، وBSI ↗، وNDMI ثابت", "غشاء الكاولين", "سجل الرش (كل أسبوعين)"], ["NDVI, GNDVI and NDRE ↘ suddenly from June, BSI ↗, NDMI flat", "Kaolin film", "Spray log (every two weeks)"], ["alikaolin"], "I"),
 (["الحيوية ↗ ديسمبر–أبريل بدقة 10 م فقط، وبكسل التاج 3 م ثابت", "حشائش أو محصول بيني", "حالة الأرض بين الصفوف"], ["Vigour ↗ December–April at 10 m only, 3 m crown pixel flat", "Weeds or intercrop", "Ground between rows"], ["battista", "intercrop"], "I"),
 (["NDMI ↘ وMSI ↗ وCWSI ↗ في مايو–سبتمبر", "عجز مائي", "الري، النقاطات، جهد ماء الساق"], ["NDMI ↘, MSI ↗ and CWSI ↗ in May–September", "Water deficit", "Irrigation, emitters, stem water potential"], ["ecolive", "berni", "ystem"], "I"),
 (["النمط السابق في يونيو–يوليو مع CWSI حتى 0.50", "ري ناقص مقصود في تصلّب النواة", "خطة الري"], ["The same in June–July with CWSI up to 0.50", "Intended deficit at pit hardening", "Irrigation plan"], ["ecolive", "haifaguide"], "I"),
 (["الحيوية ↘ وLST ↗ في بقع، من أواخر الخريف إلى الربيع", "الذبول الفيرتيسيليومي", "فحص الأشجار وعزل الفطر"], ["Vigour ↘ and LST ↗ in patches, late autumn to spring", "Verticillium wilt", "Tree inspection and fungal isolation"], ["calderon"], "M"),
 (["NDVI منخفض في القطعة كلها مقارنة بقطع مجاورة بنفس العمر", "ملوحة أو توزيع ري ضعيف", "ملوحة الماء والتربة ونظام الري"], ["NDVI low across the block compared with neighbouring blocks of the same age", "Salinity or poor water distribution", "Water and soil salinity, irrigation system"], ["egs2"], "M"),
 (["الحيوية مسطحة صيفًا في أشجار سنة الحمل الغزير", "الحمل يثبط النمو الخضري الصيفي", "حالة الحمل؛ توقع تزهيرًا أقل في الربيع التالي"], ["Vigour flat in summer on heavy-crop trees", "The crop suppresses summer shoot growth", "Crop status; expect less flowering next spring"], ["ucpheno", "haberman"], "M"),
 (["SMI منخفض وCWSI طبيعي في أشجار صغيرة", "التنقيط يبلل بقعًا حول النقاطات فقط", "لا إجراء إذا كانت الأشجار سليمة"], ["SMI low with normal CWSI on young trees", "Drip wets only spots around emitters", "No action if trees are healthy"], ["ap_idx"], "I"),
])

h2("s10e", "10. الأدلة: ما وجدته الدراسات لكل مؤشر في الزيتون", "10. Evidence: What Studies Found for Each Index in Olive")
table(["المؤشر", "ما وجدته المصادر"], ["Index", "What the sources found"], [
 (["NDVI", "مصر: بيكوال 7 سنوات 0.24–0.30 (Sentinel-2)، ومرتبط سلبيًا بالملوحة (r = −0.405)"], ["NDVI", "Egypt: 7-year Picual 0.24–0.30 (Sentinel-2), negatively related to salinity (r = −0.405)"], ["egs2"], "H"),
 (["NDVI", "إيطاليا: بستان سياجي 0.28–0.81، صيفًا 0.28–0.41؛ يرتبط بمؤشر مساحة الأوراق المقاس في كل بكسل"], ["NDVI", "Italy: hedgerow orchard 0.28–0.81, summer 0.28–0.41; related to LAI measured in each pixel"], ["cantini"], "M"),
 (["NDVI", "صقلية: تاج نقي 0.72، تربة 0.16، ونسبة الغطاء المحسوبة منهما تطابق الهندسية (R² = 0.97)"], ["NDVI", "Sicily: pure canopy 0.72, soil 0.16; fraction cover calculated from them matches geometry (R² = 0.97)"], ["sicilyfc"], "M"),
 (["NDVI، GNDVI، NDRE، MSAVI", "أقوى المؤشرات ارتباطًا بجهد ماء الساق؛ الإجهاد الشديد خفّض NDVI التاج 0.02–0.04"], ["NDVI, GNDVI, NDRE, MSAVI", "Most strongly related to stem water potential; severe stress lowered crown NDVI by 0.02–0.04"], ["ystem"], "M"),
 (["NDVI، NDRE", "على مستوى التاج: NDVI 0.55–0.81 وNDRE 0.15–0.62 بين حملات الرصد"], ["NDVI, NDRE", "At crown level: NDVI 0.55–0.81 and NDRE 0.15–0.62 between campaigns"], ["jaen"], "M"),
 (["SAVI، NDMI", "إيبيريا: SAVI 0.19–0.34 وNDMI −0.125 إلى 0.24؛ يتبعان الجفاف بتأخر شهرين"], ["SAVI, NDMI", "Iberia: SAVI 0.19–0.34 and NDMI −0.125 to 0.24; they follow drought with a two-month lag"], ["iberia"], "M"),
 (["NDVI (نسبة الغطاء)", "الحشائش وليس الأشجار هي سبب التغير الموسمي في بستان تقليدي"], ["NDVI (cover fraction)", "Grass, not the trees, drives the seasonal change in a traditional grove"], ["battista"], "M"),
 (["CWSI", "ارتبط بجهد ماء الأوراق (R² = 0.82) والتوصيل (R² = 0.91)؛ خط الأساس Tc − Ta = −0.35 × VPD + 2.08"], ["CWSI", "Related to leaf water potential (R² = 0.82) and conductance (R² = 0.91); baseline Tc − Ta = −0.35 × VPD + 2.08"], ["berni"], "M"),
 (["CWSI", "0.35–0.8 مع جهد ماء الساق −1.6 إلى −4.7 ميجاباسكال (كالاتينا)"], ["CWSI", "0.35–0.8 with stem water potential −1.6 to −4.7 MPa (Calatina)"], ["ystem"], "M"),
 (["LST / حراري", "حرارة التاج ناقص الهواء ارتفعت نحو 2 درجة عند إصابة خفيفة بالذبول الفيرتيسيليومي"], ["LST / thermal", "Crown-minus-air temperature rose about 2 K at low Verticillium severity"], ["calderon"], "H"),
 (["دقة الصورة", "بكسل لكل تاج: 1.8 (3 م)، 0.17 (10 م)، 0.02 (30 م)"], ["Resolution", "Pixels per crown: 1.8 (3 m), 0.17 (10 m), 0.02 (30 m)"], ["rsreview"], "M"),
 (["الأزهار والعقد", "1–3% فقط من الأزهار تعطي ثمارًا؛ إجهاض المتاع مبكر (30–40 يومًا قبل التفتح)؛ انقسام الخلايا يتوقف نحو 6 أسابيع بعد التزهير"], ["Flowers and fruit set", "Only 1–3% of flowers become fruit; pistil abortion is early (30–40 days before anthesis); cell division stops about 6 weeks after bloom"], ["rosatirev"], "M"),
])
h2("s11s", "11. الملوحة والزيتون", "11. Salinity and Olive")
table(["البند", "القيمة", "ملاحظة"], ["Item", "Value", "Note"], [
 (["حد تحمل الزيتون (ملوحة مستخلص التربة)", "3–6 ديسيسيمنز/م", "للمقارنة بتحليل ماء الري والتربة"], ["Olive tolerance threshold (soil-extract salinity)", "3–6 dS/m", "Compare with water and soil analyses"], ["aragues"], "M"),
 (["التأثر بالصوديوم", "نسبة صوديوم متبادل 20–40", "يتأثر الزيتون عندها"], ["Sodium effect", "Exchangeable sodium percentage 20–40", "Olive is affected at this level"], ["haifaguide"], "M"),
 (["ماء ري 7.01 ديسيسيمنز/م (البحيرة)", "NDVI 0.24–0.30", "نقاطات شريط T خفضت ملح التربة من 12500 إلى 7100 جزء في المليون؛ والنقاطات المدمجة أعطت أعلى NDVI"], ["Irrigation water 7.01 dS/m (El-Beheira)", "NDVI 0.24–0.30", "T-tape drippers lowered soil salt from 12,500 to 7,100 ppm; online drippers gave the highest NDVI"], ["egs2"], "H"),
 (["ماء ري 5.3 ديسيسيمنز/م (وادي سنور)", "—", "الكرونايكي والكوراتينا أعلى زيت وحجم تاج؛ الأربيكوينا أصغر تاج"], ["Irrigation water 5.3 dS/m (Wadi Sanour)", "—", "Koroneiki and Coratina highest oil and canopy volume; Arbequina smallest canopy"], ["assiut"], "H"),
 (["تراكيب مصرية", "—", "جيزة 48 الأعلى تحملًا وجيزة 32 الأكثر حساسية"], ["Egyptian genotypes", "—", "Giza 48 most tolerant, Giza 32 most sensitive"], ["giza48"], "M"),
 (["أصناف سيوة", "—", "الوطيقن ينخفض محصوله مع ملوحة الآبار أكثر من الحامض"], ["Siwa varieties", "—", "Wateken yield falls with well salinity more than Hamed"], ["ioc2012", "siwa"], "H"),
])
facts([
 ("في مزارع الماء المالح يُتوقع أن تقع القراءات في النصف الأدنى من نطاق الحجم؛ الفرق الثابت بين قطعتين بنفس العمر والصنف في التاريخ نفسه مؤشر على الملوحة أو توزيع الري أكثر من الاتجاه الزمني.", "On saline-water farms readings are expected in the lower half of the size band; a steady difference between two blocks of the same age and variety on the same date points to salinity or water distribution more than the time trend does.", ["egs2"], "I"),
])
h2("s12p", "12. ما تكشفه الصور وما لا تكشفه", "12. What Imagery Can and Cannot Show")
table(["المشكلة", "الإشارة", "ما وُجد", "المستشعر", "يظهر بدقة 10 م / 3 م؟"], ["Problem", "Signal", "Finding", "Sensor", "Visible at 10 m / 3 m?"], [
 (["الذبول الفيرتيسيليومي", "حراري، CWSI، فلورة", "ارتفاع حرارة التاج نحو 2 درجة مبكرًا؛ CWSI مع التوصيل R² = 0.83؛ NDVI يتبع الضرر المرئي فقط", "طائرة حرارية 20 سم وفائقة الطيف", "حراري لا (لاندسات 30 م)؛ NDVI في المراحل المتقدمة فقط"],
  ["Verticillium wilt", "Thermal, CWSI, fluorescence", "Crown temperature up about 2 K early; CWSI vs conductance R² = 0.83; NDVI follows visible damage only", "Airborne thermal 20 cm and hyperspectral", "Thermal no (Landsat 30 m); NDVI only at advanced stages"], ["calderon"], "H"),
 (["العطش", "CWSI", "مرتبط بجهد ماء الأوراق R² = 0.82", "حراري 40 سم", "لا بدقة الأشجار المفردة؛ لاندسات للقطعة كلها"],
  ["Water stress", "CWSI", "Related to leaf water potential R² = 0.82", "Thermal 40 cm", "Not at single-tree level; Landsat for the whole block"], ["berni"], "M"),
 (["العطش", "NDVI، GNDVI، NDRE، MSAVI", "مرتبطة بجهد ماء الساق؛ انخفاض 0.02–0.04 فقط في التاج", "طائرة متعددة الأطياف", "ضعيف بدقة 10 م (أقل من حد ±0.02)؛ أفضل بدقة 3 م"],
  ["Water stress", "NDVI, GNDVI, NDRE, MSAVI", "Related to stem water potential; only 0.02–0.04 drop in the crown", "Drone multispectral", "Weak at 10 m (below ±0.02); better at 3 m"], ["ystem"], "M"),
 (["الجفاف", "SAVI، NDMI", "انخفاض في سنوات الجفاف بتأخر شهرين", "HLS 30 م", "نعم"], ["Drought", "SAVI, NDMI", "Decline in drought years with a two-month lag", "HLS 30 m", "Yes"], ["iberia"], "M"),
 (["الملوحة", "NDVI، SIPI", "NDVI ↘ (r = −0.405) وSIPI ↗ (r = 0.421) مع الملوحة", "Sentinel-2 10 م", "نعم بدقة 10 م"], ["Salinity", "NDVI, SIPI", "NDVI ↘ (r = −0.405) and SIPI ↗ (r = 0.421) with salinity", "Sentinel-2 10 m", "Yes at 10 m"], ["egs2"], "H"),
 (["ذبابة الزيتون، البسيلا، عين الطاووس، الحشرات القشرية", "—", "لم تُقرأ دراسة استشعار عن بعد لها", "—", "غير معروف؛ المصائد والفحص الحقلي"], ["Olive fly, psyllid, peacock spot, scales", "—", "No remote-sensing study was read for them", "—", "Unknown; traps and field scouting"], ["olive_manual"], "I"),
 (["الزيليلا", "—", "غير موجودة في مصر", "—", "—"], ["Xylella", "—", "Absent from Egypt", "—", "—"], ["xylella"], "M"),
])

# ===================================================================== 10 gaps
h2("s10", "13. الفجوات وحدود التقرير", "13. Gaps and Limits of This Report")
gaps([
 ("القيمة المصرية الوحيدة المنشورة: NDVI من Sentinel-2 لبيكوال عمره 7 سنوات في البحيرة (0.24–0.30)؛ لا توجد قيم مصرية حسب الحجم أو الشهر أو لبقية المؤشرات.", "The only published Egyptian value: Sentinel-2 NDVI for 7-year-old Picual in El-Beheira (0.24–0.30); there are no Egyptian values by size or month, or for the other indices."),
 ("لا توجد قيم منشورة تفرّق بين أصناف الزيتون أو بين سنة الحمل وسنة الراحة.", "No published values separating olive varieties, or ON and OFF years."),
 ("لا توجد دراسة على الزيتون بصور PlanetScope بدقة 3 م.", "No study of olive with 3 m PlanetScope imagery."),
 ("حدود CWSI الرقمية للزيتون غير منشورة في المقتطفات المتاحة؛ وCWSI في AgriPulse غير معاير.", "Numeric CWSI thresholds for olive are not given in the excerpts available, and AgriPulse's CWSI is uncalibrated."),
 ("قيم أطراف EVI وSAVI وNDWI وNDMI وMSI وBSI ونطاقات LST وCWSI وSMI استنتاج خبير يحتاج تحققًا حقليًا؛ أما NDVI وGNDVI وNDRE وMSAVI فمن قياسات زيتون منشورة.", "End-members for EVI, SAVI, NDWI, NDMI, MSI and BSI, and the LST, CWSI and SMI bands, are expert inference that needs field checking; NDVI, GNDVI, NDRE and MSAVI come from published olive measurements."),
 ("قُرئت من مقتطفات فقط: Gutman وIgnatov 1998، Xiao وMoody 2005، Aldakheel 2011، مقياس USGS؛ وكل دراسات الزيتون المستخدمة قُرئت كاملة.", "Read from excerpts only: Gutman and Ignatov 1998, Xiao and Moody 2005, Aldakheel 2011 and the USGS scale; every olive study used was read in full."),
 ("حدود CWSI بالقياس على محاصيل أخرى قد لا تناسب الزيتون لأن خط أساسه منخفض الميل؛ يلزم خط أساس محلي.", "CWSI limits borrowed from other crops may not suit olive because its baseline has a low slope; a local baseline is needed."),
])
