# Django Biometric Auth Service 🔒

A robust, lightweight Django-based face authentication project that supports webcam-based registration and secure login using real-time face matching.

## ✨ Features
- **Zero Heavy Dependencies**: Uses standard OpenCV instead of heavy frameworks like TensorFlow or DeepFace.
- **Real-Time Webcam UI**: Modern, dark-mode premium UI with live camera feed and interactive face-guides.
- **Dynamic Face Capture**: Automatically matches the user's camera resolution to prevent distorted captures.
- **Face-Based Login Flow**: Compares captured faces against the database using optimized Histogram Correlation and Mean Squared Error metrics.
- **Responsive Design**: Works beautifully on both desktop and mobile web views.

## 🛠️ Tech Stack
- **Backend**: Django 5.x / 6.x (Python 3.11+)
- **Face Recognition**: `opencv-python` and `numpy` (Lightning fast, ~40MB total)
- **Database**: SQLite (Default)
- **Frontend**: Vanilla HTML5, CSS3 (Glassmorphism UI), JavaScript (MediaDevices API)

## 📁 Project Structure
```text
face-recognition-authentication-main/
  accounts/          # Core auth logic, views, models, and UI templates
  facere/            # Django project settings and root URLs
  media/user_faces/  # Runtime face file storage for registered users
  manage.py          # Django execution script
```

## 🚀 Execution & Setup Guide

### 1. Clone & Navigate
```bash
git clone <your-repository-url>
cd face-recognition-authentication-main
```

### 2. Set Up Virtual Environment
```powershell
# Create a virtual environment
python -m venv venv

# Activate it (Windows)
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\venv\Scripts\Activate.ps1
```

### 3. Install Requirements
Because we removed the massive 600MB TensorFlow dependency, installation takes seconds:
```bash
pip install django numpy opencv-python
```

### 4. Run Migrations & Start Server
```bash
python manage.py migrate
python manage.py runserver
```

### 5. Access the Application
Open your browser and navigate to: **[http://127.0.0.1:8000/](http://127.0.0.1:8000/)**
- First-time users will be redirected to the Login page.
- Click "Register here" to create an account and capture your face.

## 🛤️ Routes Overview
- `GET /` -> Redirects to login
- `GET /register/` -> Modern Registration UI
- `POST /register/` -> Registers user, decodes Base64 image, and saves to DB
- `GET /login/` -> Modern Login UI
- `POST /login/` -> Authenticates user by comparing webcam capture to DB using OpenCV metrics

## 💡 Important Details for Best Accuracy
- **Lighting**: Ensure your face is evenly lit from the front. Avoid harsh backlighting.
- **Positioning**: Keep your face within the dashed oval guide on the screen.
- **Consistency**: Try to log in using similar lighting conditions to when you registered.
