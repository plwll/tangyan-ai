"""
堂燕AI — 品牌与配置
叮咚软件科技（徐州）有限公司
"""

# ==================== 品牌信息 ====================

BRAND = {
    "name": "堂燕AI",
    "name_en": "TangYan AI",
    "company": "叮咚软件科技（徐州）有限公司",
    "company_en": "DingDong Software Technology (Xuzhou) Co., Ltd.",
    "slogan": "让企业文档开口说话",
    "slogan_en": "Make Your Documents Speak",
    "version": "0.1.0",
    "website": "https://tangyan.ai",
    "github": "https://github.com/plwll/ragflow",
    "copyright": "© 2026 叮咚软件科技（徐州）有限公司",
}

# ==================== 产品配置 ====================

PRODUCT_CONFIG = {
    # 免费版
    "community": {
        "name": "社区版",
        "max_knowledge_bases": 3,
        "max_documents": 100,
        "max_conversations_per_month": 1000,
        "max_storage_gb": 5,
        "features": [
            "基础文档解析",
            "向量检索",
            "简单对话",
        ],
    },
    # 专业版
    "pro": {
        "name": "专业版",
        "price_monthly": 999,
        "max_knowledge_bases": 10,
        "max_documents": 1000,
        "max_conversations_per_month": 100000,
        "max_storage_gb": 50,
        "features": [
            "增强文档解析",
            "多路召回",
            "SSO集成",
            "邮件支持",
        ],
    },
    # 企业版
    "enterprise": {
        "name": "企业版",
        "price_monthly": 9999,
        "max_knowledge_bases": -1,  # 无限
        "max_documents": -1,
        "max_conversations_per_month": -1,
        "max_storage_gb": -1,
        "features": [
            "全部功能",
            "私有部署",
            "SSO/LDAP/AD",
            "审计日志",
            "专属客户成功经理",
            "SLA 99.9%",
        ],
    },
}

# ==================== 中文模型配置 ====================

CHINESE_MODELS = {
    "deepseek": {
        "name": "DeepSeek",
        "api_base": "https://api.deepseek.com",
        "models": {
            "deepseek-chat": {"name": "DeepSeek-V3", "type": "chat"},
            "deepseek-reasoner": {"name": "DeepSeek-R1", "type": "reasoning"},
        },
    },
    "qwen": {
        "name": "通义千问",
        "api_base": "https://dashscope.aliyuncs.com/compatible-mode/v1",
        "models": {
            "qwen-turbo": {"name": "通义千问-Turbo", "type": "chat", "speed": "fast"},
            "qwen-plus": {"name": "通义千问-Plus", "type": "chat", "speed": "balanced"},
            "qwen-max": {"name": "通义千问-Max", "type": "chat", "speed": "quality"},
            "qwen-long": {"name": "通义千问-Long", "type": "chat", "speed": "long_context"},
        },
    },
    "glm": {
        "name": "智谱GLM",
        "api_base": "https://open.bigmodel.cn/api/paas/v4",
        "models": {
            "glm-4": {"name": "GLM-4", "type": "chat"},
            "glm-4-flash": {"name": "GLM-4-Flash", "type": "chat", "speed": "fast"},
        },
    },
    "moonshot": {
        "name": "月之暗面",
        "api_base": "https://api.moonshot.cn/v1",
        "models": {
            "moonshot-v1-8k": {"name": "Kimi-8K", "type": "chat"},
            "moonshot-v1-32k": {"name": "Kimi-32K", "type": "chat"},
            "moonshot-v1-128k": {"name": "Kimi-128K", "type": "chat"},
        },
    },
}

# ==================== 嵌入模型配置 ====================

EMBEDDING_MODELS = {
    "bge": {
        "name": "BGE",
        "provider": "huggingface",
        "models": {
            "BAAI/bge-large-zh-v1.5": {"name": "BGE中文大模型", "dimension": 1024},
            "BAAI/bge-m3": {"name": "BGE-M3多语言", "dimension": 1024},
        },
    },
    "text2vec": {
        "name": "Text2Vec",
        "provider": "huggingface",
        "models": {
            "shibing624/text2vec-base-chinese": {"name": "Text2Vec中文基础", "dimension": 768},
        },
    },
}

# ==================== IM集成配置 ====================

IM_CONFIG = {
    "dingtalk": {
        "name": "钉钉",
        "webhook_url": "https://oapi.dingtalk.com/robot/send",
        "enabled": True,
    },
    "feishu": {
        "name": "飞书",
        "webhook_url": "https://open.feishu.cn/open-apis/bot/v2/hook",
        "enabled": True,
    },
    "wecom": {
        "name": "企业微信",
        "webhook_url": "https://qyapi.weixin.qq.com/cgi-bin/webhook/send",
        "enabled": True,
    },
}

# ==================== 部署配置 ====================

DEPLOY_CONFIG = {
    "docker_image": "tangyan-ai/tangyan-ai",
    "docker_tag": "latest",
    "default_port": 80,
    "api_port": 9380,
    "mcp_port": 9382,
    "requirements": {
        "cpu_cores": 4,
        "ram_gb": 16,
        "disk_gb": 50,
        "docker_version": "24.0.0",
        "docker_compose_version": "2.26.1",
    },
}
