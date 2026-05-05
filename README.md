# 🔥 Fire Detection AI — Setup & Run Guide

## ─────────────────────────────────────────
## FOLDER STRUCTURE (YOUR EXACT PATHS)
## ─────────────────────────────────────────

```
D:\major model\fire detection project\
│
├── app.py                        ← Flask backend (NEW)
├── train_fire_cnn.py             ← Your training script
├── test_fire_model.py            ← Your test script
├── fire_classifier_model.h5      ← Generated after training
├── requirements.txt              ← Python packages (NEW)
├── Procfile                      ← For online deployment (NEW)
├── run.bat                       ← One-click launcher (NEW)
│
├── venv\                         ← Virtual environment (yours)
│
├── dataset\
│   ├── train\
│   │   ├── fire\        (your fire images - 80%)
│   │   └── no_fire\     (your no-fire images - 80%)
│   └── valid\
│       ├── fire\        (your fire images - 20%)
│       └── no_fire\     (your no-fire images - 20%)
│
├── static\                       ← NEW FOLDER (create it)
│   ├── css\
│   │   └── style.css             ← Website styles (NEW)
│   ├── js\
│   │   └── main.js               ← Website logic (NEW)
│   └── uploads\                  ← Auto-created, stores uploaded images
│
└── templates\                    ← NEW FOLDER (create it)
    └── index.html                ← Website HTML (NEW)
```

---

## ─────────────────────────────────────────
## STEP 1 — INSTALL PACKAGES
## ─────────────────────────────────────────

Open CMD inside your project folder:

```cmd
cd "D:\major model\fire detection project"
venv\Scripts\activate
pip install flask flask-cors pillow gunicorn
```

> tensorflow and numpy are already installed in your venv from training.

---

## ─────────────────────────────────────────
## STEP 2 — TRAIN THE MODEL (if not done)
## ─────────────────────────────────────────

```cmd
cd "D:\major model\fire detection project"
venv\Scripts\activate
python train_fire_cnn.py
```

This creates: `fire_classifier_model.h5`

---

## ─────────────────────────────────────────
## STEP 3 — RUN THE WEBSITE (LOCAL)
## ─────────────────────────────────────────

**Option A — Double click:**
```
run.bat
```

**Option B — CMD:**
```cmd
cd "D:\major model\fire detection project"
venv\Scripts\activate
python app.py
```

Then open browser: **http://127.0.0.1:5000**

---

## ─────────────────────────────────────────
## STEP 4 — USE THE WEBSITE
## ─────────────────────────────────────────

1. Open http://127.0.0.1:5000
2. Upload any image (JPG/PNG/WEBP)
3. Click "Analyze Image"
4. See results:
   - ✅ Fire Detected / No Fire verdict
   - Fire probability % and No-Fire probability %
   - Confidence score
   - Feature indicator bars (color, smoke, brightness, texture)
   - Donut confidence chart
   - Scan history

---

## ─────────────────────────────────────────
## STEP 5 — DEPLOY ONLINE (Render.com — FREE)
## ─────────────────────────────────────────

1. Create account at https://render.com
2. Push your project to GitHub (without venv/ and dataset/)
3. On Render: New → Web Service → Connect your repo
4. Settings:
   - Build command:  `pip install -r requirements.txt`
   - Start command:  `gunicorn app:app --bind 0.0.0.0:$PORT --workers 1 --timeout 120`
5. Upload your `fire_classifier_model.h5` to the repo (if < 100MB)
   OR use Render's Persistent Disk to store it

> NOTE: Free tier on Render sleeps after 15 mins of inactivity.

---

## ─────────────────────────────────────────
## API ENDPOINTS
## ─────────────────────────────────────────

| Method | URL            | Description                  |
|--------|----------------|------------------------------|
| GET    | /              | Main website                 |
| POST   | /predict       | Upload image → get prediction|
| GET    | /model-info    | Model metadata               |
| GET    | /health        | Server health check          |

### /predict response example:
```json
{
  "fire_detected": true,
  "fire_probability": 92.3,
  "nofire_probability": 7.7,
  "confidence": 92.3,
  "raw_score": 0.923,
  "feature_indicators": {
    "color_score": 85,
    "smoke_score": 42,
    "brightness_score": 71,
    "texture_score": 63
  },
  "image_url": "/static/uploads/abc123.jpg"
}
```

---

## ─────────────────────────────────────────
## TROUBLESHOOTING
## ─────────────────────────────────────────

| Problem | Fix |
|---------|-----|
| "Model not found" | Run train_fire_cnn.py first |
| "Module not found: flask" | Run: pip install flask flask-cors |
| Port 5000 busy | Change port in app.py: `port=5001` |
| Images not showing | Check static/uploads folder exists |
| Slow predictions | Normal — first prediction loads model into memory |
