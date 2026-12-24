"""The 15 block-level olive trees: questions, cards and their basis.

Content only; ``build_olive_trees.py`` turns it into definitions. "Guide" and
"Proposed" mean what they mean there.
"""

from __future__ import annotations

from build_olive_trees import (
    BUD,
    COPPER_AR,
    COPPER_EN,
    FLOWER,
    GROW,
    HARVEST,
    MATURE,
    PIT,
    POST,
    REST,
    SET,
    Check,
    P,
    Tree,
    attr,
    either,
    every,
    index,
    overdue,
    seen,
    sig,
    weather,
)


def _water() -> Tree:
    falling = index("ndmi", "delta", "le", P("ndmi_fall"))
    saving = attr("planned_deficit", "eq", True)
    basis = (
        "NDMI fell by 0.04 or more over 30 days. The stages are the guide's; the "
        "limit is Proposed.",
        "انخفض NDMI بمقدار 0.04 أو أكثر خلال 30 يومًا. المراحل من الدليل، والحد مقترح.",
    )
    return Tree(
        code="olive_water_stress",
        name=("Olive — water stress", "الزيتون — الإجهاد المائي"),
        about=(
            "Reads the 30-day fall in leaf water (NDMI) against the growth stage, "
            "because the same fall matters at fruit set and is normal before harvest.",
            "تقرأ هبوط ماء الأوراق (NDMI) خلال 30 يومًا حسب مرحلة النمو، فالهبوط نفسه "
            "مهم عند العقد وطبيعي قبل الحصاد.",
        ),
        needs=(
            "Needs clear satellite images over 30 days, the growth stage, and whether "
            "water saving is planned at pit hardening.",
            "تحتاج إلى صور فضائية صافية خلال 30 يومًا، ومرحلة النمو، وهل توفير المياه "
            "مخطط له عند تصلّب النواة.",
        ),
        params={
            "ndmi_fall": (
                -0.04,
                -1,
                0,
                "Smallest 30-day fall in NDMI that counts. Proposed.",
                "أصغر هبوط في NDMI خلال 30 يومًا يُحتسب. مقترح.",
            )
        },
        checks=(
            Check(
                "olive_water_critical",
                (
                    "Bud break to fruit set, or fruit growth: has NDMI fallen 0.04 or "
                    "more in 30 days?",
                    "من تفتح البراعم إلى العقد أو أثناء نمو الثمرة: هل هبط NDMI بمقدار "
                    "0.04 أو أكثر خلال 30 يومًا؟",
                ),
                falling,
                (
                    "Leaf water falling in a critical period",
                    "ماء الأوراق يهبط في فترة حرجة",
                ),
                (
                    "Leaf water is falling in a critical period. Check irrigation now: "
                    "pressure, blocked emitters and run time.",
                    "ماء الأوراق يهبط في فترة حرجة. افحص الري الآن: الضغط والنقاطات "
                    "المسدودة ومدة التشغيل.",
                ),
                basis,
                stages=(BUD, FLOWER, SET, GROW),
                status="alert",
                severity="critical",
                group="water",
            ),
            Check(
                "olive_water_planned",
                (
                    "Pit hardening with planned water saving: has NDMI fallen 0.04 or "
                    "more in 30 days?",
                    "تصلّب النواة مع توفير مياه مخطط له: هل هبط NDMI بمقدار 0.04 أو أكثر "
                    "خلال 30 يومًا؟",
                ),
                every(falling, saving),
                (
                    "Leaf water falling as planned",
                    "ماء الأوراق يهبط كما هو مخطط",
                ),
                (
                    "Leaf water is falling, as expected with the planned water saving. "
                    "Keep watching, and return to full irrigation when fruit growth "
                    "starts.",
                    "ماء الأوراق يهبط، وهو متوقع مع توفير المياه المخطط له. استمر في "
                    "المتابعة، وعُد إلى الري الكامل عند بدء نمو الثمرة.",
                ),
                basis,
                stages=(PIT,),
                status="good",
                severity="info",
                action="no_action",
                group="water",
            ),
            Check(
                "olive_water_unplanned",
                (
                    "Pit hardening without planned water saving: has NDMI fallen 0.04 "
                    "or more in 30 days?",
                    "تصلّب النواة دون توفير مياه مخطط له: هل هبط NDMI بمقدار 0.04 أو "
                    "أكثر خلال 30 يومًا؟",
                ),
                falling,
                (
                    "Leaf water falling at pit hardening",
                    "ماء الأوراق يهبط عند تصلّب النواة",
                ),
                (
                    "Leaf water is falling at pit hardening and no water saving is "
                    "planned. Check irrigation. If the saving is deliberate, record it "
                    "on the block.",
                    "ماء الأوراق يهبط عند تصلّب النواة ولا يوجد توفير مياه مخطط له. افحص "
                    "الري. وإذا كان التوفير مقصودًا فسجّله على القطعة.",
                ),
                basis,
                stages=(PIT,),
                group="water",
            ),
            Check(
                "olive_water_harvest",
                (
                    "Maturation or harvest: has NDMI fallen 0.04 or more in 30 days?",
                    "النضج أو الحصاد: هل هبط NDMI بمقدار 0.04 أو أكثر خلال 30 يومًا؟",
                ),
                falling,
                (
                    "Leaf water falling before harvest",
                    "ماء الأوراق يهبط قبل الحصاد",
                ),
                (
                    "Leaf water is falling. This is expected if irrigation has stopped "
                    "for harvest; if it has not, check the system.",
                    "ماء الأوراق يهبط. هذا متوقع إذا أُوقف الري من أجل الحصاد؛ وإن لم "
                    "يُوقف فافحص الشبكة.",
                ),
                basis,
                stages=(MATURE, HARVEST),
                status="good",
                severity="info",
                action="no_action",
                group="water",
            ),
        ),
    )


def _salinity() -> Tree:
    return Tree(
        code="olive_salinity",
        name=("Olive — soil salinity", "الزيتون — ملوحة التربة"),
        about=(
            "Compares the last soil salinity test with olive's tolerance range.",
            "تقارن آخر تحليل لملوحة التربة بحد تحمّل الزيتون.",
        ),
        needs=(
            "Needs a soil salinity test (saturated extract) from the last year.",
            "تحتاج إلى تحليل لملوحة التربة (مستخلص العجينة المشبعة) خلال السنة الأخيرة.",
        ),
        params={
            "watch_ece": (
                3,
                0,
                20,
                "Soil ECe (dS/m) from which to watch. Guide.",
                "ملوحة التربة (ديسيسيمنز/م) التي تبدأ عندها المتابعة. من الدليل.",
            ),
            "limit_ece": (
                6,
                0,
                30,
                "Soil ECe (dS/m) above olive's tolerance range. Guide.",
                "ملوحة التربة (ديسيسيمنز/م) فوق حد تحمّل الزيتون. من الدليل.",
            ),
        },
        checks=(
            Check(
                "olive_soil_too_saline",
                (
                    "Is soil salinity (ECe) above 6 dS/m?",
                    "هل ملوحة التربة (ECe) فوق 6 ديسيسيمنز/م؟",
                ),
                sig("olive_soil_ece", "gt", P("limit_ece")),
                (
                    "Soil salinity above olive's tolerance",
                    "ملوحة التربة فوق حد تحمّل الزيتون",
                ),
                (
                    "Soil salinity is above 6 dS/m, beyond olive's tolerance range. Test the irrigation water and plan leaching with an agronomist.",
                    "ملوحة التربة فوق 6 ديسيسيمنز/م، أي خارج حد تحمّل الزيتون. حلّل ماء الري وخطط للغسيل مع مهندس زراعي.",
                ),
                (
                    "Olive tolerates a soil ECe of about 3-6 dS/m. Guide.",
                    "يتحمّل الزيتون ملوحة تربة بين 3 و6 ديسيسيمنز/م تقريبًا. من الدليل.",
                ),
                status="alert",
                severity="critical",
                group="ece",
            ),
            Check(
                "olive_soil_saline_watch",
                (
                    "Is soil salinity (ECe) 3 to 6 dS/m?",
                    "هل ملوحة التربة (ECe) بين 3 و6 ديسيسيمنز/م؟",
                ),
                sig("olive_soil_ece", "ge", P("watch_ece")),
                (
                    "Soil salinity in the watch range",
                    "ملوحة التربة في نطاق المتابعة",
                ),
                (
                    "Soil salinity is between 3 and 6 dS/m. Retest, and review the "
                    "leaching water.",
                    "ملوحة التربة بين 3 و6 ديسيسيمنز/م. أعد التحليل وراجع مياه الغسيل.",
                ),
                (
                    "Olive tolerates a soil ECe of about 3-6 dS/m. Guide.",
                    "يتحمّل الزيتون ملوحة تربة بين 3 و6 ديسيسيمنز/م تقريبًا. من الدليل.",
                ),
                group="ece",
            ),
        ),
    )


def _chill() -> Tree:
    return Tree(
        code="olive_chill_frost",
        name=("Olive — chill and frost", "الزيتون — البرودة والصقيع"),
        about=(
            "Warns of frost that can damage buds, and of too few cold days for good " "flowering.",
            "تحذر من صقيع قد يضر البراعم، ومن قلة أيام البرودة اللازمة لتزهير جيد.",
        ),
        needs=(
            "Needs the farm's weather forecast and a hand-entered count of days below "
            "15 °C since 1 November.",
            "تحتاج إلى توقعات طقس المزرعة، وعدد يُدخل يدويًا للأيام التي قلّت حرارتها عن "
            "15 °م منذ 1 نوفمبر.",
        ),
        params={
            "frost_c": (
                -5,
                -15,
                5,
                "Forecast minimum (°C) that can damage buds. Guide.",
                "درجة الحرارة الصغرى المتوقعة (°م) التي قد تضر البراعم. من الدليل.",
            ),
            "cold_days_min": (
                75,
                0,
                150,
                "Fewest cold days for normal flowering. Guide, from an Israeli " "variety.",
                "أقل عدد من أيام البرودة لتزهير طبيعي. من الدليل، عن صنف إسرائيلي.",
            ),
        },
        checks=(
            Check(
                "olive_frost_risk",
                (
                    "Rest or bud break: is a minimum of -5 °C or lower forecast in 72 " "hours?",
                    "السكون أو تفتح البراعم: هل يُتوقع حد أدنى -5 °م أو أقل خلال 72 ساعة؟",
                ),
                weather("forecast_72h", "air_temp_c_min", "le", P("frost_c")),
                ("Frost that can damage buds", "صقيع قد يضر البراعم"),
                (
                    "A minimum of -5 °C or lower is forecast within 72 hours. Buds can be damaged; plan frost protection and check the buds afterwards.",
                    "يُتوقع حد أدنى -5 °م أو أقل خلال 72 ساعة. قد تتضرر البراعم؛ خطط للحماية من الصقيع وافحص البراعم بعده.",
                ),
                (
                    "72-hour forecast minimum at or below -5 °C at rest or bud break. " "Guide.",
                    "الحد الأدنى المتوقع خلال 72 ساعة عند -5 °م أو أقل في السكون أو تفتح "
                    "البراعم. من الدليل.",
                ),
                stages=(REST, BUD),
                status="alert",
                severity="critical",
                action="other",
            ),
            Check(
                "olive_chill_short",
                (
                    "Bud break: were fewer than 75 cold days counted since 1 " "November?",
                    "تفتح البراعم: هل سُجل أقل من 75 يومًا باردًا منذ 1 نوفمبر؟",
                ),
                sig("olive_cold_days", "lt", P("cold_days_min")),
                ("Too few cold days", "أيام برودة غير كافية"),
                (
                    "Fewer than 75 cold days were counted this winter. Expect weaker flowering, and review the crop plans.",
                    "سُجل أقل من 75 يومًا باردًا هذا الشتاء. توقع تزهيرًا أضعف وراجع خطط المحصول.",
                ),
                (
                    "Days below 15 °C since 1 November, counted by hand. The figure "
                    "comes from an Israeli variety; Egyptian varieties have not been "
                    "measured. Guide.",
                    "أيام تقل حرارتها عن 15 °م منذ 1 نوفمبر، تُعد يدويًا. الرقم عن صنف "
                    "إسرائيلي، ولم تُقس الأصناف المصرية. من الدليل.",
                ),
                stages=(BUD,),
                action="other",
            ),
        ),
    )


def _flowering() -> Tree:
    return Tree(
        code="olive_flowering_weather",
        name=("Olive — flowering weather", "الزيتون — طقس التزهير"),
        about=(
            "Warns of humid, wet or hot weather at flowering, and reminds the scout "
            "to record full bloom, which sets the harvest window.",
            "تحذر من الرطوبة والمطر والحر وقت التزهير، وتذكّر بتسجيل الإزهار الكامل الذي "
            "يحدد موعد الحصاد.",
        ),
        needs=(
            "Needs the growth stage, the farm's weather forecast and the scout's "
            "full-bloom record.",
            "تحتاج إلى مرحلة النمو، وتوقعات طقس المزرعة، وتسجيل الإزهار الكامل.",
        ),
        params={
            "humid_pct": (
                80,
                0,
                100,
                "Mean humidity (%) that raises flower drop. Guide.",
                "متوسط الرطوبة (%) الذي يزيد تساقط الأزهار. من الدليل.",
            ),
            "rain_mm": (
                1,
                0,
                50,
                "Rain in 72 hours (mm) that counts. Proposed.",
                "كمية المطر خلال 72 ساعة (مم) التي تُحتسب. مقترح.",
            ),
            "hot_max_c": (
                30,
                20,
                50,
                "Forecast maximum (°C) for pollen damage. Guide.",
                "الحرارة العظمى المتوقعة (°م) التي تضر حبوب اللقاح. من الدليل.",
            ),
            "hot_min_c": (
                20,
                5,
                40,
                "Forecast minimum (°C) for pollen damage. Guide.",
                "الحرارة الصغرى المتوقعة (°م) التي تضر حبوب اللقاح. من الدليل.",
            ),
            "bloom_days": (
                60,
                10,
                200,
                "Days a full-bloom record stays current. Proposed.",
                "عدد الأيام التي يبقى فيها تسجيل الإزهار الكامل حديثًا. مقترح.",
            ),
        },
        checks=(
            Check(
                "olive_flower_humid",
                (
                    "Flowering: is mean humidity above 80% forecast for 72 hours?",
                    "التزهير: هل متوسط الرطوبة المتوقع خلال 72 ساعة فوق 80%؟",
                ),
                weather("forecast_72h", "humidity_pct_mean", "gt", P("humid_pct")),
                ("Humid weather at flowering", "طقس رطب وقت التزهير"),
                (
                    "Humidity above 80% is forecast at flowering. Flowers can drop; "
                    "watch for psyllid.",
                    "تُتوقع رطوبة فوق 80% وقت التزهير. قد تتساقط الأزهار؛ راقب بسيلا " "الزيتون.",
                ),
                (
                    "72-hour mean humidity above 80%. The limit is the guide's; the "
                    "window is Proposed.",
                    "متوسط الرطوبة خلال 72 ساعة فوق 80%. الحد من الدليل، والمدة مقترحة.",
                ),
                stages=(FLOWER,),
            ),
            Check(
                "olive_flower_rain",
                (
                    "Flowering: is 1 mm of rain or more forecast in 72 hours?",
                    "التزهير: هل يُتوقع مطر 1 مم أو أكثر خلال 72 ساعة؟",
                ),
                weather("forecast_72h", "precipitation_mm_total", "ge", P("rain_mm")),
                ("Rain forecast at flowering", "مطر متوقع وقت التزهير"),
                (
                    "Rain is forecast at flowering. Fruit set may fall; delay any "
                    "spray until after the rain.",
                    "يُتوقع مطر وقت التزهير. قد يقل العقد؛ أجّل أي رش إلى ما بعد المطر.",
                ),
                (
                    "Any rain during flowering can cut fruit set. Guide; the 1 mm "
                    "amount is Proposed.",
                    "أي مطر أثناء التزهير قد يقلل العقد. من الدليل، ومقدار 1 مم مقترح.",
                ),
                stages=(FLOWER,),
                action="other",
            ),
            Check(
                "olive_flower_heat",
                (
                    "Flowering: is a maximum of 30 °C and a minimum of 20 °C or more " "forecast?",
                    "التزهير: هل يُتوقع حد أقصى 30 °م وحد أدنى 20 °م أو أكثر؟",
                ),
                every(
                    weather("forecast_72h", "air_temp_c_max", "ge", P("hot_max_c")),
                    weather("forecast_72h", "air_temp_c_min", "ge", P("hot_min_c")),
                ),
                ("Heat that can damage pollen", "حرارة قد تضر حبوب اللقاح"),
                (
                    "Hot days and warm nights are forecast at flowering, which can "
                    "damage pollen. Avoid any water shortage.",
                    "تُتوقع أيام حارة وليالٍ دافئة وقت التزهير، وقد تضر حبوب اللقاح. تجنب "
                    "أي نقص في المياه.",
                ),
                (
                    "Forecast maximum 30 °C with minimum 20 °C or higher. Guide.",
                    "حد أقصى متوقع 30 °م مع حد أدنى 20 °م أو أكثر. من الدليل.",
                ),
                stages=(FLOWER,),
                action="irrigate",
            ),
            Check(
                "olive_bloom_not_recorded",
                (
                    "Flowering or fruit set: is there no full-bloom record in the " "last 60 days?",
                    "التزهير أو العقد: ألا يوجد تسجيل للإزهار الكامل خلال آخر 60 يومًا؟",
                ),
                overdue("olive_full_bloom", P("bloom_days")),
                ("Full bloom not recorded", "الإزهار الكامل غير مسجل"),
                (
                    "Full bloom has not been recorded. Record the day at least half "
                    "the flowers are open: it sets the harvest window.",
                    "لم يُسجل الإزهار الكامل. سجّل اليوم الذي تتفتح فيه نصف الأزهار على "
                    "الأقل: فهو يحدد موعد الحصاد.",
                ),
                (
                    "Harvest windows are counted from full bloom. Guide; the 60 days "
                    "are Proposed.",
                    "يُحسب موعد الحصاد من الإزهار الكامل. من الدليل، ومدة 60 يومًا مقترحة.",
                ),
                stages=(FLOWER, SET),
                severity="info",
            ),
        ),
    )


def _fly() -> Tree:
    light = attr("crop_load", "eq", "light")
    catch = "olive_fly_females_mcphail"

    def over(normal: str, light_load: str) -> dict[str, object]:
        return either(
            every(light, sig(catch, "ge", P(light_load))),
            every({"not": light}, sig(catch, "ge", P(normal))),
        )

    corfu_en = (
        "Female flies per McPhail trap per week, from trials in Corfu; no Egyptian "
        "threshold was found. Guide."
    )
    corfu_ar = (
        "إناث الذبابة لكل مصيدة ماكفيل في الأسبوع، من تجارب في كورفو؛ ولم يُعثر على حد "
        "مصري. من الدليل."
    )
    return Tree(
        code="olive_fly_control",
        name=("Olive — olive fly", "الزيتون — ذبابة ثمار الزيتون"),
        about=(
            "Reads the weekly trap catch against the stage and the crop load, and "
            "keeps the traps, kaolin and orchard hygiene on schedule. Aggezi Shami is "
            "susceptible and Toffahi moderately so.",
            "تقرأ صيد المصائد الأسبوعي حسب المرحلة وحمل الأشجار، وتتابع مواعيد المصائد "
            "والكاولين ونظافة البستان. صنف العجيزي الشامي حساس، والتفاحي متوسط الحساسية.",
        ),
        needs=(
            "Needs weekly trap counts, the crop load for this season, and records of "
            "trap checks, kaolin sprays and fallen fruit clearing.",
            "تحتاج إلى عدّ المصائد أسبوعيًا، وحمل الأشجار هذا الموسم، وسجلات فحص المصائد "
            "ورش الكاولين وإزالة الثمار المتساقطة.",
        ),
        params={
            "growth_catch": (
                4,
                0,
                200,
                "Females per trap per week to treat during fruit growth. Guide "
                "(Corfu, September).",
                "عدد الإناث لكل مصيدة أسبوعيًا للعلاج أثناء نمو الثمرة. من الدليل (كورفو، "
                "سبتمبر).",
            ),
            "growth_catch_light": (
                16,
                0,
                200,
                "The same, when the crop load is light. Guide (Corfu).",
                "الحد نفسه عندما يكون الحمل خفيفًا. من الدليل (كورفو).",
            ),
            "late_catch": (
                1,
                0,
                200,
                "Females per trap per week to treat from maturation. Guide (Corfu, " "October).",
                "عدد الإناث لكل مصيدة أسبوعيًا للعلاج من مرحلة النضج. من الدليل (كورفو، " "أكتوبر).",
            ),
            "late_catch_light": (
                6,
                0,
                200,
                "The same, when the crop load is light. Guide (Corfu).",
                "الحد نفسه عندما يكون الحمل خفيفًا. من الدليل (كورفو).",
            ),
            "trap_days": (
                7,
                1,
                60,
                "Longest gap between trap checks, in days. Guide.",
                "أطول مدة بين فحوص المصائد، بالأيام. من الدليل.",
            ),
            "kaolin_days": (
                14,
                1,
                60,
                "Longest gap between kaolin sprays, in days. Guide.",
                "أطول مدة بين رشات الكاولين، بالأيام. من الدليل.",
            ),
            "egg_heat_c": (
                37.8,
                25,
                50,
                "Forecast maximum (°C) that cuts egg survival. Guide.",
                "الحرارة العظمى المتوقعة (°م) التي تقلل بقاء البيض. من الدليل.",
            ),
            "clear_days": (
                30,
                1,
                120,
                "Days allowed for clearing fallen fruit. Proposed.",
                "عدد الأيام المتاحة لإزالة الثمار المتساقطة. مقترح.",
            ),
        },
        checks=(
            Check(
                "olive_fly_late",
                (
                    "Maturation or harvest: is the catch 1 female or more (6 on a " "light crop)?",
                    "النضج أو الحصاد: هل الصيد أنثى واحدة أو أكثر (6 مع الحمل الخفيف)؟",
                ),
                over("late_catch", "late_catch_light"),
                (
                    "Olive fly at the action level near harvest",
                    "ذبابة الزيتون عند حد التدخل قرب الحصاد",
                ),
                (
                    "The olive fly catch is at the action level near harvest. Inspect "
                    "fruit; treat if confirmed, or pick early. Check the days allowed "
                    "between spray and picking on the label.",
                    "صيد ذبابة الزيتون عند حد التدخل قرب الحصاد. افحص الثمار؛ عالج إذا "
                    "تأكدت الإصابة، أو اجنِ مبكرًا. وراجع على الملصق المدة المسموحة بين "
                    "الرش والجني.",
                ),
                (corfu_en, corfu_ar),
                stages=(MATURE, HARVEST),
                status="alert",
                action="treat",
            ),
            Check(
                "olive_fly_growth",
                (
                    "Fruit growth: is the catch 4 females or more (16 on a light " "crop)?",
                    "نمو الثمرة: هل الصيد 4 إناث أو أكثر (16 مع الحمل الخفيف)؟",
                ),
                over("growth_catch", "growth_catch_light"),
                (
                    "Olive fly at the action level",
                    "ذبابة الزيتون عند حد التدخل",
                ),
                (
                    "The olive fly catch is at the action level. Inspect fruit; treat "
                    "if confirmed, with spinosad bait, and keep the kaolin cover.",
                    "صيد ذبابة الزيتون عند حد التدخل. افحص الثمار؛ عالج إذا تأكدت الإصابة "
                    "بطعم السبينوساد، وحافظ على غطاء الكاولين.",
                ),
                (corfu_en, corfu_ar),
                stages=(GROW,),
                status="alert",
                action="treat",
            ),
            Check(
                "olive_fly_first",
                (
                    "Pit hardening: has any female fly been caught?",
                    "تصلّب النواة: هل اصطيدت أي أنثى؟",
                ),
                sig(catch, "gt", 0),
                (
                    "First olive flies on susceptible fruit",
                    "أول ذباب زيتون مع ثمار قابلة للإصابة",
                ),
                (
                    "Olive flies are being caught and the fruit is now susceptible. "
                    "Inspect fruit for egg-laying marks.",
                    "تُصطاد ذبابة الزيتون والثمار أصبحت قابلة للإصابة. افحص الثمار بحثًا عن "
                    "آثار وضع البيض.",
                ),
                (
                    "Fruit becomes susceptible at pit hardening. Guide; any catch as "
                    "the trigger is Proposed.",
                    "تصبح الثمار قابلة للإصابة عند تصلّب النواة. من الدليل، واعتبار أي صيد "
                    "سببًا للتنبيه مقترح.",
                ),
                stages=(PIT,),
            ),
            Check(
                "olive_traps_overdue",
                (
                    "Pit hardening to harvest: were the traps left unchecked for more "
                    "than 7 days?",
                    "من تصلّب النواة إلى الحصاد: هل مر أكثر من 7 أيام دون فحص المصائد؟",
                ),
                overdue("olive_traps_checked", P("trap_days")),
                ("Fly traps overdue", "فحص مصائد الذباب متأخر"),
                (
                    "The fly traps have not been checked in the last 7 days. Check "
                    "them and renew the bait.",
                    "لم تُفحص مصائد الذباب خلال آخر 7 أيام. افحصها وجدد الطعم.",
                ),
                (
                    "Traps are read every week. Also fires when no check was ever "
                    "recorded. Guide.",
                    "تُقرأ المصائد كل أسبوع. وينطبق أيضًا إذا لم يُسجل أي فحص. من الدليل.",
                ),
                stages=(PIT, GROW, MATURE, HARVEST),
            ),
            Check(
                "olive_kaolin_overdue",
                (
                    "Pit hardening to maturation: was no kaolin sprayed for more than " "14 days?",
                    "من تصلّب النواة إلى النضج: هل مر أكثر من 14 يومًا دون رش الكاولين؟",
                ),
                overdue("olive_kaolin_sprayed", P("kaolin_days")),
                ("Kaolin cover overdue", "رش الكاولين متأخر"),
                (
                    "No kaolin spray is recorded in the last 14 days. Review the "
                    "kaolin programme.",
                    "لا يوجد رش كاولين مسجل خلال آخر 14 يومًا. راجع برنامج الكاولين.",
                ),
                (
                    "Kaolin is repeated every 2 weeks. Also fires when no spray was "
                    "ever recorded. Guide.",
                    "يُكرر الكاولين كل أسبوعين. وينطبق أيضًا إذا لم يُسجل أي رش. من الدليل.",
                ),
                stages=(PIT, GROW, MATURE),
                severity="info",
            ),
            Check(
                "olive_fallen_fruit_left",
                (
                    "Post-harvest: was fallen fruit not cleared within 30 days?",
                    "ما بعد الحصاد: ألم تُزل الثمار المتساقطة خلال 30 يومًا؟",
                ),
                overdue("olive_fallen_fruit_cleared", P("clear_days")),
                ("Fallen fruit not cleared", "الثمار المتساقطة لم تُزل"),
                (
                    "Clear fallen and leftover fruit: the olive fly overwinters "
                    "there. Record the work when it is done.",
                    "أزل الثمار المتساقطة والمتبقية: فذبابة الزيتون تقضي الشتاء فيها. "
                    "وسجّل العمل عند إتمامه.",
                ),
                (
                    "The fly overwinters in fallen fruit. Guide; the 30 days are " "Proposed.",
                    "تقضي الذبابة الشتاء في الثمار المتساقطة. من الدليل، ومدة 30 يومًا " "مقترحة.",
                ),
                stages=(POST,),
                action="other",
            ),
            Check(
                "olive_fly_heat",
                (
                    "Summer stages: is a maximum of 37.8 °C or more forecast?",
                    "مراحل الصيف: هل يُتوقع حد أقصى 37.8 °م أو أكثر؟",
                ),
                weather("forecast_72h", "air_temp_c_max", "ge", P("egg_heat_c")),
                ("Heat that lowers fly eggs", "حرارة تقلل بيض الذبابة"),
                (
                    "Forecast heat lowers the survival of fly eggs. Keep checking the " "traps.",
                    "الحرارة المتوقعة تقلل بقاء بيض الذبابة. استمر في فحص المصائد.",
                ),
                (
                    "Forecast maximum 37.8 °C or higher. Guide.",
                    "حد أقصى متوقع 37.8 °م أو أكثر. من الدليل.",
                ),
                stages=(PIT, GROW),
                status="good",
                severity="info",
                action="no_action",
            ),
        ),
    )


def _moths() -> Tree:
    return Tree(
        code="olive_moths",
        name=("Olive — olive and jasmine moths", "الزيتون — فراشة الزيتون ودودة الياسمين"),
        about=(
            "Times Bt around flowering when olive moths are caught, and flags jasmine "
            "moth in young shoots.",
            "تحدد موعد رش Bt حول التزهير عند صيد فراشة الزيتون، وتنبه إلى دودة الياسمين في "
            "النموات الحديثة.",
        ),
        needs=(
            "Needs olive moth trap counts and the share of trees with jasmine moth.",
            "تحتاج إلى عدّ مصائد فراشة الزيتون ونسبة الأشجار المصابة بدودة الياسمين.",
        ),
        params={
            "jasmine_pct": (
                5,
                0,
                100,
                "Share of trees (%) infested by jasmine moth to act on. Guide.",
                "نسبة الأشجار (%) المصابة بدودة الياسمين التي تستدعي التدخل. من الدليل.",
            )
        },
        checks=(
            Check(
                "olive_moth_before_bloom",
                (
                    "Bud break: are olive moths being caught?",
                    "تفتح البراعم: هل تُصطاد فراشة الزيتون؟",
                ),
                sig("olive_moth_catch", "gt", 0),
                (
                    "Olive moth before flowering",
                    "فراشة الزيتون قبل التزهير",
                ),
                (
                    "Olive moths are being caught. Inspect the flower buds, and time "
                    "Bt kurstaki just before the flowers open.",
                    "تُصطاد فراشة الزيتون. افحص البراعم الزهرية، وحدد موعد رش Bt kurstaki "
                    "قبيل تفتح الأزهار.",
                ),
                (
                    "Bt kurstaki works on the flower generation just before " "flowering. Guide.",
                    "يؤثر Bt kurstaki على جيل الأزهار قبيل التزهير. من الدليل.",
                ),
                stages=(BUD,),
                action="treat",
            ),
            Check(
                "olive_moth_after_set",
                (
                    "Fruit set: are olive moths being caught?",
                    "العقد: هل تُصطاد فراشة الزيتون؟",
                ),
                sig("olive_moth_catch", "gt", 0),
                ("Olive moth at fruit set", "فراشة الزيتون عند العقد"),
                (
                    "Olive moths are being caught at fruit set. Inspect the small "
                    "fruit, and time Bt kurstaki just after fruit set.",
                    "تُصطاد فراشة الزيتون عند العقد. افحص الثمار الصغيرة، وحدد موعد رش Bt "
                    "kurstaki بعد العقد مباشرة.",
                ),
                (
                    "Bt kurstaki works on the fruit generation just after fruit set. " "Guide.",
                    "يؤثر Bt kurstaki على جيل الثمار بعد العقد مباشرة. من الدليل.",
                ),
                stages=(SET,),
                action="treat",
            ),
            Check(
                "olive_jasmine_moth_high",
                (
                    "Bud break to fruit set: does jasmine moth infest more than 5% of " "trees?",
                    "من تفتح البراعم إلى العقد: هل تصيب دودة الياسمين أكثر من 5% من " "الأشجار؟",
                ),
                sig("olive_jasmine_moth_trees", "gt", P("jasmine_pct")),
                (
                    "Jasmine moth on more than 5% of trees",
                    "دودة الياسمين على أكثر من 5% من الأشجار",
                ),
                (
                    "Jasmine moth is on more than 5% of trees. Confirm on the young "
                    "shoots; in young plantings use Bt or release Trichogramma.",
                    "دودة الياسمين على أكثر من 5% من الأشجار. تأكد على النموات الحديثة؛ "
                    "وفي الزراعات الحديثة استخدم Bt أو أطلق التريكوجراما.",
                ),
                (
                    "More than 5% of trees infested. Guide.",
                    "أكثر من 5% من الأشجار مصابة. من الدليل.",
                ),
                stages=(BUD, FLOWER, SET),
                action="treat",
            ),
        ),
    )


def _psyllid() -> Tree:
    count = "olive_psyllid_per_raceme"
    tunisia = (
        "Psyllids per flower cluster, from Tunisian trials; no Egyptian threshold was "
        "found. Guide.",
        "عدد البسيلا لكل عنقود زهري، من تجارب تونسية؛ ولم يُعثر على حد مصري. من الدليل.",
    )
    return Tree(
        code="olive_psyllid",
        name=("Olive — psyllid", "الزيتون — بسيلا الزيتون"),
        about=(
            "Acts on psyllid before bud break, and reads the count per flower cluster "
            "from bud break to fruit set.",
            "تتعامل مع البسيلا قبل تفتح البراعم، وتقرأ العدد لكل عنقود زهري من تفتح "
            "البراعم إلى العقد.",
        ),
        needs=(
            "Needs scouting for psyllid on shoots, and counts per flower cluster.",
            "تحتاج إلى استكشاف البسيلا على الأفرع، وعدّها لكل عنقود زهري.",
        ),
        params={
            "treat_count": (
                6,
                0,
                200,
                "Psyllids per flower cluster to act on. Guide (Tunisia).",
                "عدد البسيلا لكل عنقود زهري الذي يستدعي التدخل. من الدليل (تونس).",
            ),
            "severe_count": (
                30,
                0,
                500,
                "Psyllids per flower cluster for heavy loss. Guide (Tunisia).",
                "عدد البسيلا لكل عنقود زهري المسبب لفقد كبير. من الدليل (تونس).",
            ),
        },
        checks=(
            Check(
                "olive_psyllid_severe",
                (
                    "Bud break to fruit set: are there more than 30 psyllids per "
                    "flower cluster?",
                    "من تفتح البراعم إلى العقد: هل يوجد أكثر من 30 بسيلا لكل عنقود زهري؟",
                ),
                sig(count, "gt", P("severe_count")),
                ("Severe psyllid on flowers", "إصابة شديدة بالبسيلا على الأزهار"),
                (
                    "More than 30 psyllids per flower cluster: losses above 40% were "
                    "measured at this level. Confirm the count today and treat.",
                    "أكثر من 30 بسيلا لكل عنقود زهري: قيس فقد يزيد على 40% عند هذا "
                    "المستوى. تأكد من العدد اليوم وعالج.",
                ),
                tunisia,
                stages=(BUD, FLOWER, SET),
                status="alert",
                severity="critical",
                action="treat",
                group="count",
            ),
            Check(
                "olive_psyllid_high",
                (
                    "Bud break to fruit set: are there 6 psyllids or more per flower " "cluster?",
                    "من تفتح البراعم إلى العقد: هل يوجد 6 بسيلا أو أكثر لكل عنقود زهري؟",
                ),
                sig(count, "ge", P("treat_count")),
                ("Psyllid at the action level", "البسيلا عند حد التدخل"),
                (
                    "Psyllid is at the action level. Treat if confirmed: about 13% "
                    "loss was measured at 6 to 8 per flower cluster.",
                    "البسيلا عند حد التدخل. عالج إذا تأكدت الإصابة: قيس فقد نحو 13% عند 6 "
                    "إلى 8 لكل عنقود زهري.",
                ),
                tunisia,
                stages=(BUD, FLOWER, SET),
                action="treat",
                group="count",
            ),
            Check(
                "olive_psyllid_winter",
                (
                    "Rest: was psyllid seen on the shoots?",
                    "السكون: هل شوهدت البسيلا على الأفرع؟",
                ),
                seen("olive_psyllid_seen"),
                ("Psyllid on shoots at rest", "بسيلا على الأفرع وقت السكون"),
                (
                    "Psyllid was seen on the shoots. Confirm it, then apply paraffin "
                    "oil at 1.5% before bud break.",
                    "شوهدت البسيلا على الأفرع. تأكد منها، ثم رش زيت البرافين بتركيز 1.5% "
                    "قبل تفتح البراعم.",
                ),
                (
                    "Paraffin oil at 1.5% before bud break. Guide.",
                    "زيت البرافين بتركيز 1.5% قبل تفتح البراعم. من الدليل.",
                ),
                stages=(REST,),
                action="treat",
            ),
        ),
    )


def _borers() -> Tree:
    return Tree(
        code="olive_scale_borers",
        name=("Olive — black scale and borers", "الزيتون — الحشرة القشرية السوداء والحفارات"),
        about=(
            "Acts on serious black scale in summer, and on leopard moth and bark "
            "beetle when a scout finds them.",
            "تتعامل مع الإصابة الشديدة بالحشرة القشرية السوداء صيفًا، ومع حفار ساق التفاح وخنفساء "
            "القلف عند العثور عليهما.",
        ),
        needs=(
            "Needs scouting for black scale, leopard moth galleries and bark beetle.",
            "تحتاج إلى استكشاف الحشرة القشرية السوداء وأنفاق حفار ساق التفاح وخنفساء القلف.",
        ),
        checks=(
            Check(
                "olive_black_scale_serious",
                (
                    "Pit hardening or fruit growth: is black scale serious?",
                    "تصلّب النواة أو نمو الثمرة: هل الإصابة بالحشرة القشرية السوداء شديدة؟",
                ),
                sig("olive_black_scale", "eq", "serious", "value_categorical"),
                ("Serious black scale", "إصابة شديدة بالحشرة القشرية السوداء"),
                (
                    "Black scale is serious. If confirmed, apply paraffin oil in late July, repeated in mid-August if needed, and control ants.",
                    "الإصابة بالحشرة القشرية السوداء شديدة. إذا تأكدت، رش زيت البرافين أواخر يوليو، ويُكرر منتصف أغسطس عند الحاجة، وكافح النمل.",
                ),
                (
                    "Paraffin oil in late July, repeated in mid-August if needed. " "Guide.",
                    "زيت البرافين أواخر يوليو، ويُكرر منتصف أغسطس عند الحاجة. من الدليل.",
                ),
                stages=(PIT, GROW),
                action="treat",
            ),
            Check(
                "olive_leopard_moth",
                (
                    "Fruit set to harvest: were fresh leopard moth galleries seen?",
                    "من العقد إلى الحصاد: هل شوهدت أنفاق حديثة لحفار ساق التفاح؟",
                ),
                seen("olive_leopard_galleries"),
                ("Fresh leopard moth galleries", "أنفاق حديثة لحفار ساق التفاح"),
                (
                    "Fresh leopard moth galleries were seen. Inspect the trees around "
                    "them, and use traps or mating disruption.",
                    "شوهدت أنفاق حديثة لحفار ساق التفاح. افحص الأشجار المحيطة، واستخدم المصائد "
                    "أو تشويش التزاوج.",
                ),
                (
                    "Traps or mating disruption against leopard moth. Guide.",
                    "المصائد أو تشويش التزاوج ضد حفار ساق التفاح. من الدليل.",
                ),
                stages=(SET, PIT, GROW, MATURE, HARVEST),
            ),
            Check(
                "olive_bark_beetle_seen",
                (
                    "Was bark beetle seen in the branches?",
                    "هل شوهدت خنفساء القلف في الفروع؟",
                ),
                seen("olive_bark_beetle"),
                ("Bark beetle in branches", "خنفساء القلف في الفروع"),
                (
                    "Bark beetle was seen. Remove the infested branches and burn " "them.",
                    "شوهدت خنفساء القلف. أزل الفروع المصابة واحرقها.",
                ),
                (
                    "Infested branches are removed and burned. Guide.",
                    "تُزال الفروع المصابة وتُحرق. من الدليل.",
                ),
                action="prune",
            ),
        ),
    )


def _peacock() -> Tree:
    copper = (
        "Copper hydroxide in March or November, within 28 kg of copper per hectare "
        "over 7 years. Guide.",
        "هيدروكسيد النحاس في مارس أو نوفمبر، ضمن 28 كجم نحاس للهكتار خلال 7 سنوات. من " "الدليل.",
    )
    return Tree(
        code="olive_peacock_knot",
        name=(
            "Olive — peacock spot and olive knot",
            "الزيتون — عين الطاووس والسل البكتيري",
        ),
        about=(
            "Flags weather that favours peacock spot, and gives the copper timing "
            "when either disease is seen. Koroneiki is less susceptible than most.",
            "تنبه إلى الطقس الملائم لعين الطاووس، وتعطي موعد النحاس عند رؤية أي من "
            "المرضين. صنف الكرونايكي أقل حساسية من معظم الأصناف.",
        ),
        needs=(
            "Needs the farm's weather and scouting for leaf spots and shoot knots.",
            "تحتاج إلى طقس المزرعة، واستكشاف بقع الأوراق وعقد الأفرع.",
        ),
        params={
            "wet_mean_min_c": (
                15,
                0,
                40,
                "Lowest mean temperature (°C) for infection. Guide.",
                "أقل متوسط حرارة (°م) للعدوى. من الدليل.",
            ),
            "wet_mean_max_c": (
                21,
                0,
                40,
                "Highest mean temperature (°C) for infection. Guide.",
                "أعلى متوسط حرارة (°م) للعدوى. من الدليل.",
            ),
            "wet_hours": (
                6,
                0,
                24,
                "Hours of leaf wetness in a day for infection. Proposed.",
                "ساعات بلل الأوراق في اليوم اللازمة للعدوى. مقترح.",
            ),
        },
        checks=(
            Check(
                "olive_peacock_spot_seen",
                (
                    "Was peacock spot seen on the leaves?",
                    "هل شوهدت بقع عين الطاووس على الأوراق؟",
                ),
                seen("olive_peacock_spot"),
                ("Peacock spot on leaves", "عين الطاووس على الأوراق"),
                (
                    "Peacock spot was seen. Confirm it, then plan copper hydroxide "
                    f"for the next March or November timing. {COPPER_EN}",
                    "شوهدت بقع عين الطاووس. تأكد منها، ثم خطط لرش هيدروكسيد النحاس في "
                    f"الموعد التالي، مارس أو نوفمبر. {COPPER_AR}",
                ),
                copper,
                action="treat",
            ),
            Check(
                "olive_knot_seen",
                (
                    "Was olive knot seen on the shoots?",
                    "هل شوهدت عقد السل البكتيري على الأفرع؟",
                ),
                seen("olive_knot"),
                ("Olive knot on shoots", "السل البكتيري على الأفرع"),
                (
                    f"Olive knot was seen. Confirm it, then plan copper hydroxide for the next March or November timing. {COPPER_EN}",
                    f"شوهد السل البكتيري. تأكد منه، ثم خطط لرش هيدروكسيد النحاس في الموعد التالي، مارس أو نوفمبر. {COPPER_AR}",
                ),
                copper,
                action="treat",
            ),
            Check(
                "olive_peacock_weather",
                (
                    "Harvest to flowering: is it 15 to 21 °C with 6 hours of leaf "
                    "wetness or more?",
                    "من الحصاد إلى التزهير: هل الحرارة بين 15 و21 °م مع 6 ساعات بلل "
                    "للأوراق أو أكثر؟",
                ),
                every(
                    weather("derived_today", "temp_mean_c", "ge", P("wet_mean_min_c")),
                    weather("derived_today", "temp_mean_c", "le", P("wet_mean_max_c")),
                    {
                        "op": "ge",
                        "left": {
                            "source": "weather_index",
                            "index_code": "leaf_wetness",
                            "key": "value",
                        },
                        "right": P("wet_hours"),
                    },
                ),
                ("Peacock spot weather", "طقس ملائم لعين الطاووس"),
                (
                    "The weather favours peacock spot infection. Inspect the lower "
                    "and inner leaves.",
                    "الطقس ملائم للعدوى بعين الطاووس. افحص الأوراق السفلية والداخلية.",
                ),
                (
                    "Mean temperature 15-21 °C with 6 hours of leaf wetness or more. "
                    "The temperatures are the guide's; the hours are Proposed.",
                    "متوسط حرارة 15-21 °م مع 6 ساعات بلل للأوراق أو أكثر. الحرارة من "
                    "الدليل، وعدد الساعات مقترح.",
                ),
                stages=(HARVEST, POST, REST, BUD, FLOWER),
                severity="info",
            ),
        ),
    )


def _wilt() -> Tree:
    return Tree(
        code="olive_verticillium",
        name=("Olive — Verticillium wilt", "الزيتون — الذبول الفيرتيسيليومي"),
        about=(
            "Acts on wilt symptoms, and points the scout to weak spots in the cool "
            "season. Picual is the most susceptible variety.",
            "تتعامل مع أعراض الذبول، وتوجه المستكشف إلى البقع الضعيفة في الموسم البارد. "
            "صنف البيكوال هو الأكثر حساسية.",
        ),
        needs=(
            "Needs scouting for wilt and clear satellite images of the block grid.",
            "تحتاج إلى استكشاف الذبول وصور فضائية صافية لشبكة القطعة.",
        ),
        params={
            "spot_sd": (
                2,
                0,
                10,
                "Standard deviations below the block's NDVI for a weak spot. " "Proposed.",
                "عدد الانحرافات المعيارية تحت متوسط NDVI للقطعة لاعتبار البقعة ضعيفة. " "مقترح.",
            )
        },
        checks=(
            Check(
                "olive_wilt_seen",
                (
                    "Were Verticillium wilt symptoms seen?",
                    "هل شوهدت أعراض الذبول الفيرتيسيليومي؟",
                ),
                seen("olive_wilt"),
                ("Verticillium wilt symptoms", "أعراض الذبول الفيرتيسيليومي"),
                (
                    "Verticillium wilt symptoms were seen. Isolate the area, confirm with a laboratory test, and remove dead trees with their roots.",
                    "شوهدت أعراض الذبول الفيرتيسيليومي. اعزل المنطقة، وتأكد بتحليل معملي، وأزل الأشجار الميتة مع جذورها.",
                ),
                (
                    "Isolate, confirm in a laboratory, remove dead trees with roots. " "Guide.",
                    "العزل، والتأكد في معمل، وإزالة الأشجار الميتة مع الجذور. من الدليل.",
                ),
                status="alert",
                severity="critical",
            ),
            Check(
                "olive_weak_spot",
                (
                    "Post-harvest to flowering: is a spot 2 SD or more below the rest "
                    "of the block (NDVI)?",
                    "من ما بعد الحصاد إلى التزهير: هل توجد بقعة دون بقية القطعة بانحرافين "
                    "معياريين أو أكثر (NDVI)؟",
                ),
                {
                    "op": "ge",
                    "left": {
                        "source": "grid",
                        "index_code": "ndvi",
                        "field": "worst_z",
                    },
                    "right": P("spot_sd"),
                },
                (
                    "Weak spot in the cool season",
                    "بقعة ضعيفة في الموسم البارد",
                ),
                (
                    "A spot in this block is much weaker than the rest. Inspect it " "for wilt.",
                    "توجد في القطعة بقعة أضعف كثيرًا من بقيتها. افحصها بحثًا عن الذبول.",
                ),
                (
                    "NDVI at least 2 standard deviations below the rest of the block. "
                    "Guide pattern; the limit is Proposed.",
                    "NDVI دون بقية القطعة بانحرافين معياريين على الأقل. النمط من الدليل، "
                    "والحد مقترح.",
                ),
                stages=(POST, REST, BUD, FLOWER),
            ),
        ),
    )


def _harvest_oil() -> Tree:
    bloom = {
        "source": "signals",
        "code": "olive_full_bloom",
        "key": "days_since_latest",
    }
    return Tree(
        code="olive_harvest_oil",
        name=("Olive — harvest timing (oil)", "الزيتون — موعد الحصاد (الزيت)"),
        about=(
            "Times the oil harvest from the days since full bloom, the maturity index "
            "and the acidity of a sample. Only 5 varieties have published days.",
            "تحدد موعد حصاد الزيت من عدد الأيام منذ الإزهار الكامل ومؤشر النضج وحموضة "
            "عينة. ولخمسة أصناف فقط أيام منشورة.",
        ),
        needs=(
            "Needs the full-bloom record, the harvest window set on the block, and "
            "maturity index and acidity tests.",
            "تحتاج إلى تسجيل الإزهار الكامل، ونافذة الحصاد المحددة على القطعة، واختبارات "
            "مؤشر النضج والحموضة.",
        ),
        crop_path="olive.oil",
        params={
            "maturity_min": (
                2.5,
                0,
                7,
                "Maturity index from which oil picking can start. Guide.",
                "مؤشر النضج الذي يمكن أن يبدأ عنده جني الزيت. من الدليل.",
            ),
            "acidity_max": (
                0.8,
                0,
                10,
                "Free acidity limit (%) for extra virgin oil. Guide.",
                "حد الحموضة الحرة (%) لزيت الزيتون البكر الممتاز. من الدليل.",
            ),
        },
        checks=(
            Check(
                "olive_oil_too_acid",
                (
                    "Harvest: is the acidity of the sample oil above 0.8%?",
                    "الحصاد: هل حموضة زيت العينة فوق 0.8%؟",
                ),
                sig("olive_oil_acidity", "gt", P("acidity_max")),
                (
                    "Oil acidity above the extra virgin limit",
                    "حموضة الزيت فوق حد البكر الممتاز",
                ),
                (
                    "The sample oil is above 0.8% acidity, the extra virgin limit. Review fly damage and the time from picking to milling.",
                    "حموضة زيت العينة فوق 0.8%، وهو حد البكر الممتاز. راجع ضرر الذبابة والوقت من الجني إلى العصر.",
                ),
                (
                    "Extra virgin oil has at most 0.8% free acidity. Guide.",
                    "لا تتجاوز حموضة الزيت البكر الممتاز 0.8%. من الدليل.",
                ),
                stages=(HARVEST,),
                status="alert",
                action="harvest_window",
            ),
            Check(
                "olive_oil_ready",
                (
                    "Maturation or harvest: is the maturity index 2.5 or higher?",
                    "النضج أو الحصاد: هل مؤشر النضج 2.5 أو أعلى؟",
                ),
                sig("olive_maturity_index", "ge", P("maturity_min")),
                ("Fruit ready for oil", "الثمار جاهزة لعصر الزيت"),
                (
                    "The fruit has reached maturity index 2.5. Picking can start; "
                    "mill within 24 to 48 hours.",
                    "بلغت الثمار مؤشر نضج 2.5. يمكن بدء الجني؛ واعصر خلال 24 إلى 48 ساعة.",
                ),
                (
                    "Maturity index 2.5 or higher on 100 healthy fruits. Guide.",
                    "مؤشر النضج 2.5 أو أعلى على 100 ثمرة سليمة. من الدليل.",
                ),
                stages=(MATURE, HARVEST),
                action="harvest_window",
            ),
            Check(
                "olive_harvest_window_open",
                (
                    "Are the days since full bloom inside this block's harvest " "window?",
                    "هل عدد الأيام منذ الإزهار الكامل داخل نافذة حصاد هذه القطعة؟",
                ),
                every(
                    {
                        "op": "ge",
                        "left": bloom,
                        "right": {
                            "source": "crop_attribute",
                            "code": "harvest_days_from",
                            "key": "value",
                        },
                    },
                    {
                        "op": "le",
                        "left": bloom,
                        "right": {
                            "source": "crop_attribute",
                            "code": "harvest_days_to",
                            "key": "value",
                        },
                    },
                ),
                ("Harvest window open", "نافذة الحصاد مفتوحة"),
                (
                    "The variety's harvest window is open. Measure the maturity index "
                    "and the oil quality now.",
                    "نافذة حصاد الصنف مفتوحة. قِس مؤشر النضج وجودة الزيت الآن.",
                ),
                (
                    "Days after full bloom: Picual 184-192, Coratina 193-199, "
                    "Arbequina 213-217, Koroneiki 216-224. Guide.",
                    "الأيام بعد الإزهار الكامل: بيكوال 184-192، كوراتينا 193-199، أربيكوينا "
                    "213-217، كرونايكي 216-224. من الدليل.",
                ),
                stages=(MATURE, HARVEST),
                action="harvest_window",
            ),
        ),
    )


def _harvest_green() -> Tree:
    return Tree(
        code="olive_harvest_green",
        name=(
            "Olive — harvest timing (green table)",
            "الزيتون — موعد الحصاد (المائدة الأخضر)",
        ),
        about=(
            "Green table olives are picked at full size, before the skin changes " "colour.",
            "يُجنى زيتون المائدة الأخضر عند اكتمال الحجم وقبل تغيّر لون القشرة.",
        ),
        needs=(
            "Needs the growth stage and a maturity index on 100 fruits.",
            "تحتاج إلى مرحلة النمو ومؤشر النضج على 100 ثمرة.",
        ),
        crop_path="olive.green",
        params={
            "maturity_pick": (
                1,
                0,
                7,
                "Maturity index at which the skin starts to lighten. Proposed.",
                "مؤشر النضج الذي تبدأ عنده القشرة في التفتح. مقترح.",
            )
        },
        checks=(
            Check(
                "olive_green_ready",
                (
                    "Maturation or harvest: is the maturity index 1 or higher?",
                    "النضج أو الحصاد: هل مؤشر النضج 1 أو أعلى؟",
                ),
                sig("olive_maturity_index", "ge", P("maturity_pick")),
                (
                    "Green olives close to colour change",
                    "الزيتون الأخضر قريب من تغيّر اللون",
                ),
                (
                    "The fruit is moving towards colour change. Check that it is full size and pick now, before it colours.",
                    "الثمار تقترب من تغيّر اللون. تأكد من اكتمال الحجم واجنِ الآن قبل التلوّن.",
                ),
                (
                    "Green olives are picked before colour change. Guide; index 1 as "
                    "the trigger is Proposed.",
                    "يُجنى الزيتون الأخضر قبل تغيّر اللون. من الدليل، واعتبار المؤشر 1 حدًا "
                    "للتنبيه مقترح.",
                ),
                stages=(MATURE, HARVEST),
                action="harvest_window",
            ),
        ),
    )


def _harvest_black() -> Tree:
    return Tree(
        code="olive_harvest_black",
        name=(
            "Olive — harvest timing (black table)",
            "الزيتون — موعد الحصاد (المائدة الأسود)",
        ),
        about=(
            "Black table olives are picked ripe, for natural fermentation.",
            "يُجنى زيتون المائدة الأسود ناضجًا للتخمير الطبيعي.",
        ),
        needs=(
            "Needs the growth stage and a maturity index on 100 fruits.",
            "تحتاج إلى مرحلة النمو ومؤشر النضج على 100 ثمرة.",
        ),
        crop_path="olive.black",
        params={
            "maturity_min": (
                4.3,
                0,
                7,
                "Maturity index for black table olives. Guide (Manzanillo).",
                "مؤشر النضج لزيتون المائدة الأسود. من الدليل (منزانيللو).",
            )
        },
        checks=(
            Check(
                "olive_black_ready",
                (
                    "Maturation or harvest: is the maturity index 4.3 or higher?",
                    "النضج أو الحصاد: هل مؤشر النضج 4.3 أو أعلى؟",
                ),
                sig("olive_maturity_index", "ge", P("maturity_min")),
                ("Black olives ready to pick", "الزيتون الأسود جاهز للجني"),
                (
                    "The fruit has reached maturity index 4.3 and is ready to pick for natural fermentation.",
                    "بلغت الثمار مؤشر نضج 4.3 وأصبحت جاهزة للجني والتخمير الطبيعي.",
                ),
                (
                    "Maturity index 4.3 or higher, measured on Manzanillo. Guide.",
                    "مؤشر النضج 4.3 أو أعلى، مقيس على صنف منزانيللو. من الدليل.",
                ),
                stages=(MATURE, HARVEST),
                action="harvest_window",
            ),
        ),
    )


def _nutrition() -> Tree:
    leaf = (
        "Leaf analysis on July samples: nitrogen below 1.4% deficient, 1.5% and above "
        "adequate, above 2.55% excessive; phosphorus below 0.05% deficient; potassium "
        "below 0.4% deficient, above 0.8% adequate. Guide.",
        "تحليل أوراق من عينات يوليو: النيتروجين دون 1.4% ناقص، و1.5% فأكثر كافٍ، وفوق "
        "2.55% زائد؛ والفوسفور دون 0.05% ناقص؛ والبوتاسيوم دون 0.4% ناقص، وفوق 0.8% كافٍ. "
        "من الدليل.",
    )
    untested = every(
        overdue("olive_leaf_n", P("test_days")),
        overdue("olive_leaf_p", P("test_days")),
        overdue("olive_leaf_k", P("test_days")),
    )
    return Tree(
        code="olive_nutrition",
        name=("Olive — leaf nutrition", "الزيتون — تغذية الأوراق"),
        about=(
            "Reads the last leaf test against the guide's levels, and asks for a test "
            "when none was done in 2 years. Results count for one year.",
            "تقرأ آخر تحليل أوراق مقابل مستويات الدليل، وتطلب تحليلًا إذا مر عامان دون "
            "تحليل. وتُعتمد النتائج لمدة سنة.",
        ),
        needs=(
            "Needs leaf tests for nitrogen, phosphorus and potassium.",
            "تحتاج إلى تحليل الأوراق للنيتروجين والفوسفور والبوتاسيوم.",
        ),
        params={
            "test_days": (
                730,
                30,
                1500,
                "Longest time between leaf tests, in days. Guide.",
                "أطول مدة بين تحليلات الأوراق، بالأيام. من الدليل.",
            ),
            "n_deficient": (
                1.4,
                0,
                5,
                "Leaf nitrogen (%) below which it is deficient. Guide.",
                "نيتروجين الأوراق (%) الذي يُعد دونه ناقصًا. من الدليل.",
            ),
            "n_adequate": (
                1.5,
                0,
                5,
                "Leaf nitrogen (%) from which it is adequate. Guide.",
                "نيتروجين الأوراق (%) الذي يُعد عنده كافيًا. من الدليل.",
            ),
            "n_excess": (
                2.55,
                0,
                5,
                "Leaf nitrogen (%) above which it is too high. Guide.",
                "نيتروجين الأوراق (%) الذي يُعد فوقه زائدًا. من الدليل.",
            ),
            "p_deficient": (
                0.05,
                0,
                1,
                "Leaf phosphorus (%) below which it is deficient. Guide.",
                "فوسفور الأوراق (%) الذي يُعد دونه ناقصًا. من الدليل.",
            ),
            "k_deficient": (
                0.4,
                0,
                5,
                "Leaf potassium (%) below which it is deficient. Guide.",
                "بوتاسيوم الأوراق (%) الذي يُعد دونه ناقصًا. من الدليل.",
            ),
            "k_adequate": (
                0.8,
                0,
                5,
                "Leaf potassium (%) from which it is adequate. Guide.",
                "بوتاسيوم الأوراق (%) الذي يُعد عنده كافيًا. من الدليل.",
            ),
        },
        checks=(
            Check(
                "olive_n_deficient",
                (
                    "Is leaf nitrogen below 1.4%?",
                    "هل نيتروجين الأوراق دون 1.4%؟",
                ),
                sig("olive_leaf_n", "lt", P("n_deficient")),
                ("Leaf nitrogen deficient", "نقص النيتروجين في الأوراق"),
                (
                    "Leaf nitrogen is deficient (below 1.4%). Plan permitted organic "
                    "nitrogen sources.",
                    "نيتروجين الأوراق ناقص (دون 1.4%). خطط لمصادر نيتروجين عضوية مسموح بها.",
                ),
                leaf,
                action="fertilize",
                group="n",
            ),
            Check(
                "olive_n_low",
                (
                    "Is leaf nitrogen 1.4 to 1.5%?",
                    "هل نيتروجين الأوراق بين 1.4 و1.5%؟",
                ),
                sig("olive_leaf_n", "lt", P("n_adequate")),
                (
                    "Leaf nitrogen below optimum",
                    "نيتروجين الأوراق دون الأمثل",
                ),
                (
                    "Leaf nitrogen is just below optimum. Review the nitrogen " "programme.",
                    "نيتروجين الأوراق دون الأمثل قليلًا. راجع برنامج النيتروجين.",
                ),
                leaf,
                severity="info",
                action="fertilize",
                group="n",
            ),
            Check(
                "olive_n_high",
                (
                    "Is leaf nitrogen above 2.55%?",
                    "هل نيتروجين الأوراق فوق 2.55%؟",
                ),
                sig("olive_leaf_n", "gt", P("n_excess")),
                ("Leaf nitrogen too high", "نيتروجين الأوراق زائد"),
                (
                    "Leaf nitrogen is too high (above 2.55%). Reduce it: it favours "
                    "peacock spot.",
                    "نيتروجين الأوراق زائد (فوق 2.55%). قلله: فهو يشجع عين الطاووس.",
                ),
                leaf,
                action="fertilize",
                group="n",
            ),
            Check(
                "olive_p_deficient",
                (
                    "Is leaf phosphorus below 0.05%?",
                    "هل فوسفور الأوراق دون 0.05%؟",
                ),
                sig("olive_leaf_p", "lt", P("p_deficient")),
                ("Leaf phosphorus deficient", "نقص الفوسفور في الأوراق"),
                (
                    "Leaf phosphorus is deficient (below 0.05%). Plan a permitted "
                    "phosphorus source for December or January.",
                    "فوسفور الأوراق ناقص (دون 0.05%). خطط لمصدر فوسفور مسموح به في ديسمبر "
                    "أو يناير.",
                ),
                leaf,
                action="fertilize",
            ),
            Check(
                "olive_k_deficient",
                (
                    "Is leaf potassium below 0.4%?",
                    "هل بوتاسيوم الأوراق دون 0.4%؟",
                ),
                sig("olive_leaf_k", "lt", P("k_deficient")),
                ("Leaf potassium deficient", "نقص البوتاسيوم في الأوراق"),
                (
                    "Leaf potassium is deficient (below 0.4%). Plan a permitted "
                    "potassium source.",
                    "بوتاسيوم الأوراق ناقص (دون 0.4%). خطط لمصدر بوتاسيوم مسموح به.",
                ),
                leaf,
                action="fertilize",
                group="k",
            ),
            Check(
                "olive_k_low",
                (
                    "Is leaf potassium 0.4 to 0.8%?",
                    "هل بوتاسيوم الأوراق بين 0.4 و0.8%؟",
                ),
                sig("olive_leaf_k", "lt", P("k_adequate")),
                ("Leaf potassium below optimum", "بوتاسيوم الأوراق دون الأمثل"),
                (
                    "Leaf potassium is below optimum. Review the potassium programme.",
                    "بوتاسيوم الأوراق دون الأمثل. راجع برنامج البوتاسيوم.",
                ),
                leaf,
                severity="info",
                action="fertilize",
                group="k",
            ),
            Check(
                "olive_leaf_test_due",
                (
                    "Pit hardening: was no leaf test done in the last 2 years?",
                    "تصلّب النواة: ألم يُجرَ تحليل أوراق خلال آخر عامين؟",
                ),
                untested,
                ("Leaf test due", "موعد تحليل الأوراق"),
                (
                    "No leaf test is recorded in the last 2 years. Take leaf samples " "in July.",
                    "لا يوجد تحليل أوراق مسجل خلال آخر عامين. خذ عينات الأوراق في يوليو.",
                ),
                (
                    "Leaves are sampled in July, at least every 2 years. Also fires "
                    "when no test was ever recorded. Guide.",
                    "تؤخذ عينات الأوراق في يوليو، مرة كل عامين على الأقل. وينطبق أيضًا إذا "
                    "لم يُسجل أي تحليل. من الدليل.",
                ),
                stages=(PIT,),
                severity="info",
                alone=True,
            ),
        ),
    )


def _young() -> Tree:
    return Tree(
        code="olive_young_trees",
        name=("Olive — young trees", "الزيتون — الأشجار الصغيرة"),
        about=(
            "Runs only on blocks whose trees are recorded as small (under 4 years).",
            "تعمل فقط على القطع المسجلة أشجارها على أنها صغيرة (أقل من 4 سنوات).",
        ),
        needs=(
            "Needs the tree size on the block and weekly inspection records.",
            "تحتاج إلى حجم الأشجار على القطعة وسجلات الفحص الأسبوعي.",
        ),
        gate=(
            (
                "Are the trees recorded as small?",
                "هل الأشجار مسجلة على أنها صغيرة؟",
            ),
            attr("tree_size", "eq", "small"),
        ),
        params={
            "inspect_days": (
                14,
                1,
                90,
                "Longest gap between inspections of young trees, in days. Proposed.",
                "أطول مدة بين فحوص الأشجار الصغيرة، بالأيام. مقترح.",
            )
        },
        checks=(
            Check(
                "olive_root_rot_seen",
                (
                    "Was root rot or wilt seen in new trees?",
                    "هل شوهد عفن الجذور أو الذبول في الأشجار الجديدة؟",
                ),
                seen("olive_root_rot"),
                ("Root rot in new trees", "عفن الجذور في الأشجار الجديدة"),
                (
                    "Root rot was seen in new trees. Confirm it on the roots, then drench the soil with humic acid at 2.5 g/L.",
                    "شوهد عفن الجذور في الأشجار الجديدة. تأكد منه على الجذور، ثم اسقِ التربة بحمض الهيوميك بتركيز 2.5 جم/لتر.",
                ),
                (
                    "Soil drench of humic acid at 2.5 g/L. Guide.",
                    "سقي التربة بحمض الهيوميك بتركيز 2.5 جم/لتر. من الدليل.",
                ),
                status="alert",
                action="treat",
            ),
            Check(
                "olive_bud_mite_seen",
                (
                    "Was bud mite seen on the young growth?",
                    "هل شوهد حلم براعم الزيتون على النموات الحديثة؟",
                ),
                seen("olive_bud_mite"),
                ("Bud mite on young growth", "حلم براعم الزيتون على النموات الحديثة"),
                (
                    "Bud mite was seen. Confirm it, then release the predatory mite Neoseiulus barkeri.",
                    "شوهد حلم براعم الزيتون. تأكد منه ثم أطلق المفترس Neoseiulus barkeri.",
                ),
                (
                    "Release of Neoseiulus barkeri; the guide gives no rate.",
                    "إطلاق Neoseiulus barkeri؛ ولا يذكر الدليل معدلًا.",
                ),
                action="treat",
            ),
            Check(
                "olive_young_uninspected",
                (
                    "Was the block left uninspected for more than 14 days?",
                    "هل مر أكثر من 14 يومًا دون فحص القطعة؟",
                ),
                overdue("olive_inspected", P("inspect_days")),
                (
                    "Young planting not inspected",
                    "الزراعة الحديثة لم تُفحص",
                ),
                (
                    "This young planting has not been inspected in the last 14 days. "
                    "Inspect it.",
                    "لم تُفحص هذه الزراعة الحديثة خلال آخر 14 يومًا. افحصها.",
                ),
                (
                    "Young trees are inspected at least every 2 weeks. Also fires "
                    "when no inspection was ever recorded. Proposed.",
                    "تُفحص الأشجار الصغيرة كل أسبوعين على الأقل. وينطبق أيضًا إذا لم يُسجل "
                    "أي فحص. مقترح.",
                ),
                severity="info",
            ),
        ),
    )


def trees() -> tuple[Tree, ...]:
    return (
        _water(),
        _salinity(),
        _chill(),
        _flowering(),
        _fly(),
        _moths(),
        _psyllid(),
        _borers(),
        _peacock(),
        _wilt(),
        _harvest_oil(),
        _harvest_green(),
        _harvest_black(),
        _nutrition(),
        _young(),
    )
