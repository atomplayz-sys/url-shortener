FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN mkdir -p /data

ENV PORT=8000
EXPOSE 8000

CMD ["sh", "-c", "exec gunicorn -b 0.0.0.0:${PORT} run:app"]
