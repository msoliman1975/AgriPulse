"""The operations log's SQL against a real tenant schema.

The unit tests stub the three selects, so a column that does not exist would
only fail in production. This runs them for real: a Medjool block with a plan
saved from the Medjool 1.7 manual, whose activities carry Arabic titles.
"""

from __future__ import annotations

from datetime import UTC, date, datetime
from uuid import uuid4

import pytest
from sqlalchemy import bindparam, text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.plan_templates.schemas import AllocationWriteRequest
from app.modules.plan_templates.service import get_plan_templates_service
from app.modules.reports.service import get_reports_service
from tests.integration.plan_templates.test_allocations import _template_id, _tenant_schema
from tests.integration.plan_templates.test_medjool_allocation import _seed_medjool_block

pytestmark = [pytest.mark.integration]


@pytest.mark.asyncio
async def test_operations_log_returns_arabic_titles(admin_session: AsyncSession) -> None:
    schema = await _tenant_schema(admin_session, f"ops-{uuid4().hex[:6]}")
    farm_id, block_id = await _seed_medjool_block(admin_session, schema, "2018-11-01")
    template_id = await _template_id(admin_session, "medjool-organic-bearing-eg-1-7")
    await admin_session.execute(
        text("UPDATE public.plan_templates SET status = 'published' WHERE id = :id").bindparams(
            bindparam("id", type_=PG_UUID(as_uuid=True))
        ),
        {"id": template_id},
    )
    await admin_session.commit()

    await admin_session.execute(text(f"SET search_path TO {schema}, public"))
    plans = get_plan_templates_service(tenant_session=admin_session, public_session=admin_session)
    await plans.save_allocation(
        farm_id=farm_id,
        allocation_id=None,
        payload=AllocationWriteRequest(
            template_id=template_id,
            season_label="2026",
            season_year=2026,
            blocks=[{"block_id": block_id, "start_date": date(2026, 1, 1)}],
        ),
        actor_user_id=None,
        tenant_schema=schema,
    )
    await admin_session.commit()

    await admin_session.execute(text(f"SET search_path TO {schema}, public"))
    reports = get_reports_service(tenant_session=admin_session, public_session=admin_session)
    out = await reports.get_operations_log_report(
        farm_id=farm_id,
        since=datetime(2026, 1, 1, tzinfo=UTC),
        until=datetime(2026, 12, 31, tzinfo=UTC),
    )
    activities = [e for e in out.entries if e.kind == "activity"]
    assert activities, "the saved plan's activities are in the log"
    assert all(e.activity_type for e in activities)
    # Manual activities have Arabic titles; the log now carries them.
    assert any(e.title_ar for e in activities)
    await admin_session.execute(text("SET search_path TO public"))
