from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from app.services.data_asset import DataAssetService
from app.models.schemas import (
    DataAssetStoreRequest,
    DataAssetStoreResponse,
    DataAssetQueryResponse
)

router = APIRouter(prefix="/api/v1/data-asset", tags=["data-asset"])

data_asset_service = DataAssetService()


@router.post("/store", response_model=DataAssetStoreResponse)
async def store_asset(request: DataAssetStoreRequest):
    try:
        result = data_asset_service.store_asset(request)
        return result
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "success": False,
                "error_code": "STORE_FAILED",
                "error_message": f"数据存储失败: {str(e)}",
                "suggestions": ["请检查请求数据格式"]
            }
        )


@router.get("/query", response_model=DataAssetQueryResponse)
async def query_asset(
    equipment_id: Optional[str] = Query(None, description="设备ID"),
    project_id: Optional[str] = Query(None, description="项目ID"),
    start_date: Optional[str] = Query(None, description="开始日期"),
    end_date: Optional[str] = Query(None, description="结束日期")
):
    try:
        result = data_asset_service.query_asset(
            equipment_id=equipment_id,
            project_id=project_id,
            start_date=start_date,
            end_date=end_date
        )
        return result
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "success": False,
                "error_code": "QUERY_FAILED",
                "error_message": f"数据查询失败: {str(e)}",
                "suggestions": ["请检查查询参数"]
            }
        )


@router.get("/statistics")
async def get_statistics():
    try:
        stats = data_asset_service.get_statistics()
        return {
            "success": True,
            "data": stats
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "success": False,
                "error_code": "STATISTICS_FAILED",
                "error_message": f"统计数据获取失败: {str(e)}"
            }
        )


@router.get("/knowledge-graph")
async def get_knowledge_graph(equipment_id: Optional[str] = Query(None)):
    try:
        if equipment_id:
            kg_nodes = [n for n in data_asset_service.knowledge_graph["nodes"] 
                       if n.get("equipment_id") == equipment_id or n.get("id").endswith(equipment_id)]
            kg_edges = [e for e in data_asset_service.knowledge_graph["edges"] 
                       if e.get("equipment_id") == equipment_id]
        else:
            kg_nodes = data_asset_service.knowledge_graph["nodes"]
            kg_edges = data_asset_service.knowledge_graph["edges"]
        
        return {
            "success": True,
            "data": {
                "nodes": kg_nodes,
                "edges": kg_edges
            }
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "success": False,
                "error_code": "KNOWLEDGE_GRAPH_FAILED",
                "error_message": f"知识图谱获取失败: {str(e)}"
            }
        )
