# 使用 Python 3.11 作为基础镜像
FROM python:3.11-slim

# 设置工作目录
WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    build-essential \
    git \
    && rm -rf /var/lib/apt/lists/*

# 复制项目文件
COPY pyproject.toml ./
COPY graphrag ./graphrag
COPY prompts ./prompts
COPY output ./output
COPY settings.yaml ./
COPY server ./server

# 安装 Python 依赖
RUN pip install --no-cache-dir -e . && \
    pip install --no-cache-dir uvicorn fastapi python-multipart

# 暴露端口
EXPOSE 8000

# 设置环境变量
ENV PYTHONUNBUFFERED=1

# 启动命令
CMD ["python", "server/app.py"]
