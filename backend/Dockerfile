FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

# Render tells the app which port to use through the PORT variable. Locally it isn't set,
# so ${PORT:-8000} falls back to 8000. "sh -c" is needed so the variable gets filled in,
# and "exec" makes uvicorn replace the shell so it receives stop signals directly.
CMD ["sh", "-c", "exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
