"""
堂燕AI Demo应用
叮咚软件科技（徐州）有限公司

一个可运行的Demo，展示中文文档处理能力
"""

import os
import re
import json
from datetime import datetime
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

# ==================== 中文处理工具 ====================

class ChineseProcessor:
    """中文文档处理器"""

    # 专业术语库
    TERMS = {
        "legal": ["甲方", "乙方", "合同编号", "签订日期", "违约责任", "保密条款", "知识产权"],
        "finance": ["营业收入", "净利润", "毛利率", "增值税", "发票号码", "价税合计"],
        "hr": ["入职日期", "基本工资", "五险一金", "劳动合同", "绩效考核"],
    }

    @staticmethod
    def normalize(text: str) -> str:
        """规范化中文文本"""
        # 全角转半角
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

        # 中英文之间加空格
        text = re.sub(r'([一-鿿])([a-zA-Z0-9])', r'\1 \2', text)
        text = re.sub(r'([a-zA-Z0-9])([一-鿿])', r'\1 \2', text)

        return text.strip()

    @staticmethod
    def extract_entities(text: str) -> dict:
        """提取中文实体"""
        entities = {
            "dates": [],
            "amounts": [],
            "companies": [],
            "persons": [],
        }

        # 日期
        date_patterns = [
            r"\d{4}年\d{1,2}月\d{1,2}日",
            r"\d{4}年\d{1,2}月",
            r"\d{4}[-/]\d{1,2}[-/]\d{1,2}",
        ]
        for pattern in date_patterns:
            entities["dates"].extend(re.findall(pattern, text))

        # 金额
        amount_pattern = r"[\d,]+\.?\d*[万亿]?元"
        entities["amounts"] = re.findall(amount_pattern, text)

        # 公司名（简单匹配）
        company_pattern = r"[一-龥]{2,20}(?:有限公司|股份有限公司|集团)"
        entities["companies"] = re.findall(company_pattern, text)

        return entities

    @staticmethod
    def extract_keywords(text: str, top_n: int = 10) -> list:
        """提取关键词（简单TF方法）"""
        # 去除标点和空白
        clean = re.sub(r'[^一-龥a-zA-Z0-9]', ' ', text)

        # 简单分词（按字符）
        words = []
        for i in range(len(clean) - 1):
            if clean[i].strip() and clean[i+1].strip():
                words.append(clean[i:i+2])

        # 统计词频
        from collections import Counter
        counter = Counter(words)

        # 过滤停用词
        stop_words = {"的了", "是在", "不了", "我们", "他们", "这个", "那个", "可以", "没有", "什么"}
        keywords = [(w, c) for w, c in counter.most_common(top_n * 2) if w not in stop_words]

        return [{"word": w, "count": c} for w, c in keywords[:top_n]]

    @staticmethod
    def detect_language(text: str) -> dict:
        """检测语言分布"""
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


# ==================== API接口 ====================

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>堂燕AI Demo</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: -apple-system, "PingFang SC", "Microsoft YaHei", sans-serif; background: #f5f7fa; }
        .header { background: linear-gradient(135deg, #1E3A5F, #2C5282); color: white; padding: 2rem; text-align: center; }
        .header h1 { font-size: 2rem; margin-bottom: 0.5rem; }
        .header p { opacity: 0.9; }
        .container { max-width: 1000px; margin: 2rem auto; padding: 0 1rem; }
        .card { background: white; border-radius: 12px; padding: 2rem; margin-bottom: 2rem; box-shadow: 0 2px 10px rgba(0,0,0,0.08); }
        .card h2 { color: #1E3A5F; margin-bottom: 1rem; }
        textarea { width: 100%; height: 200px; padding: 1rem; border: 2px solid #e0e0e0; border-radius: 8px; font-size: 1rem; resize: vertical; }
        textarea:focus { border-color: #1E3A5F; outline: none; }
        button { background: #1E3A5F; color: white; border: none; padding: 12px 32px; border-radius: 8px; font-size: 1rem; cursor: pointer; margin-top: 1rem; }
        button:hover { background: #2C5282; }
        .result { background: #f8f9fa; border-radius: 8px; padding: 1.5rem; margin-top: 1rem; }
        .result pre { white-space: pre-wrap; word-wrap: break-word; }
        .tag { display: inline-block; background: #e3f2fd; color: #1565c0; padding: 2px 8px; border-radius: 4px; margin: 2px; font-size: 0.85rem; }
        .tag.amount { background: #fff3e0; color: #e65100; }
        .tag.date { background: #e8f5e9; color: #2e7d32; }
        .footer { text-align: center; padding: 2rem; color: #999; }
    </style>
</head>
<body>
    <div class="header">
        <h1>堂燕AI Demo</h1>
        <p>叮咚软件科技（徐州）有限公司 — 让企业文档开口说话</p>
    </div>
    <div class="container">
        <div class="card">
            <h2>中文文档分析</h2>
            <p>粘贴中文文档内容，AI自动提取关键信息</p>
            <textarea id="input" placeholder="粘贴中文文档内容...&#10;&#10;示例：&#10;甲方：叮咚软件科技（徐州）有限公司&#10;签订日期：2026年5月10日&#10;服务费用：人民币9,999元/月"></textarea>
            <button onclick="analyze()">开始分析</button>
            <div id="result" class="result" style="display:none;"></div>
        </div>

        <div class="card">
            <h2>API接口</h2>
            <p>堂燕AI提供RESTful API接口</p>
            <div class="result">
                <pre>POST /api/analyze
Content-Type: application/json

{
  "text": "中文文档内容..."
}

Response:
{
  "normalized": "规范化后的文本",
  "entities": { "dates": [...], "amounts": [...], "companies": [...] },
  "keywords": [...],
  "language": { "chinese_ratio": 85.5, ... }
}</pre>
            </div>
        </div>
    </div>
    <div class="footer">
        <p>堂燕AI — 叮咚软件科技（徐州）有限公司</p>
    </div>
    <script>
        async function analyze() {
            const text = document.getElementById('input').value;
            if (!text.trim()) { alert('请输入文本'); return; }

            const res = await fetch('/api/analyze', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ text })
            });
            const data = await res.json();

            let html = '<h3>分析结果</h3>';

            // 语言分析
            html += `<p><strong>中文占比:</strong> ${data.language.chinese_ratio}% | <strong>总字数:</strong> ${data.language.total_chars}</p>`;

            // 实体
            if (data.entities.dates.length) {
                html += '<p><strong>日期:</strong> ';
                data.entities.dates.forEach(d => html += `<span class="tag date">${d}</span> `);
                html += '</p>';
            }
            if (data.entities.amounts.length) {
                html += '<p><strong>金额:</strong> ';
                data.entities.amounts.forEach(a => html += `<span class="tag amount">${a}</span> `);
                html += '</p>';
            }
            if (data.entities.companies.length) {
                html += '<p><strong>公司:</strong> ';
                data.entities.companies.forEach(c => html += `<span class="tag">${c}</span> `);
                html += '</p>';
            }

            // 关键词
            if (data.keywords.length) {
                html += '<p><strong>关键词:</strong> ';
                data.keywords.forEach(k => html += `<span class="tag">${k.word}(${k.count})</span> `);
                html += '</p>';
            }

            // 规范化文本
            const escapedNorm = data.normalized.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
            html += `<p><strong>规范化文本:</strong></p><pre>${escapedNorm}</pre>`;

            document.getElementById('result').innerHTML = html;
            document.getElementById('result').style.display = 'block';
        }
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/analyze', methods=['POST'])
def analyze():
    """分析中文文档"""
    data = request.get_json()
    text = data.get('text', '')

    if not text:
        return jsonify({"error": "text is required"}), 400

    processor = ChineseProcessor()

    result = {
        "normalized": processor.normalize(text),
        "entities": processor.extract_entities(text),
        "keywords": processor.extract_keywords(text),
        "language": processor.detect_language(text),
        "timestamp": datetime.now().isoformat(),
    }

    return jsonify(result)

@app.route('/api/health')
def health():
    """健康检查"""
    return jsonify({
        "status": "ok",
        "product": "堂燕AI",
        "company": "叮咚软件科技（徐州）有限公司",
        "version": "0.1.0",
    })

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    print(f"""
==========================================
  堂燕AI Demo Server
  叮咚软件科技（徐州）有限公司
==========================================
  访问: http://localhost:{port}
  API: http://localhost:{port}/api/analyze
==========================================
    """)
    app.run(host='0.0.0.0', port=port, debug=False)
