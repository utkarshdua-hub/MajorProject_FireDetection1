import os
import uuid
import numpy as np
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from PIL import Image
import tensorflow as tf
from tensorflow.keras.models import load_model
import io
import base64

# ──────────────────────────────────────────────
#  CONFIG
# ──────────────────────────────────────────────
BASE_DIR    = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH  = os.path.join(BASE_DIR, "fire_classifier_model.h5")
UPLOAD_DIR  = os.path.join(BASE_DIR, "static", "uploads")
IMG_SIZE    = (224, 224)
MAX_FILE_MB = 10

os.makedirs(UPLOAD_DIR, exist_ok=True)

app = Flask(__name__)
CORS(app)
app.config["MAX_CONTENT_LENGTH"] = MAX_FILE_MB * 1024 * 1024

# ──────────────────────────────────────────────
#  LOAD MODEL (once at startup)
# ──────────────────────────────────────────────
model = None

def load_fire_model():
    global model
    if not os.path.exists(MODEL_PATH):
        print(f"[WARNING] Model file not found at: {MODEL_PATH}")
        print("[INFO] Run train_fire_cnn.py first to generate fire_classifier_model.h5")
        return False
    try:
        model = load_model(MODEL_PATH)
        print(f"[OK] Model loaded from {MODEL_PATH}")
        return True
    except Exception as e:
        print(f"[ERROR] Failed to load model: {e}")
        return False

model_loaded = load_fire_model()

# ──────────────────────────────────────────────
#  HELPER: preprocess image
# ──────────────────────────────────────────────
def preprocess_image(image_bytes):
    """Convert raw image bytes → normalized numpy array (1, 224, 224, 3)."""
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    img = img.resize(IMG_SIZE)
    arr = np.array(img, dtype=np.float32) / 255.0
    return np.expand_dims(arr, axis=0), img

# ──────────────────────────────────────────────
#  HELPER: extract visual feature scores
#  (heuristics that mirror CNN feature maps)
# ──────────────────────────────────────────────
def extract_feature_scores(pil_img):
    arr = np.array(pil_img.resize((64, 64)), dtype=np.float32) / 255.0
    r, g, b = arr[:,:,0], arr[:,:,1], arr[:,:,2]

    # warm-color dominance (red/orange bias)
    warm = float(np.mean(r) - np.mean(b))
    color_score = int(np.clip(warm * 200 + 30, 0, 100))

    # brightness
    brightness = float(np.mean(arr))
    bright_score = int(np.clip(brightness * 120, 0, 100))

    # texture variance (high variance → flickering flames or smoke)
    texture_score = int(np.clip(float(np.std(arr)) * 300, 0, 100))

    # smoke proxy: desaturated mid-tone dominance
    sat = np.abs(r - g) + np.abs(g - b) + np.abs(r - b)
    smoke_score = int(np.clip(100 - float(np.mean(sat)) * 200, 0, 100))

    return {
        "color_score":      color_score,
        "smoke_score":      smoke_score,
        "brightness_score": bright_score,
        "texture_score":    texture_score,
    }

# ──────────────────────────────────────────────
#  ROUTES
# ──────────────────────────────────────────────
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict():
    if "image" not in request.files:
        return jsonify({"error": "No image file in request"}), 400

    file = request.files["image"]
    if file.filename == "":
        return jsonify({"error": "Empty filename"}), 400

    allowed = {"jpg", "jpeg", "png", "webp", "bmp"}
    ext = file.filename.rsplit(".", 1)[-1].lower()
    if ext not in allowed:
        return jsonify({"error": f"File type .{ext} not supported"}), 400

    image_bytes = file.read()

    # ── save uploaded image ──
    save_name = f"{uuid.uuid4().hex}.{ext}"
    save_path = os.path.join(UPLOAD_DIR, save_name)
    with open(save_path, "wb") as f:
        f.write(image_bytes)

    # ── preprocess ──
    img_array, pil_img = preprocess_image(image_bytes)

    # ── predict ──
    if not model_loaded or model is None:
        return jsonify({"error": "Model not loaded. Run train_fire_cnn.py first."}), 503

    raw_pred = float(model.predict(img_array, verbose=0)[0][0])

    # ── LABEL MAPPING (matches train_fire_cnn.py class_names=["no_fire","fire"]) ──
    # raw_pred > 0.5  →  fire     (class index 1)
    # raw_pred < 0.5  →  no_fire  (class index 0)
    fire_prob     = round(raw_pred * 100, 1)
    nofire_prob   = round((1 - raw_pred) * 100, 1)
    fire_detected = raw_pred > 0.5          # True = fire, False = no fire
    confidence    = round(max(raw_pred, 1 - raw_pred) * 100, 1)

    # ── feature scores ──
    features = extract_feature_scores(pil_img)

    # ── base64 thumbnail for frontend display ──
    thumb = pil_img.resize((400, 400))
    buf = io.BytesIO()
    thumb.save(buf, format="JPEG", quality=85)
    thumb_b64 = base64.b64encode(buf.getvalue()).decode()

    return jsonify({
        "fire_detected":     fire_detected,
        "fire_probability":  fire_prob,
        "nofire_probability": nofire_prob,
        "confidence":        confidence,
        "raw_score":         round(raw_pred, 4),
        "feature_indicators": features,
        "image_url":         f"/static/uploads/{save_name}",
        "thumbnail_b64":     thumb_b64,
        "filename":          file.filename,
    })


@app.route("/model-info", methods=["GET"])
def model_info():
    if not model_loaded or model is None:
        return jsonify({"loaded": False, "message": "Model not found"}), 503
    total_params = int(np.sum([np.prod(v.shape) for v in model.trainable_weights]))
    return jsonify({
        "loaded":       True,
        "input_shape":  str(model.input_shape),
        "output_shape": str(model.output_shape),
        "total_params": total_params,
        "model_path":   MODEL_PATH,
    })


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "model_loaded": model_loaded})


# ──────────────────────────────────────────────
#  ENTRY POINT
# ──────────────────────────────────────────────
if __name__ == "__main__":
    print("\n" + "="*50)
    print("  Fire Detection Web Server")
    print("="*50)
    print(f"  Project dir : {BASE_DIR}")
    print(f"  Model path  : {MODEL_PATH}")
    print(f"  Model loaded: {model_loaded}")
    print(f"  Upload dir  : {UPLOAD_DIR}")
    print("  URL         : http://127.0.0.1:5000")
    print("="*50 + "\n")
    app.run(debug=True, host="0.0.0.0", port=5000)
