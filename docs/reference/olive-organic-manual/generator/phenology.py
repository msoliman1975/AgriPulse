"""Section 7: olive phenology - growth stages, tree state, actions and results per phase.

Every row carries source keys and a confidence level (H/M/L). Week numbers are the
compiler's mapping of source timing onto the calendar (Section 13), hence Low.
"""
from text1 import h2, h3, p, note, facts, table

DESC = ("الوصف وحالة الشجرة", "Description and tree state")
CHG = ("التغيرات داخل الشجرة", "Changes inside the tree")
ACT = ("العمليات المطلوبة", "Needed actions")
RES = ("النتيجة المتوقعة", "Expected result")
RISK = ("المخاطر وما يجب تجنبه", "Risks and what to avoid")
TIME = ("التوقيت", "Timing")


def sheet(rows):
    """rows: (aspect, text_ar, text_en, keys, conf)."""
    table(["البند", "المحتوى"], ["Aspect", "Content"],
          [([a[0], ar], [a[1], en], k, c) for a, ar, en, k, c in rows])


# ============ 7
h2("sph", "7. فينولوجيا الزيتون: أطوار النمو وحالة الشجرة والعمليات ونتائجها",
   "7. Olive Phenology: Growth Stages, Tree State, Actions and Results")
p("الفينولوجيا هي توقيت الأطوار المتكررة في حياة الشجرة (تفتح البراعم، التزهير، العقد، نمو الثمرة، النضج، السكون). يربط هذا القسم كل مرحلة تشغيلية من المراحل التسع (القسم 6.3) بأطوار مقياس BBCH الدولي، ويصف حالة الشجرة والتغيرات التي تحدث فيها، والعمليات المطلوبة ونتيجتها والمخاطر، مع الإحالة إلى الأقسام التفصيلية والخطط الأسبوعية (القسم 13). كل صف مربوط بمصدره ودرجة ثقته؛ وما لم تذكره المصادر مدرج في القسم 14.",
  "Phenology is the timing of the recurring stages in the tree's life (bud break, flowering, fruit set, fruit growth, ripening, rest). This section links each of the nine operating phases (Section 6.3) to the stages of the international BBCH scale, and describes the tree's state and the changes taking place in it, the actions needed, their result and the risks, with cross-references to the detailed sections and the weekly plans (Section 13). Every row is tied to its source and confidence level; what the sources do not give is listed in Section 14.")

h3("sph-1", "7.1 مقياس BBCH لأطوار نمو الزيتون", "7.1 The BBCH scale of olive growth stages")
facts([
 ("وُصفت أطوار نمو الزيتون على مقياس BBCH بثمانية أطوار رئيسية (تطور البراعم، تطور الأوراق، تطور الأفرع، ظهور النورات، التزهير، تطور الثمرة، نضج الثمرة، الشيخوخة) و32 طورًا ثانويًا، لتوحيد وصف الأطوار في البحث والعمليات الحقلية.",
  "Olive growth stages were described on the BBCH scale with eight principal stages (bud development, leaf development, shoot development, inflorescence emergence, flowering, fruit development, fruit maturity, senescence) and 32 secondary stages, to describe stages uniformly in research and field work.", ["sanzcortes"], "M"),
])
table(["الطور الرئيسي", "الرمز", "الوصف"], ["Principal stage", "Code", "Description"], [
 (["5: ظهور النورات", "51", "انتفاخ براعم النورات على حواملها"], ["5: Inflorescence emergence", "51", "Inflorescence buds swell on their stalk"], ["sanzcortes", "bbchwiki"], "M"),
 (["5: ظهور النورات", "52", "تفتح البراعم وبدء تطور العنقود الزهري"], ["5: Inflorescence emergence", "52", "Buds open and flower-cluster development starts"], ["sanzcortes", "bbchwiki"], "M"),
 (["5: ظهور النورات", "55", "البراعم الزهرية تبدأ في التفتح"], ["5: Inflorescence emergence", "55", "Floral buds start to open"], ["sanzcortes", "bbchwiki"], "M"),
 (["5: ظهور النورات", "59", "التويج يتحول من الأخضر إلى الأبيض (البرعم الأبيض)"], ["5: Inflorescence emergence", "59", "Corolla changes from green to white (white bud)"], ["sanzcortes", "bbchwiki"], "M"),
 (["6: التزهير", "60", "تفتح أول الأزهار"], ["6: Flowering", "60", "First flowers open"], ["sanzcortes", "bbchwiki"], "M"),
 (["6: التزهير", "61", "بداية التزهير: نحو 10% من الأزهار متفتحة"], ["6: Flowering", "61", "Beginning of flowering: about 10% of flowers open"], ["sanzcortes", "bbchwiki"], "M"),
 (["6: التزهير", "65", "التزهير الكامل: 50% على الأقل من الأزهار متفتحة"], ["6: Flowering", "65", "Full flowering: at least 50% of flowers open"], ["sanzcortes", "bbchwiki"], "M"),
 (["6: التزهير", "69", "نهاية التزهير: عقد الثمار وسقوط المبايض غير المخصبة"], ["6: Flowering", "69", "End of flowering: fruit set, unfertilised ovaries fallen"], ["sanzcortes", "bbchwiki"], "M"),
 (["7: تطور الثمرة", "71", "حجم الثمرة نحو 10% من الحجم النهائي"], ["7: Fruit development", "71", "Fruit about 10% of final size"], ["sanzcortes", "bbchwiki"], "M"),
 (["7: تطور الثمرة", "75", "حجم الثمرة نحو 50% من الحجم النهائي"], ["7: Fruit development", "75", "Fruit about 50% of final size"], ["sanzcortes", "bbchwiki"], "M"),
 (["7: تطور الثمرة", "79", "حجم الثمرة نحو 90% من الحجم النهائي"], ["7: Fruit development", "79", "Fruit about 90% of final size"], ["sanzcortes", "bbchwiki"], "M"),
 (["8: نضج الثمرة", "80", "تغير لون القشرة من الأخضر الداكن إلى الأخضر الفاتح أو المصفر"], ["8: Fruit maturity", "80", "Skin turns from deep green to light green or yellowish"], ["sanzcortes", "bbchwiki"], "M"),
 (["8: نضج الثمرة", "81", "بداية التلوّن"], ["8: Fruit maturity", "81", "Beginning of colouring"], ["sanzcortes", "bbchwiki"], "M"),
 (["8: نضج الثمرة", "85", "زيادة التلوّن"], ["8: Fruit maturity", "85", "Increasing colouring"], ["sanzcortes", "bbchwiki"], "M"),
 (["8: نضج الثمرة", "89", "نضج الحصاد: الثمرة بلون الصنف المميز، ممتلئة، صالحة لاستخلاص الزيت"], ["8: Fruit maturity", "89", "Harvest maturity: fruit has the variety's typical colour, stays turgid, suitable for oil extraction"], ["sanzcortes", "bbchwiki"], "M"),
 (["9: الشيخوخة", "92", "زيادة النضج: الثمار تفقد امتلاءها وتبدأ في السقوط"], ["9: Senescence", "92", "Overripe: fruits lose turgidity and start to fall"], ["sanzcortes", "bbchwiki"], "M"),
])
note("رموز الأطوار 0 و1 و3 (البراعم والأوراق والأفرع) لم تُقرأ تفاصيلها الثانوية في المصادر المتاحة؛ النص الكامل لـ Sanz-Cortés وآخرين (2002) مطلوب (القسم 14). بعض المصادر الثانوية تستخدم الرمز 68 لنهاية التزهير بدل 69.",
     "The secondary codes of stages 0, 1 and 3 (buds, leaves, shoots) were not read in the available sources; the full text of Sanz-Cortés et al. (2002) is needed (Section 14). Some secondary sources use code 68 instead of 69 for the end of flowering.")

h3("sph-2", "7.2 التقويم الفينولوجي السنوي في مصر", "7.2 The annual phenological calendar in Egypt")
table(["المرحلة التشغيلية", "أطوار BBCH", "التوقيت حسب المصادر", "الأسابيع"],
      ["Operating phase", "BBCH stages", "Timing in the sources", "Weeks: oil / green / black"], [
 (["1 · السكون والتقليم الشتوي", "سكون؛ تحفيز الأزهار", "نمو الأفرع أدنى ما يكون شتاءً؛ بدء تكوين النورات أواخر الشتاء", "زيت 1–6؛ أخضر 1–6؛ أسود 1–6"],
  ["1 · Rest and winter pruning", "Rest; flower induction", "Shoot growth minimal in winter; inflorescence initiation in late winter", "1–6 / 1–6 / 1–6"], ["ucpheno", "haberman"], "L"),
 (["2 · تفتح البراعم والنمو الزهري", "51–59", "بدء النمو الخضري أوائل فبراير (فلسطين)؛ نحو 7 أسابيع من تفتح البراعم إلى التزهير الكامل (كونسرفوليا)", "زيت 7–10؛ أخضر 7–10؛ أسود 7–10"],
  ["2 · Bud break and inflorescence growth", "51–59", "Vegetative growth starts in early February (Palestine); about 7 weeks from bud burst to full bloom (Konservolia)", "7–10 / 7–10 / 7–10"], ["palestine", "konserv"], "L"),
 (["3 · التزهير", "60–69", "مصر (طريق القاهرة–الإسكندرية): بداية التزهير 15–29 مارس ونهايته 3–27 أبريل", "زيت 11–17؛ أخضر 11–17؛ أسود 11–17"],
  ["3 · Flowering", "60–69", "Egypt (Cairo–Alexandria road): flowering starts 15–29 March and ends 3–27 April", "11–17 / 11–17 / 11–17"], ["harvestdays"], "L"),
 (["4 · العقد والنمو الأول للثمرة", "69–71", "فترة تساقط واحدة خلال 5–6 أسابيع بعد التزهير الكامل", "زيت 18–24؛ أخضر 18–24؛ أسود 18–24"],
  ["4 · Fruit set and first fruit growth", "69–71", "One abscission period in the 5–6 weeks after full bloom", "18–24 / 18–24 / 18–24"], ["rallo"], "L"),
 (["5 · تصلّب النواة", "71–75", "منتصف يونيو–أوائل يوليو (فلسطين)؛ يوليو أو قبله حسب المناخ", "زيت 25–30؛ أخضر 25–30؛ أسود 25–30"],
  ["5 · Pit hardening", "71–75", "Mid-June to early July (Palestine); July or earlier depending on climate", "25–30 / 25–30 / 25–30"], ["palestine", "ecolive"], "L"),
 (["6 · نمو الثمرة وتراكم الزيت", "75–79", "تراكم الزيت من أغسطس إلى أواخر أكتوبر (شمال سيناء)؛ يبدأ في سبتمبر (طريق القاهرة–الإسكندرية)", "زيت 31–37؛ أخضر 31–32؛ أسود 31–39"],
  ["6 · Fruit growth and oil accumulation", "75–79", "Oil accumulates from August to late October (North Sinai); starts in September (Cairo–Alexandria road)", "31–37 / 31–32 / 31–39"], ["nagaty", "harvestdays"], "L"),
 (["7 · النضج ومتابعة الحصاد", "80–85", "بدء التلوّن منتصف أكتوبر–أوائل نوفمبر (فلسطين)؛ المنزانيللو أبكر بـ15–30 يومًا", "زيت 38–41؛ أخضر 33–35؛ أسود 40–41"],
  ["7 · Maturation and harvest monitoring", "80–85", "Colour change from mid-October to early November (Palestine); Manzanillo 15–30 days earlier", "38–41 / 33–35 / 40–41"], ["palestine", "nagaty"], "L"),
 (["8 · الحصاد", "الأخضر: قبل 81؛ الزيت والأسود: 85–89", "المنزانيللو 166–170 يومًا بعد التزهير الكامل؛ البيكوال 184–192؛ الكرونايكي 216–224", "زيت 42–46؛ أخضر 36–39؛ أسود 42–45"],
  ["8 · Harvest", "Green: before 81; oil and black: 85–89", "Manzanillo 166–170 days after full bloom; Picual 184–192; Koroneiki 216–224", "42–46 / 36–39 / 42–45"], ["harvestdays", "iocot"], "L"),
 (["9 · ما بعد الحصاد", "92 للثمار المتروكة؛ بداية السكون", "توقف نمو الأفرع بين سبتمبر وأكتوبر", "زيت 47–52؛ أخضر 40–52؛ أسود 46–52"],
  ["9 · Post-harvest", "92 for fruit left on the tree; start of rest", "Shoot growth stops between September and October", "47–52 / 40–52 / 46–52"], ["ucpheno"], "L"),
])
note("أرقام الأسابيع هي تقسيم الخطط الأسبوعية (القسم 13) وحددها المعدّ من التوقيت الشهري في المصادر؛ تختلف حسب الصنف والمنطقة والسنة.",
     "Week numbers are the split used in the weekly plans (Section 13), set by the compiler from the monthly timing in the sources; they vary with variety, region and year.")

# ---------- phase sheets
h3("sph-3", "7.3 المرحلة 1: السكون والتقليم الشتوي (تحفيز الأزهار)", "7.3 Phase 1: Rest and winter pruning (flower induction)")
sheet([
 (DESC, "نمو الأفرع أدنى ما يكون في الشتاء بعد توقفه بين سبتمبر وأكتوبر؛ الشجرة تحمل أفرع الموسم السابق التي ستحمل ثمار هذا العام.", "Shoot growth is minimal in winter after stopping between September and October; the tree carries last season's shoots, which will bear this year's fruit.", ["ucpheno"], "M"),
 (CHG, "يرتفع التعبير عن جينات OeFT1/2 في الأوراق وOeFT2 في البراعم خلال الشتاء استجابةً للبرودة، ويبدأ تكوين النورات في أواخر الشتاء.", "Expression of OeFT1/2 in leaves and OeFT2 in buds rises during winter in response to cold, and inflorescence initiation starts in late winter.", ["haberman"], "M"),
 (CHG, "يحتاج تمايز البراعم الزهرية إلى نحو شهرين من البرودة بمتوسط 1.5–10 °م، لكن أصنافًا مثل أصناف مصر تزهر ببرودة قليلة جدًا.", "Flower-bud differentiation needs about two months of chilling at 1.5–10 °C, but varieties such as those of Egypt flower with very little chilling.", ["haifaguide"], "M"),
 (ACT, "التقليم الشتوي قبل منتصف فبراير، مع تجنب التقليم الجائر للأشجار القديمة (القسم 10.1)؛ نقل مخلفات التقليم وحرق الأفرع المصابة بخنافس القلف؛ رش النحاس بعد تقليم الأشجار الكبيرة.", "Winter pruning before mid-February, avoiding heavy pruning of old trees (Section 10.1); remove prunings and burn branches infested with bark beetles; spray copper after pruning large trees.", ["haifaguide", "moafeb"], "M"),
 (ACT, "انتظام الري شتاءً مع تجنب الإفراط (ريتان أسبوعيًا بالتنقيط في فبراير)؛ الفوسفور والبوتاسيوم في يناير إن لم يُضافا في ديسمبر؛ نصف النيتروجين في يناير عند الإضافة النثرية (من مصادر مسموحة عضويًا).", "Keep winter irrigation regular without excess (twice a week by drip in February); phosphorus and potassium in January if not applied in December; half the nitrogen in January when broadcast (from organically permitted sources).", ["moafeb", "maazrraty", "haifaguide"], "L"),
 (ACT, "رش الزيت المعدني 1.5% ضد بسيلا الزيتون قبل تفتح البراعم (الزيوت البارافينية مسموحة عضويًا).", "Spray mineral oil at 1.5% against the olive psyllid before bud break (paraffin oils are permitted in organic production).", ["moafeb", "eu1165"], "L"),
 (RES, "التقليم يحسن الإضاءة والتهوية ويقلل الرطوبة وفترات البلل داخل التاج ويحسن وصول الرش، فيقل عين الطاووس.", "Pruning improves light and aeration, reduces humidity and wetness inside the canopy and improves spray penetration, reducing peacock spot.", ["buonaurio"], "H"),
 (RISK, "التقليم بين منتصف فبراير ونضج الثمار (عدا التطويش الخفيف) قد يقلل المحصول لأن الزيتون يحمل على نمو العام السابق.", "Pruning between mid-February and fruit ripening (except light tipping) can reduce the crop because olive bears on the previous year's growth.", ["haifaguide"], "M"),
 (RISK, "الشتاء الدافئ يخفض التعبير عن OeFT1/2 ويمنع التزهير؛ والحمل الغزير في الموسم السابق (حصاد نوفمبر) يقلل التزهير بشدة.", "A warm winter lowers OeFT1/2 expression and prevents flowering; a heavy crop the previous season (harvested in November) severely reduces flowering.", ["haberman"], "M"),
])

h3("sph-4", "7.4 المرحلة 2: تفتح البراعم والنمو الزهري (BBCH 51–59)", "7.4 Phase 2: Bud break and inflorescence growth (BBCH 51–59)")
sheet([
 (DESC, "تنتفخ براعم النورات (51) ثم يتطور العنقود الزهري (52) وتبدأ البراعم الزهرية في التفتح (55) ويتحول التويج إلى الأبيض (59).", "Inflorescence buds swell (51), the flower cluster develops (52), floral buds start to open (55) and the corolla turns white (59).", ["sanzcortes", "bbchwiki"], "M"),
 (DESC, "يتسارع نمو الأفرع في أواخر الشتاء وأوائل الربيع (الدفعة الربيعية).", "Shoot growth accelerates in late winter and early spring (the spring flush).", ["ucpheno"], "M"),
 (TIME, "نحو 7 أسابيع من تفتح البراعم إلى التزهير الكامل في الصنف كونسرفوليا؛ الحرارة اللازمة 10 °م لاستئناف النمو و15 °م من البراعم الزهرية حتى التزهير.", "About 7 weeks from bud burst to full bloom in cv. Konservolia; 10 °C is needed for growth resumption and 15 °C from flower buds to flowering.", ["konserv", "ecolive"], "M"),
 (CHG, "يتحدد في هذه الفترة جزء من نوع الأزهار: الأزهار الكاملة مقابل المذكرة؛ إجهاد الشجرة قبل التزهير يسبب إجهاض المتاع.", "Part of flower type is decided in this period: perfect versus staminate flowers; stress before bloom causes pistil abortion.", ["ucpheno"], "M"),
 (ACT, "الري دون عجز: الفترة من تمايز البراعم حتى التزهير والعقد من الفترات الحرجة للماء (القسم 10.2).", "Irrigate without deficit: the period from bud differentiation to flowering and fruit set is water-critical (Section 10.2).", ["ecolive"], "M"),
 (ACT, "النيتروجين في منطقة الجذور قبل النمو والتزهير (أوائل الربيع–أوائل الصيف) من مصادر مسموحة.", "Nitrogen in the root zone before growth and bloom (early spring–early summer) from permitted sources.", ["haifaguide", "eu848"], "M"),
 (ACT, "رصد البسيلا (ذروة الحوريات نحو منتصف أبريل بالعريش، وذروة المجتمع في مارس في المسح القومي)؛ Bt kurstaki قبل تفتح الأزهار ضد الجيل الزهري لفراشة الزيتون (القسم 11).", "Monitor the psyllid (nymph peak around mid-April at Al-Arish; population peak in March in the national survey); Bt kurstaki just before flowers open against the flower generation of the olive moth (Section 11).", ["psyllid", "scales", "ecolive"], "M"),
 (ACT, "عزيق سطحي نحو 10 سم في مارس لمكافحة الحشائش؛ رشة نحاس في مارس ضد السل البكتيري؛ معاملة عين الطاووس في الربيع.", "Shallow tillage about 10 cm deep in March against weeds; a copper spray in March against olive knot; peacock-spot treatment in spring.", ["maazrraty", "uccost", "buonaurio"], "L"),
 (RES, "تجنب الإجهاد يحمي تكوين الأزهار الكاملة؛ ومكافحة البسيلا تمنع سقوط العناقيد وجفاف المتاع.", "Avoiding stress protects the formation of perfect flowers; controlling the psyllid prevents raceme drop and pistil drying.", ["ucpheno", "psyllid"], "M"),
 (RISK, "البسيلا: سقوط العناقيد وقلة البراعم الزهرية وجفاف المتاع، والندوة العسلية تسبب العفن الهبابي وسقوط الأزهار والثمار الصغيرة.", "Psyllid: raceme drop, fewer flower buds and pistil drying; honeydew causes sooty mould and drop of blossoms and young fruit.", ["psyllid"], "H"),
])

h3("sph-5", "7.5 المرحلة 3: التزهير (BBCH 60–69)", "7.5 Phase 3: Flowering (BBCH 60–69)")
sheet([
 (DESC, "تتفتح أول الأزهار (60)، ثم 10% (61)، ثم 50% على الأقل (65 التزهير الكامل)، وتنتهي بالعقد وسقوط المبايض غير المخصبة (69).", "First flowers open (60), then 10% (61), then at least 50% (65, full flowering), ending with fruit set and fall of unfertilised ovaries (69).", ["sanzcortes", "bbchwiki"], "M"),
 (TIME, "في مصر بدأ التزهير بين 15 و29 مارس وانتهى بين 3 و27 أبريل: الكرونايكي أبكرها ثم الكوراتينا والمنزانيللو والأربيكوينا ثم البيكوال؛ التزهير الكامل بعد 6–11 يومًا من البداية.", "In Egypt flowering began between 15 and 29 March and ended between 3 and 27 April: Koroneiki earliest, then Coratina, Manzanillo and Arbequina, then Picual; full bloom 6–11 days after the start.", ["harvestdays"], "H"),
 (TIME, "عرّفت دراسة مصرية التزهير الكامل بتفتح 50–70% من الأزهار، وحسبت الوحدات الحرارية المتجمعة (درجة أساس 15 °م) حتى التزهير الكامل للبيكوال والمنزانيللو والعجيزي الشامي؛ الكالاماتا آخر الأصناف تزهيرًا.", "An Egyptian study defined full bloom as 50–70% of flowers open and computed growing degree days (base 15 °C) to full bloom for Picual, Manzanillo and Aggezi Shami; Kalamata is the latest variety to bloom.", ["gddegypt", "elsoda"], "M"),
 (CHG, "يحتاج التزهير حتى العقد إلى 18 °م؛ يتم التلقيح والإخصاب ثم يبدأ العقد.", "Flowering to fruit set needs 18 °C; pollination and fertilisation take place and fruit set begins.", ["ecolive", "rallo"], "M"),
 (ACT, "التأكد من وجود الملقّحات المناسبة للأصناف عالية عدم التوافق الذاتي مثل المنزانيللو والكالاماتا (القسم 3.5)؛ الصنف دولتشي ملقّح جيد للكالاماتا والكوراتينا والكرونايكي.", "Ensure suitable pollinizers for highly self-incompatible varieties such as Manzanillo and Kalamata (Section 3.5); Dolce is a good pollinizer for Kalamata, Coratina and Koroneiki.", ["elsoda"], "H"),
 (ACT, "استمرار الري المنتظم (فترة حرجة للماء)؛ تسجيل تواريخ بداية التزهير والتزهير الكامل ونهايته لكل صنف، كما فعلت الدراسات المصرية.", "Keep irrigation regular (a water-critical period); record the dates of first bloom, full bloom and end of flowering for each variety, as the Egyptian studies did.", ["ecolive", "harvestdays", "gddegypt"], "M"),
 (RES, "تاريخ التزهير الكامل هو مرجع حساب موعد الحصاد الأمثل (166–224 يومًا بعده حسب الصنف).", "The full-bloom date is the reference for calculating the optimum harvest date (166–224 days later depending on variety).", ["harvestdays"], "H"),
 (RISK, "الرطوبة أعلى من 80% أثناء التزهير تسبب سقوط الأزهار والإصابة بالحشرات المفرزة للعسلة؛ المطر أثناء التزهير قد يقلل العقد.", "Humidity above 80% at flowering causes flower drop and infestation by honeydew-producing insects; rain at flowering can reduce fruit set.", ["haifaguide", "ecolive"], "M"),
])

h3("sph-6", "7.6 المرحلة 4: العقد والنمو الأول للثمرة (BBCH 69–71)", "7.6 Phase 4: Fruit set and first fruit growth (BBCH 69–71)")
sheet([
 (DESC, "أكثر من 98% من الأزهار لا تعقد ثمارًا.", "More than 98% of flowers do not set fruit.", ["ucpheno"], "M"),
 (CHG, "في الأشجار غزيرة التزهير توجد فترة تساقط واحدة للأزهار والثمار خلال 5–6 أسابيع بعد التزهير الكامل، سببها التنافس بين الثمار بعد العقد الأولي.", "In heavily flowering trees there is a single period of flower and fruit abscission in the 5–6 weeks after full bloom, caused by competition among fruits after initial set.", ["rallo"], "M"),
 (CHG, "في المنزانيللو: ذروة سقوط الأزهار الناقصة نحو 8 أيام بعد التزهير الكامل، وذروة سقوط الأزهار الكاملة والثمار 13–15 يومًا.", "In Manzanillo: imperfect-flower drop peaks about 8 days after full bloom, and perfect-flower and fruit drop peaks at 13–15 days.", ["manzdrop"], "M"),
 (CHG, "النمو في الأسابيع الأولى يتم أساسًا بانقسام الخلايا؛ يتبع نمو الثمرة منحنى سيجمويديًا مزدوجًا كباقي الثمار الحجرية.", "Growth in the first weeks is mainly by cell division; fruit growth follows a double-sigmoid curve as in other drupes.", ["fruitgrowth"], "M"),
 (ACT, "الري دون عجز: العقد والطور الأول لنمو الثمرة من الفترات الحرجة (لزيتون الزيت: العقد؛ لزيتون المائدة: العقد وطوري النمو 1 و3).", "Irrigate without deficit: fruit set and the first fruit-growth phase are critical (oil olives: fruit set; table olives: fruit set and growth stages 1 and 3).", ["ecolive", "haifaguide"], "M"),
 (ACT, "النيتروجين أكثر ما يُحتاج عند العقد (أواخر أبريل–منتصف مايو)؛ مع التسميد بالري نحو 25% من النيتروجين بعد العقد (مصادر مسموحة).", "Nitrogen is most needed at fruit set (late April–mid-May); with fertigation about 25% of N after fruit set (permitted sources).", ["ecolive", "haifaguide"], "M"),
 (ACT, "Bt kurstaki بعد العقد مباشرة ضد الجيل الثمري لفراشة الزيتون؛ رصد الطيران الأول لدودة الياسمين (مايو–يونيو) وحفار ساق التفاح (من منتصف مايو)؛ ذروة ذبابة الزيتون في مايو بمطروح.", "Bt kurstaki just after fruit set against the fruit generation of the olive moth; monitor the first flight of the jasmine moth (May–June) and the leopard moth (from mid-May); olive fly peak in May at Matrouh.", ["ecolive", "palpitamd", "zeuzflight", "flymatrouh"], "M"),
 (ACT, "عينة أوراق 5–8 أسابيع بعد التزهير الكامل (أو في يوليو) لتقييم الحالة الغذائية.", "Leaf sample 5–8 weeks after full bloom (or in July) to assess nutrient status.", ["haifaguide"], "M"),
 (RES, "يتحدد عدد الثمار النهائي على الشجرة بانتهاء فترة التساقط.", "The final number of fruits on the tree is set when the abscission period ends.", ["rallo"], "M"),
 (RISK, "الإجهاد المائي في هذه الفترة يقلل العقد وحجم الثمرة.", "Water stress in this period reduces fruit set and fruit size.", ["ecolive", "haifaguide"], "M"),
])

h3("sph-7", "7.7 المرحلة 5: تصلّب النواة", "7.7 Phase 5: Pit hardening")
sheet([
 (DESC, "يتوقف انقسام خلايا الغلاف الداخلي (الإندوكارب) ويتخشب فتتكون النواة الصلبة؛ يتباطأ نمو الثمرة خلال هذا الطور.", "Endocarp cells stop dividing and lignify to form the stone; fruit growth slows during this stage.", ["fruitgrowth"], "M"),
 (TIME, "منتصف يونيو–أوائل يوليو في فلسطين؛ يوليو أو قبله حسب المناخ.", "Mid-June to early July in Palestine; July or earlier depending on climate.", ["palestine", "ecolive"], "M"),
 (CHG, "المحصول الحالي يثبط نمو الأفرع الصيفي؛ وهذه الأفرع هي مواقع إزهار العام التالي.", "The current crop suppresses summer shoot growth; these shoots are next year's flowering sites.", ["altbear", "ucpheno"], "M"),
 (ACT, "تصلّب النواة أكثر الأطوار تحملًا للعجز المائي وأقلها تأثيرًا على حجم الثمرة، فهو الفترة المناسبة لأي توفير في المياه (القسم 10.2).", "Pit hardening is the stage most tolerant of water deficit and with the least effect on fruit size, so it is the period for any water saving (Section 10.2).", ["ecolive", "haifaguide"], "M"),
 (ACT, "تبدأ قابلية الثمرة لذبابة الزيتون: الكاولين كل أسبوعين من 1 يونيو حتى الحصاد، وطُعم السبينوساد من أواخر يونيو، والمصائد (القسم 11.1).", "Fruit becomes susceptible to olive fly: kaolin every two weeks from 1 June to harvest, spinosad bait from late June, and traps (Section 11.1).", ["ecolive", "alikaolin", "gf120"], "H"),
 (ACT, "عينة الأوراق في يوليو؛ زيت البارافين أواخر يوليو ضد الحشرة القشرية السوداء عند الإصابة الشديدة.", "Leaf sampling in July; paraffin oil in late July against black scale if infestation is serious.", ["ucleaf", "ecolive"], "M"),
 (ACT, "في سنة الحمل الغزير: خفض حمل الثمار قبل فترة النمو الخضري الصيفي الرئيسية قد يخفف تبادل الحمل.", "In an ON year: reducing fruit load before the main summer shoot-growth period may mitigate alternate bearing.", ["altbear"], "M"),
 (RES, "توفير الماء دون خسارة في الحجم، وحماية الثمار من أول أجيال الذبابة على الثمار.", "Water saved without loss of size, and fruit protected from the first fly generations on the fruit.", ["haifaguide", "alikaolin"], "M"),
 (RISK, "ذبابة الزيتون يمكن أن تكمل جيلًا في 30–35 يومًا صيفًا.", "Olive fly can complete a generation in 30–35 days in summer.", ["ecolive"], "M"),
])

h3("sph-8", "7.8 المرحلة 6: نمو الثمرة وتراكم الزيت (BBCH 75–79)", "7.8 Phase 6: Fruit growth and oil accumulation (BBCH 75–79)")
sheet([
 (DESC, "بعد تصلّب النواة يأتي النمو أساسًا من تمدد خلايا اللحم (الميزوكارب)، ويتم تخليق الزيت أساسًا بعد تصلّب النواة في خلايا اللحم.", "After pit hardening growth comes mainly from expansion of flesh (mesocarp) cells, and oil is synthesised mainly after pit hardening in the flesh cells.", ["fruitgrowth"], "M"),
 (TIME, "يبدأ تراكم الزيت أواخر الصيف ويزداد من منتصف سبتمبر إلى منتصف أكتوبر ثم يتباطأ؛ في شمال سيناء من أغسطس إلى أواخر أكتوبر.", "Oil accumulation starts in late summer, increases from mid-September to mid-October and then slows; in North Sinai from August to late October.", ["nagaty"], "H"),
 (CHG, "الماء الوفير أواخر الصيف وأوائل الخريف يقوي الدفعة الخضرية الثانية (الخريفية).", "Ample water at the end of summer and start of autumn boosts the second (autumn) growth flush.", ["ucpheno"], "M"),
 (ACT, "الري الكامل: الطور الثاني لنمو الثمرة وتراكم الزيت من الفترات الحرجة؛ الحرارة اللازمة من العقد حتى التلوّن 20 °م.", "Full irrigation: the second fruit-growth phase and oil accumulation are critical periods; 20 °C is needed from fruit set to colour change.", ["ecolive", "haifaguide"], "M"),
 (ACT, "استمرار برنامج الذبابة مع حدود الضرر الاقتصادي في سبتمبر (16 إلى 4 إناث/مصيدة/أسبوع حسب نسبة الأشجار الحاملة)؛ رصد الطيران الثاني لدودة الياسمين (سبتمبر–نوفمبر) والجيل الثالث لفراشة الزيتون (أغسطس–أكتوبر).", "Continue the fly programme with September economic injury levels (16 down to 4 females/trap/week depending on the share of bearing trees); monitor the second jasmine-moth flight (September–November) and the third olive-moth flight (August–October).", ["corfu", "palpitamd", "hegazi2011"], "M"),
 (RES, "حجم ثمرة أكبر للمائدة ومحتوى زيت أعلى لزيتون الزيت.", "Larger fruit for table olives and higher oil content for oil olives.", ["haifaguide", "nagaty"], "M"),
 (RISK, "إصابة الذبابة ترفع حموضة الزيت وتخفض فئة زيتون المائدة.", "Fly damage raises oil acidity and lowers the table-olive trade category.", ["ecolive", "iocot"], "M"),
])

h3("sph-9", "7.9 المرحلة 7: النضج ومتابعة الحصاد (BBCH 80–85)", "7.9 Phase 7: Maturation and harvest monitoring (BBCH 80–85)")
sheet([
 (DESC, "يتغير لون القشرة من الأخضر الداكن إلى الفاتح أو المصفر (80)، ثم يبدأ التلوّن (81) ويزداد (85).", "The skin turns from deep green to light green or yellowish (80), then colouring begins (81) and increases (85).", ["sanzcortes", "bbchwiki"], "M"),
 (TIME, "بدء التلوّن منتصف أكتوبر–أوائل نوفمبر (فلسطين)؛ المنزانيللو يتلوّن قبل البيكوال والكرونايكي والشملالي بـ15–30 يومًا لأنه يزهر ويعقد قبلها بنحو أسبوعين.", "Colour change from mid-October to early November (Palestine); Manzanillo colours 15–30 days before Picual, Koroneiki and Chemlali because it flowers and sets about two weeks earlier.", ["palestine", "nagaty"], "M"),
 (CHG, "مع النضج تنخفض الفينولات والكلوروفيل وترتفع الحموضة الحرة؛ تأخير الجني يزيد حجم الثمرة ووزنها ومحتوى الزيت ويخفض البوليفينولات.", "With ripening phenols and chlorophyll fall and free acidity rises; delaying picking increases fruit size, weight and oil content and lowers polyphenols.", ["nagaty", "harvestdays"], "H"),
 (ACT, "حساب مؤشر النضج على 100 ثمرة سليمة مأخوذة عشوائيًا حول الشجرة (القسم 12.1)؛ حدود الضرر الاقتصادي للذبابة في أكتوبر 6 إلى 1 أنثى/مصيدة/أسبوع.", "Calculate the maturity index on 100 healthy fruits taken at random around the tree (Section 12.1); October fly injury levels are 6 down to 1 female/trap/week.", ["nagaty", "corfu"], "H"),
 (ACT, "إيقاف التسميد بالري قبل الحصاد بـ50 يومًا، وإيقاف الري في الأسابيع السابقة للحصاد لزيت بكر ممتاز.", "End fertigation 50 days before harvest, and stop irrigation in the weeks before harvest for extra virgin oil.", ["haifaprog", "haifaguide"], "M"),
 (RES, "اختيار موعد الجني الذي يوازن بين كمية الزيت وجودته لكل صنف وغرض.", "Choosing the picking date that balances oil quantity and quality for each variety and end use.", ["nagaty", "harvestdays"], "H"),
 (RISK, "تأخير الجني يرفع الحموضة ويخفض الفينولات.", "Late picking raises acidity and lowers phenols.", ["nagaty"], "H"),
])

h3("sph-10", "7.10 المرحلة 8: الحصاد (BBCH 89 للزيت والأسود، وقبل التلوّن للأخضر)", "7.10 Phase 8: Harvest (BBCH 89 for oil and black; before colouring for green)")
sheet([
 (DESC, "نضج الحصاد (89): الثمرة بلون الصنف المميز، ممتلئة، صالحة لاستخلاص الزيت. الزيتون الأخضر يُجنى قبل التلوّن بعد بلوغ الحجم الطبيعي، والأسود عند النضج الكامل أو قبله بقليل.", "Harvest maturity (89): fruit has the variety's typical colour, is turgid and suitable for oil extraction. Green olives are picked before colouring once normal size is reached; black olives when fully ripe or slightly before.", ["sanzcortes", "iocot"], "H"),
 (TIME, "الحصاد الأمثل بعد التزهير الكامل: المنزانيللو 166–170 يومًا، البيكوال 184–192، الكوراتينا 193–199، الأربيكوينا 213–217، الكرونايكي 216–224؛ في شمال سيناء البيكوال والشملالي 2 نوفمبر والكرونايكي 2–16 نوفمبر.", "Optimum harvest after full bloom: Manzanillo 166–170 days, Picual 184–192, Coratina 193–199, Arbequina 213–217, Koroneiki 216–224; in North Sinai Picual and Chemlali 2 November and Koroneiki 2–16 November.", ["harvestdays", "nagaty"], "H"),
 (ACT, "نقل الثمار إلى المعصرة خلال 24–48 ساعة من الجني دون ضرب الأشجار؛ تخمير طبيعي في محلول ملحي لزيتون المائدة دون صودا كاوية (القسم 12).", "Take fruit to the mill within 24–48 hours of picking without beating the trees; natural brine fermentation for table olives without lye (Section 12).", ["haifaguide", "eu1165", "iocot"], "H"),
 (RES, "زيت بكر ممتاز: في مصر أكثر من 70% من الزيت غالبًا بكر ممتاز لأن الجني يدوي.", "Extra virgin oil: in Egypt over 70% of oil is often extra virgin because picking is by hand.", ["ioc2012"], "H"),
 (RISK, "الثمار المصابة بالذبابة أكثر حساسية للتلف التأكسدي والميكروبي؛ ترك الثمار حتى زيادة النضج (92) يفقدها امتلاءها وتسقط.", "Fly-damaged fruit is more sensitive to oxidative and microbial breakdown; fruit left until overripe (92) loses turgidity and falls.", ["ecolive", "sanzcortes"], "M"),
])

h3("sph-11", "7.11 المرحلة 9: ما بعد الحصاد", "7.11 Phase 9: Post-harvest")
sheet([
 (DESC, "يتوقف نمو الأفرع بين سبتمبر وأكتوبر ويكون أدنى ما يكون في الشتاء؛ الشجرة تدخل السكون والحرارة اللازمة من النضج حتى السكون 5 °م.", "Shoot growth stops between September and October and is minimal in winter; the tree enters rest, and 5 °C is the threshold from ripening to winter rest.", ["ucpheno", "ecolive"], "M"),
 (CHG, "الحمل الغزير المحصود في نوفمبر يقلل تزهير الموسم التالي بشدة.", "A heavy crop harvested in November severely reduces flowering the next season.", ["haberman"], "M"),
 (ACT, "التسميد بعد الحصاد (نحو ثلث برنامج التسميد بالري، أو نصف النيتروجين في أكتوبر عند الإضافة النثرية) من مصادر مسموحة؛ البوتاسيوم بنسبة 2:1 للنيتروجين خاصة بعد سنة محصول عالٍ.", "Post-harvest feeding (about a third of the fertigation programme, or half the nitrogen in October when broadcast) from permitted sources; potassium at a 2:1 ratio to nitrogen, especially after a high-yield year.", ["haifaprog", "haifaguide", "ecolive"], "M"),
 (ACT, "جمع الثمار المتساقطة التي تشتو فيها الذبابة (ومنها رعي الأغنام)؛ Metarhizium تحت التاج في الخريف؛ رشة نحاس في نوفمبر ضد السل البكتيري ومعاملة عين الطاووس في الخريف (ضمن حد النحاس).", "Collect fallen fruit in which the fly overwinters (including sheep grazing); Metarhizium under the canopy in autumn; a copper spray in November against olive knot and autumn peacock-spot treatment (within the copper cap).", ["ecolive", "metarh", "uccost", "buonaurio", "eu1165"], "M"),
 (RES, "تعويض ما أزاله المحصول (9.8 كجم N و25.9 كجم P2O5 و12.4 كجم K2O لكل طن ثمار) وخفض مخزون الآفات للموسم التالي.", "Replace what the crop removed (9.8 kg N, 25.9 kg P2O5 and 12.4 kg K2O per tonne of fruit) and lower the pest carry-over to the next season.", ["haifaguide", "ecolive"], "M"),
 (RISK, "الحشرة القشرية السوداء تبلغ ذروتها في أكتوبر؛ الذبول الفيرتيسيليومي يزداد من أواخر الخريف حتى الربيع.", "Black scale peaks in October; Verticillium wilt increases from late autumn to spring.", ["scales", "calderon"], "M"),
])

h3("sph-12", "7.12 عمليات تمتد عبر المراحل: النمو الخضري وتبادل الحمل", "7.12 Processes spanning the phases: shoot growth and alternate bearing")
facts([
 ("ينمو الزيتون في دفعتين رئيسيتين (الربيع والخريف)؛ ثمار العام تُحمل على نمو العام السابق، والعُقد المتكونة في عام هي مواقع البراعم الزهرية في ربيع العام التالي.", "Olive grows in two main flushes (spring and autumn); the year's crop is borne on the previous year's growth, and nodes formed in one year are the sites of potential flower buds the following spring.", ["ucpheno", "altbear"], "M"),
 ("آلية تبادل الحمل: المحصول الحالي يثبط النمو الخضري الصيفي، وثمار سنة الحمل تقلل تفتح البراعم الربيعي؛ للحمل أثر على الشجرة كلها وأثر موضعي على الفرع الحامل؛ الآلية مفهومة جزئيًا فقط.", "Mechanism of alternate bearing: the current crop suppresses summer shoot growth, and ON-year fruit reduce spring bud break; crop load has a whole-tree effect and a local effect on the bearing shoot; the mechanism is only partly understood.", ["altbear"], "M"),
 ("الحمل الغزير يخفض التعبير عن جينات FT المحفزة للتزهير في الأوراق؛ والتزهير يحتاج إلى برودة الشتاء.", "A heavy crop lowers expression of the flowering-promoting FT genes in leaves; flowering requires winter cold.", ["haberman"], "M"),
 ("البوتاسيوم يُضاف بنسبة 2:1 للنيتروجين خاصة في العام التالي لسنة محصول عالٍ.", "Potassium is applied at a 2:1 ratio to nitrogen, especially in the year after a high-yield year.", ["ecolive"], "M"),
])

h3("sph-13", "7.13 توصيات مستندة إلى المصادر لمتابعة الفينولوجيا", "7.13 Source-based recommendations for phenology monitoring")
facts([
 ("تسجيل الأطوار برموز BBCH الموحدة لكل صنف وقطعة لتوحيد الوصف بين المواسم والمواقع.", "Record stages with the uniform BBCH codes for each variety and block, to keep descriptions consistent across seasons and sites.", ["sanzcortes"], "M"),
 ("تسجيل تاريخ التزهير الكامل لكل صنف، فهو مرجع حساب موعد الحصاد الأمثل بالأيام.", "Record the full-bloom date of each variety; it is the reference for the optimum harvest date in days.", ["harvestdays"], "H"),
 ("حساب الوحدات الحرارية المتجمعة (درجة أساس 15 °م) للتنبؤ بموعد التزهير الكامل، كما في الدراسة المصرية.", "Compute growing degree days (base 15 °C) to predict full bloom, as in the Egyptian study.", ["gddegypt"], "M"),
 ("ربط الري بالأطوار: ري كامل من تمايز البراعم حتى العقد وفي طوري نمو الثمرة، وتوفير المياه في تصلّب النواة فقط.", "Tie irrigation to stages: full irrigation from bud differentiation to fruit set and in the two fruit-growth phases, saving water only at pit hardening.", ["ecolive", "haifaguide"], "M"),
 ("استخدام صور الأقمار الصناعية والطائرات المسيّرة لمتابعة الإجهاد المائي في الأطوار الحرجة: NDVI من Sentinel-2 مع بيانات الطقس قدّر رطوبة التربة حتى متر (r² = 0.795)، ومؤشر الإجهاد المائي الحراري CWSI ارتبط بالتوصيل الثغري (R² = 0.83).", "Use satellite and drone imagery to follow water stress at critical stages: Sentinel-2 NDVI with weather data estimated soil water to 1 m (r² = 0.795), and the thermal CWSI correlated with stomatal conductance (R² = 0.83).", ["battista", "calderon"], "H"),
 ("بدء برنامج ذبابة الزيتون عند تصلّب النواة لأنه بداية قابلية الثمرة للإصابة.", "Start the olive-fly programme at pit hardening, because that is when fruit becomes susceptible.", ["ecolive"], "M"),
])
