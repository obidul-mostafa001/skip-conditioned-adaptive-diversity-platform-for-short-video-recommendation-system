# Phase 17 | Recommendation engine

Based on the application source at 170d4bc7e33da4965ce2c1647a755b4920720b93. This is a standalone application snapshot. It omits legacy tests, scripts, environment files, research data, artifacts and dependencies. The patch is an alternative for the original repository. Apply it from its root on a clean branch with git apply --check Phase17.patch and then git apply Phase17.patch. Legacy callers of the removed modules or old mode names require migration.

## Local launch

Use Python 3.12 and Node 22. In a terminal from the extracted folder run the following in Bash.

    cd backend
    python -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    export JWT_SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
    python -m pytest -q checks
    python -m alembic upgrade head
    python -m uvicorn app.main:app --port 8000

In another terminal from the extracted folder run the following.

    cd frontend
    npm ci
    npm run build
    npm run dev

Open http://localhost:5173 and register locally. Play part of a clip and select Next. Open /research to inspect a fresh shared snapshot. Change K or select a row to inspect the ranked items. The validation panel remains static. Refresh creates a new comparison. The feed and dashboard issue separate requests, so intervening plays can change the pool.

## Implemented scope

1. Binary viewer-set cosine summed across distinct watched items.
2. Up to 500 unseen observed items by log count plus log one plus smoothed engagement. Both flags count. The prior weight is five events.
3. Hybrid adds half the smoothed log ratio of personal and global tag shares.
4. Pool-local min–max normalization maps a constant vector to zero.
5. Base uses 75% normalized cosine and 25% normalized hybrid.
6. Positive plays only. Include every tie at the fifth latest timestamp. Q is mean clipped unwatched fraction. H is matching pair share with singleton H equal to one.
7. QH uses min(0.999, 1.09 Q H). No coefficient overrides.
8. Greedy selection charges g/(1-g) once per repeated tag at each position. Ties use descending observed count and lexical video ID.
9. Seven arms share one pool and score vector per comparison. Default depth ten with prefixes at five and twenty available in the inspector.
10. Synthetic checks plus a separate static DSAT development-validation summary at /api/researcher/validation-summary. No dataset evaluation, parameter search or new statistical claim.

## Data and release boundaries

Snapshot defaults to strict input checks. Live requests explicitly allow a labelled preview. Without complete flags the engagement term is omitted globally. With incomplete inputs the preview can admit unobserved catalog items with a count floor of one for log scoring. Missing tag support yields neutral affinity. Empty history gives Q=H=0. Seen IDs never re-enter. The seeded 26 IDs share eight URLs, so different IDs can replay the same media. Demo categories and durations are proxies.

For real ingestion set SEED_DEMO=false before initializing an empty database. Use a separate clean catalog with verified durations, stable video IDs and primary tags. Write one interaction_feedback row per retained play from a trusted source with interaction_id, effective_view_flag and long_view_flag. The browser cannot supply these flags. New unlabelled plays return the service to preview. Keep at least 500 observed unseen items per user. Live history changes continuously. Never use this endpoint as a temporal evaluation or upload held-out records. Strict scoring assumes the caller already isolated an eligible training snapshot.

For existing installations back up the database and check migration state first. Alembic-managed 0001_initial installations can upgrade to 0002_feedback. Startup also creates missing tables for create_all installations. Avoid applying 0001 to populated unstamped databases. Configure a private JWT_SECRET_KEY, DATABASE_URL, CORS_ORIGINS and VITE_API_BASE_URL. Release both services together. Retire legacy benchmark routes and artifacts. Current requests scan live events and rebuild global statistics. Materialize and version shared statistics before large-scale deployment. No production, browser playback or load verification was performed.
