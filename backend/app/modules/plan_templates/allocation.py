"""Pure resolver for a saved Agri Operation plan (allocation) on one block.

Builds on :func:`app.modules.plan_templates.apply.resolve_schedule` (the
manual's anchors: start, milestone, stage) and layers the farm's own changes:

1. drop manual activities whose code is in ``excluded_codes`` (D1);
2. apply ``activity_edits`` to product, dosage and notes (D1);
3. add ``custom_activities``, anchored to a week counted from the block's
   start date or to a phenology stage plus an offset (D2);
4. move any activity whose key has a date override for this block (C2, C4).

No DB or IO, so the rules are unit-tested directly.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from math import floor
from typing import Any
from uuid import UUID

from app.modules.plan_templates.apply import resolve_schedule, stage_start_date

EDITABLE_FIELDS = (
    "product_name",
    "dosage",
    "notes",
    "product_name_ar",
    "dosage_ar",
    "notes_ar",
)


@dataclass(frozen=True)
class AllocatedActivity:
    activity_key: str
    source: str  # "template" | "custom"
    template_activity_id: UUID | None
    activity_type: str
    title: str | None
    title_ar: str | None
    scheduled_date: date
    duration_days: int
    anchored_stage_code: str | None
    product_name: str | None
    dosage: str | None
    notes: str | None
    start_time: Any
    date_overridden: bool
    default_date: date
    # D20: the catalogue input and structured dose of a manual activity.
    input_id: Any = None
    dose_value: Any = None
    dose_value_max: Any = None
    dose_unit: str | None = None
    # D26: the Arabic notes travel with the English ones (tenant 0108).
    notes_ar: str | None = None
    # Time `occurrence` of `occurrences` for a repeating manual task (0115).
    activity_code: str | None = None
    occurrence: int = 1
    occurrences: int = 1
    repeat_count: int | None = None
    repeat_unit: str | None = None
    # The window the manual gives the task (first day, last day): a task done
    # once can fall on any day in it; a repeating one has its times inside it.
    window_start: date | None = None
    window_end: date | None = None


# Days a repeat unit spans. A month is the mean calendar month.
_UNIT_DAYS = {"week": 7.0, "month": 365.25 / 12}
# A guard, not a rule: no manual task should need more times than this in one
# window (daily for a little over a year).
MAX_OCCURRENCES = 400

# A plan activity spans at most 60 days (ck_plan_activities_duration_days and
# the plans API). A manual activity's duration is the window the work falls
# in and can be longer (Medjool 1.7: pollination over weeks 5-13, 63 days), so
# a one-off task from a long window is written with the longest span the board
# holds. The full window stays on the row as window_start / window_end.
PLAN_ACTIVITY_MAX_DAYS = 60


def occurrence_offsets(
    duration_days: int, repeat_count: int | None, repeat_unit: str | None
) -> list[int]:
    """Day offsets from the window start for each time a task is done.

    No repeat: once, at the start. ``week``/``month``: ``repeat_count`` times
    per unit, evenly spaced, for as long as the window lasts. ``season``:
    ``repeat_count`` times spread evenly over the whole window.
    """
    window = max(1, int(duration_days or 1))
    if not repeat_count or not repeat_unit:
        return [0]
    if repeat_unit == "season":
        step = window / repeat_count
        return sorted({floor(i * step) for i in range(repeat_count)})
    unit_days = _UNIT_DAYS.get(repeat_unit)
    if unit_days is None:
        return [0]
    step = unit_days / repeat_count
    offsets: list[int] = []
    i = 0
    while len(offsets) < MAX_OCCURRENCES:
        day = floor(i * step)
        if day >= window:
            break
        if not offsets or day != offsets[-1]:
            offsets.append(day)
        i += 1
    return offsets or [0]


def stage_dates(
    stages: list[dict[str, Any]] | None,
    *,
    is_perennial: bool,
    planting_date: date | None,
    season_year: int,
) -> list[dict[str, Any]]:
    """The calendar dates of each stage for one block, by the same rule the
    schedule uses (``stage_start_date``), so the calendar step can group its
    weeks by stage. A stage ends the day before the next one starts; the last
    ends on its own end rule, or 30 days on. Stages that don't resolve to a
    date for this block are left out."""
    dated: list[tuple[date, dict[str, Any]]] = []
    for s in stages or []:
        start = stage_start_date(
            s.get("advance") or {},
            is_perennial=is_perennial,
            planting_date=planting_date,
            season_year=season_year,
        )
        if start is not None:
            dated.append((start, s))
    dated.sort(key=lambda x: x[0])
    out: list[dict[str, Any]] = []
    for i, (start, s) in enumerate(dated):
        if i + 1 < len(dated):
            end = dated[i + 1][0] - timedelta(days=1)
        else:
            end = _own_end(s.get("advance") or {}, start, planting_date) or (
                start + timedelta(days=29)
            )
        out.append(
            {
                "code": s.get("code"),
                "name_en": s.get("name_en"),
                "name_ar": s.get("name_ar"),
                "start_date": start,
                "end_date": max(start, end),
            }
        )
    return out


def _own_end(advance: dict[str, Any], start: date, planting_date: date | None) -> date | None:
    end_doy = advance.get("end_doy")
    if isinstance(end_doy, str) and "-" in end_doy:
        month, day = (int(p) for p in end_doy.split("-"))
        end = date(start.year, month, day)
        return end if end >= start else date(start.year + 1, month, day)
    end_day = advance.get("end_day")
    if isinstance(end_day, int) and planting_date is not None:
        return planting_date + timedelta(days=end_day)
    return None


def occurrence_key(code: str, n: int) -> str:
    """The first time keeps the code (so edits, exclusions and moves saved
    before repeats existed still apply); later times are ``<code>#<n>``."""
    return code if n == 1 else f"{code}#{n}"


def _edited_notes_ar(edits: dict[str, Any], manual_notes_ar: str | None) -> str | None:
    """The Arabic notes for an allocated activity.

    The farm's own Arabic when it wrote one. When it rewrote only the English
    notes, the manual's Arabic no longer says the same thing, so it is dropped
    and the reader falls back to the farm's English.
    """
    if "notes_ar" in edits:
        return edits.get("notes_ar")
    if "notes" in edits:
        return None
    return manual_notes_ar


def custom_key(custom: dict[str, Any]) -> str:
    """Custom activity keys are stored as ``custom:<id>`` so they can never
    collide with a manual activity code."""
    key = str(custom["key"])
    return key if key.startswith("custom:") else f"custom:{key}"


def _custom_date(
    custom: dict[str, Any],
    *,
    stages_by_code: dict[str, dict[str, Any]],
    block_start_date: date,
    planting_date: date | None,
    is_perennial: bool,
    season_year: int,
) -> tuple[date | None, str | None]:
    """Date and anchored stage for a custom activity, or (None, None) when its
    stage can't be resolved for this block."""
    offset = int(custom.get("offset_days") or 0)
    if custom.get("anchor") == "stage":
        stage = stages_by_code.get(str(custom.get("stage_code")))
        if stage is None:
            return None, None
        start = stage_start_date(
            stage["advance"],
            is_perennial=is_perennial,
            planting_date=planting_date,
            season_year=season_year,
        )
        if start is None:
            return None, None
        return start + timedelta(days=offset), str(custom.get("stage_code"))
    week = max(1, int(custom.get("week") or 1))
    return block_start_date + timedelta(days=(week - 1) * 7 + offset), None


def resolve_allocation(
    *,
    activities: list[dict[str, Any]],
    milestones: list[dict[str, Any]],
    stages: list[dict[str, Any]] | None,
    block_start_date: date,
    planting_date: date | None,
    is_perennial: bool,
    season_year: int,
    excluded_codes: set[str],
    activity_edits: dict[str, dict[str, Any]],
    custom_activities: list[dict[str, Any]],
    overrides: dict[str, str],
) -> tuple[list[AllocatedActivity], list[dict[str, Any]]]:
    """Return (activities, skipped) for one block, sorted by date."""
    included = [a for a in activities if a.get("code") not in excluded_codes]
    by_id = {a["id"]: a for a in included}
    resolved, skipped = resolve_schedule(
        activities=included,
        milestones=milestones,
        stages=stages,
        block_start_date=block_start_date,
        planting_date=planting_date,
        is_perennial=is_perennial,
        season_year=season_year,
    )

    out: list[AllocatedActivity] = []
    for r in resolved:
        code = str(r.activity_code or by_id[r.template_activity_id].get("code"))
        edits = activity_edits.get(code, {})
        offsets = occurrence_offsets(r.duration_days, r.repeat_count, r.repeat_unit)
        repeats = len(offsets) > 1
        for n, day in enumerate(offsets, start=1):
            key = occurrence_key(code, n)
            planned = r.scheduled_date + timedelta(days=day)
            override = overrides.get(key)
            out.append(
                AllocatedActivity(
                    activity_key=key,
                    source="template",
                    template_activity_id=r.template_activity_id,
                    activity_type=r.activity_type,
                    title=r.title,
                    title_ar=r.title_ar,
                    scheduled_date=date.fromisoformat(override) if override else planned,
                    # One time of a repeating task is a one-day job; a task
                    # done once keeps its window.
                    duration_days=(
                        1 if repeats else min(max(1, r.duration_days), PLAN_ACTIVITY_MAX_DAYS)
                    ),
                    anchored_stage_code=r.anchored_stage_code,
                    product_name=edits.get("product_name", r.product_name),
                    dosage=edits.get("dosage", r.dosage),
                    notes=edits.get("notes", r.notes),
                    notes_ar=_edited_notes_ar(edits, r.notes_ar),
                    start_time=r.start_time,
                    date_overridden=bool(override),
                    default_date=planned,
                    input_id=r.input_id,
                    dose_value=r.dose_value,
                    dose_value_max=r.dose_value_max,
                    dose_unit=r.dose_unit,
                    activity_code=code,
                    occurrence=n,
                    occurrences=len(offsets),
                    repeat_count=r.repeat_count,
                    repeat_unit=r.repeat_unit,
                    window_start=r.scheduled_date,
                    window_end=r.scheduled_date + timedelta(days=max(1, r.duration_days) - 1),
                )
            )

    stages_by_code = {s["code"]: s for s in (stages or [])}
    for c in custom_activities:
        key = custom_key(c)
        default, stage_code = _custom_date(
            c,
            stages_by_code=stages_by_code,
            block_start_date=block_start_date,
            planting_date=planting_date,
            is_perennial=is_perennial,
            season_year=season_year,
        )
        if default is None:
            skipped.append(
                {
                    "activity_key": key,
                    "stage_code": c.get("stage_code"),
                    "reason": "stage_date_unresolvable",
                }
            )
            continue
        override = overrides.get(key)
        out.append(
            AllocatedActivity(
                activity_key=key,
                source="custom",
                template_activity_id=None,
                activity_type=str(c["activity_type"]),
                title=c.get("title"),
                title_ar=c.get("title_ar"),
                scheduled_date=date.fromisoformat(override) if override else default,
                duration_days=max(1, int(c.get("duration_days") or 1)),
                anchored_stage_code=stage_code,
                product_name=c.get("product_name"),
                dosage=c.get("dosage"),
                notes=c.get("notes"),
                start_time=None,
                date_overridden=bool(override),
                default_date=default,
            )
        )

    out.sort(key=lambda a: (a.scheduled_date, a.activity_key))
    return out, skipped


__all__ = [
    "EDITABLE_FIELDS",
    "MAX_OCCURRENCES",
    "AllocatedActivity",
    "custom_key",
    "occurrence_key",
    "occurrence_offsets",
    "resolve_allocation",
    "stage_dates",
]
