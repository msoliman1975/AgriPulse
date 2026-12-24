"""Public 0118 and 0119 against stored Medjool trees.

A test database has none of the v2 trees, so the migrations skip them there.
This stores one as production has it, live and naming no crop, and runs the
same functions on it.
"""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
from types import ModuleType

import pytest
from sqlalchemy import Connection, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.recommendations.folding_compiler import compile_folding_tree, hash_compiled

pytestmark = [pytest.mark.integration]

_REPO = Path(__file__).resolve().parents[4]
_VERSIONS = _REPO / "backend" / "migrations" / "public" / "versions"
CODE = "date_palm_medjool_canopy_diagnosis"


def _load(name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, _VERSIONS / f"{name}.py")
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.asyncio
async def test_live_tree_gets_a_draft_and_keeps_its_published_version(
    admin_session: AsyncSession,
) -> None:
    path = _REPO / "docs" / "trees" / "medjool_v2" / f"{CODE}.definition.json"
    body = json.loads(path.read_text(encoding="utf-8"))
    del body["crop_path"]
    known = set(body["registers"])
    compiled = compile_folding_tree(body, known_codes=known)
    tree_id = (
        await admin_session.execute(
            text(
                "INSERT INTO public.decision_trees (code, name_en, scope, stage, is_active)"
                " VALUES (:c, 'Canopy', 'cell', 'beta', TRUE) RETURNING id"
            ),
            {"c": CODE},
        )
    ).scalar_one()
    version_id = (
        await admin_session.execute(
            text(
                "INSERT INTO public.decision_tree_versions"
                " (tree_id, version, definition, tree_compiled, compiled_hash, published_at)"
                " VALUES (:t, 11, CAST(:d AS jsonb), CAST(:k AS jsonb), :h, now()) RETURNING id"
            ),
            {
                "t": tree_id,
                "d": json.dumps(body),
                "k": json.dumps(compiled),
                "h": hash_compiled(compiled),
            },
        )
    ).scalar_one()
    await admin_session.execute(
        text("UPDATE public.decision_trees SET current_version_id = :v WHERE id = :t"),
        {"v": version_id, "t": tree_id},
    )

    drafts = _load("0119_olive_trees_medjool_drafts")
    scope = _load("0118_medjool_kc_and_scope")

    def _run(sync: Connection) -> None:
        drafts._draft_medjool(sync)
        sync.execute(scope.TARGET_CANOPY, {"p": scope.PATH, "code": scope.CANOPY})

    await (await admin_session.connection()).run_sync(_run)

    tree = (
        await admin_session.execute(
            text("SELECT * FROM public.decision_trees WHERE id = :t"), {"t": tree_id}
        )
    ).one()
    assert tree.current_version_id == version_id
    assert tree.crop_path == "date_palm.medjool"
    assert tree.crop_paths == ["date_palm.medjool"]
    assert tree.crop_id is not None
    draft = (
        await admin_session.execute(
            text("SELECT * FROM public.decision_tree_versions WHERE tree_id = :t AND version = 12"),
            {"t": tree_id},
        )
    ).one()
    assert draft.published_at is None
    assert draft.definition["parameters"]["large_ndvi_floor"]["default"] == 0.21
    recompiled = compile_folding_tree(draft.definition, known_codes=known)
    assert draft.tree_compiled == recompiled
    assert draft.compiled_hash == hash_compiled(recompiled)
    await admin_session.rollback()
