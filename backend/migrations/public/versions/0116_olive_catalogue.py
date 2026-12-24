"""Olive catalogue: varieties, growth stages, Kc, sizes, attributes, heat units.

Sources: *Organic Olive Manual*, edition 1.4, and *Indices and Olive Phenology
Stages*, version 1.2 (December 2026). Values the design marks "Proposed" are
working values an agronomist must confirm; the dates are rated Low confidence
by the manual itself.

**Taxonomy.** End use first, then cultivar: ``olive.oil.koroneiki``. The end
use carries the calendar, so choosing a variety also chooses its dates.
Manzanillo and Hamed are grown for both green and black, so they appear twice.
A block already assigned to plain ``olive`` keeps that path and gets the oil
calendar, which sits on the crop.

**Calendar.** Nine stages. The first five are the same for every type; the
rest differ by end use, and Maraki and Wateken (Siwa) by cultivar. Those two
have no separate post-harvest stage.

**Kc.** The guide's monthly FAO-56 values at 60% ground cover, averaged over
each stage's days. They overstate the need of young or widely spaced blocks.

**Heat units.** Base 15 C, daily mean, counted from bud break. Shown for
information; published totals to full bloom range from 70 to 281, too wide for
a tree to act on.

Every write fills only what is empty, or replaces only the 0006 seed value, so
a value set in the app is kept.
"""

from __future__ import annotations

import json
from collections.abc import Sequence
from typing import Any

import sqlalchemy as sa
from alembic import op

revision: str = "0116"
down_revision: str | Sequence[str] | None = "0115"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# code -> (name_en, name_ar)
STAGE_NAMES: dict[str, tuple[str, str]] = {
    "rest": ("Rest and pruning", "السكون والتقليم"),
    "bud_break": ("Bud break", "تفتح البراعم"),
    "flowering": ("Flowering", "التزهير"),
    "fruit_set": ("Fruit set", "العقد"),
    "pit_hardening": ("Pit hardening", "تصلّب النواة"),
    "fruit_growth_oil": ("Fruit growth and oil", "نمو الثمرة والزيت"),
    "maturation": ("Maturation", "النضج"),
    "harvest": ("Harvest", "الحصاد"),
    "post_harvest": ("Post-harvest", "ما بعد الحصاد"),
}
_ORDER = {code: i for i, code in enumerate(STAGE_NAMES, start=1)}

# (stage, start, end, Kc)
_COMMON = (
    ("rest", "01-01", "02-11", "0.50"),
    ("bud_break", "02-12", "03-11", "0.56"),
    ("flowering", "03-12", "04-29", "0.62"),
    ("fruit_set", "04-30", "06-17", "0.53"),
    ("pit_hardening", "06-18", "07-29", "0.47"),
)
_OIL = (
    ("fruit_growth_oil", "07-30", "09-16", "0.48"),
    ("maturation", "09-17", "10-14", "0.58"),
    ("harvest", "10-15", "11-18", "0.63"),
    ("post_harvest", "11-19", "12-31", "0.54"),
)
_GREEN = (
    ("fruit_growth_oil", "07-30", "08-12", "0.45"),
    ("maturation", "08-13", "09-02", "0.46"),
    ("harvest", "09-03", "09-30", "0.55"),
    ("post_harvest", "10-01", "12-31", "0.58"),
)
_BLACK = (
    ("fruit_growth_oil", "07-30", "09-30", "0.50"),
    ("maturation", "10-01", "10-14", "0.60"),
    ("harvest", "10-15", "11-11", "0.62"),
    ("post_harvest", "11-12", "12-31", "0.56"),
)
# Kc is left out where the dates differ from the oil calendar's: the stage then
# inherits the oil value.
_MARAKI = (
    ("fruit_growth_oil", "07-30", "09-16", "0.48"),
    ("maturation", "09-17", "10-31", None),
    ("harvest", "11-01", "12-31", None),
)
_WATEKEN = (
    ("fruit_growth_oil", "07-30", "09-16", "0.48"),
    ("maturation", "09-17", "09-30", None),
    ("harvest", "10-01", "12-31", None),
)


def stages(late: tuple[tuple[str, str, str, str | None], ...]) -> dict[str, Any]:
    out = []
    for code, start, end, kc in (*_COMMON, *late):
        name_en, name_ar = STAGE_NAMES[code]
        stage: dict[str, Any] = {
            "code": code,
            "name_en": name_en,
            "name_ar": name_ar,
            "order": _ORDER[code],
            "advance": {"mode": "calendar_doy", "start_doy": start, "end_doy": end},
        }
        if kc is not None:
            stage["kc"] = kc
        out.append(stage)
    return {"stages": out}


CROP_STAGES = stages(_OIL)

# code -> (name_en, name_ar, stages override, {cultivar: (en, ar, override)})
VARIETIES: dict[str, tuple[str, str, dict[str, Any] | None, dict[str, tuple]]] = {
    "oil": (
        "Oil",
        "زيت",
        None,
        {
            "koroneiki": ("Koroneiki", "كرونايكي", None),
            "picual": ("Picual", "بيكوال", None),
            "coratina": ("Coratina", "كوراتينا", None),
            "chemlali": ("Chemlali", "شملالي", None),
            "arbequina": ("Arbequina", "أربيكوينا", None),
            "dolce": ("Dolce", "دولتشي", None),
            "maraki": ("Maraki", "مراقي", stages(_MARAKI)),
            "wateken": ("Wateken", "وطيقن", stages(_WATEKEN)),
        },
    ),
    "green": (
        "Green table",
        "مائدة أخضر",
        stages(_GREEN),
        {
            "aggezi_shami": ("Aggezi Shami", "عجيزي شامي", None),
            "aggezi_akse": ("Aggezi Akse", "عجيزي عقصي", None),
            "toffahi": ("Toffahi", "تفاحي", None),
            "manzanillo": ("Manzanillo", "منزانيللو", None),
            "hamed": ("Hamed", "حامض", None),
        },
    ),
    "black": (
        "Black table",
        "مائدة أسود",
        stages(_BLACK),
        {
            "kalamata": ("Kalamata", "كالاماتا", None),
            "manzanillo": ("Manzanillo", "منزانيللو", None),
            "hamed": ("Hamed", "حامض", None),
        },
    ),
}

SIZE_CLASSES: dict[str, Any] = {
    "classes": [
        {"code": "small", "name_en": "Small (<2 m)", "name_ar": "صغير (<2 م)", "order": 1},
        {"code": "medium", "name_en": "Medium (2-3.5 m)", "name_ar": "متوسط (2-3.5 م)", "order": 2},
        {"code": "large", "name_en": "Large (>3.5 m)", "name_ar": "كبير (>3.5 م)", "order": 3},
    ]
}

INDICES = ["ndvi", "savi", "msavi", "ndre", "gndvi", "ndmi", "bsi"]


def _opt(code: str, en: str, ar: str, order: int) -> dict[str, Any]:
    return {"code": code, "name_en": en, "name_ar": ar, "sort_order": order}


_YES_NO_UNKNOWN = [
    _opt("yes", "Yes", "نعم", 1),
    _opt("no", "No", "لا", 2),
    _opt("unknown", "Not known", "غير معروف", 3),
]
_TREE = ("olive_trees", "Trees and season", "الأشجار والموسم")
_HARVEST = ("olive_harvest", "Harvest window", "نافذة الحصاد")
_ORGANIC = ("organic", "Organic certification", "الشهادة العضوية")
_WINDOWS_EN = (
    "Days after full bloom in the guide: Manzanillo 166-170, Picual 184-192, Coratina "
    "193-199, Arbequina 213-217, Koroneiki 216-224. No figure exists for the others."
)
_WINDOWS_AR = (
    "الأيام بعد الإزهار الكامل في الدليل: منزانيللو 166-170، بيكوال 184-192، كوراتينا "
    "193-199، أربيكوينا 213-217، كرونايكي 216-224. ولا يوجد رقم لغيرها."
)

ATTRIBUTES: tuple[tuple[tuple[str, str, str], dict[str, Any]], ...] = (
    (
        _TREE,
        {
            "code": "tree_size",
            "name_en": "Tree size",
            "name_ar": "حجم الأشجار",
            "description_en": (
                "Sets which satellite index is read and its healthy range. Update it as "
                "the trees grow."
            ),
            "description_ar": (
                "يحدد مؤشر الأقمار الصناعية المستخدم ونطاقه السليم. حدّثه مع نمو الأشجار."
            ),
            "value_type": "single_select",
            "options": [
                _opt(
                    "small",
                    "Small (under 4 years, crown under 2 m)",
                    "صغيرة (أقل من 4 سنوات، تاج أقل من 2 م)",
                    1,
                ),
                _opt(
                    "medium",
                    "Medium (4-10 years, crown 2-3.5 m)",
                    "متوسطة (4-10 سنوات، تاج 2-3.5 م)",
                    2,
                ),
                _opt(
                    "large",
                    "Large (over 10 years, crown over 3.5 m)",
                    "كبيرة (أكثر من 10 سنوات، تاج أكثر من 3.5 م)",
                    3,
                ),
            ],
            "is_required": True,
            "sort_order": 1,
        },
    ),
    (
        _TREE,
        {
            "code": "crop_load",
            "name_en": "Crop load this season",
            "name_ar": "حمل الأشجار هذا الموسم",
            "description_en": "Sets the olive fly thresholds. Update it every season.",
            "description_ar": "يحدد حدود التدخل لذبابة الزيتون. حدّثه كل موسم.",
            "value_type": "single_select",
            "options": [
                _opt("heavy", "Heavy", "كثيف", 1),
                _opt("medium", "Medium", "متوسط", 2),
                _opt("light", "Light", "خفيف", 3),
                _opt("unknown", "Not known", "غير معروف", 4),
            ],
            "sort_order": 2,
        },
    ),
    (
        _TREE,
        {
            "code": "planned_deficit",
            "name_en": "Planned water saving at pit hardening",
            "name_ar": "توفير مياه مخطط له عند تصلّب النواة",
            "description_en": "Yes stops water-stress cards while the saving is under way.",
            "description_ar": "اختيار نعم يوقف بطاقات الإجهاد المائي أثناء فترة التوفير.",
            "value_type": "boolean",
            "sort_order": 3,
        },
    ),
    (
        _TREE,
        {
            "code": "pollinizer_present",
            "name_en": "Pollinizer variety present",
            "name_ar": "وجود صنف ملقّح",
            "description_en": (
                "Manzanillo and Kalamata hardly set fruit alone. Koroneiki suits "
                "Manzanillo; Dolce suits Kalamata."
            ),
            "description_ar": (
                "المنزانيللو والكالاماتا لا يعقدان جيدًا وحدهما. يناسب الكرونايكي "
                "المنزانيللو، والدولتشي الكالاماتا."
            ),
            "value_type": "boolean",
            "sort_order": 4,
        },
    ),
    (
        _TREE,
        {
            "code": "verticillium_history",
            "name_en": "Verticillium wilt history",
            "name_ar": "إصابة سابقة بالذبول الفيرتيسيليومي",
            "description_en": "Whether this ground had Verticillium wilt before.",
            "description_ar": "هل أصيبت هذه الأرض من قبل بالذبول الفيرتيسيليومي.",
            "value_type": "single_select",
            "options": _YES_NO_UNKNOWN,
            "sort_order": 5,
        },
    ),
    (
        _HARVEST,
        {
            "code": "harvest_days_from",
            "name_en": "Harvest from (days after full bloom)",
            "name_ar": "بداية الحصاد (أيام بعد الإزهار الكامل)",
            "description_en": _WINDOWS_EN,
            "description_ar": _WINDOWS_AR,
            "value_type": "integer",
            "unit_en": "days",
            "unit_ar": "يوم",
            "value_min": 60,
            "value_max": 300,
            "sort_order": 1,
        },
    ),
    (
        _HARVEST,
        {
            "code": "harvest_days_to",
            "name_en": "Harvest until (days after full bloom)",
            "name_ar": "نهاية الحصاد (أيام بعد الإزهار الكامل)",
            "description_en": _WINDOWS_EN,
            "description_ar": _WINDOWS_AR,
            "value_type": "integer",
            "unit_en": "days",
            "unit_ar": "يوم",
            "value_min": 60,
            "value_max": 300,
            "sort_order": 2,
        },
    ),
    (
        _ORGANIC,
        {
            "code": "organic_certified",
            "name_en": "Certified organic",
            "name_ar": "معتمد عضويًا",
            "description_en": "Whether the block holds a valid organic certificate.",
            "description_ar": "هل للقطعة شهادة عضوية سارية.",
            "value_type": "boolean",
            "sort_order": 1,
        },
    ),
    (
        _ORGANIC,
        {
            "code": "certifying_body",
            "name_en": "Certifying body",
            "name_ar": "جهة الاعتماد",
            "description_en": "Check every input against this body's list of permitted inputs.",
            "description_ar": "راجع كل مُدخل مقابل قائمة المدخلات المسموح بها لدى هذه الجهة.",
            "value_type": "text",
            "text_max_length": 200,
            "sort_order": 2,
        },
    ),
    (
        _ORGANIC,
        {
            "code": "conversion_start_date",
            "name_en": "Conversion start date",
            "name_ar": "تاريخ بدء التحول العضوي",
            "description_en": "The day the conversion to organic farming started.",
            "description_ar": "يوم بدء التحول إلى الزراعة العضوية.",
            "value_type": "date",
            "sort_order": 3,
        },
    ),
)

_COLUMNS = (
    "crop_id, crop_variety_id, crop_variety_strain_id, path, code, name_en, name_ar,"
    " description_en, description_ar, value_type, unit_en, unit_ar, value_min,"
    " value_max, decimal_places, text_max_length, options, is_required,"
    " required_when, show_when, group_code, group_name_en, group_name_ar,"
    " sort_order, is_reportable"
)
_INSERT_ATTRIBUTE = sa.text(
    f"INSERT INTO public.crop_attribute_definitions ({_COLUMNS}) "  # noqa: S608 - constant columns
    "VALUES (:crop_id, NULL, NULL, 'olive', :code, :name_en, :name_ar, :description_en,"
    " :description_ar, :value_type, :unit_en, :unit_ar, :value_min, :value_max,"
    " NULL, :text_max_length, CAST(:options AS jsonb), :is_required,"
    " NULL, NULL, :group_code, :group_name_en, :group_name_ar, :sort_order, TRUE) "
    "ON CONFLICT (path, code) DO NOTHING"
)


def _dump(value: Any) -> str | None:
    return None if value is None else json.dumps(value, ensure_ascii=False)


def upgrade() -> None:
    conn = op.get_bind()
    crop_id = conn.execute(
        sa.text("SELECT id FROM public.crops WHERE code = 'olive' AND deleted_at IS NULL")
    ).scalar()
    if crop_id is None:
        return

    conn.execute(
        sa.text(
            "UPDATE public.crops SET "
            " phenology_stages = COALESCE(phenology_stages, CAST(:stages AS jsonb)),"
            " size_classes = COALESCE(size_classes, CAST(:sizes AS jsonb)),"
            " classification_depth = 'variety_strain',"
            " gdd_base_temp_c = CASE WHEN gdd_base_temp_c IS NULL OR gdd_base_temp_c = 9"
            "                        THEN 15 ELSE gdd_base_temp_c END,"
            " gdd_start_value = CASE WHEN gdd_start_kind IS NULL THEN 'bud_break'"
            "                        ELSE gdd_start_value END,"
            " gdd_start_kind = COALESCE(gdd_start_kind, 'stage'),"
            " gdd_method = COALESCE(gdd_method, 'mean'),"
            " relevant_indices = CASE WHEN relevant_indices = ARRAY['ndvi','ndre']::text[]"
            "                         THEN CAST(:indices AS text[]) ELSE relevant_indices END "
            "WHERE id = :id"
        ),
        {
            "stages": _dump(CROP_STAGES),
            "sizes": _dump(SIZE_CLASSES),
            "indices": INDICES,
            "id": crop_id,
        },
    )

    for code, (name_en, name_ar, override, cultivars) in VARIETIES.items():
        path = f"olive.{code}"
        conn.execute(
            sa.text(
                "INSERT INTO public.crop_varieties "
                "(crop_id, code, name_en, name_ar, path, phenology_stages_override) "
                "VALUES (:crop_id, :code, :en, :ar, :path, CAST(:stages AS jsonb)) "
                "ON CONFLICT DO NOTHING"
            ),
            {
                "crop_id": crop_id,
                "code": code,
                "en": name_en,
                "ar": name_ar,
                "path": path,
                "stages": _dump(override),
            },
        )
        for strain, (strain_en, strain_ar, strain_override) in cultivars.items():
            conn.execute(
                sa.text(
                    "INSERT INTO public.crop_variety_strains "
                    "(crop_variety_id, code, name_en, name_ar, path, phenology_stages_override) "
                    "SELECT id, :code, :en, :ar, :strain_path, CAST(:stages AS jsonb) "
                    "FROM public.crop_varieties WHERE crop_id = :crop_id AND code = :variety "
                    "ON CONFLICT DO NOTHING"
                ),
                {
                    "code": strain,
                    "en": strain_en,
                    "ar": strain_ar,
                    "strain_path": f"{path}.{strain}",
                    "stages": _dump(strain_override),
                    "crop_id": crop_id,
                    "variety": code,
                },
            )

    for (group_code, group_en, group_ar), d in ATTRIBUTES:
        conn.execute(
            _INSERT_ATTRIBUTE,
            {
                "crop_id": crop_id,
                "code": d["code"],
                "name_en": d["name_en"],
                "name_ar": d["name_ar"],
                "description_en": d["description_en"],
                "description_ar": d["description_ar"],
                "value_type": d["value_type"],
                "unit_en": d.get("unit_en"),
                "unit_ar": d.get("unit_ar"),
                "value_min": d.get("value_min"),
                "value_max": d.get("value_max"),
                "text_max_length": d.get("text_max_length"),
                "options": _dump(d.get("options")),
                "is_required": d.get("is_required", False),
                "group_code": group_code,
                "group_name_en": group_en,
                "group_name_ar": group_ar,
                "sort_order": d["sort_order"],
            },
        )


def downgrade() -> None:
    """Remove the seed. Fails, rather than orphan it, if a block uses a cultivar."""
    conn = op.get_bind()
    conn.execute(
        sa.text(
            "DELETE FROM public.crop_attribute_definitions "
            "WHERE path = 'olive' AND code = ANY(:codes)"
        ).bindparams(sa.bindparam("codes", type_=sa.ARRAY(sa.Text()))),
        {"codes": [d["code"] for _, d in ATTRIBUTES]},
    )
    conn.execute(sa.text("DELETE FROM public.crop_variety_strains WHERE path LIKE 'olive.%'"))
    conn.execute(sa.text("DELETE FROM public.crop_varieties WHERE path LIKE 'olive.%'"))
    conn.execute(
        sa.text(
            "UPDATE public.crops SET phenology_stages = NULL, size_classes = NULL,"
            " classification_depth = 'crop_only', gdd_base_temp_c = 9, gdd_method = NULL,"
            " gdd_start_kind = NULL, gdd_start_value = NULL,"
            " relevant_indices = ARRAY['ndvi','ndre']::text[] WHERE code = 'olive'"
        )
    )
