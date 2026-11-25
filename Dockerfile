FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .

RUN python -m pip install --no-cache-dir -r requirements.txt

# Install LogiAI as a Python package
COPY pyproject.toml /tmp/build/
COPY logiai/ /tmp/build/logiai/
RUN pip install --no-cache-dir --no-deps /tmp/build && rm -rf /tmp/build

# Copy application data and model files
COPY data/ ./data/
COPY models/ ./models/

EXPOSE 8000

CMD ["python", "-m", "uvicorn", "logiai.api.main:app", "--host", "0.0.0.0", "--port", "8000"]