"""
Docker Service Monitor - 核心采集引擎
通过 Docker socket 获取容器状态信息
"""

import subprocess
import json
import time
from typing import Optional


class DockerMonitor:
    """采集 Docker 容器状态"""

    def __init__(self, socket_path: str = "/var/run/docker.sock"):
        self.socket_path = socket_path

    def _run_docker_cmd(self, cmd: list[str]) -> Optional[str]:
        """执行 docker CLI 命令"""
        try:
            result = subprocess.run(
                ["docker"] + cmd,
                capture_output=True,
                text=True,
                timeout=10,
            )
            if result.returncode != 0:
                return None
            return result.stdout
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return None

    def get_containers(self) -> list[dict]:
        """获取所有容器状态"""
        output = self._run_docker_cmd([
            "ps", "-a",
            "--format", '{{json .}}',
            "--no-trunc",
        ])
        if not output:
            return []

        containers = []
        for line in output.strip().split("\n"):
            if not line.strip():
                continue
            try:
                raw = json.loads(line)
                containers.append({
                    "id": raw.get("ID", "")[:12],
                    "name": raw.get("Names", "").lstrip("/"),
                    "image": raw.get("Image", ""),
                    "status": raw.get("Status", ""),
                    "state": raw.get("State", ""),
                    "ports": raw.get("Ports", ""),
                    "created": raw.get("CreatedAt", ""),
                    "compose_project": self._get_compose_project(raw),
                })
            except json.JSONDecodeError:
                continue

        return containers

    def _get_compose_project(self, raw: dict) -> Optional[str]:
        """从容器标签中提取 Docker Compose 项目名"""
        labels = raw.get("Labels", "")
        for label in labels.split(","):
            if "com.docker.compose.project" in label:
                return label.split("=")[-1].strip()
        return None

    def get_stats(self) -> dict:
        """获取容器资源使用统计"""
        output = self._run_docker_cmd(["stats", "--no-stream", "--format", "{{json .}}", "--no-trunc"])
        if not output:
            return {}

        stats = {}
        for line in output.strip().split("\n"):
            if not line.strip():
                continue
            try:
                s = json.loads(line)
                name = s.get("Name", "").lstrip("/")
                stats[name] = {
                    "cpu_percent": s.get("CPUPerc", "N/A"),
                    "mem_usage": s.get("MemUsage", "N/A"),
                    "mem_percent": s.get("MemPerc", "N/A"),
                    "net_io": s.get("NetIO", "N/A"),
                    "block_io": s.get("BlockIO", "N/A"),
                    "pids": s.get("PIDs", "N/A"),
                }
            except (json.JSONDecodeError, KeyError):
                continue

        return stats

    def get_system_info(self) -> dict:
        """获取 Docker 系统信息"""
        output = self._run_docker_cmd(["info", "--format", "{{json .}}"])
        if not output:
            return {}

        try:
            info = json.loads(output)
        except json.JSONDecodeError:
            return {}

        return {
            "containers": info.get("Containers", 0),
            "running": info.get("ContainersRunning", 0),
            "paused": info.get("ContainersPaused", 0),
            "stopped": info.get("ContainersStopped", 0),
            "images": info.get("Images", 0),
            "server_version": info.get("ServerVersion", ""),
            "os": info.get("OperatingSystem", ""),
            "kernel": info.get("KernelVersion", ""),
        }

    def get_full_status(self) -> dict:
        """获取完整状态（一步调用）"""
        return {
            "system": self.get_system_info(),
            "containers": self.get_containers(),
            "stats": self.get_stats(),
            "timestamp": time.time(),
        }
