import { useState } from 'react'
import { Button } from '@/components/ui/button'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Upload, CheckCircle, AlertCircle, Loader2 } from 'lucide-react'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

interface ParameterResult {
  success: boolean
  parameter_id: string
  error_rate: number
  data: {
    records: Array<any>
    summary: {
      total_records: number
      valid_records: number
      error_records: number
      error_rate: number
    }
    quality_report: {
      total_records: number
      valid_records: number
      error_records: number
      error_rate: number
      column_mapping: Record<string, string>
      unit_conversions: Record<string, string>
      error_details: Array<{
        row: number
        error_type: string
        field: string
        value: any
        message: string
      }>
    }
  }
  requires_review: boolean
}

export default function ParameterStructuring() {
  const [file, setFile] = useState<File | null>(null)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<ParameterResult | null>(null)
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
      const response = await fetch(`${API_URL}/api/v1/data-processing/parameter-structuring`, {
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

  const getErrorRateBadge = (errorRate: number) => {
    if (errorRate <= 0.03) return <Badge className="bg-green-500">优秀 {(errorRate * 100).toFixed(1)}%</Badge>
    if (errorRate <= 0.1) return <Badge className="bg-yellow-500">良好 {(errorRate * 100).toFixed(1)}%</Badge>
    return <Badge className="bg-red-500">较高 {(errorRate * 100).toFixed(1)}%</Badge>
  }

  return (
    <div className="space-y-6">
      <div className="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center">
        <input
          type="file"
          accept=".xlsx,.xls,.csv"
          onChange={handleFileChange}
          className="hidden"
          id="parameter-upload"
        />
        <label htmlFor="parameter-upload" className="cursor-pointer">
          <Upload className="mx-auto h-12 w-12 text-gray-400" />
          <p className="mt-2 text-sm text-gray-600">
            {file ? file.name : '点击上传参数表（Excel/CSV，最大50MB）'}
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
          '开始结构化'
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
                {result.success ? '结构化成功' : '结构化失败'}
              </span>
            </div>
            <div className="flex items-center gap-2">
              <span className="text-sm text-gray-600">错误率:</span>
              {getErrorRateBadge(result.error_rate)}
            </div>
          </div>

          {result.requires_review && (
            <Alert>
              <AlertCircle className="h-4 w-4" />
              <AlertDescription>
                此结果需要人工复核（错误率超过3%）
              </AlertDescription>
            </Alert>
          )}

          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="p-4 border rounded-lg bg-white">
              <span className="text-sm font-medium text-gray-600">总记录数</span>
              <p className="text-2xl font-bold mt-2">{result.data.summary.total_records}</p>
            </div>

            <div className="p-4 border rounded-lg bg-green-50">
              <span className="text-sm font-medium text-gray-600">有效记录</span>
              <p className="text-2xl font-bold mt-2 text-green-700">{result.data.summary.valid_records}</p>
            </div>

            <div className="p-4 border rounded-lg bg-red-50">
              <span className="text-sm font-medium text-gray-600">错误记录</span>
              <p className="text-2xl font-bold mt-2 text-red-700">{result.data.summary.error_records}</p>
            </div>
          </div>

          {Object.keys(result.data.quality_report.column_mapping).length > 0 && (
            <div className="p-4 border rounded-lg">
              <h3 className="text-sm font-medium text-gray-600 mb-3">列名映射</h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
                {Object.entries(result.data.quality_report.column_mapping).map(([original, mapped]) => (
                  <div key={original} className="flex items-center gap-2 text-sm">
                    <Badge variant="outline">{original}</Badge>
                    <span>→</span>
                    <Badge>{mapped}</Badge>
                  </div>
                ))}
              </div>
            </div>
          )}

          {Object.keys(result.data.quality_report.unit_conversions).length > 0 && (
            <div className="p-4 border rounded-lg">
              <h3 className="text-sm font-medium text-gray-600 mb-3">单位转换</h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
                {Object.entries(result.data.quality_report.unit_conversions).map(([field, conversion]) => (
                  <div key={field} className="flex items-center gap-2 text-sm">
                    <Badge variant="outline">{field}</Badge>
                    <span className="text-gray-600">{conversion}</span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {result.data.quality_report.error_details.length > 0 && (
            <div className="p-4 border rounded-lg">
              <h3 className="text-sm font-medium text-gray-600 mb-3">错误详情（前10条）</h3>
              <div className="space-y-2 max-h-96 overflow-y-auto">
                {result.data.quality_report.error_details.slice(0, 10).map((error, idx) => (
                  <div key={idx} className="p-3 bg-red-50 rounded text-sm">
                    <div className="flex items-center gap-2 mb-1">
                      <Badge variant="destructive">第{error.row}行</Badge>
                      <Badge variant="outline">{error.error_type}</Badge>
                      <Badge variant="outline">{error.field}</Badge>
                    </div>
                    <p className="text-gray-700">{error.message}</p>
                    <p className="text-gray-500 mt-1">值: {JSON.stringify(error.value)}</p>
                  </div>
                ))}
              </div>
            </div>
          )}

          <div className="text-sm text-gray-500 text-center">
            参数表ID: {result.parameter_id}
          </div>
        </div>
      )}
    </div>
  )
}
