import re
import uuid
from typing import Dict, List, Tuple, Optional
from datetime import datetime
from app.models.schemas import LedgerData, FieldExtraction, LedgerExtractionResponse
import docx
import PyPDF2


class LedgerExtractionService:
    def __init__(self):
        self.manufacturer_dict = {
            "格力", "美的", "海尔", "大金", "三菱", "日立", "东芝", "松下",
            "海信", "奥克斯", "志高", "TCL", "春兰", "科龙", "长虹"
        }
        self.efficiency_levels = {"一级", "二级", "三级", "四级", "五级", "1级", "2级", "3级", "4级", "5级"}
        self.location_patterns = [
            r'([A-Z一二三四五六七八九十百千万]+[栋楼])\s*(\d+|[一二三四五六七八九十]+)\s*[层楼]',
            r'([A-Z一二三四五六七八九十百千万]+区)\s*([A-Z一二三四五六七八九十百千万\d]+)',
        ]
    
    def extract_text_from_file(self, file_path: str) -> str:
        if file_path.endswith('.txt'):
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        elif file_path.endswith('.docx'):
            doc = docx.Document(file_path)
            return '\n'.join([para.text for para in doc.paragraphs])
        elif file_path.endswith('.pdf'):
            text = ""
            with open(file_path, 'rb') as f:
                pdf_reader = PyPDF2.PdfReader(f)
                for page in pdf_reader.pages:
                    text += page.extract_text()
            return text
        else:
            raise ValueError(f"不支持的文件格式: {file_path}")
    
    def preprocess_text(self, text: str) -> str:
        text = re.sub(r'\s+', ' ', text)
        text = re.sub(r'[\r\n]+', '\n', text)
        return text.strip()
    
    def extract_fields(self, text: str) -> Dict[str, FieldExtraction]:
        fields = {}
        
        fields["equipment_id"] = self._extract_equipment_id(text)
        fields["model"] = self._extract_model(text)
        fields["power"] = self._extract_power(text)
        fields["energy_efficiency_level"] = self._extract_efficiency_level(text)
        fields["installation_date"] = self._extract_installation_date(text)
        fields["location"] = self._extract_location(text)
        
        return fields
    
    def _extract_equipment_id(self, text: str) -> FieldExtraction:
        patterns = [
            r'设备编号[：:]\s*([A-Z0-9\-]+)',
            r'编号[：:]\s*([A-Z0-9\-]+)',
            r'ID[：:]\s*([A-Z0-9\-]+)',
            r'([A-Z]{2,3}[-_]\d{3,6})',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                value = match.group(1)
                return FieldExtraction(value=value.strip(), confidence=0.95)
        
        return FieldExtraction(value="", confidence=0.0)
    
    def _extract_model(self, text: str) -> FieldExtraction:
        patterns = [
            r'型号[：:]\s*([A-Z0-9\-/]+)',
            r'机型[：:]\s*([A-Z0-9\-/]+)',
            r'[A-Z]{2,5}[-_]?[A-Z0-9]{3,10}[/-]?[A-Z]?',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                value = match.group(1) if match.lastindex else match.group(0)
                return FieldExtraction(value=value.strip(), confidence=0.90)
        
        return FieldExtraction(value="", confidence=0.0)
    
    def _extract_power(self, text: str) -> FieldExtraction:
        patterns = [
            r'功率[：:]\s*(\d+\.?\d*)\s*[kK][wW]',
            r'制冷量[：:]\s*(\d+\.?\d*)\s*[kK][wW]',
            r'(\d+\.?\d*)\s*[kK][wW]',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                value = match.group(1)
                return FieldExtraction(value=f"{value}kW", confidence=0.85)
        
        return FieldExtraction(value="", confidence=0.0)
    
    def _extract_efficiency_level(self, text: str) -> FieldExtraction:
        for level in self.efficiency_levels:
            if level in text:
                normalized_level = level.replace("级", "级") if "级" not in level else level
                if normalized_level[0].isdigit():
                    level_map = {"1级": "一级", "2级": "二级", "3级": "三级", "4级": "四级", "5级": "五级"}
                    normalized_level = level_map.get(normalized_level, normalized_level)
                return FieldExtraction(value=normalized_level, confidence=0.90)
        
        return FieldExtraction(value="", confidence=0.0)
    
    def _extract_installation_date(self, text: str) -> FieldExtraction:
        patterns = [
            r'安装日期[：:]\s*(\d{4})[-/年](\d{1,2})[-/月](\d{1,2})',
            r'安装时间[：:]\s*(\d{4})[-/年](\d{1,2})[-/月](\d{1,2})',
            r'(\d{4})[-/年](\d{1,2})[-/月](\d{1,2})',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                year = match.group(1)
                month = match.group(2).zfill(2)
                day = match.group(3).zfill(2)
                value = f"{year}-{month}-{day}"
                return FieldExtraction(value=value, confidence=0.90)
        
        return FieldExtraction(value="", confidence=0.0)
    
    def _extract_location(self, text: str) -> FieldExtraction:
        for pattern in self.location_patterns:
            match = re.search(pattern, text)
            if match:
                value = match.group(0)
                return FieldExtraction(value=value.strip(), confidence=0.85)
        
        location_keywords = ["位置", "安装位置", "地点"]
        for keyword in location_keywords:
            pattern = f'{keyword}[：:]\\s*([^\\n，。]+)'
            match = re.search(pattern, text)
            if match:
                value = match.group(1)
                return FieldExtraction(value=value.strip(), confidence=0.80)
        
        return FieldExtraction(value="", confidence=0.0)
    
    def extract_maintenance_records(self, text: str) -> List[Dict[str, str]]:
        records = []
        
        maintenance_pattern = r'(\d{4}[-/年]\d{1,2}[-/月]\d{1,2})[日]?\s*[：:]\s*([^。\n]+)'
        matches = re.finditer(maintenance_pattern, text)
        
        for match in matches:
            date_str = match.group(1)
            description = match.group(2).strip()
            
            date_normalized = re.sub(r'[年月]', '-', date_str).replace('日', '')
            
            record = {
                "date": date_normalized,
                "type": "维护记录",
                "description": description
            }
            records.append(record)
        
        return records
    
    def calculate_completeness(self, fields: Dict[str, FieldExtraction]) -> float:
        required_fields = ["equipment_id", "model", "power", "energy_efficiency_level", 
                          "installation_date", "location"]
        
        filled_count = sum(1 for field in required_fields if fields[field].value)
        
        return filled_count / len(required_fields)
    
    def identify_missing_fields(self, fields: Dict[str, FieldExtraction]) -> List[str]:
        required_fields = ["equipment_id", "model", "power", "energy_efficiency_level", 
                          "installation_date", "location"]
        
        missing = []
        field_names_cn = {
            "equipment_id": "设备编号",
            "model": "型号",
            "power": "功率",
            "energy_efficiency_level": "能效等级",
            "installation_date": "安装日期",
            "location": "安装位置"
        }
        
        for field in required_fields:
            if not fields[field].value:
                missing.append(field_names_cn[field])
        
        return missing
    
    def process_ledger(self, file_path: str) -> LedgerExtractionResponse:
        try:
            text = self.extract_text_from_file(file_path)
            
            text = self.preprocess_text(text)
            
            fields = self.extract_fields(text)
            
            maintenance_records = self.extract_maintenance_records(text)
            
            completeness = self.calculate_completeness(fields)
            
            missing_fields = self.identify_missing_fields(fields)
            
            requires_review = completeness < 0.95 or len(missing_fields) > 0
            
            ledger_id = f"ld-{uuid.uuid4()}"
            
            return LedgerExtractionResponse(
                success=True,
                ledger_id=ledger_id,
                completeness=completeness,
                data=LedgerData(
                    **fields,
                    maintenance_records=maintenance_records
                ),
                missing_fields=missing_fields,
                conflicts=[],
                requires_review=requires_review
            )
        
        except Exception as e:
            return LedgerExtractionResponse(
                success=False,
                ledger_id="",
                completeness=0.0,
                data=LedgerData(
                    equipment_id=FieldExtraction(value="", confidence=0.0),
                    model=FieldExtraction(value="", confidence=0.0),
                    power=FieldExtraction(value="", confidence=0.0),
                    energy_efficiency_level=FieldExtraction(value="", confidence=0.0),
                    installation_date=FieldExtraction(value="", confidence=0.0),
                    location=FieldExtraction(value="", confidence=0.0),
                    maintenance_records=[]
                ),
                missing_fields=[],
                conflicts=[],
                requires_review=True
            )
