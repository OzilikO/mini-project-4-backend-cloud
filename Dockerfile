# Container image of backend-cloud (Backend server 2).
# Built and started on the Azure VM by the CD workflow (.github/workflows/cd_azure_vm.yaml).

# Small official Python image (Debian "slim" = no compilers or docs).
FROM python:3.12-slim

# Print logs immediately (no buffering) so "docker logs" shows them live,
# and do not write .pyc files into the image.
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

# Install the dependencies first: this layer is cached and only rebuilt
# when requirements.txt changes, so code-only releases build in seconds.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Then copy the application code (files in .dockerignore are left out).
COPY . .

# Run as a normal user instead of root (safer if the app were ever broken into).
RUN useradd --create-home appuser
USER appuser

# The port gunicorn listens on inside the container.
EXPOSE 8000

# gunicorn = production web server for Django (runserver is for development only).
#   --workers 2          two processes, enough for a small 1-vCPU VM
#   --access-logfile -   print one line per request to stdout -> docker logs
CMD ["gunicorn", "cloudsite.wsgi:application", \
     "--bind", "0.0.0.0:8000", \
     "--workers", "2", \
     "--access-logfile", "-"]
