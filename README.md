# PRISM — Presumptive Record and Image Sealing Module

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688.svg?logo=fastapi)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18-61DAFB.svg?logo=react)](https://reactjs.org)
[![OpenCV](https://img.shields.io/badge/OpenCV-contrib--4.9+-5C3EE8.svg?logo=opencv)](https://opencv.org)
[![Python](https://img.shields.io/badge/Python-3.11+-3776AB.svg?logo=python)](https://python.org)

**Working Proof-of-Concept Prototype** for **Smart India Hackathon Problem Statement 26231 — "Digital Companion for Field Drug Testing."**

PRISM augments physical presumptive field drug test kits (specifically **Marquis reagent**) with an objective computer-vision pipeline and cryptographic digital sealing to eliminate human subjectivity and generate court-admissible electronic records.

---

## 1. Key Capabilities

1. **Computer-Vision Color Classification**:
   - Detects 4 corner **ArUco markers (`DICT_4X4_50`, IDs `0`, `1`, `2`, `3`)** on a printable reference card.
   - Computes perspective homography (`cv2.findHomography` + `cv2.warpPerspective`) warping input photos to a canonical 800×500 px rectangle.
   - Samples white and black calibration patches to correct lighting variations and white balance.
   - Samples median RGB (robust against specular highlights) from the circular vial reaction zone.
   - Converts to CIELAB using `colour-science` and evaluates **ΔE2000** against reference profiles:
     - **Positive – Opioid** (Purple reaction)
     - **Positive – Amphetamine** (Orange/Brown reaction)
     - **Negative** (Unreacted pale baseline)
     - **Inconclusive** (When reaction does not match within threshold $\Delta E_{00} < 5.0$)
2. **Cryptographic Sealing (Ed25519 + SHA-256)**:
   - Computes SHA-256 hash of the canonical warped evidence image.
   - Deterministically serializes metadata: `{image_hash, timestamp, latitude, longitude, operator_id, classification}` using canonical JSON formatting (`sort_keys=True, separators=(",", ":")`).
   - Signs the byte stream server-side with an Ed25519 private key.
3. **Instant 1-Click Verification**:
   - `GET /api/tests/{id}/verify` checks disk image SHA-256 match, byte-for-byte canonical payload match, and authenticates the Ed25519 signature against the server's public key.
4. **Audit Ledger & Filtering**:
   - Searchable and filterable ledger supporting classification pills, operator ID filtering, and date range filters (`start_date`, `end_date`).
5. **Guaranteed Demo Path**:
   - Bundled with synthetic reference samples for 1-click execution on stage without requiring physical chemicals, plus direct in-app download of the printable reference card (PDF/PNG).

---

## 2. Quickstart

### Method A: Docker Compose (Recommended)

Start the full stack (PostgreSQL + Backend + Frontend) in one command:

```bash
# 1. Copy environment template
cp .env.example .env

# 2. Launch stack
docker compose up --build
```

- **Frontend Application**: [http://localhost:5173](http://localhost:5173)
- **Backend API & Swagger Docs**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **PostgreSQL Database**: `localhost:5432`

---

### Method B: Local Development

#### Prerequisites
- Python 3.11+
- Node.js 18+ and npm

#### 1. Backend Setup
```bash
cd backend
python -m venv .venv

# On Linux/macOS:
source .venv/bin/activate
# On Windows (PowerShell):
.venv\Scripts\Activate.ps1

pip install -r requirements.txt

# Start FastAPI server
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

#### 2. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

Visit [http://localhost:5173](http://localhost:5173).

---

## 3. Printable Reference Card

Printable reference cards with ArUco fiducials, white/black reference patches, and the designated reaction vial placement zone are located in `assets/`:

- **PNG Version (300 DPI)**: [`assets/reference_card.png`](assets/reference_card.png)
- **PDF Version (A4 Landscape)**: [`assets/reference_card.pdf`](assets/reference_card.pdf)

To regenerate cards:
```bash
python backend/scripts/generate_reference_card.py
```

---

## 4. Offline Calibration Utility

To calibrate reference color profiles against real physical laboratory photos of known drug reactions:

```bash
python backend/scripts/calibrate_reference_colors.py \
  --image path/to/physical_reaction_photo.jpg \
  --label positive_opioid \
  --update
```

This processes the photo through steps 3–7 of the pipeline, calculates the exact CIELAB coordinate, and updates `backend/app/pipeline/reference_colors.json`.

> *Note: Starting LAB values in `reference_colors.json` are placeholders for demonstration and should be calibrated against specific reagent manufacturer batches before field deployment.*

---

## 5. Verification & Testing

### Automated Backend Tests
Run the 14 unit and integration tests covering hashing determinism, signature roundtrip, tampering detection, synthetic sample classification, rotation invariance, date/operator filtering, and reference card endpoints:

```bash
pytest backend/tests/ -v
```

### End-to-End Live API Smoke Test
Verifies live server health, Swagger docs, demo sample uploads, and signature verification:

```bash
python backend/scripts/smoke_test.py
```

### Full Headless Browser Click-Through Verification
Runs an automated headless browser test exercising the capture screen, 1-click demo triggers, dashboard, and modal signature verification:

```bash
node frontend/verify_browser.cjs
```

---

## 6. Architecture & Legal Compliance Context

- **Bharatiya Sakshya Adhiniyam (BSA) 2023, §63(4)**: Requires disclosing cryptographic hash algorithms and maintaining evidence integrity — satisfied by PRISM's SHA-256 image hash and deterministic Ed25519 signature.
- **ISO/IEC 27037**: Digital evidence handling principles (integrity, authenticity, reproducibility) — satisfied by automated hash-at-capture and public key verification.
- **Marquis Reagent**: Single-reagent focus providing primary presumptive screening for alkaloids, phenethylamines, and opioids. Does not replace GC-MS laboratory confirmatory testing.
- **Digital Forensic Chain of Custody**: Establishes a verifiable chain of custody through cryptographic image hashing, timestamped evidence records, and Ed25519 digital signatures, supporting evidence authenticity and integrity throughout the verification process.
