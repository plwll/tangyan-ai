"""
堂燕AI Demo应用
叮咚软件科技（徐州）有限公司

展示中文文档RAG能力：上传→分块→向量化→检索→问答
"""

import os
import re
import math
import hashlib
from datetime import datetime
from collections import Counter
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB

# ==================== 中文处理 ====================

class ChineseProcessor:
    """中文文档处理器"""

    TERMS = {
        "legal": ["甲方", "乙方", "合同编号", "签订日期", "违约责任", "保密条款", "知识产权"],
        "finance": ["营业收入", "净利润", "毛利率", "增值税", "发票号码", "价税合计"],
        "hr": ["入职日期", "基本工资", "五险一金", "劳动合同", "绩效考核"],
    }

    @staticmethod
    def normalize(text: str) -> str:
        result = []
        for char in text:
            code = ord(char)
            if 0xFF01 <= code <= 0xFF5E:
                result.append(chr(code - 0xFEE0))
            elif code == 0x3000:
                result.append(' ')
            else:
                result.append(char)
        text = ''.join(result)
        text = re.sub(r'([一-鿿])([a-zA-Z0-9])', r'\1 \2', text)
        text = re.sub(r'([a-zA-Z0-9])([一-鿿])', r'\1 \2', text)
        return text.strip()

    @staticmethod
    def extract_entities(text: str) -> dict:
        entities = {"dates": [], "amounts": [], "companies": [], "persons": []}
        for p in [r"\d{4}年\d{1,2}月\d{1,2}日", r"\d{4}年\d{1,2}月", r"\d{4}[-/]\d{1,2}[-/]\d{1,2}"]:
            entities["dates"].extend(re.findall(p, text))
        entities["amounts"] = re.findall(r"[\d,]+\.?\d*[万亿]?元", text)
        entities["companies"] = re.findall(r"[一-鿿（）]{2,30}(?:有限公司|股份有限公司|集团)", text)
        return entities

    @staticmethod
    def extract_keywords(text: str, top_n: int = 10) -> list:
        clean = re.sub(r'[^一-龥a-zA-Z0-9]', ' ', text)
        words = [clean[i:i+2] for i in range(len(clean) - 1) if clean[i].strip() and clean[i+1].strip()]
        counter = Counter(words)
        stop_words = {"的了", "是在", "不了", "我们", "他们", "这个", "那个", "可以", "没有", "什么"}
        keywords = [(w, c) for w, c in counter.most_common(top_n * 2) if w not in stop_words]
        return [{"word": w, "count": c} for w, c in keywords[:top_n]]

    @staticmethod
    def detect_language(text: str) -> dict:
        chinese = sum(1 for c in text if '一' <= c <= '鿿')
        english = sum(1 for c in text if 'a' <= c.lower() <= 'z')
        digits = sum(1 for c in text if '0' <= c <= '9')
        total = len(text.replace(' ', '').replace('\n', ''))
        return {
            "chinese_ratio": round(chinese / max(total, 1) * 100, 1),
            "english_ratio": round(english / max(total, 1) * 100, 1),
            "digit_ratio": round(digits / max(total, 1) * 100, 1),
            "total_chars": total,
        }


# ==================== RAG引擎 ====================

class DocumentChunk:
    def __init__(self, content: str, doc_id: str, chunk_index: int, metadata: dict = None):
        self.content = content
        self.doc_id = doc_id
        self.chunk_index = chunk_index
        self.metadata = metadata or {}
        self.tokens = self._tokenize(content)

    def _tokenize(self, text: str) -> list:
        clean = re.sub(r'[^一-鿿a-zA-Z0-9]', ' ', text)
        tokens = []
        for i in range(len(clean) - 1):
            t = clean[i:i+2].strip()
            if t and len(t) == 2:
                tokens.append(t.lower())
        return tokens


class RAGEngine:
    """简易RAG引擎：分块→TF-IDF向量化→余弦检索"""

    def __init__(self):
        self.chunks: list[DocumentChunk] = []
        self.documents: dict = {}  # doc_id -> metadata
        self.idf: dict = {}
        self._idf_dirty = True

    def add_document(self, text: str, filename: str = "manual") -> dict:
        doc_id = hashlib.md5(f"{filename}{datetime.now().isoformat()}".encode()).hexdigest()[:12]
        processor = ChineseProcessor()
        normalized = processor.normalize(text)

        chunks = self._split_chunks(normalized)
        for i, chunk_text in enumerate(chunks):
            chunk = DocumentChunk(chunk_text, doc_id, i, {"filename": filename})
            self.chunks.append(chunk)

        self.documents[doc_id] = {
            "filename": filename,
            "chunk_count": len(chunks),
            "char_count": len(normalized),
            "added_at": datetime.now().isoformat(),
        }
        self._idf_dirty = True

        return {"doc_id": doc_id, "chunks": len(chunks), "chars": len(normalized)}

    def _split_chunks(self, text: str, max_len: int = 300, overlap: int = 50) -> list:
        paragraphs = re.split(r'\n{2,}', text)
        chunks = []
        for para in paragraphs:
            para = para.strip()
            if not para:
                continue
            if len(para) <= max_len:
                chunks.append(para)
            else:
                sentences = re.split(r'([。！？；\n])', para)
                buf = ""
                for s in sentences:
                    if len(buf) + len(s) > max_len and buf:
                        chunks.append(buf.strip())
                        buf = buf[-overlap:] + s
                    else:
                        buf += s
                if buf.strip():
                    chunks.append(buf.strip())
        return [c for c in chunks if len(c) >= 10]

    def _compute_idf(self):
        if not self._idf_dirty:
            return
        doc_count = len(self.chunks)
        if doc_count == 0:
            return
        df = Counter()
        for chunk in self.chunks:
            unique_tokens = set(chunk.tokens)
            for t in unique_tokens:
                df[t] += 1
        self.idf = {t: math.log((doc_count + 1) / (c + 1)) + 1 for t, c in df.items()}
        self._idf_dirty = False

    def _tfidf_vector(self, tokens: list) -> dict:
        tf = Counter(tokens)
        total = len(tokens) or 1
        return {t: (c / total) * self.idf.get(t, 1.0) for t, c in tf.items()}

    def _cosine_sim(self, v1: dict, v2: dict) -> float:
        common = set(v1.keys()) & set(v2.keys())
        if not common:
            return 0.0
        dot = sum(v1[k] * v2[k] for k in common)
        n1 = math.sqrt(sum(x * x for x in v1.values())) or 1
        n2 = math.sqrt(sum(x * x for x in v2.values())) or 1
        return dot / (n1 * n2)

    def search(self, query: str, top_k: int = 3) -> list:
        if not self.chunks:
            return []
        self._compute_idf()
        query_tokens = self._tokenize_query(query)
        q_vec = self._tfidf_vector(query_tokens)

        results = []
        for chunk in self.chunks:
            c_vec = self._tfidf_vector(chunk.tokens)
            score = self._cosine_sim(q_vec, c_vec)
            if score > 0.01:
                results.append({
                    "content": chunk.content,
                    "doc_id": chunk.doc_id,
                    "filename": chunk.metadata.get("filename", ""),
                    "score": round(score, 4),
                })

        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:top_k]

    def _tokenize_query(self, text: str) -> list:
        clean = re.sub(r'[^一-鿿a-zA-Z0-9]', ' ', text)
        return [clean[i:i+2].lower() for i in range(len(clean) - 1) if clean[i].strip() and clean[i+1].strip()]

    def get_stats(self) -> dict:
        return {
            "documents": len(self.documents),
            "chunks": len(self.chunks),
            "total_chars": sum(d["char_count"] for d in self.documents.values()),
        }

    def list_documents(self) -> list:
        return [{"doc_id": k, **v} for k, v in self.documents.items()]

    def delete_document(self, doc_id: str) -> bool:
        if doc_id not in self.documents:
            return False
        self.chunks = [c for c in self.chunks if c.doc_id != doc_id]
        del self.documents[doc_id]
        self._idf_dirty = True
        return True


# 全局RAG实例
rag = RAGEngine()

# 预加载示例文档
SAMPLE_DOCS = [
    ("contract.txt", """第一条 合同标的
甲方（叮咚软件科技（徐州）有限公司）为乙方提供堂燕AI企业知识库平台服务，包括：
1. 文档智能解析服务：支持PDF、Word、Excel等格式的中文文档解析
2. 知识库管理服务：支持文档上传、分类、标签、版本管理
3. AI对话服务：基于RAG技术的智能问答

第二条 服务期限
服务期限为2026年5月10日至2027年5月9日，共计12个月。

第三条 服务费用
服务费用为人民币9,999元/月（含税），按季度支付。
乙方应在每季度首月10日前支付当季服务费用。

第四条 违约责任
甲方违约：如服务可用性低于99.9%，甲方应按比例退还当月服务费。
乙方违约：如乙方逾期付款超过30日，甲方有权暂停服务。

第五条 保密条款
双方对在合作过程中知悉的对方商业秘密负有保密义务。
保密期限为合同终止后3年。"""),

    ("faq.txt", """堂燕AI常见问题

Q: 堂燕AI支持哪些文档格式？
A: 堂燕AI支持PDF、Word(.docx)、Excel(.xlsx)、PPT(.pptx)、TXT等主流文档格式。对于扫描件PDF，通过PaddleOCR技术进行文字识别。

Q: 堂燕AI如何保证数据安全？
A: 堂燕AI支持私有部署，所有数据存储在企业自有服务器。支持数据加密存储、访问权限控制、操作审计日志。企业数据不出企业网络。

Q: 堂燕AI支持哪些大语言模型？
A: 堂燕AI支持国产主流大模型：DeepSeek（推荐，性价比最高）、通义千问（阿里云，国内速度快）、智谱GLM（清华，中文能力强）、月之暗面Kimi（长文本能力强）。

Q: 堂燕AI的定价是多少？
A: 社区版免费，支持3个知识库。专业版999元/月，支持10个知识库和SSO。企业版9,999元/月起，支持无限知识库和私有部署。定制版根据需求面议。

Q: 如何部署堂燕AI？
A: 推荐使用Docker部署。最低配置：4核CPU、16GB内存、50GB磁盘。一键部署脚本：curl -sSL https://raw.githubusercontent.com/plwll/tangyan-ai/main/scripts/deploy.sh | bash"""),

    ("product.txt", """堂燕AI产品介绍

堂燕AI是基于RAGFlow（GitHub 80K+ Stars）深度定制的企业级知识库平台。

核心能力：
1. 中文文档深度解析：支持17种文档格式，包括PDF、Word、Excel、PPT、发票、合同等。采用PaddleOCR进行中文OCR识别，准确率领先。

2. 智能检索：基于向量检索+关键词检索的混合检索策略。支持语义搜索，理解用户意图而非简单关键词匹配。

3. AI对话：接入国产大模型（DeepSeek/通义千问/智谱GLM），支持多轮对话、上下文理解、引用溯源。

4. 企业级功能：多租户架构、RBAC权限、SSO/LDAP/AD集成、审计日志、数据加密。

5. IM集成：支持钉钉、飞书、企业微信机器人集成，让AI能力直达工作流。

技术架构：
- 前端：React + TypeScript + Tailwind CSS
- 后端：Python (Flask) + Go
- 存储：MySQL + Elasticsearch + Redis + MinIO
- 文档解析：deepdoc + PaddleOCR
- 部署：Docker + Docker Compose

适用场景：
- 法律事务所：合同知识库、案例检索
- 会计师事务所：审计文档库、政策查询
- 制造企业：产品知识库、技术文档
- 政府单位：政务知识库、政策解读
- 医疗机构：病历检索、医学文献"""),
]

for fname, text in SAMPLE_DOCS:
    rag.add_document(text, fname)


# ==================== HTML模板 ====================

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>堂燕AI Demo</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: -apple-system, "PingFang SC", "Microsoft YaHei", sans-serif; background: #f5f7fa; color: #333; }
        .header { background: linear-gradient(135deg, #1E3A5F, #2C5282); color: white; padding: 2rem; text-align: center; }
        .header h1 { font-size: 2rem; margin-bottom: 0.3rem; }
        .header p { opacity: 0.9; }
        .header .badge { display: inline-block; background: rgba(255,255,255,0.2); padding: 4px 12px; border-radius: 12px; font-size: 0.8rem; margin-top: 0.5rem; }
        .container { max-width: 1100px; margin: 2rem auto; padding: 0 1rem; }
        .tabs { display: flex; gap: 0; margin-bottom: 0; }
        .tab { padding: 12px 24px; background: #e0e0e0; border: none; cursor: pointer; font-size: 1rem; border-radius: 8px 8px 0 0; }
        .tab.active { background: white; color: #1E3A5F; font-weight: 600; }
        .card { background: white; border-radius: 0 12px 12px 12px; padding: 2rem; margin-bottom: 2rem; box-shadow: 0 2px 10px rgba(0,0,0,0.08); }
        .card h2 { color: #1E3A5F; margin-bottom: 1rem; }
        textarea, input[type="text"] { width: 100%; padding: 0.8rem; border: 2px solid #e0e0e0; border-radius: 8px; font-size: 1rem; font-family: inherit; }
        textarea { height: 160px; resize: vertical; }
        textarea:focus, input:focus { border-color: #1E3A5F; outline: none; }
        .btn { background: #1E3A5F; color: white; border: none; padding: 10px 28px; border-radius: 8px; font-size: 1rem; cursor: pointer; margin-top: 0.8rem; }
        .btn:hover { background: #2C5282; }
        .btn.secondary { background: #6c757d; }
        .btn.secondary:hover { background: #545b62; }
        .btn.danger { background: #dc3545; }
        .result { background: #f8f9fa; border-radius: 8px; padding: 1.2rem; margin-top: 1rem; }
        .result pre { white-space: pre-wrap; word-wrap: break-word; font-size: 0.9rem; }
        .tag { display: inline-block; background: #e3f2fd; color: #1565c0; padding: 2px 8px; border-radius: 4px; margin: 2px; font-size: 0.85rem; }
        .tag.amount { background: #fff3e0; color: #e65100; }
        .tag.date { background: #e8f5e9; color: #2e7d32; }
        .tag.score { background: #fce4ec; color: #c62828; }
        .doc-list { list-style: none; }
        .doc-list li { padding: 8px 12px; border-bottom: 1px solid #eee; display: flex; justify-content: space-between; align-items: center; }
        .doc-list li:last-child { border-bottom: none; }
        .doc-info { font-size: 0.85rem; color: #666; }
        .chat-box { border: 2px solid #e0e0e0; border-radius: 8px; padding: 1rem; min-height: 200px; max-height: 400px; overflow-y: auto; margin-bottom: 1rem; }
        .msg { margin-bottom: 1rem; padding: 0.8rem; border-radius: 8px; }
        .msg.user { background: #e3f2fd; margin-left: 2rem; }
        .msg.ai { background: #f5f5f5; margin-right: 2rem; }
        .msg .sources { font-size: 0.8rem; color: #888; margin-top: 0.5rem; border-top: 1px solid #ddd; padding-top: 0.5rem; }
        .stats { display: flex; gap: 2rem; flex-wrap: wrap; }
        .stat { text-align: center; }
        .stat .num { font-size: 2rem; font-weight: 700; color: #1E3A5F; }
        .stat .label { font-size: 0.85rem; color: #666; }
        .upload-zone { border: 2px dashed #ccc; border-radius: 8px; padding: 2rem; text-align: center; cursor: pointer; transition: border-color 0.3s; }
        .upload-zone:hover { border-color: #1E3A5F; }
        .upload-zone.dragover { border-color: #1E3A5F; background: #f0f4ff; }
        .hidden { display: none; }
        .footer { text-align: center; padding: 2rem; color: #999; font-size: 0.85rem; }
    </style>
</head>
<body>
    <div class="header">
        <h1>堂燕AI Demo</h1>
        <p>叮咚软件科技（徐州）有限公司 — 让企业文档开口说话</p>
        <div class="badge">基于RAGFlow深度定制 | 中文文档RAG</div>
    </div>
    <div class="container">
        <div class="tabs">
            <button class="tab active" onclick="switchTab('rag')">知识库问答</button>
            <button class="tab" onclick="switchTab('docs')">文档管理</button>
            <button class="tab" onclick="switchTab('analyze')">文本分析</button>
        </div>

        <!-- RAG问答 -->
        <div id="tab-rag" class="card">
            <h2>知识库问答</h2>
            <p>基于已上传文档进行智能问答，体验RAG检索增强生成</p>
            <div class="stats" id="kb-stats"></div>
            <div class="chat-box" id="chat-box">
                <div class="msg ai">你好！我是堂燕AI助手，已加载知识库文档。请提问试试，例如：<br>"堂燕AI支持哪些文档格式？"<br>"合同的服务费用是多少？"</div>
            </div>
            <div style="display:flex;gap:0.5rem;">
                <input type="text" id="question" placeholder="输入问题..." onkeydown="if(event.key==='Enter')askQuestion()" style="flex:1;">
                <button class="btn" onclick="askQuestion()">提问</button>
            </div>
        </div>

        <!-- 文档管理 -->
        <div id="tab-docs" class="card hidden">
            <h2>文档管理</h2>
            <p>上传文档到知识库，支持TXT格式</p>
            <div class="upload-zone" id="upload-zone" onclick="document.getElementById('file-input').click()">
                <p>点击或拖拽上传TXT文件</p>
                <p style="font-size:0.85rem;color:#999;margin-top:0.5rem;">也可以在下方直接粘贴文本</p>
            </div>
            <input type="file" id="file-input" accept=".txt,.md,.csv" style="display:none" onchange="uploadFile(this)">
            <textarea id="doc-text" placeholder="或直接粘贴文档内容..." style="margin-top:1rem;height:100px;"></textarea>
            <div style="display:flex;gap:0.5rem;margin-top:0.5rem;">
                <input type="text" id="doc-name" placeholder="文档名称（可选）" style="flex:1;">
                <button class="btn" onclick="uploadText()">添加到知识库</button>
            </div>
            <h3 style="margin-top:1.5rem;color:#1E3A5F;">已入库文档</h3>
            <ul class="doc-list" id="doc-list"></ul>
        </div>

        <!-- 文本分析 -->
        <div id="tab-analyze" class="card hidden">
            <h2>中文文档分析</h2>
            <p>粘贴中文文档，AI自动提取关键信息</p>
            <textarea id="analyze-input" placeholder="粘贴中文文档内容..."></textarea>
            <button class="btn" onclick="analyze()">开始分析</button>
            <div id="analyze-result" class="result hidden"></div>
        </div>
    </div>
    <div class="footer">
        <p>堂燕AI — 叮咚软件科技（徐州）有限公司 — 让企业文档开口说话</p>
    </div>

    <script>
        // Tab切换
        function switchTab(name) {
            document.querySelectorAll('.card').forEach(c => c.classList.add('hidden'));
            document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
            document.getElementById('tab-' + name).classList.remove('hidden');
            event.target.classList.add('active');
            if (name === 'docs') loadDocs();
            if (name === 'rag') loadStats();
        }

        // 拖拽上传
        const zone = document.getElementById('upload-zone');
        zone.addEventListener('dragover', e => { e.preventDefault(); zone.classList.add('dragover'); });
        zone.addEventListener('dragleave', () => zone.classList.remove('dragover'));
        zone.addEventListener('drop', e => {
            e.preventDefault(); zone.classList.remove('dragover');
            if (e.dataTransfer.files.length) uploadFileObj(e.dataTransfer.files[0]);
        });

        // RAG问答
        async function askQuestion() {
            const input = document.getElementById('question');
            const q = input.value.trim();
            if (!q) return;
            input.value = '';

            const chatBox = document.getElementById('chat-box');
            chatBox.innerHTML += `<div class="msg user">${escapeHtml(q)}</div>`;

            const res = await fetch('/api/rag/ask', {
                method: 'POST', headers: {'Content-Type':'application/json'},
                body: JSON.stringify({question: q})
            });
            const data = await res.json();

            let sources = '';
            if (data.sources && data.sources.length) {
                sources = '<div class="sources">参考来源: ' +
                    data.sources.map(s => `${escapeHtml(s.filename)} (相关度:${s.score})`).join(' | ') +
                    '</div>';
            }
            chatBox.innerHTML += `<div class="msg ai">${escapeHtml(data.answer)}${sources}</div>`;
            chatBox.scrollTop = chatBox.scrollHeight;
        }

        // 文档管理
        async function loadDocs() {
            const res = await fetch('/api/rag/documents');
            const data = await res.json();
            const list = document.getElementById('doc-list');
            if (!data.documents.length) {
                list.innerHTML = '<li style="color:#999;">暂无文档，请上传</li>';
                return;
            }
            list.innerHTML = data.documents.map(d =>
                `<li>
                    <div><strong>${escapeHtml(d.filename)}</strong><div class="doc-info">${d.chunk_count}个分块 | ${d.char_count}字 | ${d.doc_id}</div></div>
                    <button class="btn danger" style="padding:4px 12px;font-size:0.8rem;" onclick="deleteDoc('${d.doc_id}')">删除</button>
                </li>`
            ).join('');
        }

        async function uploadText() {
            const text = document.getElementById('doc-text').value.trim();
            const name = document.getElementById('doc-name').value.trim() || 'manual_input';
            if (!text) { alert('请输入文本'); return; }

            const res = await fetch('/api/rag/documents', {
                method: 'POST', headers: {'Content-Type':'application/json'},
                body: JSON.stringify({text, filename: name})
            });
            const data = await res.json();
            alert(`已添加: ${data.filename}, ${data.chunks}个分块, ${data.chars}字`);
            document.getElementById('doc-text').value = '';
            document.getElementById('doc-name').value = '';
            loadDocs();
        }

        function uploadFile(input) { if (input.files.length) uploadFileObj(input.files[0]); }

        async function uploadFileObj(file) {
            const text = await file.text();
            const res = await fetch('/api/rag/documents', {
                method: 'POST', headers: {'Content-Type':'application/json'},
                body: JSON.stringify({text, filename: file.name})
            });
            const data = await res.json();
            alert(`已上传: ${data.filename}, ${data.chunks}个分块`);
            loadDocs();
        }

        async function deleteDoc(docId) {
            if (!confirm('确定删除此文档？')) return;
            await fetch('/api/rag/documents/' + docId, {method:'DELETE'});
            loadDocs();
        }

        async function loadStats() {
            const res = await fetch('/api/rag/stats');
            const data = await res.json();
            document.getElementById('kb-stats').innerHTML =
                `<div class="stat"><div class="num">${data.documents}</div><div class="label">文档数</div></div>` +
                `<div class="stat"><div class="num">${data.chunks}</div><div class="label">文本块</div></div>` +
                `<div class="stat"><div class="num">${data.total_chars}</div><div class="label">总字数</div></div>`;
        }

        // 文本分析
        async function analyze() {
            const text = document.getElementById('analyze-input').value;
            if (!text.trim()) { alert('请输入文本'); return; }

            const res = await fetch('/api/analyze', {
                method: 'POST', headers: {'Content-Type':'application/json'},
                body: JSON.stringify({text})
            });
            const data = await res.json();

            let html = '<h3>分析结果</h3>';
            html += `<p><strong>中文占比:</strong> ${data.language.chinese_ratio}% | <strong>总字数:</strong> ${data.language.total_chars}</p>`;
            if (data.entities.dates.length) {
                html += '<p><strong>日期:</strong> ' + data.entities.dates.map(d => `<span class="tag date">${d}</span>`).join(' ') + '</p>';
            }
            if (data.entities.amounts.length) {
                html += '<p><strong>金额:</strong> ' + data.entities.amounts.map(a => `<span class="tag amount">${a}</span>`).join(' ') + '</p>';
            }
            if (data.entities.companies.length) {
                html += '<p><strong>公司:</strong> ' + data.entities.companies.map(c => `<span class="tag">${c}</span>`).join(' ') + '</p>';
            }
            if (data.keywords.length) {
                html += '<p><strong>关键词:</strong> ' + data.keywords.map(k => `<span class="tag">${k.word}(${k.count})</span>`).join(' ') + '</p>';
            }
            const escaped = data.normalized.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
            html += `<p><strong>规范化文本:</strong></p><pre>${escaped}</pre>`;

            document.getElementById('analyze-result').innerHTML = html;
            document.getElementById('analyze-result').classList.remove('hidden');
        }

        function escapeHtml(s) {
            return s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
        }

        // 初始加载
        loadStats();
    </script>
</body>
</html>
"""


# ==================== API接口 ====================

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)


@app.route('/api/analyze', methods=['POST'])
def analyze():
    data = request.get_json()
    text = data.get('text', '')
    if not text:
        return jsonify({"error": "text is required"}), 400

    processor = ChineseProcessor()
    return jsonify({
        "normalized": processor.normalize(text),
        "entities": processor.extract_entities(text),
        "keywords": processor.extract_keywords(text),
        "language": processor.detect_language(text),
        "timestamp": datetime.now().isoformat(),
    })


@app.route('/api/health')
def health():
    return jsonify({
        "status": "ok",
        "product": "堂燕AI",
        "company": "叮咚软件科技（徐州）有限公司",
        "version": "0.2.0",
    })


@app.route('/api/rag/stats')
def rag_stats():
    return jsonify(rag.get_stats())


@app.route('/api/rag/documents', methods=['GET'])
def rag_list_docs():
    return jsonify({"documents": rag.list_documents()})


@app.route('/api/rag/documents', methods=['POST'])
def rag_add_doc():
    data = request.get_json()
    text = data.get('text', '')
    filename = data.get('filename', 'manual')
    if not text:
        return jsonify({"error": "text is required"}), 400
    result = rag.add_document(text, filename)
    return jsonify({"filename": filename, **result})


@app.route('/api/rag/documents/<doc_id>', methods=['DELETE'])
def rag_delete_doc(doc_id):
    if rag.delete_document(doc_id):
        return jsonify({"status": "deleted"})
    return jsonify({"error": "not found"}), 404


@app.route('/api/rag/ask', methods=['POST'])
def rag_ask():
    data = request.get_json()
    question = data.get('question', '')
    if not question:
        return jsonify({"error": "question is required"}), 400

    results = rag.search(question, top_k=3)

    if not results:
        return jsonify({
            "answer": "知识库中暂无相关信息，请先上传相关文档。",
            "sources": [],
        })

    context = "\n\n".join([f"[来源: {r['filename']}]\n{r['content']}" for r in results])
    answer = _generate_answer(question, context, results)

    return jsonify({
        "answer": answer,
        "sources": [{"filename": r["filename"], "score": r["score"]} for r in results],
    })


def _generate_answer(question: str, context: str, sources: list) -> str:
    """基于检索结果生成回答（关键词匹配 + 摘要拼接）"""
    question_lower = question.lower()

    best = sources[0]
    content = best["content"]

    sentences = re.split(r'[。！？\n]', content)
    sentences = [s.strip() for s in sentences if len(s.strip()) > 5]

    q_tokens = set(re.findall(r'[一-鿿]{2,}', question_lower))

    scored = []
    for s in sentences:
        s_tokens = set(re.findall(r'[一-鿿]{2,}', s.lower()))
        overlap = len(q_tokens & s_tokens)
        scored.append((overlap, s))

    scored.sort(key=lambda x: x[0], reverse=True)
    top_sentences = [s for _, s in scored[:3] if _ > 0]

    if not top_sentences:
        top_sentences = sentences[:2]

    answer = "。".join(top_sentences)
    if not answer.endswith("。"):
        answer += "。"

    if len(sources) > 1:
        answer += f"\n\n（以上信息主要来自「{best['filename']}」，共检索到{len(sources)}个相关片段）"

    return answer


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    print(f"""
==========================================
  堂燕AI Demo Server v0.2.0
  叮咚软件科技（徐州）有限公司
==========================================
  访问: http://localhost:{port}
  API:  http://localhost:{port}/api/analyze
        http://localhost:{port}/api/rag/ask
==========================================
    """)
    app.run(host='0.0.0.0', port=port, debug=False)
