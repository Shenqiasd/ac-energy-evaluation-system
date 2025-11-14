import cv2
import numpy as np
from paddleocr import PaddleOCR
import re
from typing import Dict, List, Tuple, Optional
import uuid
from app.models.schemas import NameplateData, FieldExtraction, NameplateOCRResponse


class NameplateOCRService:
    def __init__(self):
        self.ocr = PaddleOCR(use_angle_cls=True, lang='ch')
        self.manufacturer_dict = {
            "格力", "美的", "海尔", "大金", "三菱", "日立", "东芝", "松下",
            "海信", "奥克斯", "志高", "TCL", "春兰", "科龙", "长虹"
        }
        self.refrigerant_patterns = [
            r'R\d+[A-Z]?',
            r'r\d+[a-z]?'
        ]
        self.efficiency_levels = {"一级", "二级", "三级", "四级", "五级", "1级", "2级", "3级", "4级", "5级"}
    
    def preprocess_image(self, image_path: str) -> Tuple[np.ndarray, List[str]]:
        warnings = []
        img = cv2.imread(image_path)
        
        if img is None:
            raise ValueError("无法读取图片")
        
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        blurriness = cv2.Laplacian(gray, cv2.CV_64F).var()
        if blurriness < 100:
            warnings.append("图片模糊度较高，可能影响识别准确率")
        
        denoised = cv2.fastNlMeansDenoising(gray)
        
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(denoised)
        
        edges = cv2.Canny(enhanced, 50, 150, apertureSize=3)
        lines = cv2.HoughLines(edges, 1, np.pi / 180, 200)
        
        if lines is not None and len(lines) > 0:
            angles = []
            for line in lines[:10]:
                rho, theta = line[0]
                angle = np.degrees(theta) - 90
                if abs(angle) < 45:
                    angles.append(angle)
            
            if angles:
                median_angle = np.median(angles)
                if abs(median_angle) > 2:
                    warnings.append(f"图片倾斜角度较大（{median_angle:.1f}°），已自动矫正")
                    h, w = enhanced.shape
                    center = (w // 2, h // 2)
                    M = cv2.getRotationMatrix2D(center, median_angle, 1.0)
                    enhanced = cv2.warpAffine(enhanced, M, (w, h), 
                                            flags=cv2.INTER_CUBIC,
                                            borderMode=cv2.BORDER_REPLICATE)
        
        return enhanced, warnings
    
    def extract_text_from_image(self, image: np.ndarray) -> List[Tuple[str, float, List[int]]]:
        result = self.ocr.ocr(image, cls=True)
        
        if not result or not result[0]:
            return []
        
        text_items = []
        for line in result[0]:
            text = line[1][0]
            confidence = line[1][1]
            bbox = line[0]
            text_items.append((text, confidence, bbox))
        
        return text_items
    
    def extract_fields(self, text_items: List[Tuple[str, float, List[int]]]) -> Dict[str, FieldExtraction]:
        fields = {}
        all_text = " ".join([item[0] for item in text_items])
        
        fields["model"] = self._extract_model(text_items, all_text)
        fields["power"] = self._extract_power(text_items, all_text)
        fields["energy_efficiency_level"] = self._extract_efficiency_level(text_items, all_text)
        fields["manufacturer"] = self._extract_manufacturer(text_items, all_text)
        fields["rated_voltage"] = self._extract_voltage(text_items, all_text)
        fields["rated_current"] = self._extract_current(text_items, all_text)
        fields["refrigerant"] = self._extract_refrigerant(text_items, all_text)
        fields["production_date"] = self._extract_production_date(text_items, all_text)
        
        return fields
    
    def _extract_model(self, text_items: List[Tuple[str, float, List[int]]], all_text: str) -> FieldExtraction:
        model_patterns = [
            r'[A-Z]{2,5}[-_]?[A-Z0-9]{3,10}[/-]?[A-Z]?',
            r'型号[：:]\s*([A-Z0-9\-/]+)',
        ]
        
        for pattern in model_patterns:
            match = re.search(pattern, all_text)
            if match:
                value = match.group(1) if match.lastindex else match.group(0)
                confidence = 0.95
                for text, conf, _ in text_items:
                    if value in text:
                        confidence = conf
                        break
                return FieldExtraction(value=value.strip(), confidence=confidence)
        
        return FieldExtraction(value="", confidence=0.0)
    
    def _extract_power(self, text_items: List[Tuple[str, float, List[int]]], all_text: str) -> FieldExtraction:
        power_patterns = [
            r'(\d+\.?\d*)\s*[kK][wW]',
            r'功率[：:]\s*(\d+\.?\d*)',
            r'制冷量[：:]\s*(\d+\.?\d*)',
        ]
        
        for pattern in power_patterns:
            match = re.search(pattern, all_text)
            if match:
                value = match.group(1)
                confidence = 0.9
                for text, conf, _ in text_items:
                    if value in text:
                        confidence = conf
                        break
                return FieldExtraction(value=f"{value}kW", confidence=confidence)
        
        return FieldExtraction(value="", confidence=0.0)
    
    def _extract_efficiency_level(self, text_items: List[Tuple[str, float, List[int]]], all_text: str) -> FieldExtraction:
        for level in self.efficiency_levels:
            if level in all_text:
                confidence = 0.9
                for text, conf, _ in text_items:
                    if level in text:
                        confidence = conf
                        break
                normalized_level = level.replace("级", "级") if "级" not in level else level
                if normalized_level[0].isdigit():
                    level_map = {"1级": "一级", "2级": "二级", "3级": "三级", "4级": "四级", "5级": "五级"}
                    normalized_level = level_map.get(normalized_level, normalized_level)
                return FieldExtraction(value=normalized_level, confidence=confidence)
        
        return FieldExtraction(value="", confidence=0.0)
    
    def _extract_manufacturer(self, text_items: List[Tuple[str, float, List[int]]], all_text: str) -> FieldExtraction:
        for manufacturer in self.manufacturer_dict:
            if manufacturer in all_text:
                confidence = 0.95
                for text, conf, _ in text_items:
                    if manufacturer in text:
                        confidence = conf
                        break
                return FieldExtraction(value=manufacturer, confidence=confidence)
        
        return FieldExtraction(value="", confidence=0.0)
    
    def _extract_voltage(self, text_items: List[Tuple[str, float, List[int]]], all_text: str) -> FieldExtraction:
        voltage_patterns = [
            r'(\d+)\s*[vV]',
            r'电压[：:]\s*(\d+)',
        ]
        
        for pattern in voltage_patterns:
            match = re.search(pattern, all_text)
            if match:
                value = match.group(1)
                confidence = 0.9
                for text, conf, _ in text_items:
                    if value in text:
                        confidence = conf
                        break
                return FieldExtraction(value=f"{value}V", confidence=confidence)
        
        return FieldExtraction(value="", confidence=0.0)
    
    def _extract_current(self, text_items: List[Tuple[str, float, List[int]]], all_text: str) -> FieldExtraction:
        current_patterns = [
            r'(\d+\.?\d*)\s*[aA]',
            r'电流[：:]\s*(\d+\.?\d*)',
        ]
        
        for pattern in current_patterns:
            match = re.search(pattern, all_text)
            if match:
                value = match.group(1)
                confidence = 0.9
                for text, conf, _ in text_items:
                    if value in text:
                        confidence = conf
                        break
                return FieldExtraction(value=f"{value}A", confidence=confidence)
        
        return FieldExtraction(value="", confidence=0.0)
    
    def _extract_refrigerant(self, text_items: List[Tuple[str, float, List[int]]], all_text: str) -> FieldExtraction:
        for pattern in self.refrigerant_patterns:
            match = re.search(pattern, all_text)
            if match:
                value = match.group(0).upper()
                confidence = 0.9
                for text, conf, _ in text_items:
                    if value.lower() in text.lower():
                        confidence = conf
                        break
                return FieldExtraction(value=value, confidence=confidence)
        
        return FieldExtraction(value="", confidence=0.0)
    
    def _extract_production_date(self, text_items: List[Tuple[str, float, List[int]]], all_text: str) -> FieldExtraction:
        date_patterns = [
            r'(\d{4})[-/年](\d{1,2})',
            r'生产日期[：:]\s*(\d{4})[-/年](\d{1,2})',
        ]
        
        for pattern in date_patterns:
            match = re.search(pattern, all_text)
            if match:
                year = match.group(1) if match.lastindex >= 1 else match.group(0)[:4]
                month = match.group(2) if match.lastindex >= 2 else "01"
                value = f"{year}-{month.zfill(2)}"
                confidence = 0.85
                return FieldExtraction(value=value, confidence=confidence)
        
        return FieldExtraction(value="", confidence=0.0)
    
    def validate_fields(self, fields: Dict[str, FieldExtraction]) -> List[str]:
        warnings = []
        
        if fields["power"].value and fields["rated_voltage"].value and fields["rated_current"].value:
            try:
                power = float(fields["power"].value.replace("kW", ""))
                voltage = float(fields["rated_voltage"].value.replace("V", ""))
                current = float(fields["rated_current"].value.replace("A", ""))
                
                expected_power = (voltage * current * 1.732 * 0.9) / 1000
                
                if abs(power - expected_power) / expected_power > 0.3:
                    warnings.append("功率、电压、电流数值存在不一致，请人工复核")
            except:
                pass
        
        if fields["energy_efficiency_level"].value:
            valid_levels = {"一级", "二级", "三级", "四级", "五级"}
            if fields["energy_efficiency_level"].value not in valid_levels:
                warnings.append("能效等级值异常，请人工复核")
        
        return warnings
    
    def calculate_overall_confidence(self, fields: Dict[str, FieldExtraction]) -> float:
        required_fields = ["model", "power", "energy_efficiency_level", "manufacturer", 
                          "rated_voltage", "rated_current", "refrigerant", "production_date"]
        
        confidences = []
        for field_name in required_fields:
            if field_name in fields and fields[field_name].value:
                confidences.append(fields[field_name].confidence)
            else:
                confidences.append(0.0)
        
        if not confidences:
            return 0.0
        
        return sum(confidences) / len(confidences)
    
    def process_nameplate(self, image_path: str) -> NameplateOCRResponse:
        try:
            processed_image, preprocessing_warnings = self.preprocess_image(image_path)
            
            text_items = self.extract_text_from_image(processed_image)
            
            if not text_items:
                return NameplateOCRResponse(
                    success=False,
                    nameplate_id="",
                    accuracy=0.0,
                    data=NameplateData(
                        model=FieldExtraction(value="", confidence=0.0),
                        power=FieldExtraction(value="", confidence=0.0),
                        energy_efficiency_level=FieldExtraction(value="", confidence=0.0),
                        manufacturer=FieldExtraction(value="", confidence=0.0),
                        rated_voltage=FieldExtraction(value="", confidence=0.0),
                        rated_current=FieldExtraction(value="", confidence=0.0),
                        refrigerant=FieldExtraction(value="", confidence=0.0),
                        production_date=FieldExtraction(value="", confidence=0.0)
                    ),
                    warnings=["OCR识别失败，未能提取到文字"],
                    requires_review=True
                )
            
            fields = self.extract_fields(text_items)
            
            validation_warnings = self.validate_fields(fields)
            
            overall_confidence = self.calculate_overall_confidence(fields)
            
            all_warnings = preprocessing_warnings + validation_warnings
            
            requires_review = overall_confidence < 0.8 or any(
                fields[f].confidence < 0.8 for f in fields if fields[f].value
            )
            
            nameplate_id = f"np-{uuid.uuid4()}"
            
            return NameplateOCRResponse(
                success=True,
                nameplate_id=nameplate_id,
                accuracy=overall_confidence,
                data=NameplateData(**fields),
                warnings=all_warnings,
                requires_review=requires_review
            )
        
        except Exception as e:
            return NameplateOCRResponse(
                success=False,
                nameplate_id="",
                accuracy=0.0,
                data=NameplateData(
                    model=FieldExtraction(value="", confidence=0.0),
                    power=FieldExtraction(value="", confidence=0.0),
                    energy_efficiency_level=FieldExtraction(value="", confidence=0.0),
                    manufacturer=FieldExtraction(value="", confidence=0.0),
                    rated_voltage=FieldExtraction(value="", confidence=0.0),
                    rated_current=FieldExtraction(value="", confidence=0.0),
                    refrigerant=FieldExtraction(value="", confidence=0.0),
                    production_date=FieldExtraction(value="", confidence=0.0)
                ),
                warnings=[f"处理失败: {str(e)}"],
                requires_review=True
            )
