import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# Database URL
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/prism")

# Storage paths
MEDIA_DIR = Path(os.getenv("MEDIA_DIR", str(BASE_DIR / "media")))
KEYS_DIR = Path(os.getenv("KEYS_DIR", str(BASE_DIR / "keys")))
DEMO_SAMPLES_DIR = Path(os.getenv("DEMO_SAMPLES_DIR", str(BASE_DIR / "demo_samples")))

PRIVATE_KEY_PATH = KEYS_DIR / "ed25519_private.pem"
PUBLIC_KEY_PATH = KEYS_DIR / "ed25519_public.pem"

REFERENCE_COLORS_PATH = Path(__file__).resolve().parent / "pipeline" / "reference_colors.json"

# Assets directory for printable reference card
assets_candidate = BASE_DIR.parent / "assets" if (BASE_DIR.parent / "assets").exists() else BASE_DIR / "assets"
ASSETS_DIR = Path(os.getenv("ASSETS_DIR", str(assets_candidate)))

# Ensure directories exist
MEDIA_DIR.mkdir(parents=True, exist_ok=True)
KEYS_DIR.mkdir(parents=True, exist_ok=True)
DEMO_SAMPLES_DIR.mkdir(parents=True, exist_ok=True)
ASSETS_DIR.mkdir(parents=True, exist_ok=True)
