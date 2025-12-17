"""
GraphRAG FastAPI 服务
提供四种查询方式：global, local, drift, basic
"""
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from enum import Enum
from pathlib import Path
import sys
from typing import Optional
import asyncio
from concurrent.futures import ThreadPoolExecutor

# 添加 graphrag 到路径
sys.path.append(str(Path(__file__).parent.parent))

from graphrag.cli.query import (
    run_global_search,
    run_local_search,
    run_drift_search,
    run_basic_search,
)

# 创建线程池
executor = ThreadPoolExecutor(max_workers=4)

app = FastAPI(
    title="GraphRAG 查询服务",
    description="基于 GraphRAG 的生物学知识库查询 API",
    version="1.0.0"
)

# 添加 CORS 中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class SearchMethod(str, Enum):
    """查询方法枚举"""
    GLOBAL = "global"
    LOCAL = "local"
    DRIFT = "drift"
    BASIC = "basic"


class QueryRequest(BaseModel):
    """查询请求模型"""
    query: str = Field(..., description="查询问题", min_length=1)
    method: SearchMethod = Field(
        default=SearchMethod.GLOBAL,
        description="查询方法: global(全局), local(本地), drift(漂移), basic(基础)"
    )
    community_level: int = Field(
        default=2,
        description="社区层级 (仅用于 global 和 drift 搜索)",
        ge=0,
        le=10
    )
    dynamic_community_selection: bool = Field(
        default=False,
        description="是否启用动态社区选择 (仅用于 global 搜索)"
    )
    response_type: str = Field(
        default="Multiple Paragraphs",
        description="响应类型"
    )
    streaming: bool = Field(
        default=False,
        description="是否启用流式响应"
    )


class QueryResponse(BaseModel):
    """查询响应模型"""
    success: bool = Field(..., description="查询是否成功")
    method: str = Field(..., description="使用的查询方法")
    query: str = Field(..., description="原始查询问题")
    result: Optional[str] = Field(None, description="查询结果")
    error: Optional[str] = Field(None, description="错误信息")


@app.get("/")
async def root():
    """返回前端页面"""
    return FileResponse(Path(__file__).parent / "index.html")


@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy", "service": "graphrag-api"}


def _run_query_sync(method, root_dir, config_filepath, data_dir, request):
    """在单独线程中运行查询（同步方式）"""
    if method == SearchMethod.GLOBAL:
        return run_global_search(
            config_filepath=config_filepath,
            data_dir=data_dir,
            root_dir=root_dir,
            community_level=request.community_level,
            dynamic_community_selection=request.dynamic_community_selection,
            response_type=request.response_type,
            query=request.query,
            streaming=request.streaming,
            verbose=False
        )
    elif method == SearchMethod.LOCAL:
        return run_local_search(
            config_filepath=config_filepath,
            data_dir=data_dir,
            root_dir=root_dir,
            community_level=request.community_level,
            response_type=request.response_type,
            query=request.query,
            streaming=request.streaming,
            verbose=False
        )
    elif method == SearchMethod.DRIFT:
        return run_drift_search(
            config_filepath=config_filepath,
            data_dir=data_dir,
            root_dir=root_dir,
            community_level=request.community_level,
            query=request.query,
            streaming=request.streaming,
            verbose=False
        )
    elif method == SearchMethod.BASIC:
        return run_basic_search(
            config_filepath=config_filepath,
            data_dir=data_dir,
            root_dir=root_dir,
            query=request.query,
            streaming=request.streaming,
            verbose=False
        )


@app.post("/query", response_model=QueryResponse)
async def query_graphrag(request: QueryRequest):
    """
    执行 GraphRAG 查询
    
    - **query**: 查询问题（必填）
    - **method**: 查询方法，可选 global/local/drift/basic，默认 global
    - **community_level**: 社区层级，默认 2
    - **dynamic_community_selection**: 动态社区选择（仅 global），默认 False
    - **response_type**: 响应类型，默认 "Multiple Paragraphs"
    - **streaming**: 是否流式响应，默认 False
    """
    try:
        root_dir = Path(__file__).parent.parent  # 指向项目根目录
        config_filepath = None
        data_dir = None
        
        # 在线程池中运行查询以避免事件循环冲突
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            executor,
            _run_query_sync,
            request.method,
            root_dir,
            config_filepath,
            data_dir,
            request
        )
        
        # 处理返回值：如果是元组，取第一个元素（响应文本）
        print(f"查询结果类型: {type(result)}")
        if isinstance(result, tuple):
            print(f"元组长度: {len(result)}")
            result = result[0]
            print(f"提取后的结果类型: {type(result)}")
        
        # 确保结果是字符串
        final_result = str(result) if result is not None else None
        print(f"最终结果类型: {type(final_result)}")
        
        return QueryResponse(
            success=True,
            method=request.method.value,
            query=request.query,
            result=final_result,
            error=None
        )
    
    except Exception as e:
        return QueryResponse(
            success=False,
            method=request.method.value,
            query=request.query,
            result=None,
            error=str(e)
        )


@app.get("/methods")
async def get_methods():
    """获取所有可用的查询方法"""
    return {
        "methods": [
            {
                "name": "global",
                "description": "全局搜索 - 适合需要整体理解数据集的问题",
                "supports_dynamic_community": True
            },
            {
                "name": "local",
                "description": "本地搜索 - 适合关于特定实体或细节的问题",
                "supports_dynamic_community": False
            },
            {
                "name": "drift",
                "description": "漂移搜索 - 结合社区信息的本地搜索",
                "supports_dynamic_community": False
            },
            {
                "name": "basic",
                "description": "基础搜索 - 基本的搜索方法",
                "supports_dynamic_community": False
            }
        ]
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
