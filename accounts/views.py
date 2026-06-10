"""
This file handles the core authentication flow using facial recognition.
It contains views for user registration and login, along with helper 
functions for extracting facial regions of interest (ROI) and comparing 
them using OpenCV. These views process base64 encoded images sent from 
the frontend, perform facial similarity checks, and manage user sessions.
"""

import base64
import logging
import os
import tempfile
from pathlib import Path
from typing import Optional, Tuple

import cv2
import numpy as np

from django.contrib.auth.models import User
from django.db import IntegrityError
from django.conf import settings
from django.core.files.base import ContentFile
from django.http import JsonResponse, HttpRequest, HttpResponse
from django.shortcuts import render, redirect
from django.views.decorators.csrf import csrf_exempt

from .models import UserImages

logger = logging.getLogger(__name__)

# ===========================================================================
# Core Utility Functions (Face Processing & Image Handling)
# ===========================================================================

def clean_base64_string(raw_b64_data: str) -> str:
    """
    Strips the 'data:image/jpeg;base64,' prefix from frontend canvas/video captures.
    Ensures pure base64 string for decoding.
    """
    if "," in raw_b64_data:
        return raw_b64_data.split(",", 1)[1]
    return raw_b64_data


def get_face_roi(image_path: str) -> Optional[np.ndarray]:
    """
    Reads an image from a path, detects a face using Haar cascades,
    and returns the grayscale face ROI resized to 200x200.
    """
    # -----------------------------------------------------------------------
    # Logical Breakdown: Face Detection
    # 1. Load image and convert to Grayscale (Haar cascades require 2D arrays).
    # 2. Apply pre-trained Haar cascade classifier to detect frontal faces.
    # 3. If multiple faces exist, isolate the largest one (bounding box area).
    # 4. Crop and resize to standard dimensions (200x200) for consistent comparison.
    # -----------------------------------------------------------------------
    
    img = cv2.imread(image_path)
    if img is None:
        logger.error(f"Could not read image from path: {image_path}")
        return None
        
    gray_image = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    cascade_path = os.path.join(cv2.data.haarcascades, 'haarcascade_frontalface_default.xml')
    face_cascade = cv2.CascadeClassifier(cascade_path)
    
    faces = face_cascade.detectMultiScale(
        gray_image,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(30, 30)
    )
    
    if len(faces) == 0:
        logger.warning(f"No faces detected in image: {image_path}")
        return None
        
    # Isolate the largest face detected based on bounding box area (width * height)
    (x, y, w, h) = max(faces, key=lambda rect: rect[2] * rect[3])
    face_roi = gray_image[y:y+h, x:x+w]
    
    return cv2.resize(face_roi, (200, 200))


def compare_faces(stored_roi: np.ndarray, uploaded_roi: np.ndarray) -> float:
    """
    Compares two face ROIs using Histogram Correlation (70%) and Mean Squared Error (30%).
    Returns a combined similarity score from 0.0 to 1.0 (1.0 = perfect match).
    """
    # -----------------------------------------------------------------------
    # Logical Breakdown: Multi-Metric Scoring
    # 1. Histogram Correlation: Evaluates global lighting and structural distribution.
    # 2. MSE (Mean Squared Error): Evaluates strict pixel-by-pixel intensity differences.
    # 3. Blended Score: Prevents false positives caused by relying purely on one metric.
    # -----------------------------------------------------------------------
    
    # 1. Histogram Correlation
    hist_stored = cv2.calcHist([stored_roi], [0], None, [256], [0, 256])
    cv2.normalize(hist_stored, hist_stored, alpha=0, beta=1, norm_type=cv2.NORM_MINMAX)
    
    hist_uploaded = cv2.calcHist([uploaded_roi], [0], None, [256], [0, 256])
    cv2.normalize(hist_uploaded, hist_uploaded, alpha=0, beta=1, norm_type=cv2.NORM_MINMAX)
    
    hist_similarity = cv2.compareHist(hist_stored, hist_uploaded, cv2.HISTCMP_CORREL)
    
    # 2. Mean Squared Error (MSE) similarity
    mse_error = np.sum((stored_roi.astype("float") - uploaded_roi.astype("float")) ** 2)
    mse_error /= float(stored_roi.shape[0] * stored_roi.shape[1])
    mse_similarity = max(0.0, 1.0 - (mse_error / 10000.0)) # Empirically bounded threshold
    
    # 3. Combine scores
    combined_similarity = (hist_similarity * 0.7) + (mse_similarity * 0.3)
    return float(combined_similarity)


def _save_temp_image(image_b64: str) -> str:
    """
    Decodes a base64 string and saves it to a temporary file.
    Returns the absolute file path.
    """
    try:
        face_bytes = base64.b64decode(image_b64)
    except Exception as exc:
        logger.error(f"Failed to decode base64 image data: {exc}")
        raise ValueError("Invalid base64 image data provided.")

    temp_dir = Path(settings.MEDIA_ROOT) / "tmp_faces"
    temp_dir.mkdir(parents=True, exist_ok=True)

    # delete=False ensures the file persists long enough for OpenCV to read it
    with tempfile.NamedTemporaryFile(suffix=".jpg", dir=str(temp_dir), delete=False) as tmp_file:
        tmp_file.write(face_bytes)
        return str(Path(tmp_file.name).resolve())


# ===========================================================================
# View Controllers
# ===========================================================================

def index(request: HttpRequest) -> HttpResponse:
    """Redirects the root URL to the authentication login page."""
    return redirect("accounts:login")


@csrf_exempt
def register_page(request: HttpRequest) -> HttpResponse:
    """
    Handles user registration: creates a User model and stores the base64 face.
    """
    if request.method != "POST":
        return render(request, "register.html")

    username = request.POST.get("username", "").strip()
    face_image_data = request.POST.get("face_image", "")

    if not username or not face_image_data:
        return JsonResponse({"status": "error", "message": "Username and face image are required."}, status=400)

    face_image_data = clean_base64_string(face_image_data)

    try:
        face_bytes = base64.b64decode(face_image_data)
    except Exception as exc:
        logger.warning(f"Registration failed for '{username}' due to invalid base64 image: {exc}")
        return JsonResponse({"status": "error", "message": "Invalid image data format."}, status=400)

    face_file = ContentFile(face_bytes, name=f"{username}_face.jpg")

    try:
        user = User.objects.create_user(username=username)
        UserImages.objects.create(user=user, face_image=face_file)
        logger.info(f"Successfully registered user: {username}")
        return JsonResponse({"status": "success", "message": "User registered successfully! You can now login."})
        
    except IntegrityError:
        logger.warning(f"Registration failed, username already exists: {username}")
        return JsonResponse({"status": "error", "message": "Username already exists."}, status=400)
    except Exception as exc:
        logger.exception(f"Unexpected database error while creating user {username}: {exc}")
        return JsonResponse({"status": "error", "message": "Internal server error during registration."}, status=500)


@csrf_exempt
def login_user(request: HttpRequest) -> HttpResponse:
    """
    Authenticates a user by matching live camera capture against their stored DB image.
    """
    if request.method != "POST":
        return render(request, "login.html")

    username = request.POST.get("username", "").strip()
    face_image_data = request.POST.get("face_image", "")

    if not username or not face_image_data:
        return JsonResponse({"status": "error", "message": "Username and face image are required."}, status=400)

    temp_uploaded_path = None

    try:
        # 1. Validate User and Retrieve Stored Record
        user = User.objects.get(username=username)
        user_image_record = UserImages.objects.filter(user=user).first()
        
        if not user_image_record or not user_image_record.face_image:
            return JsonResponse({"status": "error", "message": "No enrolled face found. Please register."}, status=400)

        stored_face_path = str(Path(user_image_record.face_image.path).resolve())
        if not os.path.exists(stored_face_path):
            return JsonResponse({"status": "error", "message": "Stored image missing on server."}, status=500)

        # 2. Process Live Upload
        face_image_data = clean_base64_string(face_image_data)
        temp_uploaded_path = _save_temp_image(face_image_data)

        # 3. Extract Facial Features (ROIs)
        stored_face_roi = get_face_roi(stored_face_path)
        if stored_face_roi is None:
            return JsonResponse({"status": "error", "message": "Could not detect a face in your registered image."}, status=400)
            
        uploaded_face_roi = get_face_roi(temp_uploaded_path)
        if uploaded_face_roi is None:
            return JsonResponse({"status": "error", "message": "Could not detect a face in live capture. Adjust lighting."}, status=400)

        # 4. Execute Comparison Engine
        similarity = compare_faces(stored_face_roi, uploaded_face_roi)
        logger.info(f"Similarity score for '{username}': {similarity:.2f}")
        
        MATCH_THRESHOLD = 0.60
        
        if similarity >= MATCH_THRESHOLD:
            return JsonResponse({
                "status": "success",
                "message": f"Login successful! Welcome, {username}.",
                "similarity": round(similarity, 2),
            })
        else:
            return JsonResponse({
                "status": "error",
                "message": "Face did not match. Please try again.",
                "similarity": round(similarity, 2),
            }, status=401)

    except User.DoesNotExist:
        logger.warning(f"Login failed: User '{username}' does not exist.")
        return JsonResponse({"status": "error", "message": "User not found. Please register first."}, status=404)
        
    except Exception as exc:
        logger.exception(f"Unexpected error for user '{username}': {exc}")
        return JsonResponse({"status": "error", "message": "An internal server error occurred."}, status=500)
        
    finally:
        # 5. Guaranteed Cleanup (Prevents Docker container storage overflow)
        if temp_uploaded_path and os.path.exists(temp_uploaded_path):
            try:
                os.remove(temp_uploaded_path)
            except OSError as cleanup_error:
                logger.error(f"Failed to delete temp file {temp_uploaded_path}: {cleanup_error}")