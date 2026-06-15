# Docker Service Monitor 🐳

轻量 Docker 容器健康监控看板。扫描本地 Docker 容器状态，提供美观的 Web 仪表盘。

## 功能

- 实时查看所有容器状态（运行中/已停止/异常）
- 资源使用概览（CPU、内存、网络）
- 简洁美观的 Web 界面
- 支持 Docker Compose 项目分组

## 快速开始

```bash
# 安装依赖
pip install -r requirements.txt

# 启动监控服务
python server.py

# 打开浏览器访问
# http://localhost:8080
```

## Docker 部署

```bash
docker compose up -d
```

## 项目结构

```
docker-service-monitor/
├── monitor.py      # Docker 状态采集核心
├── server.py       # Web 服务 + API
├── static/
│   └── index.html  # 前端看板
├── requirements.txt
└── README.md
```
