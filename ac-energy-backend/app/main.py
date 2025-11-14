from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import psycopg
from app.routers import data_processing, data_asset

app = FastAPI(
    title="空调负荷数据采集及能力评估系统",
    description="基于大模型的空调负荷数据采集及能力评估系统 - 模块1：非结构化数据自动化处理",
    version="1.0.0"
)

# Disable CORS. Do not remove this for full-stack development.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

app.include_router(data_processing.router)
app.include_router(data_asset.router)

@app.get("/healthz")
async def healthz():
    return {"status": "ok"}

@app.get("/")
async def root():
    return {
        "message": "空调负荷数据采集及能力评估系统 API",
        "version": "1.0.0",
        "module": "模块1：非结构化数据自动化处理",
        "endpoints": {
            "nameplate_ocr": "/api/v1/data-processing/nameplate-ocr",
            "ledger_extraction": "/api/v1/data-processing/ledger-extraction",
            "parameter_structuring": "/api/v1/data-processing/parameter-structuring",
            "data_asset_store": "/api/v1/data-asset/store",
            "data_asset_query": "/api/v1/data-asset/query",
            "statistics": "/api/v1/data-asset/statistics",
            "knowledge_graph": "/api/v1/data-asset/knowledge-graph"
        }
    }
