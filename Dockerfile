# -------------------------------------------------------------
# Optimized Dockerfile for OpenCV-based Face Authentication
# -------------------------------------------------------------
FROM python:3.11-slim

# Set environment variables for Python
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Install minimal system dependencies required for opencv-python-headless
RUN apt-get update && apt-get install -y --no-install-recommends \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Copy the requirements file and install dependencies
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

# Copy the entire project into the container
COPY . /app/

# Expose the Django default port
EXPOSE 8000

# Run migrations and start the server using Gunicorn for robust serving
CMD python manage.py migrate && gunicorn facere.wsgi:application --bind 0.0.0.0:8000 --workers 2