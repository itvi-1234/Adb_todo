# Image for the Django API (the "api" service).
# The React app and MongoDB use official images directly, see docker-compose.yml.
FROM python:3.14-slim

# PYTHONUNBUFFERED: show Python logs immediately in `docker logs`.
# PYTHONDONTWRITEBYTECODE: don't write .pyc files into the mounted code folder.
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    MONGO_HOST=mongo \
    MONGO_PORT=27017

# Install dependencies in their own layer, so it is only rebuilt when requirements.txt changes.
# The code itself is not copied: docker-compose mounts src/ at /src.
COPY src/requirements.txt /requirements.txt
RUN pip install --no-cache-dir --root-user-action=ignore -r /requirements.txt
