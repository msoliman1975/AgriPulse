"""Eight Medjool decision trees on the mango pattern, as unpublished drafts.

**Nothing here is published.** A draft never runs: the engine reads only a
tree's published version. Publishing stays the owner's step, in the Beta
designer, after a dry run.

The trees come from ``data/0121_medjool_trees_v3.json``, built by
``scripts/build_medjool_v3_trees.py``; ``docs/trees/medjool_v3/README.md`` says
what each one asks and what an agronomist must confirm. They replace the 15
``date_palm_medjool_*`` trees the owner archived, under new codes, so those
stay archived and untouched.

The file carries every finding the trees register. Four are new; the rest are
already in production, some of them added through the app, so a fresh database
would lack them. An existing finding or tree is left alone.
"""

from __future__ import annotations

import json
from collections.abc import Sequence
from pathlib import Path

import sqlalchemy as sa
from alembic import op

revision: str = "0121"
down_revision: str | Sequence[str] | None = "0120"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

DATA = Path(__file__).parent / "data" / "0121_medjool_trees_v3.json"
NOTES = "Medjool trees on the mango pattern, December 2026. Draft: dry-run before publishing."

# Only these are removed on downgrade: other trees use the rest.
NEW_FINDINGS = (
    "palm_phase_missing",
    "palm_record_conflict",
    "palm_soil_wet_ripening",
    "palm_young_soil_dry",
)

_TREE_COLUMNS = (
    "code",
    "name_en",
    "name_ar",
    "description_en",
    "description_ar",
    "crop_path",
    "crop_paths",
    "country_codes",
    "soil_textures",
    "scope",
    "applicable_regions",
)


def upgrade() -> None:
    conn = op.get_bind()
    data = json.loads(DATA.read_text(encoding="utf-8"))
    for f in data["findings"]:
        conn.execute(
            sa.text(
                "INSERT INTO public.decision_tree_findings (code, clause_en, clause_ar, name_en,"
                " name_ar, default_status, description_en, description_ar) "
                "VALUES (:code, :clause_en, :clause_ar, :name_en, :name_ar, :default_status,"
                " :description_en, :description_ar) ON CONFLICT (code) DO NOTHING"
            ),
            f,
        )
    for row in data["trees"]:
        c = row["compiled"]
        taken = conn.execute(
            sa.text("SELECT 1 FROM public.decision_trees WHERE code = :c"), {"c": c["code"]}
        ).first()
        if taken is not None:
            print(f"0121: {c['code']} already exists, skipped")
            continue
        tree_id = conn.execute(
            sa.text(
                """
                INSERT INTO public.decision_trees
                    (code, tenant_id, name_en, name_ar, description_en, description_ar,
                     crop_id, crop_path, crop_paths, country_codes, soil_textures, scope,
                     stage, applicable_regions, is_active)
                VALUES (:code, NULL, :name_en, :name_ar, :description_en, :description_ar,
                        (SELECT id FROM public.crops WHERE code = 'date_palm'),
                        :crop_path, CAST(:crop_paths AS text[]), CAST(:country_codes AS text[]),
                        CAST(:soil_textures AS text[]), :scope, 'beta',
                        CAST(:applicable_regions AS text[]), TRUE)
                RETURNING id
                """
            ),
            {k: c[k] for k in _TREE_COLUMNS},
        ).scalar_one()
        conn.execute(
            sa.text(
                """
                INSERT INTO public.decision_tree_versions
                    (tree_id, version, definition, tree_compiled, compiled_hash, notes)
                VALUES (:tree_id, 1, CAST(:definition AS jsonb), CAST(:compiled AS jsonb),
                        :hash, :notes)
                """
            ),
            {
                "tree_id": tree_id,
                "definition": json.dumps(row["definition"], ensure_ascii=False),
                "compiled": json.dumps(c, ensure_ascii=False),
                "hash": row["compiled_hash"],
                "notes": NOTES,
            },
        )


def downgrade() -> None:
    """Remove only what is still an untouched draft; published work stays."""
    conn = op.get_bind()
    data = json.loads(DATA.read_text(encoding="utf-8"))
    codes = [row["compiled"]["code"] for row in data["trees"]]
    _codes = sa.bindparam("codes", type_=sa.ARRAY(sa.Text()))
    conn.execute(
        sa.text(
            "DELETE FROM public.decision_tree_versions v USING public.decision_trees t "
            "WHERE v.tree_id = t.id AND t.tenant_id IS NULL AND v.published_at IS NULL"
            " AND t.code = ANY(:codes) AND t.current_version_id IS NULL"
            " AND v.version = 1 AND v.notes = :notes"
        ).bindparams(_codes),
        {"codes": codes, "notes": NOTES},
    )
    conn.execute(
        sa.text(
            "DELETE FROM public.decision_trees t WHERE t.tenant_id IS NULL"
            " AND t.code = ANY(:codes) AND NOT EXISTS"
            " (SELECT 1 FROM public.decision_tree_versions v WHERE v.tree_id = t.id)"
        ).bindparams(_codes),
        {"codes": codes},
    )
    conn.execute(
        sa.text(
            "DELETE FROM public.decision_tree_findings f WHERE f.code = ANY(:codes)"
            " AND NOT EXISTS (SELECT 1 FROM public.decision_trees t"
            "                 WHERE t.code = ANY(:trees) AND t.tenant_id IS NULL)"
        ).bindparams(_codes, sa.bindparam("trees", type_=sa.ARRAY(sa.Text()))),
        {"codes": list(NEW_FINDINGS), "trees": codes},
    )
