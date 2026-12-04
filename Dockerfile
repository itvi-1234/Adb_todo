FROM python:3.14-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

COPY src/requirements.txt /requirements.txt
RUN pip install --no-cache-dir --root-user-action=ignore -r /requirements.txt

# The code is not copied in: docker-compose mounts src/ at /src.
RUN useradd --create-home app
USER app
WORKDIR /src/rest
EXPOSE 8000
