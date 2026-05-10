# 堂燕AI

> 企业级知识库平台 — 让企业文档"开口说话"

**叮咚软件科技（徐州）有限公司**

[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![GitHub Stars](https://img.shields.io/github/stars/plwll/ragflow?style=social)](https://github.com/plwll/ragflow)

---

## 产品简介

堂燕AI 是基于 [RAGFlow](https://github.com/infiniflow/ragflow)（80K+ Stars）深度定制的中国企业级知识库平台。

**核心能力**:
- 📄 **中文文档深度解析** — PDF/Word/Excel/发票/合同，准确率领先30%
- 🔒 **私有部署** — 数据不出企业网络，满足合规要求
- 🤖 **国产模型** — DeepSeek/通义千问/智谱GLM原生支持
- 💬 **IM集成** — 钉钉/飞书/企业微信一键接入
- ⚡ **开箱即用** — 5分钟Docker部署，非技术人员也能用

## 快速开始

### 一键部署

```bash
git clone https://github.com/plwll/ragflow.git
cd ragflow/docker
docker compose -f docker-compose-tangyan.yml --profile cpu up -d
```

访问 `http://localhost` 即可使用。

### 环境要求

- CPU >= 4核
- 内存 >= 16GB
- 磁盘 >= 50GB
- Docker >= 24.0.0
- Docker Compose >= v2.26.1

## 定价

| 版本 | 价格 | 适用场景 |
|------|------|---------|
| 社区版 | 免费 | 开发者/小团队 |
| 专业版 | ¥999/月 | 中小企业 |
| 企业版 | ¥9,999/月起 | 中大型企业 |
| 定制版 | 面议 | 大型企业/政府 |

## 技术栈

| 组件 | 技术 |
|------|------|
| 前端 | React + TypeScript + Tailwind CSS |
| 后端 | Python (Flask) + Go |
| 存储 | MySQL + Elasticsearch + Redis + MinIO |
| AI引擎 | RAGFlow (deepdoc + rag + agent) |
| 部署 | Docker + Docker Compose |

## 项目结构

```
tangyan-ragflow/
├── api/                    # API服务
├── brand/                  # 品牌资源
├── config/                 # 配置文件
├── deepdoc/                # 文档解析引擎
├── docker/                 # Docker部署
├── docs/                   # 文档
├── rag/                    # RAG引擎
├── scripts/                # 部署脚本
└── 堂燕AI_chinese_enhancements.py  # 中文增强
```

## 文档

- [商业闭环方案](堂燕AI-商业闭环方案.md)
- [融资BP](docs/融资BP.md)
- [MVP功能清单](../堂燕AI/docs/MVP功能清单.md)
- [架构分析](../堂燕AI/docs/RAGFlow架构分析.md)
- [种子客户名单](docs/种子客户名单.md)

## 联系我们

- **公司**: 叮咚软件科技（徐州）有限公司
- **邮箱**: contact@tangyan.ai
- **GitHub**: https://github.com/plwll/ragflow

---

*堂燕AI — 旧时王谢堂前燕，飞入寻常百姓家*
