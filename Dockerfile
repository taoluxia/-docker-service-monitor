FROM python:3.11-slim

WORKDIR /app

# 安装 Docker CLI（用于 socket 通信）
RUN apt-get update && apt-get install -y --no-install-recommends \
    docker.io-cli \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8080

CMD ["python", "server.py"]
