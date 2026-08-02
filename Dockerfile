FROM python:3.11-slim

WORKDIR /app

# We MUST install gcc because our backend literally acts as a C compiler!
RUN apt-get update && apt-get install -y gcc libc-dev && rm -rf /var/lib/apt/lists/*

# Copy the whole backend project
COPY . .

# Install Python dependencies from pyproject.toml
RUN pip install .

# Expose port 8000 and run FastAPI
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
