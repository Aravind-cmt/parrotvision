/* ============================================================
   Parrot Species Detection — script.js
   Handles: image upload preview/validation, webcam capture,
            loading spinner, and camera modal lifecycle.
   ============================================================ */

document.addEventListener("DOMContentLoaded", function () {

  /* ---------------------------------------------------------
     0. Shared helpers
  --------------------------------------------------------- */
  const MAX_FILE_SIZE_MB = 16;
  const ALLOWED_TYPES = ["image/png", "image/jpeg", "image/jpg", "image/webp"];

  const loadingOverlay = document.getElementById("loadingOverlay");
  function showLoading() {
    if (loadingOverlay) loadingOverlay.classList.remove("d-none");
  }

  /* ---------------------------------------------------------
     1. UPLOAD: dropzone, preview, validation
  --------------------------------------------------------- */
  const dropZone = document.getElementById("dropZone");
  const imageInput = document.getElementById("imageInput");
  const dropZoneContent = document.getElementById("dropZoneContent");
  const imagePreview = document.getElementById("imagePreview");
  const detectUploadBtn = document.getElementById("detectUploadBtn");
  const uploadForm = document.getElementById("uploadForm");

  function validateFile(file) {
    if (!file) return false;
    if (!ALLOWED_TYPES.includes(file.type)) {
      alert("Invalid file type. Please choose a PNG, JPG, JPEG, or WEBP image.");
      return false;
    }
    if (file.size > MAX_FILE_SIZE_MB * 1024 * 1024) {
      alert(`File is too large. Please choose an image under ${MAX_FILE_SIZE_MB}MB.`);
      return false;
    }
    return true;
  }

  function handleFile(file) {
    if (!validateFile(file)) {
      imageInput.value = "";
      detectUploadBtn.disabled = true;
      return;
    }
    const reader = new FileReader();
    reader.onload = function (e) {
      imagePreview.src = e.target.result;
      imagePreview.classList.remove("d-none");
      dropZoneContent.classList.add("d-none");
      detectUploadBtn.disabled = false;
    };
    reader.readAsDataURL(file);
  }

  if (dropZone) {
    dropZone.addEventListener("click", () => imageInput.click());

    imageInput.addEventListener("change", () => {
      if (imageInput.files && imageInput.files[0]) handleFile(imageInput.files[0]);
    });

    ["dragenter", "dragover"].forEach((evt) => {
      dropZone.addEventListener(evt, (e) => {
        e.preventDefault();
        dropZone.classList.add("dragover");
      });
    });

    ["dragleave", "drop"].forEach((evt) => {
      dropZone.addEventListener(evt, (e) => {
        e.preventDefault();
        dropZone.classList.remove("dragover");
      });
    });

    dropZone.addEventListener("drop", (e) => {
      const file = e.dataTransfer.files[0];
      if (file) {
        imageInput.files = e.dataTransfer.files;
        handleFile(file);
      }
    });
  }

  if (uploadForm) {
    uploadForm.addEventListener("submit", function (e) {
      if (!imageInput.files || !imageInput.files[0]) {
        e.preventDefault();
        alert("Please choose an image first.");
        return;
      }
      showLoading();
    });
  }

  /* ---------------------------------------------------------
     2. CAMERA: open, stream, capture, retake, detect
  --------------------------------------------------------- */
  const cameraModalEl = document.getElementById("cameraModal");
  const videoElement = document.getElementById("videoElement");
  const canvasElement = document.getElementById("canvasElement");
  const capturedPreview = document.getElementById("capturedPreview");
  const cameraStatusText = document.getElementById("cameraStatusText");

  const captureBtn = document.getElementById("captureBtn");
  const retakeBtn = document.getElementById("retakeBtn");
  const detectCameraBtn = document.getElementById("detectCameraBtn");

  const cameraForm = document.getElementById("cameraForm");
  const cameraImageDataInput = document.getElementById("cameraImageData");

  let mediaStream = null;
  let capturedDataURL = null;

  async function startCamera() {
    cameraStatusText.textContent = "Requesting camera access…";
    try {
      // Try multiple camera access strategies for better compatibility
      let constraints = [
        { video: { facingMode: "environment" }, audio: false },  // Rear camera (mobile)
        { video: { facingMode: "user" }, audio: false },         // Front camera (mobile)
        { video: true, audio: false }                             // Any available camera
      ];

      let cameraAccessError = null;
      for (let constraint of constraints) {
        try {
          mediaStream = await navigator.mediaDevices.getUserMedia(constraint);
          break; // Success! Exit the loop
        } catch (err) {
          cameraAccessError = err;
          continue; // Try next constraint
        }
      }

      if (!mediaStream) {
        throw cameraAccessError || new Error("No camera available");
      }

      videoElement.srcObject = mediaStream;
      videoElement.classList.remove("d-none");
      capturedPreview.classList.add("d-none");
      cameraStatusText.textContent = "Camera live — center the parrot and capture.";

      captureBtn.classList.remove("d-none");
      retakeBtn.classList.add("d-none");
      detectCameraBtn.classList.add("d-none");
    } catch (err) {
      console.error("Camera error:", err);
      let errorMsg = "Could not access the camera. ";
      
      if (err.name === "NotAllowedError") {
        errorMsg += "Camera permission was denied. Please allow camera access in your browser settings.";
      } else if (err.name === "NotFoundError") {
        errorMsg += "No camera device found on this computer.";
      } else if (err.name === "NotReadableError") {
        errorMsg += "Camera is already in use by another application.";
      } else {
        errorMsg += "Please allow camera permission and try again.";
      }
      
      cameraStatusText.textContent = errorMsg;
    }
  }

  function stopCamera() {
    if (mediaStream) {
      mediaStream.getTracks().forEach((track) => track.stop());
      mediaStream = null;
    }
  }

  if (cameraModalEl) {
    cameraModalEl.addEventListener("shown.bs.modal", startCamera);

    cameraModalEl.addEventListener("hidden.bs.modal", function () {
      stopCamera();
      capturedDataURL = null;
      videoElement.classList.remove("d-none");
      capturedPreview.classList.add("d-none");
      captureBtn.classList.remove("d-none");
      retakeBtn.classList.add("d-none");
      detectCameraBtn.classList.add("d-none");
    });
  }

  if (captureBtn) {
    captureBtn.addEventListener("click", function () {
      const width = videoElement.videoWidth;
      const height = videoElement.videoHeight;
      if (!width || !height) return;

      canvasElement.width = width;
      canvasElement.height = height;
      const ctx = canvasElement.getContext("2d");
      ctx.drawImage(videoElement, 0, 0, width, height);

      capturedDataURL = canvasElement.toDataURL("image/jpeg", 0.92);
      capturedPreview.src = capturedDataURL;

      videoElement.classList.add("d-none");
      capturedPreview.classList.remove("d-none");
      cameraStatusText.textContent = "Photo captured. Detect now or retake.";

      captureBtn.classList.add("d-none");
      retakeBtn.classList.remove("d-none");
      detectCameraBtn.classList.remove("d-none");
    });
  }

  if (retakeBtn) {
    retakeBtn.addEventListener("click", function () {
      capturedDataURL = null;
      videoElement.classList.remove("d-none");
      capturedPreview.classList.add("d-none");
      cameraStatusText.textContent = "Camera live — center the parrot and capture.";

      captureBtn.classList.remove("d-none");
      retakeBtn.classList.add("d-none");
      detectCameraBtn.classList.add("d-none");
    });
  }

  if (detectCameraBtn) {
    detectCameraBtn.addEventListener("click", function () {
      if (!capturedDataURL) {
        alert("Please capture a photo first.");
        return;
      }
      cameraImageDataInput.value = capturedDataURL;
      showLoading();
      stopCamera();
      cameraForm.submit();
    });
  }

  /* ---------------------------------------------------------
     3. Auto-open camera modal (used by "Open Camera Again"
        button on the result page, e.g. index?open_camera=1)
  --------------------------------------------------------- */
  const urlParams = new URLSearchParams(window.location.search);
  if (urlParams.get("open_camera") === "1" && cameraModalEl && window.bootstrap) {
    const modalInstance = new bootstrap.Modal(cameraModalEl);
    modalInstance.show();
  }

  const navCameraLink = document.getElementById("navCameraLink");
  if (navCameraLink) {
    navCameraLink.addEventListener("click", function (e) {
      e.preventDefault();
      document.getElementById("detect").scrollIntoView({ behavior: "smooth" });
      const modalInstance = bootstrap.Modal.getOrCreateInstance(cameraModalEl);
      modalInstance.show();
    });
  }

  const heroCameraBtn = document.getElementById("heroCameraBtn");
  if (heroCameraBtn) {
    heroCameraBtn.addEventListener("click", function (e) {
      e.preventDefault();
      document.getElementById("detect").scrollIntoView({ behavior: "smooth" });
      setTimeout(() => {
        const modalInstance = bootstrap.Modal.getOrCreateInstance(cameraModalEl);
        modalInstance.show();
      }, 400);
    });
  }

});
