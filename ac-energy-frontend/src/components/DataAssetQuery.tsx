import { useState } from 'react'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Search, AlertCircle, Loader2 } from 'lucide-react'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

interface QueryResult {
  success: boolean
  data: any
}

export default function DataAssetQuery() {
  const [equipmentId, setEquipmentId] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<QueryResult | null>(null)
  const [error, setError] = useState<string | null>(null)

  const handleQuery = async () => {
    if (!equipmentId.trim()) {
      setError('请输入设备ID')
      return
    }

    setLoading(true)
    setError(null)

    try {
      const response = await fetch(
        `${API_URL}/api/v1/data-asset/query?equipment_id=${encodeURIComponent(equipmentId)}`,
        {
          method: 'GET',
        }
      )

      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.detail?.error_message || '查询失败')
      }

      const data = await response.json()
      setResult(data)
    } catch (err) {
      setError(err instanceof Error ? err.message : '查询失败')
    } finally {
      setLoading(false)
    }
  }

  const handleQueryAll = async () => {
    setLoading(true)
    setError(null)
    setEquipmentId('')

    try {
      const response = await fetch(`${API_URL}/api/v1/data-asset/query`, {
        method: 'GET',
      })

      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.detail?.error_message || '查询失败')
      }

      const data = await response.json()
      setResult(data)
    } catch (err) {
      setError(err instanceof Error ? err.message : '查询失败')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex gap-2">
        <Input
          placeholder="输入设备ID查询..."
          value={equipmentId}
          onChange={(e) => setEquipmentId(e.target.value)}
          onKeyPress={(e) => e.key === 'Enter' && handleQuery()}
        />
        <Button onClick={handleQuery} disabled={loading}>
          {loading ? (
            <Loader2 className="h-4 w-4 animate-spin" />
          ) : (
            <>
              <Search className="mr-2 h-4 w-4" />
              查询
            </>
          )}
        </Button>
        <Button onClick={handleQueryAll} disabled={loading} variant="outline">
          查询全部
        </Button>
      </div>

      {error && (
        <Alert variant="destructive">
          <AlertCircle className="h-4 w-4" />
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}

      {result && result.success && (
        <div className="space-y-4">
          {result.data.equipment_id ? (
            <div className="space-y-4">
              <div className="p-4 bg-blue-50 rounded-lg">
                <h3 className="font-medium mb-2">设备信息</h3>
                <div className="grid grid-cols-2 gap-2 text-sm">
                  <div>设备ID: {result.data.equipment_id}</div>
                  <div>版本: {result.data.equipment.version}</div>
                  <div className="col-span-2">
                    创建时间: {new Date(result.data.equipment.created_at).toLocaleString('zh-CN')}
                  </div>
                </div>
              </div>

              {result.data.nameplate_data && Object.keys(result.data.nameplate_data).length > 0 && (
                <div className="p-4 border rounded-lg">
                  <h3 className="font-medium mb-3">铭牌数据</h3>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                    {result.data.nameplate_data.data && (
                      <>
                        <div>
                          <span className="text-sm text-gray-600">型号:</span>
                          <p className="font-semibold">{result.data.nameplate_data.data.model?.value || '-'}</p>
                        </div>
                        <div>
                          <span className="text-sm text-gray-600">功率:</span>
                          <p className="font-semibold">{result.data.nameplate_data.data.power?.value || '-'}</p>
                        </div>
                        <div>
                          <span className="text-sm text-gray-600">能效等级:</span>
                          <p className="font-semibold">{result.data.nameplate_data.data.energy_efficiency_level?.value || '-'}</p>
                        </div>
                        <div>
                          <span className="text-sm text-gray-600">制造商:</span>
                          <p className="font-semibold">{result.data.nameplate_data.data.manufacturer?.value || '-'}</p>
                        </div>
                      </>
                    )}
                  </div>
                </div>
              )}

              {result.data.ledger_data && Object.keys(result.data.ledger_data).length > 0 && (
                <div className="p-4 border rounded-lg">
                  <h3 className="font-medium mb-3">台账数据</h3>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                    {result.data.ledger_data.data && (
                      <>
                        <div>
                          <span className="text-sm text-gray-600">设备编号:</span>
                          <p className="font-semibold">{result.data.ledger_data.data.equipment_id?.value || '-'}</p>
                        </div>
                        <div>
                          <span className="text-sm text-gray-600">安装位置:</span>
                          <p className="font-semibold">{result.data.ledger_data.data.location?.value || '-'}</p>
                        </div>
                        <div>
                          <span className="text-sm text-gray-600">安装日期:</span>
                          <p className="font-semibold">{result.data.ledger_data.data.installation_date?.value || '-'}</p>
                        </div>
                      </>
                    )}
                  </div>
                </div>
              )}

              {result.data.knowledge_graph && (
                <div className="p-4 border rounded-lg">
                  <h3 className="font-medium mb-3">知识图谱</h3>
                  <div className="space-y-2">
                    <div>
                      <span className="text-sm text-gray-600">节点数:</span>
                      <Badge className="ml-2">{result.data.knowledge_graph.nodes.length}</Badge>
                    </div>
                    <div>
                      <span className="text-sm text-gray-600">关系数:</span>
                      <Badge className="ml-2">{result.data.knowledge_graph.edges.length}</Badge>
                    </div>
                  </div>
                </div>
              )}
            </div>
          ) : result.data.equipment_list ? (
            <div className="space-y-4">
              <div className="p-4 bg-blue-50 rounded-lg">
                <h3 className="font-medium">全部设备列表</h3>
                <p className="text-sm text-gray-600 mt-1">共 {result.data.total_count} 台设备</p>
              </div>

              {result.data.equipment_list.length === 0 ? (
                <Alert>
                  <AlertCircle className="h-4 w-4" />
                  <AlertDescription>暂无设备数据</AlertDescription>
                </Alert>
              ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {result.data.equipment_list.map((equipment: any, idx: number) => (
                    <div key={idx} className="p-4 border rounded-lg hover:shadow-md transition-shadow">
                      <div className="flex items-center justify-between mb-2">
                        <h4 className="font-medium">{equipment.equipment_id}</h4>
                        <Badge>v{equipment.version}</Badge>
                      </div>
                      <div className="text-sm text-gray-600 space-y-1">
                        <div>创建: {new Date(equipment.created_at).toLocaleString('zh-CN')}</div>
                        <div className="flex gap-2 mt-2">
                          {equipment.nameplate_ids?.length > 0 && (
                            <Badge variant="outline">铭牌 {equipment.nameplate_ids.length}</Badge>
                          )}
                          {equipment.ledger_ids?.length > 0 && (
                            <Badge variant="outline">台账 {equipment.ledger_ids.length}</Badge>
                          )}
                          {equipment.parameter_ids?.length > 0 && (
                            <Badge variant="outline">参数 {equipment.parameter_ids.length}</Badge>
                          )}
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          ) : (
            <Alert>
              <AlertCircle className="h-4 w-4" />
              <AlertDescription>未找到相关数据</AlertDescription>
            </Alert>
          )}
        </div>
      )}
    </div>
  )
}
