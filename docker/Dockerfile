# Use Python 3.9 slim image
FROM python:3.9-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    libgl1-mesa-glx \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    libgthread-2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p uploads processed data/models logs

# Set environment variables
ENV PYTHONPATH=/app
ENV FLASK_APP=src/api/app.py
ENV FLASK_ENV=production

# Expose ports
EXPOSE 5000 8501

# Create startup script
RUN echo '#!/bin/bash\n\
# Start API server in background\n\
cd /app && python src/api/app.py &\n\
# Start Streamlit dashboard\n\
cd /app && streamlit run src/dashboard/dashboard.py --server.port=8501 --server.address=0.0.0.0\n\
' > /app/start.sh && chmod +x /app/start.sh

# Default command
CMD ["/app/start.sh"]
