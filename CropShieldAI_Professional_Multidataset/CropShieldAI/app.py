
import json
import logging
import os
import random
import math
import re

from pathlib import Path
from datetime import datetime

from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
from google import genai
from google.genai import types
from PIL import Image


# ============================================================
# 1. PROJECT CONFIGURATION
# ============================================================

BASE = Path(__file__).resolve().parent

load_dotenv(BASE / ".env", override=True)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()

GEMINI_MODEL = "gemini-3.5-flash-lite"
GEMINI_FALLBACK_MODEL = "gemini-3.5-flash"

gemini_client = (
    genai.Client(
        api_key=GEMINI_API_KEY,
        http_options=types.HttpOptions(timeout=30000)
    )
    if GEMINI_API_KEY
    else None
)

MODEL_PATH = BASE / "models" / "disease_ensemble.joblib"

UPLOADS = BASE / "static" / "uploads"
UPLOADS.mkdir(parents=True, exist_ok=True)

# Store verified medicine/product pictures here.
MEDICINE_IMAGE_DIR = BASE / "static" / "medicine_images"
MEDICINE_IMAGE_DIR.mkdir(parents=True, exist_ok=True)

# Product information and image filenames are maintained here.
MEDICINE_CATALOG_PATH = MEDICINE_IMAGE_DIR / "catalog.json"

CONFIDENCE_THRESHOLD = 50.0

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 25 * 1024 * 1024

ALLOWED = {"png", "jpg", "jpeg", "webp"}
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}

app.logger.setLevel(logging.INFO)


# ============================================================
# 2. GENERAL HELPER FUNCTIONS
# ============================================================

def allowed_file(name: str) -> bool:
    return (
        "." in name
        and name.rsplit(".", 1)[1].lower() in ALLOWED
    )


def clamp(value, low, high):
    return max(low, min(high, value))


def normalise_ingredient(value):
    """Create a consistent key for active ingredient matching."""

    return re.sub(
        r"\s+",
        " ",
        str(value).strip().lower()
    )


# ============================================================
# 3. VERIFIED MEDICINE IMAGE CATALOGUE
# ============================================================

def load_medicine_catalog():
    """
    Read the local verified product catalogue.

    The catalogue is optional. No product or image is invented
    when the catalogue does not contain a matching ingredient.
    """

    if not MEDICINE_CATALOG_PATH.exists():
        return {}

    try:
        with open(
            MEDICINE_CATALOG_PATH,
            "r",
            encoding="utf-8"
        ) as file:
            data = json.load(file)

        if not isinstance(data, dict):
            app.logger.warning(
                "Medicine catalogue must contain a JSON object."
            )
            return {}

        return data

    except Exception:
        app.logger.exception(
            "Could not read medicine catalogue."
        )
        return {}


def get_medicine_products(active_ingredients):
    """
    Match Gemini active ingredients against locally verified
    product entries and return their available pictures.

    Images must exist inside static/medicine_images.
    """

    catalogue = load_medicine_catalog()

    products = []
    seen = set()

    for ingredient in active_ingredients:

        ingredient_key = normalise_ingredient(ingredient)

        if not ingredient_key or ingredient_key in seen:
            continue

        seen.add(ingredient_key)

        item = catalogue.get(ingredient_key)

        if not isinstance(item, dict):
            continue

        image_name = str(
            item.get("image", "")
        ).strip()

        if not image_name:
            continue

        image_path = (
            MEDICINE_IMAGE_DIR / image_name
        ).resolve()

        # Prevent paths outside the medicine image folder.
        if MEDICINE_IMAGE_DIR.resolve() not in image_path.parents:
            app.logger.warning(
                "Rejected medicine image path: %s",
                image_name
            )
            continue

        if image_path.suffix.lower() not in IMAGE_EXTENSIONS:
            continue

        if not image_path.is_file():
            continue

        products.append({
            "name": str(
                item.get("product_name", ingredient)
            ),
            "active_ingredient": ingredient,
            "description": str(
                item.get("description", "")
            ),
            "image_url": (
                "/static/medicine_images/"
                + image_path.name
            )
        })

    return products


# ============================================================
# 4. DISEASE MODEL LOADING
# ============================================================

_DISEASE_ARTIFACT = None


def load_disease_model():
    """Load the trained PlantVillage model once."""

    global _DISEASE_ARTIFACT

    if _DISEASE_ARTIFACT is None:

        import joblib

        if not MODEL_PATH.exists():
            raise FileNotFoundError(
                f"Disease model not found: {MODEL_PATH}"
            )

        app.logger.info(
            "Loading PlantVillage disease model..."
        )

        artifact = joblib.load(MODEL_PATH)

        if "model" not in artifact or "labels" not in artifact:
            raise ValueError(
                "Invalid disease model artifact."
            )

        if len(artifact["labels"]) != 38:
            raise ValueError(
                "Expected a 38-class PlantVillage model."
            )

        _DISEASE_ARTIFACT = artifact

        app.logger.info(
            "Disease model loaded successfully. Classes: %s",
            len(artifact["labels"])
        )

    return _DISEASE_ARTIFACT


# ============================================================
# 5. IMAGE FEATURE EXTRACTION
# ============================================================

def extract_crop_features(path: Path):
    """
    Extract exactly the same 1,782 features used during training.

    Features:
    - 24 x 24 RGB pixel values: 1728
    - RGB mean and standard deviation: 6
    - RGB histograms: 48

    Total: 1782
    """

    import numpy as np

    with Image.open(path) as image:

        image = image.convert("RGB").resize((24, 24))

        x = np.asarray(
            image,
            dtype=np.float32
        ) / 255.0

    raw = x.reshape(-1)

    stats = np.array(
        [x[:, :, i].mean() for i in range(3)]
        + [x[:, :, i].std() for i in range(3)],
        dtype=np.float32
    )

    hist = np.concatenate([
        np.histogram(
            x[:, :, i],
            bins=16,
            range=(0, 1),
            density=True
        )[0]
        for i in range(3)
    ]).astype(np.float32)

    features = np.concatenate([
        raw,
        stats,
        hist
    ]).reshape(1, -1)

    if features.shape[1] != 1782:
        raise ValueError(
            f"Expected 1782 features, got {features.shape[1]}"
        )

    return features


# ============================================================
# 6. GEMINI RESPONSE PARSING
# ============================================================

def parse_gemini_json(answer):
    """Parse Gemini JSON, including JSON inside Markdown fences."""

    cleaned = str(answer).strip()

    cleaned = re.sub(
        r"^```(?:json)?\s*",
        "",
        cleaned,
        flags=re.IGNORECASE
    )

    cleaned = re.sub(
        r"\s*```$",
        "",
        cleaned
    )

    return json.loads(cleaned)


# ============================================================
# 7. GEMINI DISEASE & CHEMICAL ADVISOR
# ============================================================

def gemini_treatment_advice(crop, disease, confidence):

    healthy = "healthy" in str(disease).lower()

    # --------------------------------------------------------
    # Healthy prediction
    # --------------------------------------------------------

    if healthy:

        return {
            "disease_information": (
                f"The {crop} image is predicted to be healthy. "
                "Continue regular crop monitoring and maintain "
                "appropriate irrigation and nutrition. "
                "This is an AI prediction, not a guarantee."
            ),
            "chemical_advice": (
                "No chemical treatment is recommended because "
                "the crop is predicted to be healthy."
            ),
            "active_ingredients": [],
            "medicine_products": [],
            "treatment_eligible": False
        }

    # --------------------------------------------------------
    # Low-confidence prediction
    # --------------------------------------------------------

    if confidence is None or confidence < CONFIDENCE_THRESHOLD:

        confidence_text = (
            f"{confidence}%"
            if confidence is not None
            else "unavailable"
        )

        return {
            "disease_information": (
                f"The model has predicted {disease} in {crop}, "
                f"but its confidence is {confidence_text}. "
                "The diagnosis is uncertain. Take a clear photo "
                "of the affected leaf, including both sides, and "
                "seek confirmation from an agricultural expert."
            ),
            "chemical_advice": (
                "Do not apply pesticide or fungicide based only "
                "on this low-confidence prediction. First confirm "
                "the disease. Meanwhile, remove severely affected "
                "plant material where appropriate, avoid overhead "
                "watering, and monitor nearby plants."
            ),
            "active_ingredients": [],
            "medicine_products": [],
            "treatment_eligible": False
        }

    # --------------------------------------------------------
    # Gemini unavailable
    # --------------------------------------------------------

    if not gemini_client:

        return {
            "disease_information": (
                "Gemini AI is not configured. Please check "
                "your .env file."
            ),
            "chemical_advice": (
                "The diagnosis requires expert confirmation "
                "before any chemical treatment."
            ),
            "active_ingredients": [],
            "medicine_products": [],
            "treatment_eligible": False
        }

    # --------------------------------------------------------
    # Gemini prompt
    # --------------------------------------------------------

    prompt = f"""
You are CropShield AI, an agricultural assistant for Indian farmers.

Crop: {crop}
ML predicted disease: {disease}
ML confidence: {confidence}%

Return ONLY a valid JSON object with these exact keys:

{{
  "disease_information": "Explain the suspected disease, symptoms,
  possible causes and limitations of this image-based prediction.",

  "chemical_advice": "Explain whether chemical treatment may be
  appropriate. Mention scientifically justified active ingredients
  only when appropriate for this crop and suspected disease.",

  "active_ingredients": ["ingredient 1", "ingredient 2"]
}}

Rules:

- This is an AI prediction, not a confirmed diagnosis.
- Do not invent pesticide brands or product names.
- Do not invent Indian registrations or approvals.
- Never provide dosages, mixing ratios or spray schedules.
- Only mention active ingredients when scientifically justified.
- If chemical treatment is not appropriate, return an empty
  active_ingredients array.
- Tell the farmer to check the current Indian product label
  and consult a local agricultural expert.
- Do not claim a product is approved for this crop.
- Use simple language.
- Do not include Markdown or text outside the JSON object.
"""

    # --------------------------------------------------------
    # Call Gemini
    # --------------------------------------------------------

    for model_name in [
        GEMINI_MODEL,
        GEMINI_FALLBACK_MODEL
    ]:

        try:

            app.logger.info(
                "Requesting Gemini advice using %s",
                model_name
            )

            response = gemini_client.models.generate_content(
                model=model_name,
                contents=prompt
            )

            answer = (response.text or "").strip()

            if not answer:
                continue

            try:

                data = parse_gemini_json(answer)

                disease_information = str(
                    data.get("disease_information", "")
                ).strip()

                chemical_advice = str(
                    data.get("chemical_advice", "")
                ).strip()

                active_ingredients = data.get(
                    "active_ingredients",
                    []
                )

                if not isinstance(active_ingredients, list):
                    active_ingredients = []

                active_ingredients = [
                    str(item).strip()
                    for item in active_ingredients
                    if str(item).strip()
                ]

            except Exception:

                app.logger.warning(
                    "Gemini returned invalid JSON. "
                    "Using safe fallback advice."
                )

                disease_information = (
                    "The AI generated a response that could not "
                    "be processed reliably. Please confirm the "
                    "suspected disease with an agricultural expert."
                )

                chemical_advice = (
                    "No chemical recommendation is available "
                    "because the response could not be verified."
                )

                active_ingredients = []

            if not disease_information:
                disease_information = (
                    "Please confirm the suspected disease "
                    "with an agricultural expert."
                )

            if not chemical_advice:
                chemical_advice = (
                    "Confirm the disease before considering "
                    "chemical treatment."
                )

            # Match ingredients against verified local products.
            medicine_products = get_medicine_products(
                active_ingredients
            )

            return {
                "disease_information": disease_information,
                "chemical_advice": chemical_advice,
                "active_ingredients": active_ingredients,
                "medicine_products": medicine_products,
                "treatment_eligible": True
            }

        except Exception as error:

            app.logger.warning(
                "Gemini advice failed with %s: %s",
                model_name,
                str(error)[:300]
            )

    return {
        "disease_information": (
            "Gemini advice is temporarily unavailable. "
            "Please try again."
        ),
        "chemical_advice": (
            "No chemical recommendation is available. "
            "Confirm the disease with an agricultural expert."
        ),
        "active_ingredients": [],
        "medicine_products": [],
        "treatment_eligible": False
    }


# ============================================================
# 8. TRAINED DISEASE CLASSIFICATION + GEMINI
# ============================================================

def model_crop_analysis(path: Path):
    """
    First classify the image using the PlantVillage model.
    Then send the prediction to Gemini for agricultural guidance.
    """

    import numpy as np

    artifact = load_disease_model()

    model = artifact["model"]
    labels = artifact["labels"]

    features = extract_crop_features(path)

    prediction = int(
        model.predict(features)[0]
    )

    if prediction < 0 or prediction >= len(labels):
        raise ValueError(
            "Invalid class prediction from disease model."
        )

    predicted_label = labels[prediction]

    parts = predicted_label.split("___", 1)

    crop_name = (
        parts[0]
        .replace("_", " ")
        .strip()
    )

    disease_name = (
        parts[1]
        .replace("_", " ").strip()
        if len(parts) > 1
        else "Unknown"
    )

    healthy = "healthy" in disease_name.lower()

    confidence = None

    if hasattr(model, "predict_proba"):

        probabilities = model.predict_proba(features)[0]

        confidence = round(
            float(np.max(probabilities)) * 100,
            1
        )

    low_confidence = (
        confidence is None
        or confidence < CONFIDENCE_THRESHOLD
    )

    app.logger.info(
        "PlantVillage prediction: %s - %s (%.1f%%)",
        crop_name,
        disease_name,
        confidence if confidence is not None else 0
    )

    gemini_advice = gemini_treatment_advice(
        crop=crop_name,
        disease=disease_name,
        confidence=confidence
    )

    if healthy:

        health_score = 92
        severity = "Low"

    else:

        health_score = 70
        severity = "Medium"

    return {
        "crop": crop_name,
        "disease": disease_name,
        "health_score": health_score,
        "condition": f"{crop_name} — {disease_name}",
        "severity": severity,
        "confidence": confidence,

        "disease_information": (
            gemini_advice["disease_information"]
        ),

        "chemical_advice": (
            gemini_advice["chemical_advice"]
        ),

        "active_ingredients": (
            gemini_advice["active_ingredients"]
        ),

        "medicine_products": (
            gemini_advice["medicine_products"]
        ),

        "treatment_eligible": (
            gemini_advice["treatment_eligible"]
        ),

        "recommendation": (
            gemini_advice["disease_information"]
        ),

        "confidence_warning": (
            "Low confidence. Confirm the diagnosis before treatment."
            if low_confidence
            else "ML prediction is an estimate, not a confirmed diagnosis."
        ),

        "analysis_mode": (
            "PlantVillage 38-class ensemble + Gemini AI advisor "
            f"({artifact.get('accuracy', 0) * 100:.1f}% "
            "validation accuracy)"
        ),

        "model_status": "PlantVillage ML + Gemini LLM",
        "gemini_enabled": bool(gemini_client)
    }


# ============================================================
# 9. PROTOTYPE FALLBACK
# ============================================================

def demo_crop_analysis(path: Path):
    """
    Basic image-evidence prototype.
    This is not a disease classifier.
    """

    with Image.open(path) as image:

        image = image.convert("RGB")
        image.thumbnail((160, 160))
        pixels = list(image.getdata())

    count = max(1, len(pixels))

    green = sum(
        1 for r, g, b in pixels
        if g > r * 1.05 and g > b * 1.05
    )

    yellow = sum(
        1 for r, g, b in pixels
        if r > 125 and g > 105 and b < 110
    )

    brown = sum(
        1 for r, g, b in pixels
        if r > 80 and g > b * 1.2 and g > b * 1.15
    )

    green_ratio = green / count
    stress_ratio = (yellow + brown) / count

    health = int(
        clamp(
            55 + green_ratio * 45 - stress_ratio * 35,
            15,
            96
        )
    )

    if health >= 82:

        condition = "Healthy / Low Risk"
        severity = "Low"

        recommendation = (
            "Continue regular irrigation and crop monitoring."
        )

    elif health >= 65:

        condition = "Early Stress Detected"
        severity = "Medium"

        recommendation = (
            "Check soil moisture and inspect affected leaves."
        )

    else:

        condition = "Possible Disease / Water Stress"
        severity = "High"

        recommendation = (
            "Inspect affected areas and consult an agricultural expert."
        )

    return {
        "crop": "Unknown",
        "disease": "Prototype estimate",
        "health_score": health,
        "condition": condition,
        "severity": severity,
        "confidence": None,

        "medicine_products": [],
        "active_ingredients": [],
        "treatment_eligible": False,

        "disease_information": recommendation,

        "chemical_advice": (
            "This is a prototype estimate, not a confirmed "
            "disease diagnosis. Do not apply chemicals based "
            "on this result."
        ),

        "recommendation": recommendation,

        "confidence_warning": (
            "Prototype estimate only. Confirm the crop condition."
        ),

        "analysis_mode": "Prototype image-evidence inference",
        "model_status": "Prototype only — no trained model available",
        "gemini_enabled": bool(gemini_client)
    }


# ============================================================
# 10. HOME PAGE
# ============================================================

@app.route("/")
def index():
    return render_template("index.html")


# ============================================================
# 11. CROP DISEASE ANALYSIS API
# ============================================================

@app.route("/api/analyze", methods=["POST"])
def analyze():

    if "file" not in request.files:
        return jsonify({
            "error": "No crop image uploaded."
        }), 400

    file = request.files["file"]

    if not file.filename or not allowed_file(file.filename):
        return jsonify({
            "error": "Please upload PNG, JPG, JPEG or WEBP image."
        }), 400

    safe_name = secure_filename(file.filename)

    if not safe_name:
        return jsonify({
            "error": "Invalid filename."
        }), 400

    filename = (
        f"{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}_"
        f"{safe_name}"
    )

    target = UPLOADS / filename

    try:

        file.save(target)

        if MODEL_PATH.exists():
            result = model_crop_analysis(target)
        else:
            result = demo_crop_analysis(target)

        result["file_url"] = f"/static/uploads/{filename}"

        result["timestamp"] = datetime.now().strftime(
            "%d %b %Y, %I:%M %p"
        )

        return jsonify(result)

    except Exception:

        app.logger.exception(
            "Crop disease analysis failed."
        )

        return jsonify({
            "error": (
                "Crop analysis failed. "
                "Please check the model and server logs."
            )
        }), 500


# ============================================================
# 12. THERMAL ANALYSIS API
# ============================================================

@app.route("/api/thermal", methods=["POST"])
def thermal():

    temp_map = [
        31.2, 32.4, 33.7,
        34.1, 35.2, 33.0,
        31.8, 32.7, 34.8
    ]

    max_temp = max(temp_map)

    avg_temp = round(
        sum(temp_map) / len(temp_map),
        1
    )

    stress = (
        "Moderate water stress"
        if max_temp >= 34.5
        else "Low thermal stress"
    )

    risk = (
        "Medium"
        if max_temp >= 34.5
        else "Low"
    )

    return jsonify({
        "average_temp": avg_temp,
        "max_temp": max_temp,
        "stress": stress,
        "risk": risk,

        "recommendation": (
            "Cross-check soil moisture before triggering irrigation."
        )
    })


# ============================================================
# 13. SENSOR API
# ============================================================

@app.route("/api/sensors")
def sensors():

    now = datetime.now()
    minute = now.minute

    moisture = round(
        clamp(
            42 + 9 * math.sin(minute / 5),
            18,
            78
        ),
        1
    )

    canal = round(
        clamp(
            68 + 10 * math.cos(minute / 7),
            30,
            95
        ),
        1
    )

    temperature = round(
        30 + 3 * math.sin(minute / 8),
        1
    )

    humidity = round(
        clamp(
            62 - 8 * math.sin(minute / 8),
            35,
            90
        ),
        1
    )

    flow = round(
        max(
            0.1,
            4.0 + 1.6 * math.sin(minute / 6)
        ),
        1
    )

    prediction = round(
        clamp(
            moisture - 6 + (temperature - 30) * 0.7,
            12,
            80
        ),
        1
    )

    need = (
        "HIGH"
        if prediction < 35
        else "MEDIUM"
        if prediction < 50
        else "LOW"
    )

    return jsonify({
        "soil_moisture": moisture,
        "canal_level": canal,
        "temperature": temperature,
        "humidity": humidity,
        "flow_rate": flow,
        "predicted_moisture": prediction,
        "water_need": need,
        "gate": "OPEN" if need == "HIGH" else "CLOSED",
        "updated_at": now.strftime("%I:%M:%S %p")
    })


# ============================================================
# 14. IRRIGATION GATE CONTROL API
# ============================================================

@app.route("/api/gate", methods=["POST"])
def gate():

    payload = request.get_json(silent=True) or {}

    state = str(
        payload.get("state", "CLOSED")
    ).upper()

    if state not in {"OPEN", "CLOSED", "AUTO"}:
        return jsonify({
            "error": "Invalid gate state"
        }), 400

    if state == "AUTO":

        state = (
            "OPEN"
            if random.random() > 0.5
            else "CLOSED"
        )

    return jsonify({
        "state": state,
        "message": f"Gate command accepted: {state}",
        "timestamp": datetime.now().isoformat(
            timespec="seconds"
        )
    })


# ============================================================
# 15. GEMINI AGRICULTURAL CHATBOT
# ============================================================

@app.route("/api/chat", methods=["POST"])
def chat():

    if not gemini_client:
        return jsonify({
            "error": "Gemini API key is not configured."
        }), 500

    payload = request.get_json(silent=True) or {}

    message = str(
        payload.get("message", "")
    ).strip()

    if not message:
        return jsonify({
            "error": "Please enter a message."
        }), 400

    if len(message) > 4000:
        return jsonify({
            "error": "Message is too long. Maximum 4000 characters."
        }), 400

    prompt = f"""
You are CropShield AI, a friendly agricultural assistant.

Your responsibilities:

1. Help farmers understand crop diseases.
2. Explain possible causes of yellow or damaged leaves.
3. Provide guidance about soil moisture and irrigation.
4. Explain crop health and thermal stress.
5. Give practical agricultural recommendations.

Important rules:

- Use simple language.
- Do not invent sensor readings or crop analysis results.
- Do not claim a disease is confirmed without sufficient evidence.
- Do not invent pesticide brands, medicine dosages,
  mixing ratios or spray schedules.
- Recommend consulting an agricultural expert when necessary.
- For chemical treatment, advise checking the current
  registered product label and local agricultural guidance.

Farmer's question:

{message}
"""

    models_to_try = [
        GEMINI_MODEL,
        GEMINI_FALLBACK_MODEL
    ]

    last_error = None

    for model_name in models_to_try:

        try:

            response = gemini_client.models.generate_content(
                model=model_name,
                contents=prompt
            )

            answer = response.text

            if not answer:
                raise ValueError(
                    "Gemini returned an empty response."
                )

            return jsonify({
                "reply": answer,
                "provider": f"Google Gemini ({model_name})"
            })

        except Exception as error:

            last_error = error

            error_code = (
                getattr(error, "code", None)
                or getattr(error, "status_code", None)
            )

            temporary_error = (
                error_code in (429, 500, 502, 503, 504)
                or any(
                    str(code) in str(error)
                    for code in (429, 500, 502, 503, 504)
                )
            )

            if not temporary_error:

                app.logger.exception(
                    "Gemini chatbot error."
                )

                return jsonify({
                    "error": (
                        "The chatbot encountered an error. "
                        "Please try again."
                    )
                }), 502

            app.logger.warning(
                "Gemini model %s temporarily unavailable.",
                model_name
            )

    app.logger.error(
        "Gemini models unavailable: %s",
        type(last_error).__name__
        if last_error
        else "Unknown error"
    )

    return jsonify({
        "error": (
            "The AI service is temporarily busy. "
            "Please try again in a minute."
        )
    }), 503


# ============================================================
# 16. HEALTH CHECK API
# ============================================================

@app.route("/health")
def health():

    return jsonify({
        "status": "ok",
        "service": "CropShield AI"
    })


# ============================================================
# 17. SYSTEM STATUS API
# ============================================================

@app.route("/api/system-status")
def system_status():

    return jsonify({
        "disease_model": MODEL_PATH.exists(),

        "gemini_configured": bool(gemini_client),

        "medicine_catalog": MEDICINE_CATALOG_PATH.exists(),

        "moisture_model": (
            BASE / "models" / "moisture_ensemble.joblib"
        ).exists(),

        "mode": (
            "trained-model"
            if MODEL_PATH.exists()
            else "prototype"
        ),

        "datasets": {
            "PlantVillage": (
                "54,305 colour images / 38 classes"
            ),

            "Paddy Doctor": (
                "16,225 images / 13 classes"
            ),

            "Rice Multi-source": (
                "30,000+ images / 17 disease classes + healthy/pest"
            )
        }
    })


# ============================================================
# 18. START FLASK SERVER
# ============================================================

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )
