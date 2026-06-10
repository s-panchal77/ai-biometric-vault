# 🔒 AI Biometric Vault - Django Face Auth Service

A robust, lightweight Django-based face authentication project that supports webcam-based registration and secure login using real-time face matching. Built with a standalone Dockerized architecture for seamless deployment.

## ✨ Features
- **Dockerized Architecture**: Fully isolated environment using Docker and Docker Compose. No local dependency conflicts.
- **Zero Heavy Dependencies**: Uses standard OpenCV instead of heavy frameworks like TensorFlow or DeepFace, keeping the image size extremely lightweight (~40MB core).
- **Real-Time Webcam UI**: Modern, dark-mode premium UI (Deep Slate aesthetic) with live camera feed and interactive face-guides.
- **Dynamic Face Capture**: Automatically matches the user's camera resolution to prevent distorted captures.
- **Advanced Face-Based Login Flow**: Compares captured faces against the database using a custom multi-metric scoring engine (Histogram Correlation + Mean Squared Error).
- **Responsive Design**: Works beautifully on both desktop and mobile web views.

## 🛠️ Tech Stack
- **Backend**: Django (Python 3.11+)
- **Face Recognition**: `opencv-python` and `numpy`
- **Infrastructure**: Docker, Docker Compose
- **Database**: SQLite (Default)
- **Frontend**: HTML5, CSS3 (Glassmorphism UI), JavaScript (MediaDevices API)

## 📁 Project Structure
```text
ai-biometric-vault/
├── accounts/          # Core auth logic, views, models, and UI templates
├── facere/            # Django project settings and root URLs
├── media/             # Runtime face file storage for registered users (ignored in git)
├── docker-compose.yml # Container orchestration configuration
├── Dockerfile         # Docker image blueprint
└── manage.py          # Django execution script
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
