# GraphRAG 生物学知识库服务

基于 GraphRAG 的生物学知识图谱查询微服务。

## 功能特性

- 🔍 四种查询方式：全局搜索、本地搜索、漂移搜索、基础搜索
- 🧬 生物学领域知识库
- 🌐 Web 界面和 RESTful API
- 🐳 Docker 容器化部署
- ⚡ 异步处理，高性能

## 快速开始

### 使用 Docker（推荐）

1. 拉取镜像：
```bash
docker pull crpi-925djdtsud86yqkr.cn-hangzhou.personal.cr.aliyuncs.com/hhc510105200301150090/simple_graphrag_service_biology:latest
```

2. 创建 `.env` 文件（参考 `.env.example`）：
```bash
cp .env.example .env
# 编辑 .env 文件，填入你的 API 配置
```

3. 运行容器：
```bash
docker run -d \
  --name graphrag-biology \
  -p 8000:8000 \
  --env-file .env \
  crpi-925djdtsud86yqkr.cn-hangzhou.personal.cr.aliyuncs.com/hhc510105200301150090/simple_graphrag_service_biology:latest
```

4. 访问服务：
- Web 界面: http://localhost:8000
- API 文档: http://localhost:8000/docs

### 使用 Docker Compose

```bash
# 创建 .env 文件
cp .env.example .env

# 启动服务
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down
```

### 本地开发

1. 安装依赖：
```bash
conda create -n graphrag python=3.11
conda activate graphrag
pip install -e .
```

2. 配置环境变量：
```bash
cp .env.example .env
# 编辑 .env 文件
```

3. 启动服务：
```bash
python server/app.py
```

## API 使用

### 查询接口

**POST** `/query`

请求体：
```json
{
  "query": "这个数据库包含哪些主要的生物学主题？",
  "method": "global",
  "community_level": 2,
  "dynamic_community_selection": false
}
```

响应：
```json
{
  "success": true,
  "method": "global",
  "query": "这个数据库包含哪些主要的生物学主题？",
  "result": "查询结果...",
  "error": null
}
```

### 查询方法

- `global`: 全局搜索 - 适合需要整体理解数据集的问题
- `local`: 本地搜索 - 适合关于特定实体或细节的问题
- `drift`: 漂移搜索 - 结合社区信息的本地搜索
- `basic`: 基础搜索 - 基本的搜索方法

## 环境变量配置

| 变量名 | 说明 | 示例 |
|--------|------|------|
| GRAPHRAG_API_BASE | LLM API 基础 URL | https://api.openai.com/v1 |
| GRAPHRAG_API_KEY | LLM API 密钥 | sk-xxx |
| GRAPHRAG_MODEL_NAME | LLM 模型名称 | gpt-4 |
| Embedding_API_BASE | 嵌入模型 API URL | https://api.openai.com/v1 |
| Embedding_API_KEY | 嵌入模型 API 密钥 | sk-xxx |
| Embedding_MODEL_NAME | 嵌入模型名称 | text-embedding-3-small |

## 镜像构建

### 本地构建
```bash
docker build -t graphrag-biology:local .
```

### 推送到阿里云
```bash
# 登录
docker login --username=nick1329599640 crpi-925djdtsud86yqkr.cn-hangzhou.personal.cr.aliyuncs.com

# 标记镜像
docker tag graphrag-biology:local crpi-925djdtsud86yqkr.cn-hangzhou.personal.cr.aliyuncs.com/hhc510105200301150090/simple_graphrag_service_biology:v1.0.0

# 推送
docker push crpi-925djdtsud86yqkr.cn-hangzhou.personal.cr.aliyuncs.com/hhc510105200301150090/simple_graphrag_service_biology:v1.0.0
```

## CI/CD

项目使用 GitHub Actions 自动构建和推送镜像到阿里云容器镜像服务。

需要在 GitHub 仓库设置以下 Secrets：
- `ALIYUN_USERNAME`: 阿里云账号用户名
- `ALIYUN_PASSWORD`: 阿里云容器镜像服务密码

每次推送到 main/master 分支或创建 tag 时，会自动触发构建和推送。

## 技术栈

- **后端**: FastAPI, GraphRAG
- **前端**: HTML, CSS, JavaScript
- **容器化**: Docker, Docker Compose
- **CI/CD**: GitHub Actions

## 许可证

MIT License
