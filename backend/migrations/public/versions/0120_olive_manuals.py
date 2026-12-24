"""Olive operation manuals: oil, green table, black table and new planting.

From the *Organic Olive Manual*, edition 1.4: section 13 (the three 52-week
plans for bearing trees) and section 9.5 (from preparation to first fruit).
All four are inserted as **drafts**. Publishing goes through the API, so the
publish step writes the snapshot and the audit trail.

The text is the manual's own, English and Arabic, with its "How often" line,
source numbers and confidence. How it was turned into activities:

* A task the manual repeats in consecutive weeks is one activity over that
  window. A task with two windows a year is two activities.
* Irrigation is one activity per crop-coefficient period. The manual's other
  irrigation lines for those weeks (Haifa schedule, critical period, water
  saving) are in its notes, so a week gets one irrigation task, not four.
* ``repeat_*`` follows the "How often" line, a range by its lower bound as in
  0115. A treatment that depends on a threshold (spinosad) is not repeated.
* Activities anchor to the growth stages of 0116. In the oil plan, Maraki and
  Wateken harvest later and have no post-harvest stage, so only work tied to
  the harvest is anchored to ``harvest``; the rest keeps its calendar week.

Also adds the manual's 98 references to the sources library and the inputs the
plans name that the catalogue lacks. As in 0108, no input is marked permitted:
the certifying body's list has not been checked.
"""

from __future__ import annotations

import json
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import sqlalchemy as sa
from alembic import op

revision: str = "0120"
down_revision: str | Sequence[str] | None = "0119"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_DATA_DIR = Path(__file__).parent / "data"
MANUALS = _DATA_DIR / "0120_olive_manuals.json"
SOURCES = _DATA_DIR / "0120_olive_sources.json"
DOCUMENT = "olive_manual_1_4"
DOCUMENT_TITLE = "Organic Olive Manual, edition 1.4 — section 15, scientific references"
_INPUT_LIST = (
    "Not yet checked. Olive manual 1.4, section 5.3: check every input with the certifying body."
)

# code -> (name_en, name_ar, category, methods)
INPUTS: dict[str, tuple[str, str, str, list[str]]] = {
    "kaolin": ("Kaolin", "كاولين", "mineral_or_botanical_treatment", ["spray"]),
    "metarhizium_brunneum": (
        "Metarhizium brunneum",
        "ميتاريزيوم برونيوم",
        "biological_agent",
        ["spray"],
    ),
    "trichogramma": ("Trichogramma", "تريكوجراما", "biological_agent", ["release"]),
    "humic_acid": ("Humic acid", "حمض الهيوميك", "organic_fertiliser", ["basin"]),
    "borax": ("Borax", "بوراكس", "foliar_nutrient", []),
    "olive_fly_trap": (
        "Olive fly traps (yellow sticky, McPhail)",
        "مصائد ذبابة الزيتون (صفراء لاصقة، ماكفيل)",
        "trap_or_bait",
        ["trap"],
    ),
    "olive_moth_pheromone_trap": (
        "Olive moth pheromone trap",
        "مصيدة فرمونية لفراشة الزيتون",
        "trap_or_bait",
        ["trap"],
    ),
    "leopard_moth_pheromone": (
        "Leopard moth dispensers and traps",
        "موزعات ومصائد حفار ساق التفاح",
        "trap_or_bait",
        ["trap"],
    ),
}

TEMPLATES: dict[str, dict[str, str]] = {
    "olive-organic-oil-eg-1-4": {
        "key": "oil",
        "path": "olive.oil",
        "name": "Organic olive 1.4 - oil, bearing trees (Egypt)",
        "name_ar": "الزيتون العضوي 1.4 - زيتون الزيت، الأشجار المثمرة (مصر)",
        "description": (
            "52-week plan for oil olives (Koroneiki, Picual, Coratina, Chemlali, Maraki, "
            "Arbequina) from the Organic Olive Manual, edition 1.4, section 13.2."
        ),
        "description_ar": (
            "خطة 52 أسبوعًا لزيتون الزيت (كرونايكي، بيكوال، كوراتينا، شملالي، المراقي، "
            "أربيكوينا) من دليل الزيتون العضوي، الإصدار 1.4، القسم 13.2."
        ),
    },
    "olive-organic-green-eg-1-4": {
        "key": "green",
        "path": "olive.green",
        "name": "Organic olive 1.4 - green table, bearing trees (Egypt)",
        "name_ar": "الزيتون العضوي 1.4 - زيتون المائدة الأخضر، الأشجار المثمرة (مصر)",
        "description": (
            "52-week plan for green table olives (Aggezi Shami, Aggezi Akse, Toffahi, "
            "Manzanillo, Hamed) from the Organic Olive Manual, edition 1.4, section 13.3."
        ),
        "description_ar": (
            "خطة 52 أسبوعًا لزيتون المائدة الأخضر (عجيزي شامي، عجيزي عقصي، تفاحي، "
            "منزانيللو، حامض) من دليل الزيتون العضوي، الإصدار 1.4، القسم 13.3."
        ),
    },
    "olive-organic-black-eg-1-4": {
        "key": "black",
        "path": "olive.black",
        "name": "Organic olive 1.4 - black table, bearing trees (Egypt)",
        "name_ar": "الزيتون العضوي 1.4 - زيتون المائدة الأسود، الأشجار المثمرة (مصر)",
        "description": (
            "52-week plan for black table olives (Kalamata, Manzanillo, Hamed) from the "
            "Organic Olive Manual, edition 1.4, section 13.4."
        ),
        "description_ar": (
            "خطة 52 أسبوعًا لزيتون المائدة الأسود (كالاماتا، منزانيللو، حامض) من دليل "
            "الزيتون العضوي، الإصدار 1.4، القسم 13.4."
        ),
    },
    "olive-organic-new-planting-eg-1-4": {
        "key": "new_planting",
        "path": "olive",
        "name": "Organic olive 1.4 - new planting to first fruit (Egypt)",
        "name_ar": "الزيتون العضوي 1.4 - من الزراعة حتى بداية الإثمار (مصر)",
        "description": (
            "From a year before planting to the first organic harvest, for every olive type, "
            "from the Organic Olive Manual, edition 1.4, section 9.5. Set the plan start "
            "date to the field planting week."
        ),
        "description_ar": (
            "من سنة قبل الزراعة حتى أول حصاد عضوي، لكل أنواع الزيتون، من دليل الزيتون "
            "العضوي، الإصدار 1.4، القسم 9.5. اجعل تاريخ بداية الخطة أسبوع الزراعة في الحقل."
        ),
    },
}


def load() -> dict[str, list[dict[str, Any]]]:
    data: dict[str, list[dict[str, Any]]] = json.loads(MANUALS.read_text(encoding="utf-8"))
    return data


def activity_rows(key: str) -> list[dict[str, Any]]:
    """The rows to insert for one manual, in plan order."""
    rows = []
    for sort, a in enumerate(load()[key], 1):
        row = {**a, "sort_order": sort, "anchor": "stage" if a["stage_code"] else "start"}
        first, last = row.pop("first_week"), row.pop("last_week")
        if first is not None:
            one = first == last
            en = f"Week {first}." if one else f"Weeks {first}-{last}."
            ar = f"الأسبوع {first}." if one else f"الأسابيع {first}-{last}."
            row["notes"] = f"{en} {a['notes']}"
            row["notes_ar"] = f"{ar} {a['notes_ar']}"
        rows.append(row)
    return rows


def _seed_sources(conn: sa.Connection) -> None:
    for s in json.loads(SOURCES.read_text(encoding="utf-8")):
        # A publication already in the library gets this manual's number too.
        source_id = conn.execute(
            sa.text(
                "SELECT id FROM public.sources WHERE lower(doi) = lower(CAST(:doi AS text)) "
                "OR rtrim(url, '/') = rtrim(CAST(:url AS text), '/') LIMIT 1"
            ),
            {"doi": s["doi"], "url": s["url"]},
        ).scalar()
        if source_id is None:
            source_id = conn.execute(
                sa.text(
                    "INSERT INTO public.sources (kind, citation, year, doi, url) "
                    "VALUES ('web', :citation, :year, :doi, :url) RETURNING id"
                ),
                {k: s[k] for k in ("citation", "year", "doi", "url")},
            ).scalar_one()
        conn.execute(
            sa.text(
                "INSERT INTO public.source_aliases "
                "(source_id, document_code, document_title, ref_number) "
                "VALUES (:sid, :doc, :title, :ref) ON CONFLICT DO NOTHING"
            ),
            {"sid": source_id, "doc": DOCUMENT, "title": DOCUMENT_TITLE, "ref": s["ref"]},
        )


def _seed_inputs(conn: sa.Connection) -> None:
    for code, (name_en, name_ar, category, methods) in INPUTS.items():
        conn.execute(
            sa.text(
                "INSERT INTO public.inputs "
                "(code, name_en, name_ar, category, methods, organic_status, organic_list) "
                "SELECT CAST(:code AS text), :en, :ar, :cat, CAST(:methods AS text[]), "
                "       'unverified', :list "
                "WHERE NOT EXISTS (SELECT 1 FROM public.inputs "
                "                  WHERE code = :code AND tenant_id IS NULL)"
            ),
            {
                "code": code,
                "en": name_en,
                "ar": name_ar,
                "cat": category,
                "methods": methods,
                "list": _INPUT_LIST,
            },
        )


def upgrade() -> None:
    conn = op.get_bind()
    _seed_sources(conn)
    _seed_inputs(conn)
    crop_id = conn.execute(
        sa.text("SELECT id FROM public.crops WHERE code = 'olive' AND deleted_at IS NULL")
    ).scalar()
    if crop_id is None:
        return
    for code, meta in TEMPLATES.items():
        exists = conn.execute(
            sa.text("SELECT 1 FROM public.plan_templates WHERE code = :c AND deleted_at IS NULL"),
            {"c": code},
        ).first()
        if exists is not None:
            continue
        template_id = conn.execute(
            sa.text(
                "INSERT INTO public.plan_templates "
                "(code, name, name_ar, crop_path, crop_id, country, region, description, "
                " description_ar, status) "
                "VALUES (:code, :name, :name_ar, :path, :crop_id, 'EG', NULL, :description, "
                " :description_ar, 'draft') RETURNING id"
            ),
            {"code": code, "crop_id": crop_id, **{k: v for k, v in meta.items() if k != "key"}},
        ).scalar_one()
        for row in activity_rows(meta["key"]):
            _insert_activity(conn, code, template_id, row)


def _insert_activity(conn: sa.Connection, code: str, template_id: Any, row: dict[str, Any]) -> None:
    conn.execute(
        sa.text(
            "INSERT INTO public.plan_template_activities "
            "(template_id, code, activity_type, title, title_ar, anchor, milestone_id, "
            " stage_code, offset_days, duration_days, product_name, product_name_ar, "
            " dosage, dosage_ar, notes, notes_ar, input_id, dose_value, dose_value_max, "
            " dose_unit, repeat_count, repeat_unit, evidence_tier, source_tree_code, "
            " sort_order) "
            "VALUES (:tid, :code, :activity_type, :title, :title_ar, :anchor, NULL, "
            " :stage_code, :offset_days, :duration_days, :product_name, :product_name_ar, "
            " :dosage, :dosage_ar, :notes, :notes_ar, "
            " (SELECT id FROM public.inputs WHERE code = CAST(:input_code AS text) "
            "   AND tenant_id IS NULL), "
            " :dose_value, :dose_value_max, :dose_unit, :repeat_count, :repeat_unit, "
            " 'manual', :source_tree_code, :sort_order)"
        ),
        {
            "tid": template_id,
            **{
                k: v
                for k, v in row.items()
                if k not in ("source_refs", "confidence", "manual_section")
            },
        },
    )
    conn.execute(
        sa.text(
            "INSERT INTO public.source_links "
            "(source_id, entity_type, entity_key, detail, confidence) "
            "SELECT DISTINCT a.source_id, 'plan_template_activity', CAST(:key AS text), "
            "       CAST(:detail AS text), CAST(:conf AS text) "
            "FROM public.source_aliases a "
            "WHERE a.document_code = :doc AND a.ref_number = ANY(CAST(:refs AS int[])) "
            "ON CONFLICT DO NOTHING"
        ),
        {
            "key": f"{code}/{row['code']}",
            "detail": row["manual_section"],
            "conf": row["confidence"],
            "doc": DOCUMENT,
            "refs": row["source_refs"],
        },
    )


def downgrade() -> None:
    # The sources and inputs stay: rows written since may point at them, and
    # the upgrade skips the ones it finds.
    conn = op.get_bind()
    codes = list(TEMPLATES)
    conn.execute(
        sa.text(
            "DELETE FROM public.source_links WHERE entity_type = 'plan_template_activity' "
            "AND split_part(entity_key, '/', 1) = ANY(CAST(:codes AS text[]))"
        ),
        {"codes": codes},
    )
    conn.execute(
        sa.text("DELETE FROM public.plan_templates WHERE code = ANY(CAST(:codes AS text[]))"),
        {"codes": codes},
    )
