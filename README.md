# 二手房数据可视化平台

基于 Vue 3 + Flask + ECharts + DeepSeek AI 的二手房数据可视化分析平台，支持多维度数据统计、AI 智能对话分析和可视化大屏展示。

## 🌟 功能亮点

### 数据可视化大屏
- 多维度统计图表展示（柱状图、饼图、玫瑰图、词云图等）
- 支持实时数据筛选和图表交互
- 一键导出图表为高清图片

### AI 智能助手
- 接入 DeepSeek 大语言模型
- 支持自然语言提问和流式输出
- 自动生成 ECharts 图表配置

### 后台管理
- 图表配置的增删改查
- AI 对话记录管理
- 独立的管理员认证通道

### 技术架构
- 前后端分离设计
- 内存缓存加速查询（毫秒级响应）
- SQLite 持久化存储

## 🛠️ 技术栈

### 前端
- Vue 3 + Vite
- ECharts 5（数据可视化）
- Vue Router（路由管理）
- Axios（HTTP 请求）

### 后端
- Flask（Python Web 框架）
- SQLite 3（数据库）
- Flask-CORS（跨域处理）

### AI 服务
- DeepSeek API

## 📦 安装步骤

### 前端安装

```bash
cd frontend
npm install
```

### 后端安装

```bash
cd backend
pip install -r requirements.txt
```

## 🚀 启动方式

### 开发模式

**启动后端服务（端口 5000）：**
```bash
cd backend
python app.py
```

**启动前端开发服务器（端口 5173）：**
```bash
cd frontend
npm run dev
```

### 生产构建

**构建前端：**
```bash
cd frontend
npm run build
```

**后端部署：**
```bash
cd backend
gunicorn -w 4 app:app
```

## 📊 数据配置

### 方式一：数据库导入（推荐）

1. 确保 SQLite 数据库文件存在于 `backend/instance/` 目录
2. 首次启动时，系统会自动从数据库加载数据到内存
3. 如需重新导入数据，可使用以下步骤：
   ```bash
   cd backend
   python -c "from database import init_db; init_db()"
   ```

### 方式二：CSV 直接读取（需要修改代码）

1. 将 CSV 数据文件放置在 `backend/data/` 目录
2. 修改 `backend/data_loader.py` 中的数据加载逻辑：
   ```python
   # 将 load_data() 方法改为从 CSV 文件读取
   import pandas as pd
   df = pd.read_csv('data/your_data.csv')
   self._data = df.to_dict('records')
   ```

### 建表说明

数据库初始化脚本位于 `backend/database.sql`，包含以下表：
- `users` - 用户表
- `admins` - 管理员表
- `house_data` - 房源数据表
- `ai_conversations` - AI 对话记录表
- `chart_configs` - 图表配置表

## 🔐 默认账号

### 用户账号
- 用户名：`user`
- 密码：`user123`

### 管理员账号
- 用户名：`admin`
- 密码：`admin123`

## ⚙️ 需要替换的配置

### 1. AI API Key
编辑 `frontend/src/api/deepseek.js`：
```javascript
const API_KEY = 'your-api-key-here'  // 替换为你的 DeepSeek API Key
```

获取地址：https://platform.deepseek.com/api_keys

### 2. 数据库路径（可选）
编辑 `backend/config.py`：
```python
DATABASE_PATH = 'instance/example_db.sqlite'  // 数据库文件路径
```

## 📁 项目结构

```
├── backend/                # Flask 后端
│   ├── app.py             # 应用入口
│   ├── config.py          # 配置文件
│   ├── database.py        # 数据库操作
│   ├── data_loader.py     # 数据加载器（内存缓存）
│   ├── stats.py           # 统计计算模块
│   ├── routes/            # 路由模块
│   │   ├── auth.py        # 用户认证
│   │   ├── stats.py       # 数据统计
│   │   ├── data.py        # 数据查询
│   │   ├── admin.py       # 后台管理
│   │   └── conv.py        # AI 对话记录
│   └── instance/          # 数据库文件目录
├── frontend/              # Vue 前端
│   ├── src/
│   │   ├── views/         # 页面组件
│   │   │   ├── Login.vue          # 登录页
│   │   │   ├── Dashboard.vue      # 可视化大屏
│   │   │   ├── Wenzi.vue          # AI 对话页
│   │   │   ├── Admin.vue          # 后台管理
│   │   │   ├── ChartManagement.vue # 图表管理
│   │   │   └── AIConversations.vue # 对话记录
│   │   ├── api/           # API 封装
│   │   ├── utils/         # 工具函数
│   │   └── router/        # 路由配置
│   ├── package.json
│   └── vite.config.js
└── README.md
```

## 🎯 使用说明

1. **登录系统**：访问 http://localhost:5173，使用用户账号登录
2. **查看大屏**：登录后自动跳转至可视化大屏，查看多维度数据统计
3. **AI 对话**：点击导航栏"AI助手"，用自然语言提问数据分析问题
4. **后台管理**：访问 http://localhost:5173/admin，使用管理员账号登录

## 📝 注意事项

- AI 对话功能需要有效的 DeepSeek API Key
- 首次启动时，数据加载可能需要几秒时间
- 推荐使用现代浏览器（Chrome、Firefox、Edge）
- 如需部署到生产环境，建议配置 HTTPS 和强密码策略

## 🗑️ 部署前清理（上传 GitHub 前）

### 需要删除的文件

```bash
# 1. 开发工具配置
rm -rf .idea/

# 2. Python 编译缓存
rm -rf backend/__pycache__/
rm -rf backend/routes/__pycache__/

# 3. 前端构建产物
rm -rf frontend/dist/

# 4. SQLite 数据库文件（关键！）
rm -f backend/data.db
rm -f backend/data.db-shm
rm -f backend/data.db-wal

# 5. 可选：原始 CSV 数据文件
rm -f "二手房数据.csv"
```

### 说明

- **数据库文件**：包含实际房源数据，上传 GitHub 会导致仓库过大。第三方使用者删除后，首次启动时系统会自动初始化空数据库，再按说明导入自己的 CSV 数据。
- **Python 缓存**：`.pyc` 文件会在运行时自动生成。
- **前端构建产物**：`dist/` 目录会在 `npm run build` 时重新生成。

## 📄 许可证

MIT License