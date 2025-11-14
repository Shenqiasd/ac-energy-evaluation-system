import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import NameplateOCR from './components/NameplateOCR'
import LedgerExtraction from './components/LedgerExtraction'
import ParameterStructuring from './components/ParameterStructuring'
import DataAssetQuery from './components/DataAssetQuery'
import Statistics from './components/Statistics'
import { Database, FileText, Table, Search, BarChart3 } from 'lucide-react'

function App() {
  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 py-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-2xl font-bold text-gray-900">空调负荷数据采集及能力评估系统</h1>
              <p className="text-sm text-gray-600 mt-1">模块1：非结构化数据自动化处理</p>
            </div>
            <div className="flex items-center gap-2">
              <Database className="h-6 w-6 text-blue-600" />
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 py-8 sm:px-6 lg:px-8">
        <Tabs defaultValue="nameplate" className="space-y-6">
          <TabsList className="grid w-full grid-cols-5 lg:w-auto">
            <TabsTrigger value="nameplate" className="flex items-center gap-2">
              <FileText className="h-4 w-4" />
              <span className="hidden sm:inline">铭牌识别</span>
            </TabsTrigger>
            <TabsTrigger value="ledger" className="flex items-center gap-2">
              <FileText className="h-4 w-4" />
              <span className="hidden sm:inline">台账抽取</span>
            </TabsTrigger>
            <TabsTrigger value="parameter" className="flex items-center gap-2">
              <Table className="h-4 w-4" />
              <span className="hidden sm:inline">参数结构化</span>
            </TabsTrigger>
            <TabsTrigger value="query" className="flex items-center gap-2">
              <Search className="h-4 w-4" />
              <span className="hidden sm:inline">数据查询</span>
            </TabsTrigger>
            <TabsTrigger value="statistics" className="flex items-center gap-2">
              <BarChart3 className="h-4 w-4" />
              <span className="hidden sm:inline">统计信息</span>
            </TabsTrigger>
          </TabsList>

          <TabsContent value="nameplate" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>铭牌OCR识别</CardTitle>
                <CardDescription>
                  上传空调设备铭牌图片，自动识别设备型号、功率、能效等级等关键信息
                </CardDescription>
              </CardHeader>
              <CardContent>
                <NameplateOCR />
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="ledger" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>设备台账语义抽取</CardTitle>
                <CardDescription>
                  上传设备台账文档（TXT/DOCX/PDF），自动提取设备编号、安装位置、维护记录等信息
                </CardDescription>
              </CardHeader>
              <CardContent>
                <LedgerExtraction />
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="parameter" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>运行参数表结构化</CardTitle>
                <CardDescription>
                  上传运行参数表（Excel/CSV），自动识别列名、单位归一化、数据清洗
                </CardDescription>
              </CardHeader>
              <CardContent>
                <ParameterStructuring />
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="query" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>能源数据资产库查询</CardTitle>
                <CardDescription>
                  查询已存储的设备数据、铭牌信息、台账记录和运行参数
                </CardDescription>
              </CardHeader>
              <CardContent>
                <DataAssetQuery />
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="statistics" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>系统统计信息</CardTitle>
                <CardDescription>
                  查看系统整体数据统计和知识图谱信息
                </CardDescription>
              </CardHeader>
              <CardContent>
                <Statistics />
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </main>

      <footer className="bg-white border-t mt-12">
        <div className="max-w-7xl mx-auto px-4 py-6 sm:px-6 lg:px-8">
          <p className="text-center text-sm text-gray-500">
            空调负荷数据采集及能力评估系统 v1.0.0 - 基于大模型的智能数据处理平台
          </p>
        </div>
      </footer>
    </div>
  )
}

export default App
