from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class EnergyEfficiencyLevel(str, Enum):
    LEVEL_1 = "一级"
    LEVEL_2 = "二级"
    LEVEL_3 = "三级"
    LEVEL_4 = "四级"
    LEVEL_5 = "五级"


class FieldExtraction(BaseModel):
    value: str
    confidence: float = Field(ge=0.0, le=1.0)
    source: Optional[str] = None


class NameplateData(BaseModel):
    model: FieldExtraction
    power: FieldExtraction
    energy_efficiency_level: FieldExtraction
    manufacturer: FieldExtraction
    rated_voltage: FieldExtraction
    rated_current: FieldExtraction
    refrigerant: FieldExtraction
    production_date: FieldExtraction


class NameplateOCRResponse(BaseModel):
    success: bool
    nameplate_id: str
    accuracy: float
    data: NameplateData
    warnings: List[str] = []
    requires_review: bool


class LedgerData(BaseModel):
    equipment_id: FieldExtraction
    model: FieldExtraction
    power: FieldExtraction
    energy_efficiency_level: FieldExtraction
    installation_date: FieldExtraction
    location: FieldExtraction
    maintenance_records: Optional[List[Dict[str, Any]]] = []


class LedgerExtractionResponse(BaseModel):
    success: bool
    ledger_id: str
    completeness: float
    data: LedgerData
    missing_fields: List[str] = []
    conflicts: List[Dict[str, Any]] = []
    requires_review: bool


class ParameterRecord(BaseModel):
    timestamp: datetime
    indoor_temp: Optional[float] = None
    outdoor_temp: Optional[float] = None
    humidity: Optional[float] = None
    power_consumption: Optional[float] = None
    cooling_capacity: Optional[float] = None
    cop: Optional[float] = None


class QualityReport(BaseModel):
    total_records: int
    valid_records: int
    error_records: int
    error_rate: float
    column_mapping: Dict[str, str] = {}
    unit_conversions: Dict[str, str] = {}
    error_details: List[Dict[str, Any]] = []


class ParameterStructuringResponse(BaseModel):
    success: bool
    parameter_id: str
    error_rate: float
    data: Dict[str, Any]
    requires_review: bool


class Equipment(BaseModel):
    equipment_id: str
    model: str
    manufacturer: str
    power: float
    energy_efficiency_level: str
    installation_date: Optional[str] = None
    location: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class DataAssetStoreRequest(BaseModel):
    equipment_id: str
    nameplate_data: Optional[Dict[str, Any]] = None
    ledger_data: Optional[Dict[str, Any]] = None
    parameter_data: Optional[Dict[str, Any]] = None


class DataAssetStoreResponse(BaseModel):
    success: bool
    asset_id: str
    version: int
    message: str


class DataAssetQueryResponse(BaseModel):
    success: bool
    data: Dict[str, Any]


class ErrorResponse(BaseModel):
    success: bool = False
    error_code: str
    error_message: str
    suggestions: List[str] = []
