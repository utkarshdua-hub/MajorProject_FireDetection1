import cv2
import numpy as np
from tensorflow.keras.models import load_model

# ──────────────────────────────────────────────
#  CLASS LABEL FIX EXPLAINED:
#
#  Keras image_dataset_from_directory sorts folders alphabetically:
#    "fire"    → comes first  → index 0  (WRONG if not fixed in training)
#    "no_fire" → comes second → index 1
#
#  In train_fire_cnn.py we now use class_names=["no_fire", "fire"]
#  so the model correctly learns:
#    output > 0.5  →  fire     (label 1)
#    output < 0.5  →  no_fire  (label 0)
# ──────────────────────────────────────────────

# 1. Load trained model
model = load_model("fire_classifier_model.h5")
print("✅ Model loaded successfully")
print(f"   Input shape : {model.input_shape}")
print(f"   Output shape: {model.output_shape}\n")

# 2. Load test image
img_path = "test.jpg"   # ⚠️ change to your image filename
img = cv2.imread(img_path)

if img is None:
    print(f"❌ Error: Image not found at path '{img_path}'")
    print("   Make sure the image is in the same folder as this script.")
    exit()

# 3. Preprocess — must match training exactly (224x224, /255)
img_resized = cv2.resize(img, (224, 224))
img_array   = img_resized.astype(np.float32) / 255.0
img_array   = np.expand_dims(img_array, axis=0)

# 4. Predict
raw_score = float(model.predict(img_array, verbose=0)[0][0])

# 5. Interpret result
#    output > 0.5 = fire (label 1)
#    output < 0.5 = no fire (label 0)
fire_prob    = raw_score * 100
nofire_prob  = (1 - raw_score) * 100
confidence   = max(fire_prob, nofire_prob)

if raw_score > 0.5:
    label = "FIRE DETECTED"
    color = (0, 0, 255)      # Red in BGR
    icon  = "🔥"
else:
    label = "NO FIRE"
    color = (0, 255, 0)      # Green in BGR
    icon  = "✅"

# 6. Print results
print("═" * 40)
print(f"  {icon}  {label}")
print("═" * 40)
print(f"  Fire probability  : {fire_prob:.1f}%")
print(f"  No-fire prob.     : {nofire_prob:.1f}%")
print(f"  Confidence        : {confidence:.1f}%")
print(f"  Raw sigmoid score : {raw_score:.4f}")
print("═" * 40)

# 7. Display result on image
display_img = cv2.resize(img, (800, 500))

# Dark background box
cv2.rectangle(display_img, (10, 10), (500, 110), (0, 0, 0), -1)
cv2.rectangle(display_img, (10, 10), (500, 110), color, 2)

# Main label
cv2.putText(display_img, label, (20, 55),
            cv2.FONT_HERSHEY_SIMPLEX, 1.2, color, 2)

# Probability line
cv2.putText(display_img,
            f"Fire: {fire_prob:.1f}%  |  No Fire: {nofire_prob:.1f}%  |  Conf: {confidence:.1f}%",
            (20, 90),
            cv2.FONT_HERSHEY_SIMPLEX, 0.55, (200, 200, 200), 1)

cv2.imshow("Fire Detection Result", display_img)
cv2.waitKey(0)
cv2.destroyAllWindows()
