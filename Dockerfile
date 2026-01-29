# Production-grade Dockerfile for PhantomUX
FROM python:3.12-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PIP_NO_CACHE_DIR=1

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements and install
COPY requirements.txt .
RUN pip install --upgrade pip && \
    pip install -r requirements.txt

# Copy source code and Resources
COPY phantomux/ ./phantomux/
COPY Resources/ ./Resources/
COPY setup.py .
COPY README.md .

# Install the package
RUN pip install -e .

# Create reports directory
RUN mkdir -p reports

# Expose ports for Web Dashboard and Worker mode
EXPOSE 8000
EXPOSE 9000

# Set entrypoint
ENTRYPOINT ["phantomux"]
CMD ["--help"]
