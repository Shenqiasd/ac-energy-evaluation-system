import { useState, useEffect } from 'react'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { AlertCircle, Loader2, Database, FileText, Table, Network } from 'lucide-react'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

interface StatisticsData {
  total_equipment: number
  total_nameplates: number
  total_ledgers: number
  total_parameters: number
  knowledge_graph_nodes: number
  knowledge_graph_edges: number
}

export default function Statistics() {
  const [loading, setLoading] = useState(true)
  const [stats, setStats] = useState<StatisticsData | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    fetchStatistics()
  }, [])

  const fetchStatistics = async () => {
    setLoading(true)
    setError(null)

    try {
      const response = await fetch(`${API_URL}/api/v1/data-asset/statistics`)

      if (!response.ok) {
        throw new Error('获取统计信息失败')
      }

      const data = await response.json()
      if (data.success) {
        setStats(data.data)
      } else {
        throw new Error('获取统计信息失败')
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : '获取统计信息失败')
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center py-12">
        <Loader2 className="h-8 w-8 animate-spin text-gray-400" />
      </div>
    )
  }

  if (error) {
    return (
      <Alert variant="destructive">
        <AlertCircle className="h-4 w-4" />
        <AlertDescription>{error}</AlertDescription>
      </Alert>
    )
  }

  if (!stats) {
    return (
      <Alert>
        <AlertCircle className="h-4 w-4" />
        <AlertDescription>暂无统计数据</AlertDescription>
      </Alert>
    )
  }

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        <div className="p-6 border rounded-lg bg-gradient-to-br from-blue-50 to-white">
          <div className="flex items-center justify-between mb-4">
            <Database className="h-8 w-8 text-blue-600" />
            <Badge className="bg-blue-600">设备</Badge>
          </div>
          <div className="text-3xl font-bold text-gray-900">{stats.total_equipment}</div>
          <div className="text-sm text-gray-600 mt-1">总设备数</div>
        </div>

        <div className="p-6 border rounded-lg bg-gradient-to-br from-green-50 to-white">
          <div className="flex items-center justify-between mb-4">
            <FileText className="h-8 w-8 text-green-600" />
            <Badge className="bg-green-600">铭牌</Badge>
          </div>
          <div className="text-3xl font-bold text-gray-900">{stats.total_nameplates}</div>
          <div className="text-sm text-gray-600 mt-1">铭牌识别数</div>
        </div>

        <div className="p-6 border rounded-lg bg-gradient-to-br from-purple-50 to-white">
          <div className="flex items-center justify-between mb-4">
            <FileText className="h-8 w-8 text-purple-600" />
            <Badge className="bg-purple-600">台账</Badge>
          </div>
          <div className="text-3xl font-bold text-gray-900">{stats.total_ledgers}</div>
          <div className="text-sm text-gray-600 mt-1">台账抽取数</div>
        </div>

        <div className="p-6 border rounded-lg bg-gradient-to-br from-orange-50 to-white">
          <div className="flex items-center justify-between mb-4">
            <Table className="h-8 w-8 text-orange-600" />
            <Badge className="bg-orange-600">参数</Badge>
          </div>
          <div className="text-3xl font-bold text-gray-900">{stats.total_parameters}</div>
          <div className="text-sm text-gray-600 mt-1">参数表数</div>
        </div>

        <div className="p-6 border rounded-lg bg-gradient-to-br from-pink-50 to-white">
          <div className="flex items-center justify-between mb-4">
            <Network className="h-8 w-8 text-pink-600" />
            <Badge className="bg-pink-600">节点</Badge>
          </div>
          <div className="text-3xl font-bold text-gray-900">{stats.knowledge_graph_nodes}</div>
          <div className="text-sm text-gray-600 mt-1">知识图谱节点</div>
        </div>

        <div className="p-6 border rounded-lg bg-gradient-to-br from-indigo-50 to-white">
          <div className="flex items-center justify-between mb-4">
            <Network className="h-8 w-8 text-indigo-600" />
            <Badge className="bg-indigo-600">关系</Badge>
          </div>
          <div className="text-3xl font-bold text-gray-900">{stats.knowledge_graph_edges}</div>
          <div className="text-sm text-gray-600 mt-1">知识图谱关系</div>
        </div>
      </div>

      <div className="p-6 border rounded-lg bg-gray-50">
        <h3 className="font-medium mb-4">系统概览</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
          <div className="flex justify-between">
            <span className="text-gray-600">数据处理能力:</span>
            <span className="font-medium">铭牌OCR + 台账抽取 + 参数结构化</span>
          </div>
          <div className="flex justify-between">
            <span className="text-gray-600">存储方式:</span>
            <span className="font-medium">内存数据库（PoC）</span>
          </div>
          <div className="flex justify-between">
            <span className="text-gray-600">知识图谱:</span>
            <span className="font-medium">设备-制造商-能效-制冷剂</span>
          </div>
          <div className="flex justify-between">
            <span className="text-gray-600">系统版本:</span>
            <span className="font-medium">v1.0.0</span>
          </div>
        </div>
      </div>

      <Alert>
        <AlertCircle className="h-4 w-4" />
        <AlertDescription>
          <div className="space-y-1">
            <div className="font-medium">注意事项:</div>
            <div>• 当前使用内存数据库，重启后数据将丢失</div>
            <div>• 生产环境建议使用PostgreSQL持久化存储</div>
            <div>• 知识图谱为最小可用范围，可根据需求扩展</div>
          </div>
        </AlertDescription>
      </Alert>
    </div>
  )
}
