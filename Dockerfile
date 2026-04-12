FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies (including Playwright Chromium deps)
RUN apt-get update && apt-get install -y \
    git \
    ffmpeg \
    libsm6 \
    libxext6 \
    libnss3 \
    libnspr4 \
    libatk1.0-0 \
    libatk-bridge2.0-0 \
    libcups2 \
    libdrm2 \
    libdbus-1-3 \
    libxkbcommon0 \
    libatspi2.0-0 \
    libxcomposite1 \
    libxdamage1 \
    libxfixes3 \
    libxrandr2 \
    libgbm1 \
    libpango-1.0-0 \
    libcairo2 \
    libasound2 \
    libwayland-client0 \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user early so Playwright installs browsers for this user
RUN useradd -m -u 1000 user

# Copy requirements first for caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Switch to non-root user BEFORE installing browsers
# so the browser cache is owned by this user
USER user
ENV HOME=/home/user \
    PATH=/home/user/.local/bin:$PATH

# Install Playwright Chromium for the non-root user
RUN playwright install chromium

# Switch back to root to copy files, then back to user
USER root

# Copy application code
COPY analyzers/ ./analyzers/
COPY scoring/ ./scoring/
COPY salary/ ./salary/
COPY risk_assessment/ ./risk_assessment/
COPY app.py .
COPY leaderboard.py .

# Make sure the non-root user can read everything
RUN chown -R user:user /app

USER user
WORKDIR /app

# Expose Gradio port
EXPOSE 7860

# Run the app
CMD ["python", "app.py"]
