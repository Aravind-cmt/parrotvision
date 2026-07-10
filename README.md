# Parrot Species Detection Using YOLOv8n 🦜

A professional Flask web application that detects parrot species from an **uploaded image** or **live webcam capture**, using a custom-trained YOLOv8n (Ultralytics) model.

**Live Demo**: http://localhost:5000  
**GitHub**: https://github.com/Aravind-cmt/parrotvision

---

## Features ✨

- 🖼️ **Image Upload** - Upload parrot photos (PNG, JPG, JPEG, WEBP)
- 📷 **Live Camera Capture** - Use your webcam to capture parrot images
- 🤖 **YOLOv8n Detection** - Real-time species detection with confidence scores
- 📊 **Detailed Results** - View species info, detection confidence, and annotated images
- 🎨 **Modern UI** - Beautiful responsive design with Bootstrap 5
- 🔒 **Privacy First** - All processing happens on your machine

---

## Tech Stack

- **Backend**: Python 3.10, Flask
- **ML Model**: YOLOv8n (Ultralytics)
- **Image Processing**: OpenCV, NumPy
- **Frontend**: HTML5, CSS3, Bootstrap 5, JavaScript
- **Icons**: Bootstrap Icons

---

## Folder Structure

```
ParrotSpeciesDetection/
│── app.py                    # Flask backend (routes + YOLO inference)
│── best.pt                   # Trained YOLOv8n weights
│── requirements.txt          # Python dependencies
│── README.md                 # This file
│
├── templates/
│     ├── layout.html         # Base template (navbar + footer)
│     ├── index.html          # Home page (hero, about, upload/camera)
│     └── result.html         # Detection results page
│
└── static/
      ├── css/
      │   └── style.css       # Custom styling
      ├── js/
      │   └── script.js       # Frontend functionality
      ├── images/
      │   ├── logo.png
      │   └── hero.jpg
      ├── uploads/            # Original uploaded images
      └── results/            # Annotated detection results
```

---

## Installation & Setup

### Prerequisites
- Python 3.10+
- Git
- Webcam (optional, for camera feature)

### 1. Clone the Repository

```bash
git clone https://github.com/Aravind-cmt/parrotvision.git
cd parrotvision
```

### 2. Create a Virtual Environment

```bash
python3.10 -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Add your trained model

Place your trained YOLOv8n weights file in the project root, next to `app.py`,
and rename it to:

```
best.pt
```

### 4. Run the app

```bash
python app.py
```

Open your browser at **http://127.0.0.1:5000**

> **Note on the camera feature:** browsers only allow webcam access
> (`getUserMedia`) on `localhost` or over `HTTPS`. Running on `127.0.0.1` /
> `localhost` during development works out of the box.

---

## Routes

| Route              | Method | Purpose                                             |
|---------------------|--------|------------------------------------------------------|
| `/`                 | GET    | Home page (hero, about, upload/camera UI)             |
| `/predict`          | POST   | Handles uploaded-image detection                      |
| `/camera_predict`   | POST   | Handles webcam-captured image detection                |
| `/download/<file>`  | GET    | Downloads the annotated result image                    |

---

## How It Works

1. The YOLOv8n model is loaded **once** at startup (not per-request) for speed.
2. **Upload flow:** user selects/drags an image → `/predict` → OpenCV decodes
   it → YOLO runs inference → bounding boxes + labels are drawn → result page
   shows the original & annotated images, species, confidence, detection
   time, and parrot facts.
3. **Camera flow:** JavaScript opens the webcam via `getUserMedia`, the user
   captures a frame, it's base64-encoded and POSTed to `/camera_predict`,
   which follows the same detection pipeline.
4. The result page lets the user **download** the annotated image, **detect
   another image**, **open the camera again**, or go **home**.

---

## Notes

- Confidence threshold is `0.4` — change `CONFIDENCE_THRESHOLD` in `app.py`.
- Allowed upload types: `.png`, `.jpg`, `.jpeg`, `.webp` (max 16 MB).
- If `best.pt` is missing, the home page shows a friendly warning instead of
  crashing the server.
- `static/images/logo.png` and `static/images/hero.jpg` are generated
  placeholder graphics in the forest-green theme — swap them with your own
  logo/photo for a fully custom look.
- This uses Flask's built-in development server (`debug=True`). For
  production, use a proper WSGI server (e.g. `gunicorn`) and set
  `debug=False`.

---

## Developer

**Project:** Parrot Species Detection Using YOLOv8n
**Developer:** Your Name
**Purpose:** Final-year AI project demonstration
