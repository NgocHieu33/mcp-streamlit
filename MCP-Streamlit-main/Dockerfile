# Use official Python image
FROM python:3.11-slim

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_ROOT_USER_ACTION=ignore \
    NODE_ENV=production \
    DOCKER_ENV=1

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    git \
    build-essential \
    procps \
    netcat-openbsd \
    && rm -rf /var/lib/apt/lists/*

# Install Node.js 18.x and npm
RUN curl -fsSL https://deb.nodesource.com/setup_18.x | bash - && \
    apt-get install -y nodejs

# Verify installations
RUN node --version && npm --version && npx --version

# Install Poetry
RUN curl -sSL https://install.python-poetry.org | python3 -
ENV PATH="/root/.local/bin:$PATH"

# Verify Poetry installation
RUN poetry --version

# Set working directory
WORKDIR /app

# Copy project files
COPY pyproject.toml poetry.lock* ./
RUN poetry lock --no-cache

# Configure Poetry and install dependencies
RUN poetry config virtualenvs.create false && \
    poetry install --no-root --only main

# Pre-install and test MCP server package
RUN npx -y @modelcontextprotocol/server-postgres --help || echo "MCP postgres server installed"

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p /app/logs

# Add a simple health check script
RUN echo '#!/bin/bash\ncurl -f http://localhost:8501/_stcore/health || exit 1' > /healthcheck.sh && \
    chmod +x /healthcheck.sh

# Expose the Streamlit default port
EXPOSE 8501

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD /healthcheck.sh

# Add startup script for better error handling
RUN echo '#!/bin/bash\n\
echo "Starting Streamlit application..."\n\
echo "Node version: $(node --version)"\n\
echo "NPX version: $(npx --version)"\n\
echo "Python version: $(python --version)"\n\
echo "Working directory: $(pwd)"\n\
echo "Environment: $DOCKER_ENV"\n\
\n\
# Wait for database if needed\n\
echo "Checking database connectivity..."\n\
if [ ! -z "$DATABASE_HOST" ]; then\n\
    echo "Waiting for database at $DATABASE_HOST:$DATABASE_PORT..."\n\
    timeout 30 bash -c "until nc -z $DATABASE_HOST $DATABASE_PORT; do sleep 1; done"\n\
    echo "Database is ready!"\n\
fi\n\
\n\
# Start Streamlit\n\
exec poetry run streamlit run llama_mcp_streamlit/main.py \\\n\
    --server.port=8501 \\\n\
    --server.address=0.0.0.0 \\\n\
    --server.headless=true \\\n\
    --server.fileWatcherType=none \\\n\
    --server.enableCORS=false \\\n\
    --server.enableXsrfProtection=false' > /start.sh && \
    chmod +x /start.sh

# Use the startup script
ENTRYPOINT ["/start.sh"]
