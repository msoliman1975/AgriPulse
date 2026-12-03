"""Application settings.

Loaded from environment variables (with .env support in dev). Single source
of truth â€” modules import `get_settings()` rather than reading os.environ.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import Field, PostgresDsn, RedisDsn, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Top-level settings. Field names map to env vars (case-insensitive)."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_nested_delimiter="__",
        extra="ignore",
        case_sensitive=False,
    )

    # --- Service ----------------------------------------------------------
    app_env: Literal["dev", "staging", "production", "test"] = "dev"
    app_debug: bool = False
    app_log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    app_metrics_port: int = 9090
    service_name: str = "agripulse-api"

    # --- Database ---------------------------------------------------------
    database_url: PostgresDsn = Field(
        default=PostgresDsn("postgresql+asyncpg://agripulse:agripulse@localhost:5432/agripulse")
    )
    database_sync_url: PostgresDsn = Field(
        default=PostgresDsn("postgresql+psycopg://agripulse:agripulse@localhost:5432/agripulse")
    )
    # When set, gets merged into database_url + database_sync_url if those
    # DSNs have no password component. Lets k8s deployments keep the
    # secret out of the URL string (which leaks into logs and tracebacks)
    # and only join them at runtime. The CNPG-managed `agripulse-pg-app`
    # k8s Secret exposes the rotating password as DATABASE_PASSWORD.
    database_password: str = ""
    database_pool_size: int = 5
    database_max_overflow: int = 10
    database_echo: bool = False

    # --- Redis ------------------------------------------------------------
    redis_url: RedisDsn = Field(default=RedisDsn("redis://localhost:6379/0"))

    # --- Keycloak ---------------------------------------------------------
    keycloak_issuer: str = "https://keycloak.dev.agripulse.local/realms/agripulse"
    keycloak_audience: str = "agripulse-api"
    keycloak_jwks_url: str = (
        "https://keycloak.dev.agripulse.local/realms/agripulse" "/protocol/openid-connect/certs"
    )
    keycloak_jwks_cache_ttl_seconds: int = 3600

    # Admin-API client used by tenancy for ensure_group / invite_user etc.
    # When `keycloak_provisioning_enabled=False` the tenancy module wires a
    # no-op client; tenant creation still succeeds (operator follows the
    # runbook for the kcadm.sh fallback). Production envs flip this on +
    # set the four credentials. Tests inject FakeKeycloakClient directly.
    keycloak_provisioning_enabled: bool = False

    # --- Feature flags ---------------------------------------------------
    # Gates the /v1/farms/{id}/config/subscriptions/* endpoints + the
    # Defaults tab in FarmDrawer. ON by default — farm-level templates
    # are the canonical config surface. Override per-env to `False`
    # only if you need to stage the backfill of existing per-block
    # subscriptions before exposing templates. Removed in PR-4.
    farm_config_template_enabled: bool = True
    # Decides a block's health from decision-tree output instead of NDVI
    # break points. See `app/shared/health_definition.py`.
    #
    # OFF by default, and that is the rollback: with the flag off the answer
    # is byte-for-byte the old NDVI rule, so turning it back is a config
    # change and not a redeploy. The evidence and the reason are computed
    # either way and reported either way — only which of the two answers
    # lands in the `health` field moves.
    #
    # Turning it ON changes what a farm sees, in two directions at once.
    # Blocks whose NDVI is naturally low — a wide-spaced orchard on desert
    # soil — stop reading Critical. Blocks nobody has swept, or that no tree
    # targets, start reading Unknown instead of Healthy. The second is the
    # one to warn a tenant about: it looks like a regression and it is the
    # truth arriving late.
    #
    # Retire it by deleting `app/shared/health.py` and this flag together.
    # The NDVI break points live in that module and nowhere else, and they
    # have to stay while the off-path can still be taken.
    health_definition_enabled: bool = False
    # Whether a tenant purge may skip the 30-day grace window via `force`.
    # Defaults True, which is exactly today's behaviour — `force` has always
    # been available to anyone holding platform.manage_tenants. It is a setting
    # now so a real production deployment can turn the escape hatch off without
    # a code change; dev and staging need it, because a test tenant that cannot
    # be removed for 30 days is a test tenant that never gets removed.
    purge_allow_immediate: bool = True
    keycloak_base_url: str = "https://keycloak.dev.agripulse.local"
    keycloak_realm: str = "agripulse"
    keycloak_admin_client_id: str = "agripulse-tenancy"
    keycloak_admin_client_secret: str = ""
    keycloak_admin_request_timeout_seconds: float = 10.0
    # Where Keycloak sends the user after the welcome email's
    # UPDATE_PASSWORD action succeeds. Empty string omits both params,
    # and KC then falls back to the account console of whatever client
    # the action token names -- which is why an invited owner used to
    # land on a Keycloak page and had to open the app by hand.
    #
    # `redirect_uri` is only honoured when it matches a registered
    # redirect URI of `keycloak_invite_client_id`, so the two settings
    # move together. `agripulse-api` is the realm's public SPA client
    # and already lists https://app.<envHost>/* (see
    # infra/helm/keycloak/files/agripulse-realm.json).
    keycloak_invite_redirect_url: str = ""
    keycloak_invite_client_id: str = "agripulse-api"
    # When False, the invite / welcome flow skips the SMTP-dependent
    # `execute-actions-email` step and instead sets a one-time temporary
    # password that is returned in the API response (the inviting admin
    # hands it off out of band). When True (default) we email the reset
    # link and only fall back to a temp password if the send fails. Set
    # False for environments with no SMTP configured so onboarding never
    # silently strands users without a credential.
    keycloak_smtp_enabled: bool = True

    # --- Platform-admin bootstrap (PR-Reorg6) -----------------------------
    # On cold start, if no PlatformAdmin exists in
    # `public.platform_role_assignments`, the lifespan creates one from
    # these env values. Idempotent â€” subsequent boots are no-ops once a
    # PlatformAdmin exists. Empty email skips the bootstrap entirely.
    platform_admin_email: str = ""
    platform_admin_full_name: str = "Platform Admin"

    # --- Observability ----------------------------------------------------
    otel_exporter_otlp_endpoint: str | None = None
    otel_service_name: str = "agripulse-api"
    otel_resource_attributes: str = "deployment.environment=dev"

    # --- Celery -----------------------------------------------------------
    celery_broker_url: str = "redis://localhost:6379/1"
    celery_result_backend: str = "redis://localhost:6379/2"

    # --- Object storage (S3-compatible) ----------------------------------
    s3_endpoint_url: str | None = "http://localhost:9000"
    s3_region: str = "us-east-1"
    s3_access_key_id: str = "agripulse"
    s3_secret_access_key: str = "agripulse-dev"
    s3_bucket_uploads: str = "agripulse-uploads"
    s3_path_style: bool = True
    s3_presign_expires_seconds: int = 900

    # --- Periodic jobs ---------------------------------------------------
    # Cross-schema FK consistency check for `public.farm_scopes` â†”
    # `tenant_<id>.farms`. Hourly is enough â€” orphans only happen when a
    # farm is hard-deleted, which is operationally rare.
    farm_scope_consistency_check_seconds: int = 3600

    # Phenology auto-advance sweep cadence. Daily is plenty — stage windows
    # are day-granular (calendar DOY / days-from-planting). Runs after the
    # weather-derive cadence so any future GDD-based stages see fresh data.
    phenology_advance_seconds: int = 86400

    # IH-6: cadence for the DB -> Keycloak reconciler that re-asserts each
    # user's enabled flag + tenant attributes from the DB (source of
    # truth). 15 min keeps the drift window at most one token-refresh
    # beyond the access-token lifespan.
    keycloak_reconcile_seconds: int = 900

    # Sweep cadence for the Beat task that walks active subscriptions and
    # enqueues `discover_scenes`. Production overrides via env. Hourly in
    # dev so a fresh subscription returns imagery within one Beat cycle.
    imagery_discover_active_subscriptions_seconds: int = 3600

    # --- Sentinel Hub ----------------------------------------------------
    # Empty-by-default so dev fails closed if no creds are wired:
    # SentinelHubProvider.__init__ raises SentinelHubNotConfiguredError
    # when client_id or client_secret is empty (PR-B). Local dev fills
    # these via infra/dev/.env (gitignored); cluster envs via the
    # ExternalSecret agripulse-sentinel-hub.
    sentinel_hub_client_id: str = ""
    sentinel_hub_client_secret: str = ""
    sentinel_hub_oauth_url: str = "https://services.sentinel-hub.com/oauth/token"
    sentinel_hub_catalog_url: str = "https://services.sentinel-hub.com/api/v1/catalog/1.0.0/search"
    sentinel_hub_process_url: str = "https://services.sentinel-hub.com/api/v1/process"

    # --- Microsoft Planetary Computer (Landsat C2 L2 thermal) ------------
    # Anonymous: the STAC search needs no auth at all, and the SAS token
    # endpoint issues a ~1h read token for the blob container without an
    # account. That's why there are no credential settings here — if PC
    # ever gates this, the same files are in AWS `s3://usgs-landsat/`
    # (requester-pays), which is a credentials change, not a rewrite.
    planetary_computer_stac_url: str = "https://planetarycomputer.microsoft.com/api/stac/v1"
    planetary_computer_sas_url: str = "https://planetarycomputer.microsoft.com/api/sas/v1/token"
    # Landsat C2 L2 is delivered on a 30 m grid (the thermal band is
    # 100 m native, resampled up by USGS). Keep the fetch on the native
    # grid — resampling to 10 m would fake precision we do not have.
    landsat_native_resolution_m: float = 30.0

    # --- Open-Meteo (weather provider) -----------------------------------
    # Free public endpoints; no auth required. Override via env if you
    # ever stand up the commercial / self-hosted variant.
    open_meteo_forecast_url: str = "https://api.open-meteo.com/v1/forecast"
    open_meteo_archive_url: str = "https://archive-api.open-meteo.com/v1/archive"

    # Default cadence applied when `weather_subscriptions.cadence_hours`
    # is NULL. 3h x 24h/day = 8 fetches/farm/day, comfortably under
    # Open-Meteo's free-tier 10k req/day cap even with hundreds of farms.
    weather_default_cadence_hours: int = 3

    # Default cadence applied when `imagery_aoi_subscriptions.cadence_hours`
    # or `imagery_farm_subscriptions.cadence_hours` is NULL. Sentinel-2
    # revisits every 2 to 5 days, so polling once a day finds every pass
    # without asking the provider for the same scene twice.
    #
    # The integration health views and the Queue tab's overdue scan both
    # need this number. Until now the scan carried its own literal 24 and
    # the weather half carried its own literal 3, so the Queue tab could
    # not follow a change made here.
    imagery_default_cadence_hours: int = 24

    # Hour counts the ingestion task asks the provider for per fetch.
    # 48h past covers two days of "observations" (Open-Meteo updates the
    # past hourly model output every cycle, so re-fetching past entries
    # corrects them); 120h forecast = 5 days, the agronomy sweet spot.
    weather_past_hours: int = 48
    weather_forecast_hours: int = 120

    # Sweep cadence for the Beat task that walks active subscriptions
    # and enqueues `weather.fetch_weather`. 15 min in dev so a fresh
    # subscription returns observations within one Beat cycle.
    weather_discover_active_subscriptions_seconds: int = 900

    # Cadence for `indices.recompute_baselines_sweep`. Weekly in
    # production; one hour in dev so a fresh tenant sees baselines
    # land within a Beat cycle of getting their first imagery scenes.
    indices_baseline_recompute_seconds: int = 3600

    # Cadence for `weather.recompute_baselines_sweep` — the farm-scoped
    # climatology baselines over `weather_index_daily` (Weather-Indices
    # PR-W3). Same rationale + default as the indices baseline sweep.
    weather_baseline_recompute_seconds: int = 3600

    # Cadence for `indices.refresh_index_caggs_sweep`. The daily/weekly
    # continuous aggregates have rolling refresh policies (3d / 21d), so a
    # historical backfill lands outside them and stays unmaterialized —
    # i.e. invisible to every reader. A full refresh measured ~2.5s per
    # tenant, so hourly is cheap and bounds "backfilled history is not
    # visible yet" to one cycle.
    indices_cagg_refresh_seconds: int = 3600

    # Cadence for `weather.compute_risk_daily_sweep` — the per-block disease/
    # pest risk scores over a trailing weather window (Weather-Indices PR-R2).
    # 86400 = once per day; pure accumulation math, light queue.
    weather_risk_compute_seconds: int = 86400

    # Cadence for `alerts.evaluate_alerts_sweep`. Nightly in production;
    # 30 minutes in dev so a freshly-ingested scene flips into alerts
    # within one Beat cycle.
    alerts_evaluate_sweep_seconds: int = 1800

    # Cadence for `irrigation.generate_sweep`. Once per day suffices
    # in production (recommendations target a calendar day); hourly in
    # dev for fast iteration. The partial UNIQUE on schedules keeps
    # re-runs within the same day from duplicating.
    irrigation_generate_sweep_seconds: int = 3600

    # Cadence for `irrigation.water_balance_sweep`. Targets YESTERDAY, so
    # the interval governs how quickly a late irrigation log is reflected
    # rather than how fresh the reading is. Hourly keeps that responsive;
    # the upsert is idempotent on `(block_id, date)`.
    irrigation_water_balance_sweep_seconds: int = 3600

    # Cadence for `weather.compute_spi_sweep`. Daily: a 90-day rainfall
    # accumulation does not move meaningfully within a day, and the task
    # rescores the previous day rather than a partial one.
    weather_spi_sweep_seconds: int = 86400

    # How often Beat asks which tenants are due for a decision-tree sweep.
    # This is a tick, not a cadence: each tenant's own cadence is the
    # settings key `recommendations.sweep_cadence_hours` (4, 8, 24 or 168),
    # and the task enqueues only the tenants whose cadence has elapsed. The
    # tick has to be at least as frequent as the fastest cadence on offer,
    # so 3600 (hourly) covers the 4-hour choice with room to spare. See
    # public migration 0080.
    recommendations_evaluate_sweep_seconds: int = 3600

    # Cadence for `recommendations.prune_eval_runs`. Daily — the rows it
    # drops are already past the retention window below, so running it more
    # often only changes how promptly a day's worth of expiry is reclaimed.
    recommendations_eval_run_prune_seconds: int = 86400
    # How long decision-tree evaluation lineage is kept. Deleting a run
    # cascades to its traces (tenant migration 0062), so this one number
    # governs the whole table. 100 days spans a full season's worth of
    # "why did this fire back in March?" without letting ~5k rows/tenant/day
    # accumulate indefinitely.
    recommendations_eval_run_retention_days: int = 100

    # Per-cell grid observation retention (block_grid_aggregates). None =
    # compress-only, keep everything (the current deliberate policy — see
    # docs/proposals/grid-aggregates-retention.md). Set to a day count
    # (e.g. 730 for ~24 months) and run scripts/apply_grid_retention to
    # add a TimescaleDB retention policy that drops older chunks. Disabled
    # by default so no data is ever dropped without an explicit opt-in.
    grid_aggregates_retention_days: int | None = None

    # Cadence for `grid.detect_anomalies_sweep` — per-tenant spatial
    # anomaly detection over each active sub-block grid. Hourly by default
    # (same grain as the recommendations sweep); a fresh scene's per-cell
    # aggregates turn into a worst-cells alert within one Beat cycle.
    # Idempotent on the alerts partial UNIQUE (block_id, rule_code).
    grid_anomaly_detect_sweep_seconds: int = 3600

    # Cadence for `grid.settle_rezones_sweep` — step 2 of a rezone, which
    # hands history to the new geometry once the backfill has recomputed
    # it. Hourly: it is idempotent and cheap when there is nothing to
    # settle, and a rezone that finishes backfilling should not sit in a
    # two-geometry state for long.
    grid_settle_rezones_sweep_seconds: int = 3600

    # Cadence for `grid.cleanup_superseded_grids`. Daily — the rows it
    # drops are already governing nothing, and the retention delay below
    # is what actually decides when they go.
    grid_cleanup_superseded_seconds: int = 86400
    # How long a fully-replaced geometry's rows are kept. This is a
    # deliberate delay, not a performance knob: it keeps the previous
    # geometry recoverable after a rezone that turns out to be a mistake.
    grid_superseded_retention_days: int = 7

    # Cadence for `integrations_health.probe_providers` (PR-IH5). 5 min
    # is the proposal default for Open-Meteo; if Sentinel Hub probe
    # costs need throttling, raise it. Each probe is a single HTTP
    # round-trip per provider, so the cost grows linearly with the
    # provider catalog rather than tenant count.
    provider_probe_seconds: int = 300

    # How long a running ingestion attempt may sit before the Queue tab
    # calls it stuck rather than running. 30 minutes is longer than any
    # healthy fetch: the slowest imagery job on prod runs under 4 minutes.
    integration_health_stuck_minutes: int = 30

    # PR-IH11. Beat cadence for the consecutive-failure-streak watcher.
    # 10 min strikes a balance: alerting within a beat or two of the
    # third failure (so a 15-min weather cadence with 3 fails crosses
    # the threshold within ~45 min) while keeping the sweep cheap.
    integration_failure_check_seconds: int = 600

    # Streak length that triggers a single inbox alert. Three is
    # conservative: a one-off network blip + a noisy retry both
    # naturally clear without paging anyone; sustained breakage
    # (3 strikes) is worth a notification. Per-tenant override via
    # `platform_defaults` is a future follow-up.
    integration_failure_streak_threshold: int = 3

    # --- Platform alert sweep (stop-gap operator observability) ----------
    # `platform_alerts.sweep` walks every active tenant and writes into
    # `public.platform_alerts`. 10 min matches the streak watcher: these
    # are hours-scale problems, so a tighter cadence buys nothing and the
    # sweep is linear in tenant count.
    platform_alert_sweep_seconds: int = 600

    # Staleness ceilings, in hours, per stream. A stream older than its
    # warning ceiling opens a `warning`; older than its critical ceiling
    # escalates the same row to `critical`.
    #
    # These are revisit-aware, not arbitrary. Weather polls on a 24h
    # cadence, so 26h is one missed poll plus slack. Sentinel-2 over a
    # single tile is covered by one relative orbit, which in the worst
    # case is a 5-day gap between usable passes -- 6 days is the first
    # age that cannot be explained by the satellite. Landsat 8 + 9
    # interleave to about 8 days over one path, so thermal needs roughly
    # double the optical ceiling before silence means anything.
    #
    # Set them lower and the page fills with alerts for farms that are
    # merely between passes, which is exactly how an alert list becomes
    # something operators stop reading.
    platform_alert_weather_warn_hours: int = 26
    platform_alert_weather_crit_hours: int = 50
    platform_alert_optical_warn_hours: int = 144
    platform_alert_optical_crit_hours: int = 240
    platform_alert_thermal_warn_hours: int = 288
    platform_alert_thermal_crit_hours: int = 480

    # Peer-lag detector. A farm is "behind its peers" when another farm in
    # the same tenant ingested a scene for the same product and this farm
    # still has not, this many hours later.
    #
    # 26h is deliberate. Discovery runs on a 24h cadence whose phase is
    # whatever time of day the subscription last ran, so two farms on the
    # same tile can legitimately sit up to a full day apart -- that is a
    # phase offset, not a fault. Anything past 26h is no longer explained
    # by the cadence.
    # A subscription created less than this many hours ago is not yet
    # reported as silent or as lagging its peers. One daily discovery
    # poll plus slack: below it, "never succeeded" only means "has not
    # run yet". Enabling thermal on a farm used to open a critical
    # alert on the sweep that ran one minute later.
    platform_alert_new_subscription_grace_hours: int = 26
    platform_alert_peer_lag_hours: int = 26

    # An imagery job still in a non-terminal state after this long has
    # stopped, not slowed. Production had one sitting in `running` for
    # eleven days; nothing flagged it, because a job that never finishes
    # also never fails.
    platform_alert_stuck_job_hours: int = 6

    # A farm gridded this recently is left alone, because the backfill the
    # apply fired is still running and its cells are legitimately empty.
    # Past it, empty cells mean the backfill found nothing to replay. Six
    # hours is well beyond the queue latency and well short of a working
    # day, so an operator hears about it the same morning.
    platform_alert_grid_backfill_grace_hours: int = 6

    # A `task_error` alert has no sweep to re-detect it -- it is written by
    # a Celery failure signal, so absence of news is the only recovery
    # signal available. Auto-resolve after this long with no new failure.
    # 6h spans several runs of every scheduled task we have.
    platform_alert_task_quiet_hours: int = 6

    # --- Platform alert email --------------------------------------------
    # Who gets the mail is a per-admin checkbox on
    # `public.platform_role_assignments.receives_alert_emails`, not a
    # setting. This switch exists so an environment can turn the whole
    # channel off without editing anyone's record - useful in dev, where
    # SMTP points at MailHog and the alert list is mostly noise.
    platform_alert_email_enabled: bool = True
    # One digest per sweep, capped. A tenant migration that breaks every
    # farm at once can produce hundreds of findings; a mail listing all of
    # them is unreadable and would very likely be rejected on size. The
    # ones past the cap are still marked as notified, and the mail says how
    # many were left out - repeating them in the next digest would mean a
    # mail every 10 minutes for as long as the problem lasted.
    platform_alert_email_max_items: int = 25

    # --- Imagery thresholds ----------------------------------------------
    # ARCHITECTURE.md Â§ 9: 60% for visualization, 20% for index aggregation.
    # Per-tenant overrides live on `imagery_aoi_subscriptions.cloud_cover_max_pct`
    # (NULL = use these defaults) â€” applied by service code in PR-B/PR-C.
    imagery_cloud_cover_visualization_max_pct: int = 60
    imagery_cloud_cover_aggregation_max_pct: int = 20
    # Discovery re-scans `[last_successful_ingest_at - lookback, now]` on every
    # poll. The watermark is the sensing time of the newest scene the
    # subscription holds, and the catalogue `from` filter is sensing time too,
    # so the two are the same clock. A scene sensed before that one but
    # published to the catalogue later would still fall behind the watermark
    # and be skipped forever. The lookback re-covers that publication-latency
    # gap;
    # `upsert_pending_ingestion_job` is idempotent on (subscription_id,
    # scene_id), so the overlap costs one cheap catalogue search and no
    # re-acquisition. 48h comfortably covers a 24h cadence + L2A latency and
    # tolerates one missed poll.
    imagery_discovery_lookback_hours: int = 48

    # Hour of day (UTC) a daily subscription becomes due, on top of the plain
    # "last attempt older than cadence" rule.
    #
    # Without it, a 24h cadence is anchored wherever the previous attempt
    # happened to land and stays there. Measured on prod 2026-08-20: the
    # Agrosina farm subscription last polled at 03:23 UTC, while that day's
    # Sentinel-2 L2A scene was published at 12:30 UTC. The poll ran nine hours
    # before the scene existed, so the newest reading in the product was three
    # days old while a same-day scene sat in the catalogue.
    #
    # 20:00 UTC. The first value here was 14:00, chosen against Sentinel-2's
    # documented 3-6h L2A publication latency for EMEA longitudes (sensing
    # ~08:30 UTC over Egypt). Measured on prod 2026-08-25, that is not enough
    # margin: the Mango Republic pass was sensed at 08:41 UTC and processed at
    # 13:51 UTC, but was still absent from the Copernicus catalogue when the
    # 14:32 UTC poll searched it. The same search from a worker pod at 22:21
    # UTC returned it. The product therefore served 20 August imagery for a
    # whole extra day with a 25 August scene sitting in the catalogue.
    #
    # 20:00 UTC leaves 11.5h after sensing, and 6h after the latest processing
    # time seen on this farm. It is late evening in EMEA, so the scene is in
    # the product before the next working morning.
    #
    # It is a single global hour, so a fleet spread over many longitudes wants
    # either a later value or a per-subscription column; set it to None to
    # switch the rule off and keep pure cadence behaviour.
    imagery_discovery_anchor_hour_utc: int | None = 20

    # Cold-start floor: how far back a *fresh* subscription's discovery reaches
    # when it has no `last_successful_ingest_at` watermark yet. Normal daily
    # discovery is watermark-driven, so this only bounds the very first poll.
    # The one-shot historical backfill task (`imagery.backfill_scenes`)
    # overrides the discovery window explicitly and ignores this floor.
    imagery_backfill_floor_days: int = 90

    # --- Stuck-job reaper -------------------------------------------------
    # `imagery.reap_stuck_jobs` returns jobs left in a non-terminal state to
    # `pending` and dispatches them again. A worker killed between
    # `mark_running` and the terminal write leaves a row nothing else can
    # reach, so without this the scene is lost for that block for good.
    #
    # This matches `platform_alert_stuck_job_hours` on purpose. The alert and
    # the recovery should agree on what "stuck" means: if they differ, the
    # page shows a problem that is already being fixed, or the fix runs on
    # rows the page calls healthy.
    imagery_stuck_job_reap_hours: int = 6

    # A `pending` job is waiting in the queue, not stuck, and a large
    # backfill queues hundreds of them behind a few heavy workers. Measured
    # from `requested_at`, 6 hours failed the tail of a two-year backfill:
    # 301 of 490 jobs on 2026-09-30, none of which had started. So a
    # pending job gets its own, longer limit. It still exists because a
    # message lost by the broker leaves a pending row nothing re-sends.
    imagery_stuck_pending_reap_hours: int = 72

    # How many times the reaper may reset one job before it gives up and
    # marks it `failed` with `error_code = 'stuck_no_progress'`. Without a
    # cap, a job that can never succeed is reset every sweep for ever. Three
    # attempts covers a worker restart and a redeploy landing on the same job.
    imagery_stuck_job_max_attempts: int = 3

    # Cadence for `imagery.reap_stuck_jobs`. 10 minutes matches
    # `platform_alert_sweep_seconds`, so a reaped job clears its alert on the
    # next sweep rather than a cycle later.
    imagery_reap_stuck_jobs_seconds: int = 600

    # `weather.reap_stale_attempts`. A weather fetch is one provider call
    # per farm on a cadence, so six hours is far longer than any live
    # attempt and short enough that the health page self-corrects the
    # same day. Matches the imagery reaper's window on purpose.
    weather_stale_attempt_reap_hours: int = 6
    weather_reap_stale_attempts_seconds: int = 600

    # Native ground sample distance (metres) requested from the provider's
    # Process API per scene. The fetch payload previously omitted output
    # resolution, so Sentinel Hub defaulted to a fixed 256x256 grid — every
    # AOI was resampled regardless of true size, inflating pixel counts
    # 25-55x and biasing the mean on smaller / non-square blocks by up to
    # ~0.03 NDVI (see docs/reports/index-accuracy-agrosina-2026-06-20.md).
    # Pinning resx/resy to the product's native GSD makes aggregates match
    # the provider's own server-side computation. 10 m = Sentinel-2 L2A.
    imagery_native_resolution_m: float = 10.0

    # Apply the Sentinel-2 SCL scene-classification mask before aggregating:
    # cloud / shadow / cirrus / snow / saturated pixels become NaN, so they
    # drop out of `valid_pixel_count` and `valid_pixel_pct` reflects the real
    # clear-pixel fraction (the cloud-cover gate then has teeth). Requires the
    # provider to fetch one extra band (SCL) into the raw COG. Off → legacy
    # behaviour: no mask, every in-AOI pixel counts as valid. Raw COGs written
    # before this flag (no SCL band) are read unmasked regardless.
    imagery_cloud_mask_enabled: bool = True

    # --- Tile server -----------------------------------------------------
    # Served to the frontend via GET /api/v1/config in PR-C so the SPA
    # never hard-codes the URL. Local dev: TiTiler on host port 8001.
    tile_server_base_url: str = "http://localhost:8001"

    # --- SMTP (notifications email channel, PR-S4-D) ---------------------
    # Local dev: MailHog from infra/dev/compose.yaml on localhost:1025
    # (no auth, no TLS). Cluster envs override via ExternalSecret.
    smtp_host: str = "localhost"
    smtp_port: int = 1025
    smtp_username: str = ""
    smtp_password: str = ""
    smtp_starttls: bool = False
    smtp_from: str = "AgriPulse <noreply@agripulse.local>"
    smtp_timeout_seconds: float = 10.0

    # Origin the web app is served from. Notification links are built
    # relative (`/action-center/...`) because the in-app bell hands them
    # straight to react-router's `navigate()`, which treats an absolute
    # URL as a path and produces `/https://...`. An email has no origin to
    # resolve a relative path against, so the email channel prefixes this.
    # Trailing slashes are stripped when the link is built.
    app_base_url: str = "http://localhost:5173"

    # The API's own public origin, for URLs a client opens without the API
    # client: crop images in an <img> tag (`/api/v1/public/crop-images/...`).
    # Not the app origin: `app.<host>/api/*` serves the SPA's index.html.
    api_public_base_url: str = "http://localhost:8000"

    # --- AgriPulse Investor app (Android) --------------------------------
    # A direct APK does not update itself, so the app asks for these at
    # start. Below the minimum it shows "Update required"; the link is where
    # the APK is downloaded. Empty link: no download place chosen yet.
    # 0.2.0 (investor app v2) adds Activities and Harvest; 0.1.0 still works
    # against this api, so the minimum stays until a download place exists.
    investor_app_min_version: str = "0.1.0"
    investor_app_latest_version: str = "0.2.0"
    investor_app_download_url: str = ""

    # --- FCM (notifications push channel, scout app S2) ------------------
    # Off by default so a dev environment without Firebase credentials records
    # `skipped` dispatch rows rather than failing every send. Cluster envs
    # override via ExternalSecret.
    fcm_enabled: bool = False
    fcm_project_id: str = ""
    # Path to the Firebase service-account JSON. Preferred: the app mints and
    # refreshes its own bearer, because FCM v1 tokens expire after an hour.
    fcm_service_account_file: str = ""
    # The same credential inline, for deployments that inject secrets as env
    # vars rather than mounted files. Hetzner seeds plain Secrets consumed via
    # `envFrom` and the charts mount no secret volumes, so requiring a path
    # would mean adding a volume to every chart that sends push.
    fcm_service_account_json: str = ""
    # Escape hatch for a one-off manual test: a hand-minted bearer. Wins over
    # the service account when set, and stops working an hour later.
    fcm_access_token: str = ""
    fcm_timeout_seconds: float = 10.0

    # --- Webhook channel (PR-S4-E) ---------------------------------------
    # Per-tenant ``webhook_endpoint_url`` is the receiver URL; the HMAC
    # secret in production resolves through KMS (the per-tenant
    # ``webhook_signing_secret_kms_key`` row), but dev has no KMS â€” so
    # ``webhook_dev_secret`` is the fallback when no KMS key is wired.
    # Empty string disables the dev fallback (failed signature).
    webhook_dev_secret: str = "dev-only-not-for-prod"
    webhook_timeout_seconds: float = 5.0

    # --- Notification sink (simulation harness) ---------------------------
    # Tenants whose slug starts with this prefix have every outbound
    # notification suppressed: email, push and webhook are recorded as
    # dispatched-but-suppressed and nothing leaves the system. The simulation
    # harness runs a throwaway tenant on production beside real customers, so
    # this must stay per-tenant — a process-wide switch would silence theirs.
    # Empty (the default) disables suppression entirely, which is correct for
    # every environment that does not host simulation runs.
    notification_sink_tenant_prefix: str = ""

    # --- Demo history replay ----------------------------------------------
    # Only a tenant whose schema starts with this prefix may be replayed
    # under a moved clock. Empty, the default, means no tenant qualifies and
    # `demo_history.runner.replay` refuses to start. Production runs on the
    # default. The build environment that produces the demo snapshot is the
    # one place this is set.
    demo_history_build_schema_prefix: str = ""

    # --- Self-serve trial -------------------------------------------------
    # Every number here is configuration on purpose. A price, a cap or a
    # trial length compiled into the image cannot be changed without a
    # release, and the roadmap gate says grepping the image for one must
    # find nothing.
    #
    # Where the visitor is sent. The verification link and the status page
    # live on the marketing site; the set-password link goes to the app.
    trial_marketing_base_url: str = "http://localhost:4321"
    trial_app_base_url: str = "http://localhost:5173"
    #: The API's own public origin. The verification link points here, not
    #: at the SPA host — `app.agripulse.cloud/api/*` serves the SPA, so a
    #: link built from the app URL would return HTML and verify nothing.
    trial_api_base_url: str = "http://localhost:8000"
    #: Days from provisioning to read-only.
    trial_length_days: int = 30
    #: Hours a verification link stays usable.
    trial_verification_ttl_hours: int = 48
    #: Entitlement caps written onto the trial term at provisioning.
    trial_max_area_feddan: int = 100
    trial_max_farms: int = 2
    trial_max_seats: int = 5
    #: Approval caps. Approve is refused past these unless an admin
    #: overrides with a reason, which is audited.
    trial_approvals_per_day: int = 3
    trial_approvals_per_week: int = 10
    #: Public-endpoint rate limits. Signups, not tenants — these protect
    #: the queue and the mail sender, not the database.
    #: How often the chase sweep runs. Hourly: the mail it sends is keyed
    #: on a 24-hour wait, so the sweep only needs to be finer than that.
    trial_chase_sweep_seconds: int = 3600
    trial_signups_per_ip_per_hour: int = 5
    trial_signups_per_domain_per_day: int = 3
    #: Cloudflare Turnstile. Empty secret disables the check, which is what
    #: a dev stack and the test suite run with. A cluster env must set it.
    turnstile_secret_key: str = ""
    turnstile_verify_url: str = "https://challenges.cloudflare.com/turnstile/v0/siteverify"
    turnstile_timeout_seconds: float = 5.0
    #: Domains that never reach the queue. Comma-separated in the env var.
    trial_disposable_domains: list[str] = Field(
        default_factory=lambda: [
            "mailinator.com",
            "10minutemail.com",
            "guerrillamail.com",
            "yopmail.com",
            "tempmail.com",
            "trashmail.com",
            "sharklasers.com",
            "getnada.com",
            "dispostable.com",
            "maildrop.cc",
        ]
    )

    @field_validator("trial_disposable_domains", mode="before")
    @classmethod
    def _split_domains(cls, value: object) -> list[str] | object:
        if isinstance(value, str):
            return [d.strip().lower() for d in value.split(",") if d.strip()]
        return value

    # --- Product telemetry (TEL-2) ----------------------------------------
    # Server-side half of the kill switch; the client half is
    # VITE_TELEMETRY_ENABLED. Either off => nothing is collected and the app is
    # unaffected. The endpoint still answers 202 when disabled so a client
    # running ahead of a rollback does not start logging errors.
    telemetry_ingest_enabled: bool = True

    # --- CORS -------------------------------------------------------------
    cors_allowed_origins: list[str] = Field(default_factory=list)

    @field_validator("cors_allowed_origins", mode="before")
    @classmethod
    def _split_csv(cls, value: object) -> list[str] | object:
        """Allow CORS_ALLOWED_ORIGINS to be passed as a comma-separated string."""
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return value

    @model_validator(mode="after")
    def _inject_database_password(self) -> Settings:
        """Splice `database_password` into the DSNs if they carry no
        password of their own. Lets k8s deployments keep the secret out
        of the URL env var (URLs leak into logs and tracebacks).
        Operates on the URL string because PostgresDsn is a multi-host
        URL in pydantic v2 and `.password` lives per-host, not top-level.
        """
        if not self.database_password:
            return self
        from urllib.parse import quote

        pw = quote(self.database_password, safe="")
        for attr in ("database_url", "database_sync_url"):
            raw = str(getattr(self, attr))
            scheme, _, rest = raw.partition("://")
            if not rest:
                continue
            authority, slash, path = rest.partition("/")
            # `user@host` => splice password as `user:pw@host`. Skip if
            # an `:password@` is already present so explicit URLs win.
            userinfo, at, hostport = authority.partition("@")
            if not at or ":" in userinfo:
                continue
            new_url = f"{scheme}://{userinfo}:{pw}@{hostport}"
            if slash:
                new_url += "/" + path
            object.__setattr__(self, attr, PostgresDsn(new_url))
        return self


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return the singleton Settings instance.

    The lru_cache means env-var changes mid-process require a manual
    `get_settings.cache_clear()` â€” used in tests.
    """
    return Settings()
