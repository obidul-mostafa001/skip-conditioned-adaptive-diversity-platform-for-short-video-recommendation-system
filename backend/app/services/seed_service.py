"""
Demonstration Video Catalog Seeder.

IMPORTANT RESEARCH INTEGRITY NOTE:
The Kwai26 dataset (`kwai26_100k.csv`) contains anonymized numeric `photo_id`s and NO playable
video URLs. Therefore, this module seeds a separate, legally open/public sample video catalog
for live demonstration purposes. Category IDs mirror the top Kwai26 `mmu_primary_tag_id` values
so researchers can inspect category-overlap penalties transparently.
"""

from typing import Dict, List
from sqlalchemy.orm import Session
from app.models.video import Video

# Publicly accessible open/CC sample MP4 streams (Google Cloud Sample Videos / Blender Open Movies)
SAMPLE_URLS = [
    "https://storage.googleapis.com/gtv-videos-bucket/sample/ForBiggerBlazes.mp4",
    "https://storage.googleapis.com/gtv-videos-bucket/sample/ForBiggerEscapes.mp4",
    "https://storage.googleapis.com/gtv-videos-bucket/sample/ForBiggerFun.mp4",
    "https://storage.googleapis.com/gtv-videos-bucket/sample/ForBiggerJoyrides.mp4",
    "https://storage.googleapis.com/gtv-videos-bucket/sample/ForBiggerMeltdowns.mp4",
    "https://storage.googleapis.com/gtv-videos-bucket/sample/WeAreGoingOnBullrun.mp4",
    "https://storage.googleapis.com/gtv-videos-bucket/sample/SubaruOutbackOnStreetAndDirt.mp4",
    "https://storage.googleapis.com/gtv-videos-bucket/sample/VolkswagenGTIReview.mp4",
]

DEMO_CATEGORIES = [
    (381, "Tech & Gadgets"),
    (380, "Street Food & Cooking"),
    (403, "Travel & Landscapes"),
    (386, "Sports & Fitness"),
    (391, "Comedy & Skits"),
    (390, "Music & Performance"),
    (379, "Science & Education"),
    (392, "Automotive & Mobility"),
]

DEMO_VIDEOS: List[Dict] = [
    # Category 381 - Tech & Gadgets (4 videos)
    {"title": "Micro-Chip Fabrication in 15 Seconds", "creator": "@lab_silicon", "category_id": 381, "category_name": "Tech & Gadgets", "duration_ms": 15000, "popularity_count": 112, "url_idx": 0},
    {"title": "Mechanical Keyboard Sound Test", "creator": "@keycap_studio", "category_id": 381, "category_name": "Tech & Gadgets", "duration_ms": 15000, "popularity_count": 98, "url_idx": 1},
    {"title": "Minimal Desk Setup Breakdown", "creator": "@dev_workspace", "category_id": 381, "category_name": "Tech & Gadgets", "duration_ms": 60000, "popularity_count": 86, "url_idx": 2},
    {"title": "Edge AI Camera Latency Demo", "creator": "@vision_ml", "category_id": 381, "category_name": "Tech & Gadgets", "duration_ms": 15000, "popularity_count": 74, "url_idx": 3},

    # Category 380 - Street Food & Cooking (4 videos)
    {"title": "Crispy Samosa Fold Technique", "creator": "@dhaka_bites", "category_id": 380, "category_name": "Street Food & Cooking", "duration_ms": 15000, "popularity_count": 108, "url_idx": 4},
    {"title": "30-Second Espresso Extraction", "creator": "@roast_daily", "category_id": 380, "category_name": "Street Food & Cooking", "duration_ms": 15000, "popularity_count": 95, "url_idx": 0},
    {"title": "Wok-Fired Garlic Noodles", "creator": "@midnight_wok", "category_id": 380, "category_name": "Street Food & Cooking", "duration_ms": 15000, "popularity_count": 82, "url_idx": 1},
    {"title": "Artisan Sourdough Crumb Reveal", "creator": "@crust_craft", "category_id": 380, "category_name": "Street Food & Cooking", "duration_ms": 60000, "popularity_count": 69, "url_idx": 2},

    # Category 403 - Travel & Landscapes (3 videos)
    {"title": "Sunrise Over Kaptai Lake Hills", "creator": "@hill_trails", "category_id": 403, "category_name": "Travel & Landscapes", "duration_ms": 15000, "popularity_count": 103, "url_idx": 3},
    {"title": "Mountain Ridge Drone Flythrough", "creator": "@aerial_frame", "category_id": 403, "category_name": "Travel & Landscapes", "duration_ms": 15000, "popularity_count": 88, "url_idx": 4},
    {"title": "Coastal Highway Rain Timelapse", "creator": "@monsoon_lens", "category_id": 403, "category_name": "Travel & Landscapes", "duration_ms": 47000, "popularity_count": 76, "url_idx": 5},

    # Category 386 - Sports & Fitness (3 videos)
    {"title": "Explosive Sprint Start Mechanics", "creator": "@track_biomech", "category_id": 386, "category_name": "Sports & Fitness", "duration_ms": 15000, "popularity_count": 99, "url_idx": 0},
    {"title": "Calisthenics Core Progression", "creator": "@street_barz", "category_id": 386, "category_name": "Sports & Fitness", "duration_ms": 15000, "popularity_count": 84, "url_idx": 3},
    {"title": "Badminton Footwork Shadow Drill", "creator": "@court_pulse", "category_id": 386, "category_name": "Sports & Fitness", "duration_ms": 60000, "popularity_count": 72, "url_idx": 2},

    # Category 391 - Comedy & Skits (3 videos)
    {"title": "When Production Breaks on Friday", "creator": "@commit_chaos", "category_id": 391, "category_name": "Comedy & Skits", "duration_ms": 15000, "popularity_count": 96, "url_idx": 4},
    {"title": "Exam Night vs Semester Plans", "creator": "@campus_chronicles", "category_id": 391, "category_name": "Comedy & Skits", "duration_ms": 15000, "popularity_count": 80, "url_idx": 1},
    {"title": "Group Project Role Breakdown", "creator": "@cse_memes", "category_id": 391, "category_name": "Comedy & Skits", "duration_ms": 15000, "popularity_count": 66, "url_idx": 0},

    # Category 390 - Music & Performance (3 videos)
    {"title": "Acoustic Fingerstyle Loop Session", "creator": "@fret_notes", "category_id": 390, "category_name": "Music & Performance", "duration_ms": 15000, "popularity_count": 91, "url_idx": 1},
    {"title": "Lo-Fi Beat Made From Raindrops", "creator": "@synth_alley", "category_id": 390, "category_name": "Music & Performance", "duration_ms": 60000, "popularity_count": 78, "url_idx": 2},
    {"title": "Classical Tabla Rhythm Pattern", "creator": "@taal_studio", "category_id": 390, "category_name": "Music & Performance", "duration_ms": 15000, "popularity_count": 64, "url_idx": 3},

    # Category 379 - Science & Education (3 videos)
    {"title": "Visualizing Sigmoid Decision Curves", "creator": "@math_intuition", "category_id": 379, "category_name": "Science & Education", "duration_ms": 15000, "popularity_count": 89, "url_idx": 4},
    {"title": "How Laminar Flow Tricks the Eye", "creator": "@fluid_lab", "category_id": 379, "category_name": "Science & Education", "duration_ms": 47000, "popularity_count": 75, "url_idx": 5},
    {"title": "Why Short-Video Feeds Repeat Topics", "creator": "@recsys_explained", "category_id": 379, "category_name": "Science & Education", "duration_ms": 15000, "popularity_count": 68, "url_idx": 0},

    # Category 392 - Automotive & Mobility (3 videos)
    {"title": "Off-Road Suspension Articulation", "creator": "@trail_rig", "category_id": 392, "category_name": "Automotive & Mobility", "duration_ms": 59000, "popularity_count": 87, "url_idx": 6},
    {"title": "Hatchback Cornering Telemetry", "creator": "@apex_drive", "category_id": 392, "category_name": "Automotive & Mobility", "duration_ms": 59000, "popularity_count": 73, "url_idx": 7},
    {"title": "Electric Commuter Range Test", "creator": "@ev_metrics", "category_id": 392, "category_name": "Automotive & Mobility", "duration_ms": 47000, "popularity_count": 61, "url_idx": 5},
]


def seed_demo_videos(db: Session) -> int:
    """Insert demo videos if the catalog table is empty. Returns count inserted."""
    existing = db.query(Video).count()
    if existing > 0:
        return 0

    created = 0
    for idx, item in enumerate(DEMO_VIDEOS, start=1):
        video_url = SAMPLE_URLS[item["url_idx"] % len(SAMPLE_URLS)]
        # Clean SVG placeholder thumbnail data-safe URL or picsum seed
        thumbnail_url = f"https://picsum.photos/seed/demo_vid_{idx}/400/700"
        video = Video(
            title=item["title"],
            creator=item["creator"],
            category_id=item["category_id"],
            category_name=item["category_name"],
            video_url=video_url,
            thumbnail_url=thumbnail_url,
            duration_ms=item["duration_ms"],
            kwai_proxy_photo_id=f"DEMO_CAT_{item['category_id']}_{idx:03d}",
            popularity_count=item["popularity_count"],
            is_demo_asset=True,
        )
        db.add(video)
        created += 1

    db.commit()
    return created


def build_demo_cooccurrence_histories(videos: List[Video]) -> Dict[int, List[int]]:
    """
    Construct deterministic synthetic seed sessions over the demo catalog so item-to-item CF
    produces authentic, non-zero co-occurrence scores during live demonstration (combining strong
    intra-category co-occurrence with realistic cross-category bridges).
    """
    by_cat: Dict[int, List[int]] = {}
    for v in sorted(videos, key=lambda x: x.id):
        by_cat.setdefault(v.category_id, []).append(v.id)

    histories: Dict[int, List[int]] = {}
    synthetic_uid = -1

    # Intra-category co-consumption sessions
    for _cat_id, vids in sorted(by_cat.items()):
        for rep in range(3):
            histories[synthetic_uid] = list(vids)
            synthetic_uid -= 1

    # Cross-category exploration sessions (adjacent topic pairs)
    cat_keys = sorted(by_cat.keys())
    for i in range(len(cat_keys)):
        c1 = by_cat[cat_keys[i]]
        c2 = by_cat[cat_keys[(i + 1) % len(cat_keys)]]
        histories[synthetic_uid] = [c1[0], c2[0], c1[-1]]
        synthetic_uid -= 1

    return histories
