FROM python:3.11-slim

WORKDIR /app

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY agents.py .
COPY app.py .
COPY static/ ./static/

# Expose port (will be overridden by PORT env var)
EXPOSE 5001

# Use gunicorn for production with proper PORT handling
CMD sh -c "gunicorn --bind 0.0.0.0:${PORT:-5001} --workers 1 --timeout 300 --graceful-timeout 30 app:app"

