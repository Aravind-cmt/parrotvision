"""
====================================================================================
 Parrot Species Detection using YOLOv8n  —  Flask Web Application
====================================================================================
Main backend file. Responsibilities:
  1. Start the Flask web server.
  2. Load the trained YOLOv8n model ONE time when the app starts.
  3. Serve the home page (upload form + webcam capture UI).
  4. Run YOLO detection on an uploaded image OR a webcam-captured image.
  5. Draw bounding boxes, save the annotated result image.
  6. Render the result page with species, confidence, detection time, etc.
  7. Let the user download the annotated result image.
====================================================================================
"""

import os
import io
import time
import base64
import uuid

import cv2
import numpy as np
from flask import (
    Flask, render_template, request, redirect,
    url_for, send_from_directory, flash
)
from werkzeug.utils import secure_filename
from ultralytics import YOLO

# ------------------------------------------------------------------------------------
# STEP 1: Create the Flask application
# ------------------------------------------------------------------------------------
app = Flask(__name__)
app.secret_key = "parrot-species-detection-secret-key"  # needed for flash() messages

# ------------------------------------------------------------------------------------
# STEP 2: Define folder paths
# ------------------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
RESULT_FOLDER = os.path.join(BASE_DIR, "static", "results")

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(RESULT_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["RESULT_FOLDER"] = RESULT_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16 MB max upload size

# ------------------------------------------------------------------------------------
# STEP 3: Load the YOLOv8n model ONCE when the server starts
# ------------------------------------------------------------------------------------
MODEL_PATH = os.path.join(BASE_DIR, "best.pt")

model = None
model_load_error = None

try:
    if not os.path.exists(MODEL_PATH):
        model_load_error = (
            f"Model file 'best.pt' was not found in the project folder. "
            f"Please place your trained YOLOv8n weights at: {MODEL_PATH}"
        )
    else:
        model = YOLO(MODEL_PATH)
        print("[INFO] YOLOv8n model loaded successfully.")
except Exception as e:
    model_load_error = f"Failed to load YOLO model: {e}"

CONFIDENCE_THRESHOLD = 0.4

# ------------------------------------------------------------------------------------
# STEP 4: Parrot species information database (used on the result page)
# ------------------------------------------------------------------------------------
PARROT_INFO_DATABASE = [
    (["macaw"], {
        "icon": "bi-feather",
        "description": "Macaws are large, long-tailed parrots known for their brilliant, "
                        "vividly colored plumage and powerful curved beaks.",
        "habitat": "Rainforests and woodlands of Central and South America",
        "diet": "Fruits, nuts, seeds, and nectar",
        "lifespan": "50-60 years in the wild",
        "fun_fact": "A macaw's beak is strong enough to crack open the toughest Brazil nuts."
    }),
    (["african grey", "african-grey", "congo grey", "timneh"], {
        "icon": "bi-mic",
        "description": "The African Grey Parrot is famous for being one of the most "
                        "intelligent birds, with an exceptional ability to mimic human speech.",
        "habitat": "Dense rainforests of West and Central Africa",
        "diet": "Fruits, seeds, nuts, and leafy vegetation",
        "lifespan": "40-60 years in captivity",
        "fun_fact": "African Greys can learn hundreds of words and use them in context."
    }),
    (["cockatoo"], {
        "icon": "bi-music-note-beamed",
        "description": "Cockatoos are recognized by their expressive crest of feathers "
                        "that they raise when excited, alarmed, or curious.",
        "habitat": "Forests, woodlands, and scrublands of Australia and Indonesia",
        "diet": "Seeds, nuts, roots, and insects",
        "lifespan": "40-70 years, some live over 80",
        "fun_fact": "Cockatoos are one of the few bird species known to dance to a beat."
    }),
    (["amazon"], {
        "icon": "bi-tree",
        "description": "Amazon parrots are stocky, medium-to-large parrots known for their "
                        "loud calls and remarkable talking ability.",
        "habitat": "Tropical forests of Central and South America and the Caribbean",
        "diet": "Fruits, seeds, nuts, and blossoms",
        "lifespan": "40-80 years",
        "fun_fact": "Amazon parrots can mimic not just words, but also tones of voice."
    }),
    (["lovebird"], {
        "icon": "bi-heart",
        "description": "Lovebirds are small, stocky parrots named for the strong, "
                        "affectionate bonds they form with their mates.",
        "habitat": "African savannas, forests, and the island of Madagascar",
        "diet": "Seeds, fruits, berries, and grasses",
        "lifespan": "10-15 years",
        "fun_fact": "Lovebirds are one of the smallest parrot species, averaging 5-7 inches."
    }),
    (["budgerigar", "budgie", "parakeet"], {
        "icon": "bi-stars",
        "description": "Budgerigars (budgies) are small, colorful parrots and one of the "
                        "most popular pet birds in the world.",
        "habitat": "Open grasslands and scrublands of Australia",
        "diet": "Grass seeds and grains",
        "lifespan": "5-10 years, up to 15 in captivity",
        "fun_fact": "Wild budgerigars travel in flocks that can number in the thousands."
    }),
    (["conure"], {
        "icon": "bi-brightness-high",
        "description": "Conures are small-to-medium parrots known for their playful, "
                        "energetic personalities and bright, striking colors.",
        "habitat": "Forests and woodlands of Central and South America",
        "diet": "Fruits, seeds, nuts, and flowers",
        "lifespan": "20-30 years",
        "fun_fact": "Conures are sometimes called 'pocket parrots' for their big personality."
    }),
    (["cockatiel"], {
        "icon": "bi-music-note",
        "description": "Cockatiels are the smallest members of the cockatoo family, "
                        "easily recognized by their pointed head crest and cheek patches.",
        "habitat": "Arid inland regions and grasslands of Australia",
        "diet": "Seeds, grains, and fruit",
        "lifespan": "15-25 years",
        "fun_fact": "Male cockatiels are well known for whistling entire tunes."
    }),
    (["eclectus"], {
        "icon": "bi-gender-ambiguous",
        "description": "Eclectus parrots show striking differences between males (bright "
                        "green) and females (red and purple) — dramatic sexual dimorphism.",
        "habitat": "Rainforests of New Guinea, the Solomon Islands, and northern Australia",
        "diet": "Fruits, blossoms, nectar, and seeds",
        "lifespan": "30-50 years",
        "fun_fact": "Males and females look so different they were once thought separate species."
    }),
    (["ringneck", "ring-necked", "kakariki"], {
        "icon": "bi-record-circle",
        "description": "Ring-necked parakeets are slender, long-tailed parrots named for "
                        "the thin colored ring around the necks of mature males.",
        "habitat": "Forests, savannas, and urban parks across Africa and Asia",
        "diet": "Fruits, seeds, nuts, and berries",
        "lifespan": "25-30 years",
        "fun_fact": "Feral populations now thrive in several European cities."
    }),
    (["lorikeet", "lory"], {
        "icon": "bi-droplet",
        "description": "Lorikeets are small, brightly colored parrots with a specialized "
                        "brush-tipped tongue for feeding on nectar and pollen.",
        "habitat": "Rainforests, coastal bush, and woodlands across Australasia",
        "diet": "Nectar, pollen, and soft fruits",
        "lifespan": "20-30 years",
        "fun_fact": "A lorikeet's tongue has a brush-like tip made for lapping up nectar."
    }),
    (["kakapo"], {
        "icon": "bi-moon-stars",
        "description": "The Kakapo is a large, flightless, nocturnal parrot — one of the "
                        "world's rarest and most unusual birds.",
        "habitat": "Forests and scrublands of New Zealand (mainly predator-free islands)",
        "diet": "Native plants, seeds, fruits, and pollen",
        "lifespan": "60+ years, among the longest-lived birds",
        "fun_fact": "The Kakapo is the only flightless parrot in the world."
    }),
    (["quaker", "monk parakeet"], {
        "icon": "bi-house",
        "description": "Quaker parrots (Monk Parakeets) are unique among parrots for "
                        "building large, communal stick nests rather than tree hollows.",
        "habitat": "Temperate and subtropical regions of South America",
        "diet": "Seeds, fruits, and grains",
        "lifespan": "20-30 years",
        "fun_fact": "Quakers are the only parrot species known to build stick nests."
    }),
]

DEFAULT_PARROT_INFO = {
    "icon": "bi-feather",
    "description": "Parrots are a diverse group of birds known for their intelligence, "
                    "vibrant plumage, and strong curved beaks.",
    "habitat": "Varies by species — typically tropical and subtropical regions",
    "diet": "Typically fruits, seeds, nuts, and nectar",
    "lifespan": "Varies widely by species",
    "fun_fact": "There are over 350 recognized parrot species found around the world."
}


def get_parrot_info(species_name):
    """Looks up extra info about the detected species using keyword matching."""
    name_lower = species_name.lower()
    for keywords, info in PARROT_INFO_DATABASE:
        if any(keyword in name_lower for keyword in keywords):
            return info
    return DEFAULT_PARROT_INFO


# ------------------------------------------------------------------------------------
# STEP 5: Helper functions
# ------------------------------------------------------------------------------------
def allowed_file(filename):
    """Returns True if the filename ends with an allowed image extension."""
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def decode_base64_image(data_url):
    """
    Converts a 'data:image/jpeg;base64,....' string (sent by the webcam capture
    JavaScript) into an OpenCV BGR image (numpy array).
    """
    if "," in data_url:
        data_url = data_url.split(",", 1)[1]
    img_bytes = base64.b64decode(data_url)
    np_arr = np.frombuffer(img_bytes, np.uint8)
    image = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
    return image


def run_detection(image, source_tag):
    """
    Runs YOLOv8n inference on an OpenCV BGR image (numpy array), draws bounding
    boxes + labels, and saves both the original and annotated images to disk.

    Returns a dict with all the information the result page needs.
    """
    unique_id = uuid.uuid4().hex[:8]
    original_filename = f"{source_tag}_{unique_id}.jpg"
    result_filename = f"result_{source_tag}_{unique_id}.jpg"

    original_path = os.path.join(app.config["UPLOAD_FOLDER"], original_filename)
    result_path = os.path.join(app.config["RESULT_FOLDER"], result_filename)

    # Save the original (un-annotated) image so the result page can show it too.
    cv2.imwrite(original_path, image)

    start_time = time.time()
    results = model.predict(source=image, conf=CONFIDENCE_THRESHOLD, verbose=False)
    elapsed = time.time() - start_time
    result = results[0]

    annotated = image.copy()
    detections_found = 0
    best_species = "No parrot detected"
    best_confidence = 0.0
    detected_list = []

    box_color = (34, 87, 46)       # forest-green in BGR
    label_bg_color = (17, 54, 27)  # dark-green in BGR

    for box in result.boxes:
        x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
        confidence = float(box.conf[0])
        class_id = int(box.cls[0])
        species_name = model.names.get(class_id, f"Class {class_id}")

        detections_found += 1
        detected_list.append({"species": species_name, "confidence": round(confidence * 100, 2)})

        if confidence > best_confidence:
            best_confidence = confidence
            best_species = species_name

        cv2.rectangle(annotated, (x1, y1), (x2, y2), box_color, 3)
        label_text = f"{species_name} {confidence * 100:.1f}%"
        (text_w, text_h), _ = cv2.getTextSize(label_text, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
        label_y_top = max(y1 - text_h - 12, 0)
        cv2.rectangle(annotated, (x1, label_y_top), (x1 + text_w + 10, label_y_top + text_h + 10),
                      label_bg_color, -1)
        cv2.putText(annotated, label_text, (x1 + 5, label_y_top + text_h + 3),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2, cv2.LINE_AA)

    cv2.imwrite(result_path, annotated)

    confidence_display = f"{best_confidence * 100:.2f}%" if detections_found > 0 else "N/A"
    species_info = get_parrot_info(best_species) if detections_found > 0 else None

    return {
        "original_image": original_filename,
        "result_image": result_filename,
        "species": best_species,
        "confidence": confidence_display,
        "detections_found": detections_found,
        "detected_list": detected_list,
        "detection_time": f"{elapsed:.3f}",
        "info": species_info,
    }


# ------------------------------------------------------------------------------------
# STEP 6: Routes
# ------------------------------------------------------------------------------------
@app.route("/")
def index():
    """Home / landing page: hero banner, about section, upload + camera UI."""
    model_error = model_load_error if model is None else None
    return render_template("index.html", model_error=model_error)


@app.route("/predict", methods=["POST"])
def predict():
    """Handles the 'Upload Image' form submission."""
    if model is None:
        flash(model_load_error or "Model is not available.", "danger")
        return redirect(url_for("index"))

    if "image" not in request.files or request.files["image"].filename == "":
        flash("No image selected. Please choose a file.", "warning")
        return redirect(url_for("index"))

    file = request.files["image"]

    if not allowed_file(file.filename):
        flash("Invalid file type. Please upload a PNG, JPG, JPEG, or WEBP image.", "warning")
        return redirect(url_for("index"))

    filename = secure_filename(file.filename)
    file_bytes = np.frombuffer(file.read(), np.uint8)
    image = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)

    if image is None:
        flash("Could not read the uploaded image. Please try a different file.", "danger")
        return redirect(url_for("index"))

    try:
        data = run_detection(image, "upload")
    except Exception as e:
        flash(f"Detection failed: {e}", "danger")
        return redirect(url_for("index"))

    return render_template("result.html", source="upload", **data)


@app.route("/camera_predict", methods=["POST"])
def camera_predict():
    """Handles an image captured from the browser webcam (sent as base64 JSON/form data)."""
    if model is None:
        flash(model_load_error or "Model is not available.", "danger")
        return redirect(url_for("index"))

    image_data = request.form.get("image_data")
    if not image_data:
        flash("No image captured from the camera. Please try again.", "warning")
        return redirect(url_for("index"))

    try:
        image = decode_base64_image(image_data)
    except Exception:
        flash("Could not process the captured image. Please try again.", "danger")
        return redirect(url_for("index"))

    if image is None:
        flash("Could not process the captured image. Please try again.", "danger")
        return redirect(url_for("index"))

    try:
        data = run_detection(image, "camera")
    except Exception as e:
        flash(f"Detection failed: {e}", "danger")
        return redirect(url_for("index"))

    return render_template("result.html", source="camera", **data)


@app.route("/download/<filename>")
def download_result(filename):
    """Lets the user download the annotated result image."""
    safe_name = secure_filename(filename)
    return send_from_directory(app.config["RESULT_FOLDER"], safe_name, as_attachment=True)


# ------------------------------------------------------------------------------------
# STEP 7: Run the Flask development server
# ------------------------------------------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
