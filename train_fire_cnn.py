import tensorflow as tf
from tensorflow.keras import layers, models

# Image settings
img_size = (224, 224)
batch_size = 32

print("Loading dataset...")

# ──────────────────────────────────────────────
#  IMPORTANT: class_names are assigned alphabetically by Keras:
#    index 0 → "fire"
#    index 1 → "no_fire"
#
#  We use class_names parameter explicitly so that:
#    fire   = index 1  (prediction > 0.5 means FIRE ✅)
#    no_fire= index 0  (prediction < 0.5 means NO FIRE ✅)
#
#  This is done by listing no_fire FIRST so it gets label 0,
#  and fire SECOND so it gets label 1.
# ──────────────────────────────────────────────

train_ds = tf.keras.utils.image_dataset_from_directory(
    "dataset/train",
    image_size=img_size,
    batch_size=batch_size,
    class_names=["no_fire", "fire"]   # ← FIX: no_fire=0, fire=1
)

val_ds = tf.keras.utils.image_dataset_from_directory(
    "dataset/valid",
    image_size=img_size,
    batch_size=batch_size,
    class_names=["no_fire", "fire"]   # ← FIX: no_fire=0, fire=1
)

# Print class mapping so you can verify
print(f"\n✅ Class mapping:")
print(f"   0 → no_fire  (prediction < 0.5 = No Fire)")
print(f"   1 → fire     (prediction > 0.5 = Fire Detected)\n")

# Normalize pixel values to [0, 1]
normalization_layer = layers.Rescaling(1./255)
train_ds = train_ds.map(lambda x, y: (normalization_layer(x), y))
val_ds   = val_ds.map(lambda x, y:   (normalization_layer(x), y))

# Cache and prefetch for speed
AUTOTUNE = tf.data.AUTOTUNE
train_ds = train_ds.cache().shuffle(1000).prefetch(buffer_size=AUTOTUNE)
val_ds   = val_ds.cache().prefetch(buffer_size=AUTOTUNE)

print("Building model...")

# ── CNN model ──
model = models.Sequential([
    # Data augmentation (only active during training)
    layers.RandomFlip("horizontal", input_shape=(224, 224, 3)),
    layers.RandomRotation(0.1),
    layers.RandomZoom(0.1),

    # Block 1
    layers.Conv2D(32, 3, activation='relu', padding='same'),
    layers.BatchNormalization(),
    layers.MaxPooling2D(),

    # Block 2
    layers.Conv2D(64, 3, activation='relu', padding='same'),
    layers.BatchNormalization(),
    layers.MaxPooling2D(),

    # Block 3
    layers.Conv2D(128, 3, activation='relu', padding='same'),
    layers.BatchNormalization(),
    layers.MaxPooling2D(),

    layers.Flatten(),
    layers.Dense(256, activation='relu'),
    layers.Dropout(0.4),
    layers.Dense(1, activation='sigmoid')   # sigmoid → 0=no_fire, 1=fire
])

model.compile(
    optimizer='adam',
    loss='binary_crossentropy',
    metrics=['accuracy']
)

model.summary()

print("\nTraining started...")

history = model.fit(
    train_ds,
    validation_data=val_ds,
    epochs=10
)

# Save model
model.save("fire_classifier_model.h5")

print("\n✅ Training completed and model saved as fire_classifier_model.h5")
print("   Prediction guide:")
print("   → output > 0.5  =  🔥 FIRE DETECTED")
print("   → output < 0.5  =  ✅ NO FIRE")
