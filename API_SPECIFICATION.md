# API Specification - 空调负荷数据采集及能力评估系统

## 1. 非结构化数据自动化处理模块 APIs

### 1.1 设备铭牌识别 (Nameplate OCR Recognition)
**Endpoint:** `POST /api/v1/data-processing/nameplate-ocr`

**Request:**
```json
{
  "image": "base64_encoded_image_string",
  "image_url": "optional_url_to_image"
}
```

**Response:**
```json
{
  "success": true,
  "accuracy": 0.99,
  "data": {
    "model": "格力GMV-H140WL/A",
    "power": "14.0kW",
    "energy_efficiency_level": "一级",
    "manufacturer": "格力",
    "production_date": "2023-05",
    "rated_voltage": "380V",
    "rated_current": "25A",
    "refrigerant": "R410A",
    "confidence_scores": {
      "model": 0.99,
      "power": 0.98,
      "energy_efficiency_level": 0.97
    }
  }
}
```

### 1.2 设备台账语义抽取 (Equipment Ledger Extraction)
**Endpoint:** `POST /api/v1/data-processing/ledger-extraction`

**Request:**
```json
{
  "text": "设备台账文本内容",
  "file_url": "optional_url_to_file"
}
```

**Response:**
```json
{
  "success": true,
  "completeness": 0.96,
  "data": {
    "equipment_id": "AC-001",
    "model": "格力GMV-H140WL/A",
    "power": "14.0kW",
    "energy_efficiency_level": "一级",
    "installation_date": "2023-06-15",
    "location": "A栋3楼",
    "maintenance_records": [
      {
        "date": "2024-01-10",
        "type": "定期保养",
        "description": "清洗过滤网，检查制冷剂"
      }
    ]
  }
}
```

### 1.3 运行参数表结构化 (Parameter Table Structuring)
**Endpoint:** `POST /api/v1/data-processing/parameter-structuring`

**Request:**
```json
{
  "file": "base64_encoded_excel_or_csv",
  "file_type": "excel|csv"
}
```

**Response:**
```json
{
  "success": true,
  "error_rate": 0.02,
  "data": {
    "records": [
      {
        "timestamp": "2024-01-01 00:00:00",
        "indoor_temp": 26.5,
        "outdoor_temp": 35.2,
        "humidity": 65,
        "power_consumption": 12.3,
        "cooling_capacity": 140.0,
        "cop": 3.8
      }
    ],
    "summary": {
      "total_records": 8760,
      "valid_records": 8585,
      "error_records": 175
    }
  }
}
```

### 1.4 能源数据资产库 (Energy Data Asset Library)
**Endpoint:** `POST /api/v1/data-asset/store`

**Request:**
```json
{
  "equipment_id": "AC-001",
  "nameplate_data": {...},
  "ledger_data": {...},
  "parameter_data": {...}
}
```

**Response:**
```json
{
  "success": true,
  "asset_id": "asset-uuid-123",
  "message": "数据已成功存储到能源数据资产库"
}
```

**Endpoint:** `GET /api/v1/data-asset/query?equipment_id=AC-001`

**Response:**
```json
{
  "success": true,
  "data": {
    "equipment_id": "AC-001",
    "nameplate_data": {...},
    "ledger_data": {...},
    "parameter_data": {...},
    "knowledge_graph": {
      "nodes": [...],
      "edges": [...]
    }
  }
}
```

## 2. 智能能效评估模块 APIs

### 2.1 能效评估 (Energy Efficiency Evaluation)
**Endpoint:** `POST /api/v1/evaluation/efficiency`

**Request:**
```json
{
  "equipment_id": "AC-001",
  "static_attributes": {
    "model": "格力GMV-H140WL/A",
    "power": "14.0kW",
    "energy_efficiency_level": "一级"
  },
  "dynamic_parameters": {
    "avg_indoor_temp": 26.5,
    "avg_outdoor_temp": 35.2,
    "avg_humidity": 65,
    "operating_hours": 2400
  }
}
```

**Response:**
```json
{
  "success": true,
  "evaluation": {
    "current_efficiency_rating": "良好",
    "actual_cop": 3.6,
    "theoretical_cop": 3.8,
    "efficiency_score": 94.7,
    "factors_analysis": {
      "equipment_age": "影响度: 中等",
      "maintenance_quality": "影响度: 高",
      "operating_conditions": "影响度: 中等"
    }
  }
}
```

### 2.2 节能量预测 (Energy Saving Prediction)
**Endpoint:** `POST /api/v1/evaluation/energy-saving-prediction`

**Request:**
```json
{
  "equipment_id": "AC-001",
  "current_consumption": 29520,
  "proposed_upgrade": {
    "new_model": "格力GMV-H180WL/A",
    "new_energy_efficiency_level": "一级+",
    "estimated_cop": 4.2
  }
}
```

**Response:**
```json
{
  "success": true,
  "prediction": {
    "baseline_consumption_kwh": 29520,
    "predicted_consumption_kwh": 25200,
    "energy_saving_kwh": 4320,
    "energy_saving_percentage": 14.6,
    "uncertainty_range": {
      "min_saving": 3800,
      "max_saving": 4800,
      "confidence_level": 0.95
    },
    "annual_cost_saving": 3456,
    "co2_reduction_tons": 2.16
  }
}
```

## 3. 生成式AI方案生成模块 APIs

### 3.1 生成勘察报告 (Generate Survey Report)
**Endpoint:** `POST /api/v1/report/survey`

**Request:**
```json
{
  "project_id": "proj-001",
  "equipment_data": [...],
  "evaluation_results": {...},
  "template_type": "standard|detailed|summary"
}
```

**Response:**
```json
{
  "success": true,
  "report": {
    "title": "XX大厦空调系统负荷勘察报告",
    "content": "完整的报告内容...",
    "sections": {
      "executive_summary": "...",
      "equipment_inventory": "...",
      "current_status_analysis": "...",
      "recommendations": "..."
    },
    "completeness_score": 0.95,
    "requires_manual_review": false
  }
}
```

### 3.2 生成节能方案 (Generate Energy Saving Proposal)
**Endpoint:** `POST /api/v1/report/energy-saving-proposal`

**Request:**
```json
{
  "project_id": "proj-001",
  "evaluation_results": {...},
  "prediction_results": {...},
  "budget_constraint": 500000
}
```

**Response:**
```json
{
  "success": true,
  "proposal": {
    "title": "XX大厦空调系统节能改造方案",
    "content": "完整的方案内容...",
    "recommendations": [
      {
        "priority": 1,
        "action": "更换老旧空调设备",
        "equipment_list": [...],
        "estimated_cost": 280000,
        "estimated_saving": 4320,
        "payback_period": 5.4
      }
    ],
    "total_investment": 450000,
    "total_annual_saving": 8640,
    "overall_payback_period": 4.3
  }
}
```

### 3.3 生成营销话术 (Generate Marketing Script)
**Endpoint:** `POST /api/v1/report/marketing-script`

**Request:**
```json
{
  "project_id": "proj-001",
  "client_type": "commercial|industrial|residential",
  "key_benefits": [...]
}
```

**Response:**
```json
{
  "success": true,
  "script": {
    "opening": "...",
    "value_proposition": "...",
    "technical_highlights": "...",
    "closing": "...",
    "objection_handling": [...]
  }
}
```

### 3.4 可视化数据 (Visualization Data)
**Endpoint:** `GET /api/v1/visualization/energy-comparison?project_id=proj-001`

**Response:**
```json
{
  "success": true,
  "data": {
    "energy_consumption_comparison": {
      "labels": ["1月", "2月", "3月", ...],
      "before": [2500, 2400, 2600, ...],
      "after": [2100, 2000, 2200, ...]
    },
    "roi_curve": {
      "years": [0, 1, 2, 3, 4, 5],
      "cumulative_savings": [0, 8640, 17280, 25920, 34560, 43200],
      "cumulative_investment": [450000, 450000, 450000, 450000, 450000, 450000]
    }
  }
}
```

### 3.5 成本效益分析 (Cost-Benefit Analysis)
**Endpoint:** `POST /api/v1/analysis/cost-benefit`

**Request:**
```json
{
  "project_id": "proj-001",
  "investment": 450000,
  "annual_saving": 8640,
  "equipment_lifetime": 15,
  "discount_rate": 0.05
}
```

**Response:**
```json
{
  "success": true,
  "analysis": {
    "payback_period_years": 4.3,
    "npv": 125000,
    "irr": 0.18,
    "benefit_cost_ratio": 1.85,
    "total_lifetime_savings": 129600,
    "recommendation": "项目经济效益良好，建议实施"
  }
}
```

## 4. 系统管理 APIs

### 4.1 项目管理
**Endpoint:** `POST /api/v1/projects`
**Endpoint:** `GET /api/v1/projects`
**Endpoint:** `GET /api/v1/projects/{project_id}`
**Endpoint:** `PUT /api/v1/projects/{project_id}`
**Endpoint:** `DELETE /api/v1/projects/{project_id}`

### 4.2 模板管理
**Endpoint:** `GET /api/v1/templates`
**Endpoint:** `POST /api/v1/templates`
**Endpoint:** `PUT /api/v1/templates/{template_id}`

## 性能指标要求

- 铭牌识别准确度: ≥98%
- 台账抽取完整率: ≥95%
- 参数表转换错误率: ≤3%
- 报告内容完整度: ≥90%
- 人工修改需求: ≤10%
- API响应时间: <2秒（常规请求）
- 报告生成时间: <30秒
