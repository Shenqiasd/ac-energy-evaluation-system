import uuid
from typing import Dict, List, Optional, Any
from datetime import datetime
from app.models.schemas import DataAssetStoreRequest, DataAssetStoreResponse, DataAssetQueryResponse


class DataAssetService:
    def __init__(self):
        self.equipment_db: Dict[str, Dict[str, Any]] = {}
        self.nameplate_db: Dict[str, Dict[str, Any]] = {}
        self.ledger_db: Dict[str, Dict[str, Any]] = {}
        self.parameter_db: Dict[str, Dict[str, Any]] = {}
        self.knowledge_graph = {
            "nodes": [],
            "edges": []
        }
    
    def store_asset(self, request: DataAssetStoreRequest) -> DataAssetStoreResponse:
        try:
            equipment_id = request.equipment_id
            asset_id = f"asset-{uuid.uuid4()}"
            version = 1
            
            if equipment_id in self.equipment_db:
                version = self.equipment_db[equipment_id].get("version", 0) + 1
            
            if request.nameplate_data:
                nameplate_id = request.nameplate_data.get("nameplate_id", f"np-{uuid.uuid4()}")
                self.nameplate_db[nameplate_id] = {
                    **request.nameplate_data,
                    "equipment_id": equipment_id,
                    "created_at": datetime.now().isoformat(),
                    "version": version
                }
            
            if request.ledger_data:
                ledger_id = request.ledger_data.get("ledger_id", f"ld-{uuid.uuid4()}")
                self.ledger_db[ledger_id] = {
                    **request.ledger_data,
                    "equipment_id": equipment_id,
                    "created_at": datetime.now().isoformat(),
                    "version": version
                }
            
            if request.parameter_data:
                parameter_id = request.parameter_data.get("parameter_id", f"pm-{uuid.uuid4()}")
                self.parameter_db[parameter_id] = {
                    **request.parameter_data,
                    "equipment_id": equipment_id,
                    "created_at": datetime.now().isoformat(),
                    "version": version
                }
            
            equipment_data = {
                "equipment_id": equipment_id,
                "version": version,
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat(),
                "nameplate_ids": [k for k, v in self.nameplate_db.items() if v.get("equipment_id") == equipment_id],
                "ledger_ids": [k for k, v in self.ledger_db.items() if v.get("equipment_id") == equipment_id],
                "parameter_ids": [k for k, v in self.parameter_db.items() if v.get("equipment_id") == equipment_id]
            }
            
            self.equipment_db[equipment_id] = equipment_data
            
            self._update_knowledge_graph(equipment_id, request)
            
            return DataAssetStoreResponse(
                success=True,
                asset_id=asset_id,
                version=version,
                message="数据已成功存储到能源数据资产库"
            )
        
        except Exception as e:
            return DataAssetStoreResponse(
                success=False,
                asset_id="",
                version=0,
                message=f"存储失败: {str(e)}"
            )
    
    def query_asset(self, equipment_id: Optional[str] = None, 
                   project_id: Optional[str] = None,
                   start_date: Optional[str] = None,
                   end_date: Optional[str] = None) -> DataAssetQueryResponse:
        try:
            if equipment_id:
                if equipment_id not in self.equipment_db:
                    return DataAssetQueryResponse(
                        success=False,
                        data={"error": f"设备 {equipment_id} 不存在"}
                    )
                
                equipment = self.equipment_db[equipment_id]
                
                nameplate_data = {}
                for nameplate_id in equipment.get("nameplate_ids", []):
                    if nameplate_id in self.nameplate_db:
                        nameplate_data = self.nameplate_db[nameplate_id]
                        break
                
                ledger_data = {}
                for ledger_id in equipment.get("ledger_ids", []):
                    if ledger_id in self.ledger_db:
                        ledger_data = self.ledger_db[ledger_id]
                        break
                
                parameter_data = {}
                for parameter_id in equipment.get("parameter_ids", []):
                    if parameter_id in self.parameter_db:
                        parameter_data = self.parameter_db[parameter_id]
                        break
                
                kg_nodes = [n for n in self.knowledge_graph["nodes"] if n.get("equipment_id") == equipment_id]
                kg_edges = [e for e in self.knowledge_graph["edges"] if e.get("equipment_id") == equipment_id]
                
                return DataAssetQueryResponse(
                    success=True,
                    data={
                        "equipment_id": equipment_id,
                        "equipment": equipment,
                        "nameplate_data": nameplate_data,
                        "ledger_data": ledger_data,
                        "parameter_data": parameter_data,
                        "knowledge_graph": {
                            "nodes": kg_nodes,
                            "edges": kg_edges
                        }
                    }
                )
            else:
                all_equipment = list(self.equipment_db.values())
                return DataAssetQueryResponse(
                    success=True,
                    data={
                        "equipment_list": all_equipment,
                        "total_count": len(all_equipment)
                    }
                )
        
        except Exception as e:
            return DataAssetQueryResponse(
                success=False,
                data={"error": str(e)}
            )
    
    def _update_knowledge_graph(self, equipment_id: str, request: DataAssetStoreRequest):
        manufacturer = None
        efficiency_level = None
        refrigerant = None
        
        if request.nameplate_data:
            data = request.nameplate_data.get("data", {})
            if "manufacturer" in data:
                manufacturer = data["manufacturer"].get("value")
            if "energy_efficiency_level" in data:
                efficiency_level = data["energy_efficiency_level"].get("value")
            if "refrigerant" in data:
                refrigerant = data["refrigerant"].get("value")
        
        if request.ledger_data:
            data = request.ledger_data.get("data", {})
            if not manufacturer and "manufacturer" in data:
                manufacturer = data.get("manufacturer", {}).get("value")
            if not efficiency_level and "energy_efficiency_level" in data:
                efficiency_level = data.get("energy_efficiency_level", {}).get("value")
        
        equipment_node = {
            "id": f"equipment-{equipment_id}",
            "type": "Equipment",
            "equipment_id": equipment_id,
            "label": equipment_id
        }
        
        existing_equipment = next((n for n in self.knowledge_graph["nodes"] 
                                  if n.get("id") == equipment_node["id"]), None)
        if not existing_equipment:
            self.knowledge_graph["nodes"].append(equipment_node)
        
        if manufacturer:
            manufacturer_node = {
                "id": f"manufacturer-{manufacturer}",
                "type": "Manufacturer",
                "label": manufacturer
            }
            existing_manufacturer = next((n for n in self.knowledge_graph["nodes"] 
                                         if n.get("id") == manufacturer_node["id"]), None)
            if not existing_manufacturer:
                self.knowledge_graph["nodes"].append(manufacturer_node)
            
            edge = {
                "source": equipment_node["id"],
                "target": manufacturer_node["id"],
                "type": "MANUFACTURED_BY",
                "equipment_id": equipment_id
            }
            existing_edge = next((e for e in self.knowledge_graph["edges"] 
                                 if e.get("source") == edge["source"] and e.get("target") == edge["target"]), None)
            if not existing_edge:
                self.knowledge_graph["edges"].append(edge)
        
        if efficiency_level:
            efficiency_node = {
                "id": f"efficiency-{efficiency_level}",
                "type": "EnergyEfficiencyLevel",
                "label": efficiency_level
            }
            existing_efficiency = next((n for n in self.knowledge_graph["nodes"] 
                                       if n.get("id") == efficiency_node["id"]), None)
            if not existing_efficiency:
                self.knowledge_graph["nodes"].append(efficiency_node)
            
            edge = {
                "source": equipment_node["id"],
                "target": efficiency_node["id"],
                "type": "HAS_EFFICIENCY_LEVEL",
                "equipment_id": equipment_id
            }
            existing_edge = next((e for e in self.knowledge_graph["edges"] 
                                 if e.get("source") == edge["source"] and e.get("target") == edge["target"]), None)
            if not existing_edge:
                self.knowledge_graph["edges"].append(edge)
        
        if refrigerant:
            refrigerant_node = {
                "id": f"refrigerant-{refrigerant}",
                "type": "Refrigerant",
                "label": refrigerant
            }
            existing_refrigerant = next((n for n in self.knowledge_graph["nodes"] 
                                        if n.get("id") == refrigerant_node["id"]), None)
            if not existing_refrigerant:
                self.knowledge_graph["nodes"].append(refrigerant_node)
            
            edge = {
                "source": equipment_node["id"],
                "target": refrigerant_node["id"],
                "type": "USES_REFRIGERANT",
                "equipment_id": equipment_id
            }
            existing_edge = next((e for e in self.knowledge_graph["edges"] 
                                 if e.get("source") == edge["source"] and e.get("target") == edge["target"]), None)
            if not existing_edge:
                self.knowledge_graph["edges"].append(edge)
    
    def get_statistics(self) -> Dict[str, Any]:
        return {
            "total_equipment": len(self.equipment_db),
            "total_nameplates": len(self.nameplate_db),
            "total_ledgers": len(self.ledger_db),
            "total_parameters": len(self.parameter_db),
            "knowledge_graph_nodes": len(self.knowledge_graph["nodes"]),
            "knowledge_graph_edges": len(self.knowledge_graph["edges"])
        }
