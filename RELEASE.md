> Phase 18.4.1 • For Supabase use Supabase-18.4.1-BN.md. It replaces the earlier cloud instructions below.

# Drift 18.3 release runbook

Status is staging only. Existing production URL is https://skip-conditioned-adaptive-diversity.vercel.app/. No external account was modified. The frontend uses Vercel with root frontend. The API needs a separate FastAPI service. The full archive includes local media. Commit only the source archive contents on a separate branch after reviewing your diff.

## Preflight

1. Review per-file credits, share-alike obligations, author and depicted-person rights before redistribution. Each muted portrait variant inherits its canonical source, author and license. Match the key in backend/starter/portrait.json to digest in index.json or Phase18.1-Credits.csv for the time offset and complete attribution. Each variant is a different encoding of the same excerpt. Review privacy, retention, erasure and study consent before enrolling any participant. The history toggle covers personalization and activity analytics only.
2. Keep credentials outside Git. Create a dedicated S3-compatible bucket and an HTTPS CDN with public read access to media/ only. Enable byte ranges and allow the Vercel origin for GET and HEAD. Preserve MIME types. Never give bucket write access to the frontend.
3. From the full backend directory with the virtual environment active install boto3 separately. Set S3_BUCKET and MEDIA_BASE (https://your-cdn-host/media), optional S3_ENDPOINT and a scoped AWS credential chain. Run python -m app.cloud for offline checks. After approving rights and costs, python -m app.cloud --apply writes content-addressed objects and verifies the first hundred bytes with HTTP 206 through the CDN. It prints CDN_RECEIPT only after all checks succeed. Partial uploads may remain on error. The receipt links the manifest to that endpoint. It does not monitor availability. Never use a rehearsal receipt.
4. Create a dedicated PostgreSQL database with encrypted connections and backups. Check migration history before reusing any database. Use postgresql+psycopg2:// and URL-encode password characters. Prefer sslmode=verify-full with provider CA. Keep live, development and rehearsal DBs isolated.
5. Use backend as Docker build context. Configure the API host's secret manager with PRODUCTION=true, SEED_DEMO=false, DATABASE_URL, MEDIA_BASE, CDN_RECEIPT, JWT_SECRET_KEY (generate with python -c 'import secrets; print(secrets.token_urlsafe(64))'), ACCESS_TOKEN_EXPIRE_MINUTES=60 and CORS_ORIGINS=https://skip-conditioned-adaptive-diversity.vercel.app. Add a specific preview origin for staging if needed. Set ADMIN_USER_ID only after confirming ownership of an existing operator account. Leave unset to disable access. No S3 keys are needed at runtime.
6. Start a single instance for migrations and catalog initialization. The container checks configuration before running Alembic and installing URL metadata. Serialize deployments. Set a trusted reverse proxy, enforce request size and distributed rate limits and configure forwarded IP trust only for that proxy. The app's limit of 12 login or signup attempts per minute per visible IP is per process. Check /ready for 1000 assets and /health for the algorithm version. Confirm /api/ops rejects anonymous requests and /admin shows aggregates only for the configured operator.
7. On Vercel set frontend as root, npm ci as install command, npm run build as build command, dist as output. Set VITE_API_BASE_URL to the HTTPS API origin without /api in preview and production. Deploy to preview first. Check signup, consent, portrait fallback, CDN 206, logout, revocation, history and /research from the preview site before promoting. Never place secrets in VITE variables.
8. Monitor HTTP errors, buffering, database saturation, missing labels and latency. Revert frontend deployment and API image together on failure. Preserve old immutable assets. Restore backups to a separate database for investigation. Do not downgrade a live database blindly.

## Verification

Run from backend with Python 3.12, FFmpeg and ffprobe and the full pack.

    python -m pytest -q checks
    python -m checks.smoke_live
    python -m checks.audit_catalog
    python -m app.cloud

For python -m checks.load183 use a disposable loopback PostgreSQL instance, a newly migrated DB with only starter content and no users, DISPOSABLE_DB=yes and PRODUCTION=false. It creates eight synthetic accounts and synthetic rows in that disposable instance. Use python -m checks.release_smoke on a different newly migrated empty instance with the same restrictions. It simulates storage. checks.transport only exercises a loopback HTTP server at port 8183 with local /media delivery. Never run fixtures against live services. Results in verification/ describe local workloads and omit CDN and mobile networks.

## Limits

Session storage is accessible to same-origin JavaScript. Tokens expire and logout clears the tab. Server-side token revocation and account recovery are not implemented. Review dependencies and edge settings before public traffic. Missing feedback remains marked preview. No provider flags are inferred from likes or watch duration. Preloading is best-effort and the next live recommendation can change after feedback. Portrait fallback can reduce visual detail. Landscape clips open in fit mode. The fixed catalog client loads two pages of metadata and needs pagination redesign before growing beyond 1000 clips. Use REQUIRE_CONSENT=true in local servers for API enforcement. Production always requires consent.

## Local release evidence

- The base 1,000 clips and 1,000 posters passed checksum checks. 98 portrait candidates yielded 81 accepted H.264 additional encodes, including 18 at least 720 by 1280 pixels. Alternatives passed full decoding, duration matching within 1 ms, portrait orientation and a 4 MB file cap. The other 17 were excluded. The viewer still has exactly 1,000 unique items. The offline viewer only uses the baseline encodes.
- The frontend production build and 19 backend checks passed, with a deprecation warning. Chromium at 390 by 844 verified portrait playback, onboarding, consent, pause, skip, reranking and the operator page against a local SQLite database.
- PostgreSQL 17.12 passed initial migrations, cold start, duplicate event retries and access restrictions. Eight concurrent accounts produced exactly 32 synthetic skip events. A separate local HTTP run used 12 clients and 144 requests. See verification/*.json. Timings are local measurements, not an SLA.
- The production-mode application rehearsal exercised two installations in an empty loopback PostgreSQL database using a simulated CDN and simulated configuration. Docker image execution, actual cloud uploads, Vercel promotion, production traffic and real participant collection remain outstanding.
- Ranking and service source files match Phase 18.2 byte for byte. No research test split was accessed and no tuning was performed.
