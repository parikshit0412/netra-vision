# Use official lightweight Python image
FROM python:3.11-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Set working directory inside container
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy and install python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code
COPY . .

# Create uploads directory if not present
RUN mkdir -p uploads

# Ensure entrypoint script is executable
RUN chmod +x entrypoint.sh

# Expose FastAPI (8000) and Streamlit (8501) ports
EXPOSE 8000 8501

# Run the startup script that launches both FastAPI backend and Streamlit UI
ENTRYPOINT ["./entrypoint.sh"]
