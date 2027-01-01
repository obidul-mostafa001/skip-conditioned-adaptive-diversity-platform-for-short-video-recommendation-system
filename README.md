# Drift | Phase 18.2

Use the full archive for local playback. Source-only users must restore the matching Phase 18.1 MP4 and JPEG files into backend/starter before installation. Catalog.html is only the legacy offline viewer in the full archive. The app starts at /feed.

## Run locally

Use Python 3.12, Node 22 and FFmpeg with ffprobe. Run the following in Bash from the project folder.

    cd backend
    python -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    export JWT_SECRET_KEY="$(python -c 'import secrets;print(secrets.token_hex(32))')"
    python -m alembic upgrade head
    python -m app.starter
    python -m uvicorn app.main:app --port 8000

In another terminal from the same root run

    cd frontend
    npm ci
    npm run dev

Open http://localhost:5173/catalog to browse. Sign up locally for /feed and /research. Use a private JWT_SECRET_KEY, explicit CORS_ORIGINS, a dedicated DATABASE_URL, SEED_DEMO=false, persistent MEDIA_ROOT, public MEDIA_BASE ending in /media, and frontend VITE_API_BASE_URL for deployment. Keep backend/starter with the service for attribution. Store media separately from Git when deploying. No hosting or accounts are provided.

The installer checks category quotas, source identities, hashes and database separation. Running it twice reuses the same assets. New defaults live181.db and media181 leave earlier data intact. Users and past events are not migrated. When integrating into an existing repository replace the old starter folder instead of merging media folders. The old 38 excerpts are not counted.

## Scope and checks

Categories are primary labels based on Commons searches, file categories and visual screening. Tags 11 to 20 are local metadata. They are not Kwai26 labels. No ranking coefficients, scoring functions, evaluation data or windows were changed. Catalog balance is independent of feed ranking. With no observed histories or incomplete provider flags the live results remain marked preview. Catalog previews are separate from consumption in the authenticated feed.

Run the following from backend with the virtual environment active.

    python -m pytest -q checks
    python -m checks.smoke_live
    python -m checks.audit_catalog

The smoke command uses a temporary DB, installs twice, checks catalog counts, search, media range requests and posters, records synthetic playback and checks the comparison endpoint. The audit checks hashes, identity, decoding and perceptual distance. The three-frame fingerprint concatenates horizontal brightness comparisons in 9 by 8 grayscale frames from roughly 20%, 50% and 80% of each excerpt. Clips within 11 bits of a retained one are dropped. This screen can miss edits or different shots of the same event. The frontend build command is npm run build.

## Credits and reuse

See Phase18.1-Credits.csv or backend/starter/index.json for creator credits, original file pages, license links, offsets, durations and identifiers. Each silent excerpt and its JPEG poster use the indicated terms of its source, including ShareAlike where applicable. CC0 material retains the CC0 dedication. Excerpts were shortened where applicable, muted, sampled at 20 frames per second, resized or transcoded to H.264. Posters were extracted from the resulting clips. No soundtrack is distributed. No contributor endorsement is implied.

Evidence in sourcing/commons-evidence.json is based on Wikimedia Commons file metadata. No independent legal assessment of authorship, personality rights, trademarks or commercial clearance is included. Review the original pages before public redistribution. Preserve the attribution and license notices when sharing. See https://commons.wikimedia.org/wiki/Commons:Reusing_content_outside_Wikimedia and individual Creative Commons links. Media terms apply individually.

## Phase 18.2 deployment

Keep the JWT secret stable between restarts and outside Git. Back up any existing database before running Alembic. A Phase 18.1 database managed by Alembic can upgrade to 0004_library. If an old DB has no migration history, use a fresh database for this build. The account library stores creator names as supplied by the catalog. Two contributors with identical display names share a follow filter. Like records a historical like in For you. Removing it changes the library without rewriting event history. Dislike, save, follow and interests are stored outside the scoring tables. Swipe up sends Next. Skip explicitly flags a skip. Terminal updates use an idempotency key. Closing the page mid-play does not finalize the event.

For optional S3-compatible storage, run from backend with the media pack and virtual environment. Install boto3 separately with python -m pip install boto3. Use a dedicated bucket or namespace, AWS credential chain, S3_BUCKET, optional S3_ENDPOINT, and MEDIA_BASE set to the HTTPS CDN URL ending in /media. Configure CDN read access, GET/HEAD, byte ranges, and the frontend origin. Keep bucket write access private. Run python -m app.cloud for the offline checksum check. Only after reviewing rights and storage costs, python -m app.cloud --apply uploads or replaces 2,000 digest-named objects under media/ and checks a byte range on each public URL. A failed check may leave partial uploads. Rerun after fixing the endpoint. Run python -m app.starter with that MEDIA_BASE to update catalog URLs, then restart the backend. Keep index.json for attribution. The installer still needs local assets and copies them into MEDIA_ROOT by default. No cloud resources were provisioned. The upload integration was tested with simulated storage.

The local browser checks used temporary accounts. The website loads up to 1,000 catalog entries in two requests. This design targets this fixed pack. No production load test or physical-device certification was performed. Media credits apply to both posters and clips. Do not commit secrets, archives, database files, or media binaries.
