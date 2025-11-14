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

interface NameplateData {
  model: FieldExtraction
  power: FieldExtraction
  energy_efficiency_level: FieldExtraction
  manufacturer: FieldExtraction
  rated_voltage: FieldExtraction
  rated_current: FieldExtraction
  refrigerant: FieldExtraction
  production_date: FieldExtraction
}

interface NameplateResult {
  success: boolean
  nameplate_id: string
  accuracy: number
  data: NameplateData
  warnings: string[]
  requires_review: boolean
}

export default function NameplateOCR() {
  const [file, setFile] = useState<File | null>(null)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<NameplateResult | null>(null)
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
    formData.append('image', file)

    try {
      const response = await fetch(`${API_URL}/api/v1/data-processing/nameplate-ocr`, {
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

  const getConfidenceBadge = (confidence: number) => {
    if (confidence >= 0.9) return <Badge className="bg-green-500">高 {(confidence * 100).toFixed(0)}%</Badge>
    if (confidence >= 0.7) return <Badge className="bg-yellow-500">中 {(confidence * 100).toFixed(0)}%</Badge>
    return <Badge className="bg-red-500">低 {(confidence * 100).toFixed(0)}%</Badge>
  }

  return (
    <div className="space-y-6">
      <div className="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center">
        <input
          type="file"
          accept="image/jpeg,image/png,image/jpg"
          onChange={handleFileChange}
          className="hidden"
          id="nameplate-upload"
        />
        <label htmlFor="nameplate-upload" className="cursor-pointer">
          <Upload className="mx-auto h-12 w-12 text-gray-400" />
          <p className="mt-2 text-sm text-gray-600">
            {file ? file.name : '点击上传铭牌图片（JPG/PNG，最大10MB）'}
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
          '开始识别'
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
                {result.success ? '识别成功' : '识别失败'}
              </span>
            </div>
            <div className="flex items-center gap-2">
              <span className="text-sm text-gray-600">准确度:</span>
              {getConfidenceBadge(result.accuracy)}
            </div>
          </div>

          {result.requires_review && (
            <Alert>
              <AlertCircle className="h-4 w-4" />
              <AlertDescription>
                此结果需要人工复核（置信度低于80%或存在异常）
              </AlertDescription>
            </Alert>
          )}

          {result.warnings.length > 0 && (
            <Alert>
              <AlertCircle className="h-4 w-4" />
              <AlertDescription>
                <div className="space-y-1">
                  {result.warnings.map((warning, idx) => (
                    <div key={idx}>• {warning}</div>
                  ))}
                </div>
              </AlertDescription>
            </Alert>
          )}

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="p-4 border rounded-lg">
              <div className="flex justify-between items-start mb-2">
                <span className="text-sm font-medium text-gray-600">型号</span>
                {getConfidenceBadge(result.data.model.confidence)}
              </div>
              <p className="text-lg font-semibold">{result.data.model.value || '未识别'}</p>
            </div>

            <div className="p-4 border rounded-lg">
              <div className="flex justify-between items-start mb-2">
                <span className="text-sm font-medium text-gray-600">功率</span>
                {getConfidenceBadge(result.data.power.confidence)}
              </div>
              <p className="text-lg font-semibold">{result.data.power.value || '未识别'}</p>
            </div>

            <div className="p-4 border rounded-lg">
              <div className="flex justify-between items-start mb-2">
                <span className="text-sm font-medium text-gray-600">能效等级</span>
                {getConfidenceBadge(result.data.energy_efficiency_level.confidence)}
              </div>
              <p className="text-lg font-semibold">{result.data.energy_efficiency_level.value || '未识别'}</p>
            </div>

            <div className="p-4 border rounded-lg">
              <div className="flex justify-between items-start mb-2">
                <span className="text-sm font-medium text-gray-600">制造商</span>
                {getConfidenceBadge(result.data.manufacturer.confidence)}
              </div>
              <p className="text-lg font-semibold">{result.data.manufacturer.value || '未识别'}</p>
            </div>

            <div className="p-4 border rounded-lg">
              <div className="flex justify-between items-start mb-2">
                <span className="text-sm font-medium text-gray-600">额定电压</span>
                {getConfidenceBadge(result.data.rated_voltage.confidence)}
              </div>
              <p className="text-lg font-semibold">{result.data.rated_voltage.value || '未识别'}</p>
            </div>

            <div className="p-4 border rounded-lg">
              <div className="flex justify-between items-start mb-2">
                <span className="text-sm font-medium text-gray-600">额定电流</span>
                {getConfidenceBadge(result.data.rated_current.confidence)}
              </div>
              <p className="text-lg font-semibold">{result.data.rated_current.value || '未识别'}</p>
            </div>

            <div className="p-4 border rounded-lg">
              <div className="flex justify-between items-start mb-2">
                <span className="text-sm font-medium text-gray-600">制冷剂</span>
                {getConfidenceBadge(result.data.refrigerant.confidence)}
              </div>
              <p className="text-lg font-semibold">{result.data.refrigerant.value || '未识别'}</p>
            </div>

            <div className="p-4 border rounded-lg">
              <div className="flex justify-between items-start mb-2">
                <span className="text-sm font-medium text-gray-600">生产日期</span>
                {getConfidenceBadge(result.data.production_date.confidence)}
              </div>
              <p className="text-lg font-semibold">{result.data.production_date.value || '未识别'}</p>
            </div>
          </div>

          <div className="text-sm text-gray-500 text-center">
            铭牌ID: {result.nameplate_id}
          </div>
        </div>
      )}
    </div>
  )
}
