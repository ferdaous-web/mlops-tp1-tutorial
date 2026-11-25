# Image minimale à adapter. Figer la version de Python utilisée.
FROM python:3.11-slim
# Java 17 requis par PySpark 3.5
RUN apt-get update && apt-get install -y --no-recommends openjdk-17-jre-headless \
    && rm -rf /var/lib/apt/lists/*
ENV JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["python", "src/main.py"]
