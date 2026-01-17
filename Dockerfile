# ItsPTV Dockerfile
# Production-ready multi-channel IPTV broadcasting platform

FROM ubuntu:22.04

LABEL maintainer="ItsPTV"
LABEL description="Multi-channel IPTV broadcasting platform"
LABEL version="1.0.0"

# Prevent interactive prompts during build
ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1

# Install system dependencies
RUN apt-get update && apt-get install -y \
    ffmpeg \
    python3.10 \
    python3-pip \
    nginx \
    supervisor \
    curl \
    net-tools \
    iproute2 \
    && rm -rf /var/lib/apt/lists/*

# Verify FFmpeg installation
RUN ffmpeg -version

# Create application directory
WORKDIR /app

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip3 install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p /var/itsptv \
    /var/itsptv/logs \
    /var/log/nginx \
    /var/log/supervisor \
    /etc/itsptv

# Install ItsPTV CLI
RUN pip3 install -e .

# Copy default configuration
COPY config.sample.yaml /etc/itsptv/config.yaml

# Copy nginx configuration
COPY docker/nginx.conf /etc/nginx/nginx.conf

# Copy supervisor configuration
COPY docker/supervisord.conf /etc/supervisor/conf.d/supervisord.conf

# Expose ports
# 1935-1945: RTMP ingest ports (10 channels)
# 8080: HTTP/HLS delivery
# 5000-5010: UDP multicast (optional)
EXPOSE 1935-1945 8080

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:8080/status || exit 1

# Set volumes for persistence
VOLUME ["/var/itsptv", "/etc/itsptv"]

# Entry point
COPY docker/entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

ENTRYPOINT ["/entrypoint.sh"]
CMD ["supervisord", "-c", "/etc/supervisor/conf.d/supervisord.conf"]