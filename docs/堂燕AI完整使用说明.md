# 堂燕AI 完整使用说明

**叮咚软件科技（徐州）有限公司** | 版本 1.0 | 2026-05-10

---

## 目录

1. [项目概览](#一项目概览)
2. [环境准备](#二环境准备)
3. [快速启动](#三快速启动)
4. [Demo应用使用](#四demo应用使用)
5. [核心功能详解](#五核心功能详解)
6. [Docker部署](#六docker部署)
7. [配置说明](#七配置说明)
8. [API接口文档](#八api接口文档)
9. [品牌与官网](#九品牌与官网)
10. [商业运营](#十商业运营)
11. [常见问题](#十一常见问题)

---

## 一、项目概览

### 1.1 什么是堂燕AI

堂燕AI是基于RAGFlow（80K+ Stars）深度定制的**企业级知识库平台**，专注于：

- 中文文档深度解析（PDF/Word/Excel/发票/合同）
- 私有部署（数据不出企业网络）
- 国产模型支持（DeepSeek/通义千问/智谱GLM）
- IM集成（钉钉/飞书/企业微信）

### 1.2 项目结构

```
tangyan-ragflow/
│
├── .github/workflows/     # CI/CD配置
│   └── ci.yml
│
├── api/                   # API服务（来自RAGFlow）
│   └── ragflow_server.py
│
├── brand/                 # 品牌资源
│   ├── index.html         # 官网首页
│   └── logo-design.md     # Logo设计方案
│
├── config/                # 配置文件
│   ├── __init__.py
│   ├── custom_dict.txt    # 中文自定义词典
│   └── tangyan_config.py  # 品牌与产品配置
│
├── deepdoc/               # 文档解析引擎（来自RAGFlow）
│   ├── parser/
│   │   ├── pdf_parser.py
│   │   └── paddleocr_parser.py
│   └── vision/
│       ├── ocr.py
│       ├── layout_recognizer.py
│       └── table_structure_recognizer.py
│
├── demo/                  # 可运行Demo
│   ├── app.py             # Flask应用
│   ├── Dockerfile
│   ├── docker-compose.yml
│   └── requirements.txt
│
├── docker/                # 生产部署配置
│   ├── docker-compose-tangyan.yml
│   ├── docker-compose.yml
│   ├── .env
│   └── tangyan-ai.env
│
├── docs/                  # 文档
│   ├── 堂燕AI完整使用说明.md
│   ├── 融资BP.md
│   ├── 种子客户名单.md
│   ├── 域名注册指南.md
│   └── 微信公众号创建指南.md
│
├── rag/                   # RAG引擎（来自RAGFlow）
│   ├── nlp/rag_tokenizer.py
│   └── settings.py
│
├── scripts/               # 脚本
│   └── deploy.sh          # 一键部署
│
├── .gitignore
├── README.md
├── pyproject.toml
└── 堂燕AI_chinese_enhancements.py  # 中文增强模块
```

### 1.3 技术栈

| 组件 | 技术 | 说明 |
|------|------|------|
| 前端 | React + TypeScript + Tailwind CSS | 来自RAGFlow |
| 后端 | Python (Flask) + Go | 来自RAGFlow |
| 数据库 | MySQL 8.0 | 主数据库 |
| 搜索引擎 | Elasticsearch 8.x | 向量检索 |
| 缓存 | Redis 7 | 会话缓存 |
| 对象存储 | MinIO | 文档存储 |
| 文档解析 | deepdoc + PaddleOCR | 核心能力 |
| 部署 | Docker + Docker Compose | 容器化 |

---

## 二、环境准备

### 2.1 硬件要求

| 资源 | 最低要求 | 推荐配置 |
|------|---------|---------|
| CPU | 4核 | 8核+ |
| 内存 | 16GB | 32GB+ |
| 磁盘 | 50GB | 100GB+ |
| GPU | 无（CPU模式） | NVIDIA GPU（加速） |

### 2.2 软件要求

| 软件 | 版本 | 安装命令 |
|------|------|---------|
| Git | 2.30+ | `apt install git` 或 `brew install git` |
| Docker | 24.0+ | https://docs.docker.com/engine/install/ |
| Docker Compose | 2.26+ | 随Docker安装 |
| Python | 3.10-3.12 | https://python.org |
| Node.js | 18+ | https://nodejs.org |

### 2.3 Windows环境安装

```powershell
# 1. 安装Git
winget install Git.Git

# 2. 安装Docker Desktop
winget install Docker.DockerDesktop

# 3. 安装Python
winget install Python.Python.3.12

# 4. 安装Node.js
winget install OpenJS.NodeJS.LTS
```

### 2.4 Linux/Mac环境安装

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install -y git python3 python3-pip docker.io docker-compose-plugin

# Mac
brew install git python@3.12 docker
```

---

## 三、快速启动

### 3.1 克隆项目

```bash
# 克隆堂燕AI仓库
git clone https://github.com/plwll/ragflow.git tangyan-ragflow
cd tangyan-ragflow
```

### 3.2 启动Demo应用（最简单）

```bash
# 进入Demo目录
cd demo

# 安装依赖
pip install -r requirements.txt

# 启动服务
python app.py
```

访问 http://localhost:5000 即可使用。

### 3.3 Docker启动Demo

```bash
# 进入Demo目录
cd demo

# 构建并启动
docker compose up -d

# 查看日志
docker compose logs -f

# 停止服务
docker compose down
```

### 3.4 启动完整RAGFlow环境

```bash
# 进入Docker目录
cd docker

# 复制环境变量
cp tangyan-ai.env .env

# 编辑配置（设置API Key等）
nano .env

# 启动服务（CPU模式）
docker compose -f docker-compose-tangyan.yml --profile cpu up -d

# 查看服务状态
docker compose -f docker-compose-tangyan.yml ps

# 查看日志
docker compose -f docker-compose-tangyan.yml logs -f
```

访问 http://localhost 即可使用完整功能。

---

## 四、Demo应用使用

### 4.1 功能说明

Demo应用展示堂燕AI的中文文档分析能力：

1. **文本规范化** — 全角转半角、中英文空格、标点处理
2. **实体提取** — 自动识别日期、金额、公司名
3. **关键词提取** — 基于TF算法提取关键词
4. **语言分析** — 计算中文/英文/数字占比

### 4.2 Web界面使用

1. 启动Demo：`python demo/app.py`
2. 访问 http://localhost:5000
3. 在文本框中粘贴中文文档内容
4. 点击"开始分析"按钮
5. 查看分析结果

### 4.3 测试文本示例

```
甲方：叮咚软件科技（徐州）有限公司
乙方：某企业客户

合同编号：TY-2026-001
签订日期：2026年5月10日

第一条 合同标的
甲方为乙方提供堂燕AI企业知识库平台服务，包括：
1. 文档智能解析服务
2. 知识库管理服务
3. AI对话服务

服务费用：人民币9,999元/月（含税）
付款方式：银行转账，每月10日前支付
```

### 4.4 API调用示例

```bash
# 使用curl调用
curl -X POST http://localhost:5000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"text": "甲方：叮咚软件科技（徐州）有限公司，签订日期：2026年5月10日，服务费用：9,999元/月"}'
```

返回结果：
```json
{
  "normalized": "甲方：叮咚软件科技（徐州）有限公司，签订日期：2026年5月10日，服务费用：9,999元/月",
  "entities": {
    "dates": ["2026年5月10日"],
    "amounts": ["9,999元"],
    "companies": ["叮咚软件科技（徐州）有限公司"],
    "persons": []
  },
  "keywords": [
    {"word": "甲方", "count": 1},
    {"word": "签订", "count": 1},
    {"word": "日期", "count": 1}
  ],
  "language": {
    "chinese_ratio": 45.2,
    "english_ratio": 0,
    "digit_ratio": 12.5,
    "total_chars": 58
  }
}
```

---

## 五、核心功能详解

### 5.1 中文增强模块

文件：`堂燕AI_chinese_enhancements.py`

#### 5.1.1 中文分词增强

```python
from 堂燕AI_chinese_enhancements import ChineseTokenizerEnhanced

# 初始化分词器
tokenizer = ChineseTokenizerEnhanced(custom_dict_path="config/custom_dict.txt")

# 增强分词
text = "甲方：叮咚软件科技（徐州）有限公司"
protected, term_map = tokenizer.enhance_tokenize(text)

# 查看识别的术语
for placeholder, term in term_map.items():
    print(f"{placeholder} -> {term}")
```

#### 5.1.2 文档规范化

```python
from 堂燕AI_chinese_enhancements import ChineseDocumentNormalizer

text = "甲方：叮咚软件科技（徐州）有限公司"
normalized = ChineseDocumentNormalizer.normalize(text)

# 功能：
# - 全角数字/字母转半角
# - 中英文之间加空格
# - 多余空白处理
# - 换行符统一
```

#### 5.1.3 PDF后处理

```python
from 堂燕AI_chinese_enhancements import ChinesePDFPostProcessor

# 修复断行
text = "第一条\n合同标的"
fixed = ChinesePDFPostProcessor.fix_line_breaks(text)
# 结果: "第一条 合同标的"

# 合并双栏
left = "第一条 合同标的\n甲方为乙方"
right = "提供服务\n第二条 价格"
merged = ChinesePDFPostProcessor.merge_columns(left, right)
```

#### 5.1.4 国产模型适配

```python
from 堂燕AI_chinese_enhancements import DeepSeekAdapter, QwenAdapter, GLMAdapter

# DeepSeek配置
config = DeepSeekAdapter.get_config(api_key="your-key", model="deepseek-chat")
print(config)
# {'api_key': 'your-key', 'api_base': 'https://api.deepseek.com', 'model': 'deepseek-chat', 'model_display': 'DeepSeek-V3'}

# 通义千问配置
config = QwenAdapter.get_config(api_key="your-key", model="qwen-plus")

# 智谱GLM配置
config = GLMAdapter.get_config(api_key="your-key", model="glm-4")
```

### 5.2 自定义词典

文件：`config/custom_dict.txt`

词典格式：每行一个词，`#`开头为注释

```
# 公司相关
叮咚软件
堂燕AI

# 法律术语
甲方
乙方
违约责任

# 财务术语
营业收入
净利润
增值税
```

添加新词后重启服务生效。

### 5.3 品牌配置

文件：`config/tangyan_config.py`

```python
# 修改品牌信息
BRAND = {
    "name": "堂燕AI",
    "company": "叮咚软件科技（徐州）有限公司",
    "slogan": "让企业文档开口说话",
    "version": "0.1.0",
    "website": "https://tangyan.ai",
}

# 修改定价
PRODUCT_CONFIG = {
    "pro": {
        "price_monthly": 999,  # 修改价格
    },
}

# 添加新模型
CHINESE_MODELS["new_model"] = {
    "name": "新模型",
    "api_base": "https://api.example.com",
    "models": {"model-1": {"name": "模型1"}},
}
```

---

## 六、Docker部署

### 6.1 部署架构

```
┌─────────────────────────────────────────┐
│              Nginx (可选)                │
│           反向代理 + SSL                 │
├─────────────────────────────────────────┤
│           堂燕AI 主服务                   │
│      (Python + Go + React)              │
├──────┬──────┬──────┬────────────────────┤
│MySQL │  ES  │Redis │     MinIO          │
│ 3306 │ 9200 │ 6379 │    9000            │
└──────┴──────┴──────┴────────────────────┘
```

### 6.2 环境变量配置

文件：`docker/tangyan-ai.env`

```bash
# 必须配置的项：

# 1. MySQL密码（首次启动自动生成，建议修改）
MYSQL_PASSWORD=your_secure_password

# 2. 国产模型API Key（至少配置一个）
DEEPSEEK_API_KEY=sk-xxx
QWEN_API_KEY=sk-xxx
GLM_API_KEY=xxx

# 3. HuggingFace镜像（国内必须）
HF_ENDPOINT=https://hf-mirror.com
```

### 6.3 启动命令

```bash
# 进入docker目录
cd docker

# CPU模式启动
docker compose -f docker-compose-tangyan.yml --profile cpu up -d

# GPU模式启动（需要NVIDIA Docker）
docker compose -f docker-compose-tangyan.yml --profile gpu up -d

# 查看服务状态
docker compose -f docker-compose-tangyan.yml ps

# 查看日志
docker compose -f docker-compose-tangyan.yml logs -f tangyan-ai-cpu

# 停止服务
docker compose -f docker-compose-tangyan.yml down

# 停止并删除数据
docker compose -f docker-compose-tangyan.yml down -v
```

### 6.4 服务端口

| 服务 | 端口 | 说明 |
|------|------|------|
| Web界面 | 80 | 用户界面 |
| API服务 | 9380 | REST API |
| 管理后台 | 9381 | 管理员界面 |
| MCP服务 | 9382 | MCP协议 |
| Go服务 | 9384 | Go后端 |
| MinIO控制台 | 9001 | 对象存储管理 |

### 6.5 数据持久化

Docker Volume：
- `mysql-data` — MySQL数据
- `es-data` — Elasticsearch数据
- `minio-data` — MinIO文件数据

备份：
```bash
# 备份MySQL
docker exec tangyan-ai-mysql mysqldump -u root -p rag_flow > backup.sql

# 备份MinIO
docker cp tangyan-ai-minio:/data ./minio-backup
```

---

## 七、配置说明

### 7.1 国产模型配置

在 `docker/tangyan-ai.env` 中配置：

```bash
# DeepSeek（推荐，性价比最高）
DEEPSEEK_API_KEY=sk-xxxxxxxxxxxxxxxx
DEEPSEEK_API_BASE=https://api.deepseek.com

# 通义千问（阿里云，国内速度快）
QWEN_API_KEY=sk-xxxxxxxxxxxxxxxx
QWEN_API_BASE=https://dashscope.aliyuncs.com/compatible-mode/v1

# 智谱GLM（清华，中文能力强）
GLM_API_KEY=xxxxxxxxxxxxxxxx
GLM_API_BASE=https://open.bigmodel.cn/api/paas/v4

# 月之暗面 Kimi（长文本能力强）
MOONSHOT_API_KEY=sk-xxxxxxxxxxxxxxxx
MOONSHOT_API_BASE=https://api.moonshot.cn/v1
```

### 7.2 嵌入模型配置

推荐中文嵌入模型：

| 模型 | 维度 | 说明 |
|------|------|------|
| BAAI/bge-large-zh-v1.5 | 1024 | 中文效果最好 |
| BAAI/bge-m3 | 1024 | 多语言支持 |
| shibing624/text2vec-base-chinese | 768 | 轻量级 |

在RAGFlow管理界面中配置嵌入模型。

### 7.3 IM集成配置

#### 钉钉机器人

1. 钉钉群 → 智能群助手 → 添加机器人
2. 选择"自定义"机器人
3. 复制Webhook地址
4. 在堂燕AI管理界面配置

#### 飞书机器人

1. 飞书群 → 设置 → 群机器人 → 添加机器人
2. 选择"自定义机器人"
3. 复制Webhook地址
4. 在堂燕AI管理界面配置

#### 企业微信机器人

1. 企业微信群 → 群机器人 → 添加
2. 复制Webhook地址
3. 在堂燕AI管理界面配置

---

## 八、API接口文档

### 8.1 健康检查

```
GET /api/health

Response:
{
  "status": "ok",
  "product": "堂燕AI",
  "company": "叮咚软件科技（徐州）有限公司",
  "version": "0.1.0"
}
```

### 8.2 文档分析

```
POST /api/analyze
Content-Type: application/json

Request:
{
  "text": "中文文档内容..."
}

Response:
{
  "normalized": "规范化后的文本",
  "entities": {
    "dates": ["2026年5月10日"],
    "amounts": ["9,999元"],
    "companies": ["叮咚软件科技（徐州）有限公司"],
    "persons": []
  },
  "keywords": [
    {"word": "关键词", "count": 3}
  ],
  "language": {
    "chinese_ratio": 85.5,
    "english_ratio": 5.2,
    "digit_ratio": 9.3,
    "total_chars": 1000
  }
}
```

### 8.3 RAGFlow API（完整版）

完整RAGFlow环境启动后，API文档访问：
- Swagger UI: http://localhost:9380/swagger
- API Base: http://localhost:9380/api/v1

主要接口：

| 接口 | 方法 | 说明 |
|------|------|------|
| `/api/v1/datasets` | GET/POST | 知识库管理 |
| `/api/v1/documents` | GET/POST | 文档管理 |
| `/api/v1/chats` | GET/POST | 对话管理 |
| `/api/v1/completion` | POST | AI问答 |
| `/api/v1/retrieval` | POST | 向量检索 |

---

## 九、品牌与官网

### 9.1 品牌信息

| 项目 | 内容 |
|------|------|
| 产品名称 | 堂燕AI |
| 英文名称 | TangYan AI |
| 公司名称 | 叮咚软件科技（徐州）有限公司 |
| 品牌口号 | 让企业文档开口说话 |
| 品牌释义 | 旧时王谢堂前燕，飞入寻常百姓家 |

### 9.2 配色方案

| 用途 | 颜色 | 色值 |
|------|------|------|
| 主色 | 深蓝 | #1E3A5F |
| 辅助色 | 金色 | #D4A843 |
| 背景色 | 浅灰 | #F5F7FA |
| 文字色 | 深灰 | #333333 |

### 9.3 官网部署

1. 修改 `brand/index.html` 中的链接和联系方式
2. 部署到任意静态托管服务：
   - GitHub Pages（免费）
   - Vercel（免费）
   - Netlify（免费）
   - 阿里云OSS（国内）

GitHub Pages部署：
```bash
# 创建gh-pages分支
git checkout -b gh-pages
git add brand/index.html
git commit -m "deploy: 官网"
git push origin gh-pages

# 在GitHub仓库设置中启用Pages
```

---

## 十、商业运营

### 10.1 定价策略

| 版本 | 价格 | 功能 | 目标客户 |
|------|------|------|---------|
| 社区版 | 免费 | 基础功能，3个知识库 | 开发者/小团队 |
| 专业版 | ¥999/月 | 10个知识库，SSO | 中小企业 |
| 企业版 | ¥9,999/月 | 无限，私有部署 | 中大型企业 |
| 定制版 | 面议 | 行业定制 | 大型企业/政府 |

### 10.2 获客渠道

1. **开源社区** — GitHub运营，技术博客
2. **内容营销** — 知乎/公众号/CSDN
3. **产业园区** — 徐州高新区/软件园
4. **行业协会** — 软件协会/律师协会
5. **高校合作** — 矿大/江苏师范

### 10.3 销售流程

```
冷接触 → 需求沟通 → 产品演示 → 免费试用 → 付费转化
  1周      1周        3天       1-3个月     持续
```

### 10.4 种子客户开发

参考 `docs/种子客户名单.md`，优先开发：

1. 律师事务所（合同知识库）
2. 会计师事务所（财务文档库）
3. 制造企业（产品知识库）
4. 政府单位（政务知识库）

---

## 十一、常见问题

### Q1: Docker启动失败

```
Error: MySQL container is unhealthy
```

**解决**：
```bash
# 增加vm.max_map_count
sudo sysctl -w vm.max_map_count=262144

# 重启Docker
sudo systemctl restart docker

# 清理旧数据
docker compose -f docker-compose-tangyan.yml down -v
docker compose -f docker-compose-tangyan.yml up -d
```

### Q2: HuggingFace模型下载失败

```
Error: Failed to download model
```

**解决**：
```bash
# 设置HuggingFace镜像
export HF_ENDPOINT=https://hf-mirror.com

# 或在.env文件中添加
HF_ENDPOINT=https://hf-mirror.com
```

### Q3: 中文OCR识别不准

**解决**：
1. 确保PaddleOCR已正确安装
2. 使用GPU模式加速
3. 调整图片分辨率（建议300DPI以上）
4. 检查图片是否倾斜

### Q4: API调用返回500错误

**解决**：
```bash
# 查看日志
docker compose logs tangyan-ai-cpu

# 检查MySQL连接
docker exec tangyan-ai-mysql mysql -u root -p -e "SHOW DATABASES;"

# 检查ES连接
curl http://localhost:9200/_cluster/health
```

### Q5: 如何更新堂燕AI

```bash
# 拉取最新代码
git pull origin main

# 重新构建
docker compose -f docker-compose-tangyan.yml build

# 重启服务
docker compose -f docker-compose-tangyan.yml up -d
```

### Q6: 如何添加自定义词典

1. 编辑 `config/custom_dict.txt`
2. 每行添加一个词
3. 重启服务

```
# 示例添加
新词1
新词2
专业术语
```

### Q7: 如何切换国产模型

1. 登录堂燕AI管理界面
2. 设置 → 模型管理
3. 添加模型：
   - DeepSeek: API Base = https://api.deepseek.com
   - 通义千问: API Base = https://dashscope.aliyuncs.com/compatible-mode/v1
   - 智谱GLM: API Base = https://open.bigmodel.cn/api/paas/v4
4. 填入API Key
5. 测试连接

---

## 附录

### A. 命令速查

```bash
# 启动Demo
cd demo && python app.py

# Docker启动完整版
cd docker && docker compose -f docker-compose-tangyan.yml --profile cpu up -d

# 查看日志
docker compose -f docker-compose-tangyan.yml logs -f

# 停止服务
docker compose -f docker-compose-tangyan.yml down

# 重启服务
docker compose -f docker-compose-tangyan.yml restart

# 进入容器
docker exec -it tangyan-ai-server bash

# 备份数据库
docker exec tangyan-ai-mysql mysqldump -u root -p rag_flow > backup.sql
```

### B. 重要文件路径

| 文件 | 说明 |
|------|------|
| `config/tangyan_config.py` | 品牌和产品配置 |
| `config/custom_dict.txt` | 中文自定义词典 |
| `docker/tangyan-ai.env` | 环境变量 |
| `docker/docker-compose-tangyan.yml` | Docker部署配置 |
| `demo/app.py` | Demo应用源码 |
| `堂燕AI_chinese_enhancements.py` | 中文增强模块 |

### C. 联系方式

| 项目 | 内容 |
|------|------|
| 公司 | 叮咚软件科技（徐州）有限公司 |
| 产品 | 堂燕AI |
| GitHub | https://github.com/plwll/ragflow |
| 邮箱 | contact@tangyan.ai |

---

*堂燕AI — 旧时王谢堂前燕，飞入寻常百姓家*

*叮咚软件科技（徐州）有限公司 © 2026*
