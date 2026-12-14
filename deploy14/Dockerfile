FROM python:3.13-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends gcc libpq-dev && rm -rf /var/lib/apt/lists/*
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt gunicorn redis psycopg[binary]
COPY . /app
RUN groupadd -g 10001 app && useradd -u 10001 -g app app && mkdir -p /vol/static /vol/media && chown -R app:app /vol
USER app
CMD ["sh", "deploy14/start.sh"]
