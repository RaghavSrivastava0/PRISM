# PRISM — Live Stage Presentation & Demo Script
**Smart India Hackathon • Problem Statement 26231**  
**"Digital Companion for Field Drug Testing"**

> **Presenter Note**: This script is designed for a seamless 2–3 minute presentation before the judging panel. Follow this sequence exactly. You do not need to show terminal windows or code during the presentation.

---

## Pre-Demo Checklist (Before Stepping On Stage)

1. Ensure the stack is running:
   - Open browser tab: [http://localhost:5173](http://localhost:5173) (PRISM App)
   - Open browser tab: [http://localhost:8000/docs](http://localhost:8000/docs) (Swagger API Docs)
2. (Optional) Have the printed card from `assets/reference_card.pdf` on the podium in case judges ask to see the physical fiducials.

---

## Demo Sequence (Step-by-Step)

### 1. Opening Hook (25 Seconds)
> *"Judges, when narcotics officers perform presumptive drug tests in the field today, they drop a chemical reagent like Marquis into a vial and judge the color change entirely by eye under headlights, streetlamps, or daylight.*  
> *This creates two fatal problems:*  
> 1. *Human subjectivity and color misinterpretation.*  
> 2. *Zero verifiable, tamper-evident digital record for court proceedings under Section 63 of the Bharatiya Sakshya Adhiniyam (BSA) 2023.*  
> *This is PRISM: Presumptive Record and Image Sealing Module. It transforms an unmodified chemical field kit into an objective, cryptographically sealed evidentiary record in under 3 seconds."*

---

### 2. Capture & Objective Analysis (60 Seconds)

1. **Point to the Screen ([http://localhost:5173/capture](http://localhost:5173/capture))**:
   - Point out the **Officer ID** (`OFFICER-4192`) and **GPS Geolocation** coordinates automatically captured.
   - Explain: *"Every test is bound to the operator, timestamp, and location coordinates."*

2. **Trigger Sample 1 — Opioid Reaction**:
   - Click **`Run Opioid Sample`** (Purple reaction).
   - *Instant Result Card appears below.*
   - Point to the Result Card:
     > *"Notice what just happened: the system detected 4 ArUco markers on our reference card, computed a perspective homography matrix, warped the image to our canonical coordinate space, calibrated white balance against neutral patches, and converted the median vial color into CIELAB space.*  
     > *Behind this decision is objective color science: $\Delta E_{00}$ against Opioid reference is **0.00**, while Amphetamine is **45.1** and Negative is **67.2**. The classification is unequivocally **Positive – Opioid**."*

3. **Trigger Sample 2 — Amphetamine Reaction**:
   - Click **`Run Amphetamine Sample`** (Orange/Brown reaction).
   - Point to the updated Result Card:
     > *"Here we test an amphetamine sample. The Marquis reagent shifts to orange/brown. The pipeline immediately identifies $\Delta E_{00} = 0.00$ for amphetamine and classifies it accordingly."*

4. **Trigger Sample 3 — Negative (Unreacted)**:
   - Click **`Run Negative Sample`** (Pale yellow baseline).
   - Point to the Result Card:
     > *"Here is an unreacted negative baseline reagent. The system classifies it as Negative."*

5. **(Bonus/Optional) Trigger Sample 4 — Inconclusive Ambiguous Reaction**:
   - If judges ask how the system handles inconclusive or non-matching reactions, click **`Run Inconclusive Sample`**.
   - Point to the yellow badge and $\Delta E_{00}$ values ($5.0 \le \Delta E_{00} < 15.0$):
     > *"If an ambiguous reaction occurs where no outcome matches within our confidence threshold, PRISM marks it 'Inconclusive' rather than guessing, triggering secondary laboratory confirmatory analysis."*

---

### 3. Cryptographic Sealing & Verification (50 Seconds)

1. **Open Verification Modal**:
   - On any Result Card, click the blue button: **`Inspect & Verify Record`**.
   - Show the side-by-side view:
     > *"Judges, look at the evidence breakdown: on the left is the raw field photograph; on the right is the computer-calibrated canonical image with lighting normalized."*

2. **Demonstrate Digital Sealing**:
   - Point to the **SHA-256 Image Hash**:
     > *"We compute a SHA-256 hash directly from the calibrated image bytes."*
   - Point to the **Deterministic Signed Payload**:
     > *"We assemble a canonical JSON payload containing the image hash, ISO 8601 UTC timestamp, GPS coordinates, officer ID, and classification."*
   - Point to the **Ed25519 Digital Signature**:
     > *"The server cryptographically signs this payload using an Ed25519 private key."*

3. **Live Verification Click**:
   - Click the **`Verify Signature`** button.
   - The large green banner appears: **`✅ Cryptographic Seal Authentic & Verified`**.
     > *"When an officer, magistrate, or forensic laboratory receives this record, they press 'Verify Signature'. PRISM recomputes the image hash from disk, reconstructs the canonical payload byte-for-byte, and validates the digital signature against the published server public key.*  
     > *If even a single pixel or metadata character had been tampered with, verification would instantly fail."*
   - Close modal.

---

### 4. Audit Ledger & Search (25 Seconds)

1. **Navigate to Dashboard**:
   - Click **`Dashboard`** in the top navigation bar ([http://localhost:5173/dashboard](http://localhost:5173/dashboard)).
2. **Show Filter & Search**:
   - Click filter pill: **`Opioid (+)`** — table filters instantly.
   - Click filter pill: **`Amphetamine (+)`** — table updates.
   - Show the **Operator ID** filter and **Date Range** (From / To) pickers.
   - Type `OFFICER-4192` into the search bar or operator filter.
   > *"Every field test performed is preserved in an immutable, searchable ledger filterable by date range, officer, or drug class, providing complete auditability for field commanders and legal counsel."*

3. **Show Public Key & Interactive Docs**:
   - Click **`Public Key`** in the header to show the Ed25519 public key.
   - Click **`API Docs`** in the header to show the live FastAPI Swagger UI at `/docs`.

---

## Anticipated Judge Questions & Answers

**Q: Does PRISM replace laboratory GC-MS confirmatory testing?**  
> **A**: *"No, sir/ma'am. Presumptive field chemical tests under the NDPS Act are screening tools used to establish probable cause for seizure and arrest. PRISM removes human subjectivity and preserves a cryptographically verifiable electronic record of that initial field test so it cannot be challenged or forged before confirmatory laboratory analysis."*

**Q: How do you handle poor lighting or camera angle variations in the field?**  
> **A**: *"The printed reference card contains 4 ArUco fiducials (`DICT_4X4_50`). Regardless of camera angle or distance, OpenCV computes a perspective homography matrix warping the image into a standardized 800×500 px rectangle. The white and black reference patches on the card calibrate color balance and black point per-channel before sampling the vial."*

**Q: Why use CIELAB and $\Delta E_{00}$ instead of simple RGB distance?**  
> **A**: *"Standard RGB Euclidean distance does not correspond to human visual perception. CIELAB $\Delta E_{00}$ (CIE 2000) is the international gold standard in color science, accounting for lightness, chroma, and hue non-uniformities. A $\Delta E_{00} < 5.0$ indicates an imperceptible or confident match."*

**Q: How does this satisfy Bharatiya Sakshya Adhiniyam (BSA) Section 63?**  
> **A**: *"Section 63(4) requires establishing the authenticity and integrity of electronic records. By generating a SHA-256 hash at the point of capture and signing it with Ed25519 together with device GPS and UTC timestamp, we provide mathematically provable proof that the record has not been altered since the moment of capture."*
