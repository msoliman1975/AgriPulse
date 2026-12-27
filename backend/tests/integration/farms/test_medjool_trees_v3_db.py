"""Public 0121: eight Medjool drafts are stored, unpublished, and removable."""

from __future__ import annotations

import importlib.util
from pathlib import Path
from types import ModuleType

import pytest
from alembic.migration import MigrationContext
from alembic.operations import Operations
from sqlalchemy import Connection, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.recommendations.folding_compiler import compile_folding_tree, hash_compiled

pytestmark = [pytest.mark.integration]

_PATH = (
    Path(__file__).resolve().parents[3]
    / "migrations"
    / "public"
    / "versions"
    / "0121_medjool_trees_v3_drafts.py"
)
_ROWS = text(
    "SELECT t.code, t.stage, t.is_active, t.tenant_id, t.crop_id, t.crop_paths,"
    "       t.current_version_id, v.version, v.definition, v.tree_compiled,"
    "       v.compiled_hash, v.published_at "
    "FROM public.decision_trees t "
    "JOIN public.decision_tree_versions v ON v.tree_id = t.id "
    "WHERE v.notes = :notes"
)


def _migration() -> ModuleType:
    spec = importlib.util.spec_from_file_location("medjool_0121", _PATH)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.asyncio
async def test_eight_unpublished_drafts_that_come_and_go(admin_session: AsyncSession) -> None:
    migration = _migration()
    rows = (await admin_session.execute(_ROWS, {"notes": migration.NOTES})).all()
    assert len(rows) == 8
    known = set(
        (await admin_session.execute(text("SELECT code FROM public.decision_tree_findings")))
        .scalars()
        .all()
    )
    for row in rows:
        assert (row.stage, row.is_active, row.version) == ("beta", True, 1), row.code
        assert row.tenant_id is None
        assert row.crop_id is not None
        assert row.crop_paths == ["date_palm.medjool"]
        # Unpublished on both sides, so the engine never runs it.
        assert row.current_version_id is None
        assert row.published_at is None
        compiled = compile_folding_tree(row.definition, known_codes=known)
        assert row.tree_compiled == compiled
        assert row.compiled_hash == hash_compiled(compiled)

    def _down_up_up(sync: Connection) -> list[int]:
        counts = []
        with Operations.context(MigrationContext.configure(sync)):
            for step in (migration.downgrade, migration.upgrade, migration.upgrade):
                step()
                counts.append(len(sync.execute(_ROWS, {"notes": migration.NOTES}).all()))
        return counts

    connection = await admin_session.connection()
    assert await connection.run_sync(_down_up_up) == [0, 8, 8]
    await admin_session.rollback()
