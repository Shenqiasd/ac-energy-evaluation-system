import { useState } from 'react'
import { Button } from '@/components/ui/button'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Upload, CheckCircle, AlertCircle, Loader2 } from 'lucide-react'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

interface FieldExtraction {
  value: string
  confidence: number
}

interface LedgerData {
  equipment_id: FieldExtraction
  model: FieldExtraction
  power: FieldExtraction
  energy_efficiency_level: FieldExtraction
  installation_date: FieldExtraction
  location: FieldExtraction
  maintenance_records?: Array<{ date: string; type: string; description: string }>
}

interface LedgerResult {
  success: boolean
  ledger_id: string
  completeness: number
  data: LedgerData
  missing_fields: string[]
  requires_review: boolean
}

export default function LedgerExtraction() {
  const [file, setFile] = useState<File | null>(null)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<LedgerResult | null>(null)
  const [error, setError] = useState<string | null>(null)

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0])
      setResult(null)
      setError(null)
    }
  }

  const handleUpload = async () => {
    if (!file) return

    setLoading(true)
    setError(null)

    const formData = new FormData()
    formData.append('file', file)

    try {
      const response = await fetch(`${API_URL}/api/v1/data-processing/ledger-extraction`, {
        method: 'POST',
        body: formData,
      })

      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.detail?.error_message || '上传失败')
      }

      const data = await response.json()
      setResult(data)
    } catch (err) {
      setError(err instanceof Error ? err.message : '处理失败')
    } finally {
      setLoading(false)
    }
  }

  const getCompletenessBadge = (completeness: number) => {
    if (completeness >= 0.95) return <Badge className="bg-green-500">优秀 {(completeness * 100).toFixed(0)}%</Badge>
    if (completeness >= 0.8) return <Badge className="bg-yellow-500">良好 {(completeness * 100).toFixed(0)}%</Badge>
    return <Badge className="bg-red-500">不足 {(completeness * 100).toFixed(0)}%</Badge>
  }

  return (
    <div className="space-y-6">
      <div className="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center">
        <input
          type="file"
          accept=".txt,.docx,.pdf"
          onChange={handleFileChange}
          className="hidden"
          id="ledger-upload"
        />
        <label htmlFor="ledger-upload" className="cursor-pointer">
          <Upload className="mx-auto h-12 w-12 text-gray-400" />
          <p className="mt-2 text-sm text-gray-600">
            {file ? file.name : '点击上传台账文档（TXT/DOCX/PDF，最大20MB）'}
          </p>
        </label>
      </div>

      <Button
        onClick={handleUpload}
        disabled={!file || loading}
        className="w-full"
      >
        {loading ? (
          <>
            <Loader2 className="mr-2 h-4 w-4 animate-spin" />
            处理中...
          </>
        ) : (
          '开始抽取'
        )}
      </Button>

      {error && (
        <Alert variant="destructive">
          <AlertCircle className="h-4 w-4" />
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}

      {result && (
        <div className="space-y-4">
          <div className="flex items-center justify-between p-4 bg-blue-50 rounded-lg">
            <div className="flex items-center gap-2">
              {result.success ? (
                <CheckCircle className="h-5 w-5 text-green-600" />
              ) : (
                <AlertCircle className="h-5 w-5 text-red-600" />
              )}
              <span className="font-medium">
                {result.success ? '抽取成功' : '抽取失败'}
              </span>
            </div>
            <div className="flex items-center gap-2">
              <span className="text-sm text-gray-600">完整率:</span>
              {getCompletenessBadge(result.completeness)}
            </div>
          </div>

          {result.requires_review && (
            <Alert>
              <AlertCircle className="h-4 w-4" />
              <AlertDescription>
                此结果需要人工复核（完整率低于95%或存在缺失字段）
              </AlertDescription>
            </Alert>
          )}

          {result.missing_fields.length > 0 && (
            <Alert>
              <AlertCircle className="h-4 w-4" />
              <AlertDescription>
                <div className="space-y-1">
                  <div className="font-medium">缺失字段:</div>
                  {result.missing_fields.map((field, idx) => (
                    <div key={idx}>• {field}</div>
                  ))}
                </div>
              </AlertDescription>
            </Alert>
          )}

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="p-4 border rounded-lg">
              <span className="text-sm font-medium text-gray-600">设备编号</span>
              <p className="text-lg font-semibold mt-2">{result.data.equipment_id.value || '未识别'}</p>
            </div>

            <div className="p-4 border rounded-lg">
              <span className="text-sm font-medium text-gray-600">型号</span>
              <p className="text-lg font-semibold mt-2">{result.data.model.value || '未识别'}</p>
            </div>

            <div className="p-4 border rounded-lg">
              <span className="text-sm font-medium text-gray-600">功率</span>
              <p className="text-lg font-semibold mt-2">{result.data.power.value || '未识别'}</p>
            </div>

            <div className="p-4 border rounded-lg">
              <span className="text-sm font-medium text-gray-600">能效等级</span>
              <p className="text-lg font-semibold mt-2">{result.data.energy_efficiency_level.value || '未识别'}</p>
            </div>

            <div className="p-4 border rounded-lg">
              <span className="text-sm font-medium text-gray-600">安装日期</span>
              <p className="text-lg font-semibold mt-2">{result.data.installation_date.value || '未识别'}</p>
            </div>

            <div className="p-4 border rounded-lg">
              <span className="text-sm font-medium text-gray-600">安装位置</span>
              <p className="text-lg font-semibold mt-2">{result.data.location.value || '未识别'}</p>
            </div>
          </div>

          {result.data.maintenance_records && result.data.maintenance_records.length > 0 && (
            <div className="p-4 border rounded-lg">
              <h3 className="text-sm font-medium text-gray-600 mb-3">维护记录</h3>
              <div className="space-y-2">
                {result.data.maintenance_records.map((record, idx) => (
                  <div key={idx} className="p-3 bg-gray-50 rounded">
                    <div className="flex items-center gap-2 mb-1">
                      <Badge variant="outline">{record.date}</Badge>
                      <Badge>{record.type}</Badge>
                    </div>
                    <p className="text-sm text-gray-700">{record.description}</p>
                  </div>
                ))}
              </div>
            </div>
          )}

          <div className="text-sm text-gray-500 text-center">
            台账ID: {result.ledger_id}
          </div>
        </div>
      )}
    </div>
  )
}
