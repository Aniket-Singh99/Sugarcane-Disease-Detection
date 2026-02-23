from flask import Flask, request, jsonify
from flask_cors import CORS
import tensorflow as tf
from tensorflow.keras.preprocessing import image
import numpy as np
import os
import uuid

# Tell Flask to use the external frontened folder
app = Flask(
    __name__,
    static_folder="../frontened",   # go one level up
    static_url_path=""
)

CORS(app)

# Load model
model = tf.keras.models.load_model("keras_model.h5", compile=False)

classes = [
    "Sugarcane_Healthy",
    "Sugarcane_Mosaic",
    "Sugarcane_RedRot",
    "Sugarcane_Rust",
    "Sugarcane_Yellow"
]

remedy_dict = {
    "Sugarcane_Healthy": "No action needed.",
    "Sugarcane_Mosaic": "Remove infected plants and control aphids.",
    "Sugarcane_RedRot": "Use resistant varieties and apply fungicide.",
    "Sugarcane_Rust": "Apply sulfur-based fungicide.",
    "Sugarcane_Yellow": "Ensure proper nutrient supply."
}

# Serve index.html
@app.route("/")
def home():
    return app.send_static_file("index.html")

# Prediction route
@app.route("/predict", methods=["POST"])
def predict():
    try:
        if "image" not in request.files:
            return jsonify({"error": "No image received"}), 400

        file = request.files["image"]

        os.makedirs("uploads", exist_ok=True)
        filename = str(uuid.uuid4()) + ".jpg"
        path = os.path.join("uploads", filename)
        file.save(path)

        img = image.load_img(path, target_size=(224, 224))
        x = image.img_to_array(img) / 255.0
        x = np.expand_dims(x, axis=0)

        preds = model.predict(x)
        idx = np.argmax(preds)

        disease = classes[idx]
        confidence = float(preds[0][idx]) * 100

        return jsonify({
            "disease": disease,
            "confidence": round(confidence, 2),
            "remedy": remedy_dict[disease]
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)