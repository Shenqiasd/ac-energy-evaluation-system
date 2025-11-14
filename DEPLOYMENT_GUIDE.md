# 部署指南 - 空调负荷数据采集及能力评估系统

本指南将帮助您将应用部署到云端：
- 后端：Render.com
- 前端：Vercel.com

## 前提条件

1. GitHub账号（用于连接Render和Vercel）
2. Render.com账号（免费）
3. Vercel.com账号（免费）

## 第一步：准备GitHub仓库

### 1.1 创建GitHub仓库

1. 访问 https://github.com/new
2. 创建新仓库，例如：`ac-energy-evaluation-system`
3. 不要初始化README、.gitignore或license（我们已有这些文件）

### 1.2 推送代码到GitHub

在本地项目目录执行：

```bash
cd /home/ubuntu/ac-energy-evaluation-system
git remote add origin https://github.com/YOUR_USERNAME/ac-energy-evaluation-system.git
git push -u origin devin/1763108967-module1-implementation
```

将 `YOUR_USERNAME` 替换为您的GitHub用户名。

## 第二步：部署后端到Render.com

### 2.1 创建Render账号并连接GitHub

1. 访问 https://render.com
2. 使用GitHub账号登录
3. 授权Render访问您的GitHub仓库

### 2.2 创建Web Service

1. 点击 "New +" → "Web Service"
2. 选择您的GitHub仓库：`ac-energy-evaluation-system`
3. 配置如下：

**基本设置：**
- **Name**: `ac-energy-backend`（或您喜欢的名称）
- **Region**: 选择离您最近的区域（如Singapore）
- **Branch**: `devin/1763108967-module1-implementation`
- **Root Directory**: `ac-energy-backend`

**Build设置：**
- **Runtime**: `Docker`
- Render会自动检测到Dockerfile

**实例设置：**
- **Instance Type**: 选择 `Standard` 或更高（推荐2GB内存）
  - Free tier可能内存不足，PaddleOCR需要较多内存
  - 建议选择：Standard 2GB ($7/月) 或 Standard 4GB ($15/月)

**高级设置：**
- **Health Check Path**: `/healthz`
- **Auto-Deploy**: 启用（代码更新时自动部署）

4. 点击 "Create Web Service"

### 2.3 等待部署完成

- 首次部署需要10-15分钟（下载依赖和PaddleOCR模型）
- 在Render控制台可以查看部署日志
- 部署成功后，您会看到一个URL，例如：`https://ac-energy-backend.onrender.com`

### 2.4 测试后端API

访问以下URL测试：
- 健康检查：`https://YOUR_APP.onrender.com/healthz`
- API文档：`https://YOUR_APP.onrender.com/docs`
- 根路径：`https://YOUR_APP.onrender.com/`

## 第三步：部署前端到Vercel

### 3.1 更新前端环境变量

在本地修改前端环境变量文件：

```bash
cd /home/ubuntu/ac-energy-evaluation-system/ac-energy-frontend
```

编辑 `.env` 文件，将后端URL改为Render的URL：

```
VITE_API_URL=https://YOUR_APP.onrender.com
```

将 `YOUR_APP` 替换为您的Render应用名称。

提交更改：

```bash
git add .env
git commit -m "Update API URL for production deployment"
git push
```

### 3.2 创建Vercel账号并连接GitHub

1. 访问 https://vercel.com
2. 使用GitHub账号登录
3. 授权Vercel访问您的GitHub仓库

### 3.3 导入项目

1. 点击 "Add New..." → "Project"
2. 选择您的GitHub仓库：`ac-energy-evaluation-system`
3. 配置如下：

**项目设置：**
- **Framework Preset**: `Vite`
- **Root Directory**: `ac-energy-frontend`
- **Build Command**: `npm run build`
- **Output Directory**: `dist`

**环境变量：**
添加以下环境变量：
- Key: `VITE_API_URL`
- Value: `https://YOUR_APP.onrender.com`（您的Render后端URL）

4. 点击 "Deploy"

### 3.4 等待部署完成

- 首次部署需要2-3分钟
- 部署成功后，您会看到一个URL，例如：`https://ac-energy-evaluation-system.vercel.app`

## 第四步：配置CORS（重要）

为了安全，需要限制后端只接受来自Vercel前端的请求。

### 4.1 更新后端CORS配置

编辑 `ac-energy-backend/app/main.py`，修改CORS配置：

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://YOUR_VERCEL_APP.vercel.app",  # 您的Vercel域名
        "http://localhost:5173",  # 本地开发
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

提交并推送更改：

```bash
git add app/main.py
git commit -m "Update CORS to allow Vercel domain"
git push
```

Render会自动重新部署（如果启用了Auto-Deploy）。

## 第五步：测试完整应用

1. 访问您的Vercel前端URL
2. 测试所有5个功能模块：
   - 铭牌识别
   - 台账抽取
   - 参数结构化
   - 数据查询
   - 统计信息

## 故障排除

### 后端部署失败

**问题：内存不足**
- 解决：升级到Standard 2GB或4GB实例

**问题：PaddleOCR模型下载失败**
- 解决：检查Render日志，可能需要重新部署

### 前端无法连接后端

**问题：CORS错误**
- 解决：确保后端CORS配置包含您的Vercel域名

**问题：API URL错误**
- 解决：检查Vercel环境变量中的VITE_API_URL是否正确

### 首次请求很慢

**原因：**
- Render Free tier会在15分钟无活动后休眠
- PaddleOCR首次加载模型需要时间

**解决：**
- 升级到付费实例（不会休眠）
- Dockerfile已配置预加载模型，应该会快一些

## 成本估算

### Render.com
- Free tier: $0/月（有限制，会休眠）
- Standard 2GB: $7/月（推荐）
- Standard 4GB: $15/月（如需更好性能）

### Vercel
- Hobby: $0/月（个人项目足够）
- Pro: $20/月（商业项目）

## 后续优化建议

1. **数据持久化**：添加PostgreSQL数据库（Render提供）
2. **文件存储**：使用云存储服务（AWS S3, Cloudflare R2等）
3. **监控告警**：配置Render的监控和告警
4. **自定义域名**：在Vercel和Render配置自定义域名
5. **性能优化**：添加Redis缓存、CDN加速等

## 需要帮助？

如有问题，请查看：
- Render文档：https://render.com/docs
- Vercel文档：https://vercel.com/docs
- 项目README：查看项目根目录的README文件
