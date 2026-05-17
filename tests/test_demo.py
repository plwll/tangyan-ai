"""堂燕AI Demo应用测试"""

import json
import pytest
from demo.app import app, ChineseProcessor, RAGEngine


@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


@pytest.fixture
def rag_engine():
    return RAGEngine()


# ==================== 健康检查 ====================

class TestHealthEndpoint:
    def test_health_returns_ok(self, client):
        resp = client.get('/api/health')
        data = json.loads(resp.data)
        assert resp.status_code == 200
        assert data['status'] == 'ok'
        assert data['product'] == '堂燕AI'


# ==================== 文本分析 ====================

class TestAnalyzeEndpoint:
    def test_analyze_requires_text(self, client):
        resp = client.post('/api/analyze', json={})
        assert resp.status_code == 400

    def test_analyze_returns_entities(self, client):
        resp = client.post('/api/analyze', json={
            'text': '甲方：叮咚软件科技（徐州）有限公司，签订日期：2026年5月10日，费用：9,999元'
        })
        data = json.loads(resp.data)
        assert resp.status_code == 200
        assert '2026年5月10日' in data['entities']['dates']
        assert '9,999元' in data['entities']['amounts']
        assert len(data['entities']['companies']) > 0

    def test_analyze_returns_keywords(self, client):
        resp = client.post('/api/analyze', json={'text': '测试文本内容分析功能'})
        data = json.loads(resp.data)
        assert len(data['keywords']) > 0

    def test_analyze_returns_language_stats(self, client):
        resp = client.post('/api/analyze', json={'text': '中文测试test123'})
        data = json.loads(resp.data)
        assert data['language']['chinese_ratio'] > 0
        assert data['language']['total_chars'] > 0


# ==================== 中文处理器 ====================

class TestChineseProcessor:
    def test_normalize_fullwidth(self):
        assert ChineseProcessor.normalize('ＡＢＣ１２３') == 'ABC123'

    def test_normalize_cjk_spacing(self):
        result = ChineseProcessor.normalize('测试test')
        assert ' ' in result

    def test_extract_dates(self):
        entities = ChineseProcessor.extract_entities('签订日期：2026年5月10日')
        assert '2026年5月10日' in entities['dates']

    def test_extract_amounts(self):
        entities = ChineseProcessor.extract_entities('费用：9,999元/月')
        assert '9,999元' in entities['amounts']

    def test_detect_language(self):
        result = ChineseProcessor.detect_language('中文abc')
        assert result['chinese_ratio'] > 0
        assert result['english_ratio'] > 0


# ==================== RAG引擎 ====================

class TestRAGEngine:
    def test_add_document(self, rag_engine):
        result = rag_engine.add_document("这是一段测试文档内容，用于验证RAG引擎的文档添加功能。", "test.txt")
        assert result['chunks'] > 0
        assert result['chars'] > 0

    def test_search_returns_results(self, rag_engine):
        rag_engine.add_document("堂燕AI支持PDF和Word文档格式解析。", "faq.txt")
        results = rag_engine.search("支持哪些文档格式")
        assert len(results) > 0
        assert results[0]['score'] > 0

    def test_search_empty_knowledge_base(self, rag_engine):
        results = rag_engine.search("任何问题")
        assert results == []

    def test_get_stats(self, rag_engine):
        rag_engine.add_document("这是一段足够长的测试文档内容，用于验证RAG引擎的统计功能。", "test.txt")
        stats = rag_engine.get_stats()
        assert stats['documents'] == 1
        assert stats['chunks'] >= 1

    def test_list_documents(self, rag_engine):
        rag_engine.add_document("文档内容。", "test.txt")
        docs = rag_engine.list_documents()
        assert len(docs) == 1
        assert docs[0]['filename'] == 'test.txt'

    def test_delete_document(self, rag_engine):
        result = rag_engine.add_document("待删除文档。", "delete_me.txt")
        doc_id = result['doc_id']
        assert rag_engine.delete_document(doc_id) is True
        assert rag_engine.get_stats()['documents'] == 0

    def test_delete_nonexistent(self, rag_engine):
        assert rag_engine.delete_document("nonexistent") is False

    def test_chunking_long_text(self, rag_engine):
        long_text = "。".join(["这是第" + str(i) + "个句子" for i in range(50)])
        result = rag_engine.add_document(long_text, "long.txt")
        assert result['chunks'] > 1

    def test_multiple_documents_search(self, rag_engine):
        rag_engine.add_document("合同服务费用为9999元每月。", "contract.txt")
        rag_engine.add_document("堂燕AI支持PDF文档解析。", "product.txt")
        results = rag_engine.search("服务费用")
        assert len(results) > 0
        assert 'contract' in results[0]['filename'] or '9999' in results[0]['content']


# ==================== RAG API ====================

class TestRAGAPI:
    def test_rag_stats(self, client):
        resp = client.get('/api/rag/stats')
        data = json.loads(resp.data)
        assert resp.status_code == 200
        assert 'documents' in data

    def test_rag_add_and_list(self, client):
        resp = client.post('/api/rag/documents', json={
            'text': 'API测试文档内容，用于验证知识库接口。',
            'filename': 'api_test.txt'
        })
        data = json.loads(resp.data)
        assert resp.status_code == 200
        assert data['chunks'] > 0

    def test_rag_ask(self, client):
        resp = client.post('/api/rag/ask', json={'question': '堂燕AI支持哪些文档格式'})
        data = json.loads(resp.data)
        assert resp.status_code == 200
        assert 'answer' in data
        assert 'sources' in data

    def test_rag_ask_empty(self, client):
        resp = client.post('/api/rag/ask', json={'question': ''})
        assert resp.status_code == 400
