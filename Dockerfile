# Dockerfile for Mapping Tables Automation Tool
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p output logs examples

# Make scripts executable
RUN chmod +x setup.sh test_setup.py

# Set environment variables
ENV PYTHONPATH=/app/src
ENV OLLAMA_HOST=http://ollama:11434

# Expose port (if needed for web interface)
EXPOSE 8000

# Default command
CMD ["python", "main.py", "--help"]