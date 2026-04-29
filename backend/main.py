"""
Math-Chronicle 后端主程序
FastAPI 服务入口
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.mathematicians import router as mathematician_router, init_cache
from api.ai_chat import router as ai_chat_router

# 创建FastAPI应用
app = FastAPI(
    title="Math-Chronicle API",
    description="数林史话 - 交互式数学文明图谱 API",
    version="1.0.0"
)


# 启动事件：初始化缓存
@app.on_event("startup")
async def startup_event():
    """应用启动时执行"""
    print("=" * 60)
    print("正在初始化缓存...")
    print("=" * 60)
    init_cache()
    print("=" * 60)
    print("缓存初始化完成！")
    print("=" * 60)

# 配置CORS（允许前端跨域访问）
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:3000",
        "https://tiancheng.spailab.com",  # 生产环境
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(mathematician_router)
app.include_router(ai_chat_router)


@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "欢迎使用 Math-Chronicle API",
        "docs": "/docs",
        "version": "1.0.0"
    }


@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    import os
    host = os.environ.get("BIND_ADDR", "0.0.0.0")
    port = int(os.environ.get("PORT", 5002))
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=False  # 生产模式
    )
