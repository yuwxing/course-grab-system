FROM python:3.11-slim

LABEL maintainer="your-email@example.com"
LABEL description="AI Voice Production and Broadcasting System"

WORKDIR /app

RUN apt-get update && apt-get install -y \
    ffmpeg \
    libsndfile1 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN mkdir -p uploads audio_output

ENV FLASK_APP=teaching_system.web.app:create_app
ENV FLASK_ENV=production
ENV PYTHONUNBUFFERED=1

EXPOSE 5000

HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:5000/ || exit 1

CMD ["gunicorn", "-c", "gunicorn_config.py", "teaching_system.web.app:create_app()"]
