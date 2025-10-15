FROM python:3.13-slim

RUN apt-get update && apt-get install -y \
    chromium-driver \
    chromium \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY ./app/ /app

RUN pip install --upgrade pip
RUN pip install -r /app/requirements.txt

RUN mkdir -p /app/targets

# Default command
CMD ["python3", "/app/watch.py"]