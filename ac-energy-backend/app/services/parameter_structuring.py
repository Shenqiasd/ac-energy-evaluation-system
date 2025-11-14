import pandas as pd
import uuid
from typing import Dict, List, Tuple, Optional, Any
from datetime import datetime
from app.models.schemas import ParameterRecord, QualityReport, ParameterStructuringResponse


class ParameterStructuringService:
    def __init__(self):
        self.column_mappings = {
            "时间": "timestamp",
            "日期": "timestamp",
            "时间戳": "timestamp",
            "timestamp": "timestamp",
            "室内温度": "indoor_temp",
            "内温": "indoor_temp",
            "T_in": "indoor_temp",
            "indoor_temp": "indoor_temp",
            "室外温度": "outdoor_temp",
            "外温": "outdoor_temp",
            "T_out": "outdoor_temp",
            "outdoor_temp": "outdoor_temp",
            "相对湿度": "humidity",
            "湿度": "humidity",
            "RH": "humidity",
            "humidity": "humidity",
            "功耗": "power_consumption",
            "耗电量": "power_consumption",
            "power": "power_consumption",
            "power_consumption": "power_consumption",
            "制冷量": "cooling_capacity",
            "cooling": "cooling_capacity",
            "cooling_capacity": "cooling_capacity",
            "能效比": "cop",
            "COP": "cop",
            "cop": "cop",
        }
        
        self.unit_conversions = {
            "indoor_temp": {"℃": 1.0, "°C": 1.0, "F": lambda x: (x - 32) * 5/9},
            "outdoor_temp": {"℃": 1.0, "°C": 1.0, "F": lambda x: (x - 32) * 5/9},
            "humidity": {"%": 1.0, "%RH": 1.0},
            "power_consumption": {"kW": 1.0, "W": 0.001, "MW": 1000.0},
            "cooling_capacity": {"kW": 1.0, "W": 0.001, "MW": 1000.0},
            "cop": {"-": 1.0, "": 1.0},
        }
        
        self.value_ranges = {
            "indoor_temp": (-20, 50),
            "outdoor_temp": (-40, 60),
            "humidity": (0, 100),
            "power_consumption": (0, 10000),
            "cooling_capacity": (0, 10000),
            "cop": (0, 10),
        }
    
    def read_file(self, file_path: str, sheet_name: Optional[str] = None) -> pd.DataFrame:
        if file_path.endswith('.xlsx') or file_path.endswith('.xls'):
            if sheet_name:
                df = pd.read_excel(file_path, sheet_name=sheet_name)
            else:
                xls = pd.ExcelFile(file_path)
                for sheet in xls.sheet_names:
                    df = pd.read_excel(file_path, sheet_name=sheet)
                    if not df.empty and len(df.columns) > 2:
                        break
        elif file_path.endswith('.csv'):
            df = pd.read_csv(file_path)
        else:
            raise ValueError(f"不支持的文件格式: {file_path}")
        
        return df
    
    def detect_header_row(self, df: pd.DataFrame) -> int:
        for i in range(min(5, len(df))):
            row = df.iloc[i]
            non_null_count = row.notna().sum()
            if non_null_count >= len(df.columns) * 0.5:
                return i
        return 0
    
    def map_columns(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, str]]:
        mapping = {}
        new_columns = []
        
        for col in df.columns:
            col_str = str(col).strip()
            mapped = None
            
            for key, value in self.column_mappings.items():
                if key in col_str or col_str in key:
                    mapped = value
                    mapping[col_str] = value
                    break
            
            if mapped:
                new_columns.append(mapped)
            else:
                new_columns.append(col_str)
        
        df.columns = new_columns
        return df, mapping
    
    def parse_timestamp(self, df: pd.DataFrame) -> pd.DataFrame:
        if "timestamp" in df.columns:
            df["timestamp"] = pd.to_datetime(df["timestamp"], errors='coerce')
        
        return df
    
    def normalize_units(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, str]]:
        conversions = {}
        
        for col in df.columns:
            if col in self.unit_conversions:
                first_value = df[col].dropna().iloc[0] if not df[col].dropna().empty else None
                
                if first_value is not None and isinstance(first_value, str):
                    for unit, conversion in self.unit_conversions[col].items():
                        if unit in str(first_value):
                            df[col] = df[col].apply(lambda x: self._convert_unit(x, unit, conversion))
                            conversions[col] = f"{unit} -> 标准单位"
                            break
        
        return df, conversions
    
    def _convert_unit(self, value: Any, unit: str, conversion: Any) -> Optional[float]:
        if pd.isna(value):
            return None
        
        try:
            if isinstance(value, str):
                numeric_value = float(value.replace(unit, "").strip())
            else:
                numeric_value = float(value)
            
            if callable(conversion):
                return conversion(numeric_value)
            else:
                return numeric_value * conversion
        except:
            return None
    
    def detect_anomalies(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        anomalies = []
        
        for col in df.columns:
            if col in self.value_ranges:
                min_val, max_val = self.value_ranges[col]
                
                for idx, value in df[col].items():
                    if pd.notna(value):
                        try:
                            numeric_value = float(value)
                            if numeric_value < min_val or numeric_value > max_val:
                                anomalies.append({
                                    "row": int(idx) + 2,
                                    "error_type": "值域超界",
                                    "field": col,
                                    "value": numeric_value,
                                    "message": f"{col}超出合理范围[{min_val}, {max_val}]"
                                })
                        except:
                            anomalies.append({
                                "row": int(idx) + 2,
                                "error_type": "解析失败",
                                "field": col,
                                "value": str(value),
                                "message": f"{col}数据类型转换失败"
                            })
        
        return anomalies
    
    def validate_timestamp_order(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        errors = []
        
        if "timestamp" in df.columns:
            timestamps = df["timestamp"].dropna()
            for i in range(1, len(timestamps)):
                if timestamps.iloc[i] <= timestamps.iloc[i-1]:
                    errors.append({
                        "row": timestamps.index[i] + 2,
                        "error_type": "时间不递增",
                        "field": "timestamp",
                        "value": str(timestamps.iloc[i]),
                        "message": "时间戳未按递增顺序排列"
                    })
        
        return errors
    
    def calculate_error_rate(self, total_records: int, error_records: int) -> float:
        if total_records == 0:
            return 0.0
        return error_records / total_records
    
    def process_parameters(self, file_path: str, sheet_name: Optional[str] = None) -> ParameterStructuringResponse:
        try:
            df = self.read_file(file_path, sheet_name)
            
            header_row = self.detect_header_row(df)
            if header_row > 0:
                df = df.iloc[header_row:].reset_index(drop=True)
                df.columns = df.iloc[0]
                df = df.iloc[1:].reset_index(drop=True)
            
            df, column_mapping = self.map_columns(df)
            
            df = self.parse_timestamp(df)
            
            df, unit_conversions = self.normalize_units(df)
            
            anomalies = self.detect_anomalies(df)
            
            timestamp_errors = self.validate_timestamp_order(df)
            
            all_errors = anomalies + timestamp_errors
            
            error_rows = set(error["row"] for error in all_errors)
            total_records = len(df)
            error_records = len(error_rows)
            valid_records = total_records - error_records
            error_rate = self.calculate_error_rate(total_records, error_records)
            
            records = []
            for _, row in df.iterrows():
                record = {
                    "timestamp": row.get("timestamp"),
                    "indoor_temp": row.get("indoor_temp"),
                    "outdoor_temp": row.get("outdoor_temp"),
                    "humidity": row.get("humidity"),
                    "power_consumption": row.get("power_consumption"),
                    "cooling_capacity": row.get("cooling_capacity"),
                    "cop": row.get("cop"),
                }
                records.append(record)
            
            quality_report = QualityReport(
                total_records=total_records,
                valid_records=valid_records,
                error_records=error_records,
                error_rate=error_rate,
                column_mapping=column_mapping,
                unit_conversions=unit_conversions,
                error_details=all_errors[:100]
            )
            
            parameter_id = f"pm-{uuid.uuid4()}"
            
            requires_review = error_rate > 0.03
            
            return ParameterStructuringResponse(
                success=True,
                parameter_id=parameter_id,
                error_rate=error_rate,
                data={
                    "records": records[:1000],
                    "summary": {
                        "total_records": total_records,
                        "valid_records": valid_records,
                        "error_records": error_records,
                        "error_rate": error_rate
                    },
                    "quality_report": quality_report.dict()
                },
                requires_review=requires_review
            )
        
        except Exception as e:
            return ParameterStructuringResponse(
                success=False,
                parameter_id="",
                error_rate=1.0,
                data={
                    "error": str(e),
                    "summary": {
                        "total_records": 0,
                        "valid_records": 0,
                        "error_records": 0,
                        "error_rate": 1.0
                    }
                },
                requires_review=True
            )
