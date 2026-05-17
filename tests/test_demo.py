"""堂燕AI Demo应用测试"""

import json
import pytest
from demo.app import app, ChineseProcessor


@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


class TestHealthEndpoint:
    def test_health_returns_ok(self, client):
        resp = client.get('/api/health')
        data = json.loads(resp.data)
        assert resp.status_code == 200
        assert data['status'] == 'ok'
        assert data['product'] == '堂燕AI'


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
        assert '叮咚软件科技（徐州）有限公司' in data['entities']['companies']

    def test_analyze_returns_keywords(self, client):
        resp = client.post('/api/analyze', json={'text': '测试文本内容分析'})
        data = json.loads(resp.data)
        assert len(data['keywords']) > 0

    def test_analyze_returns_language_stats(self, client):
        resp = client.post('/api/analyze', json={'text': '中文测试test123'})
        data = json.loads(resp.data)
        assert data['language']['chinese_ratio'] > 0
        assert data['language']['total_chars'] > 0


class TestChineseProcessor:
    def test_normalize_fullwidth(self):
        result = ChineseProcessor.normalize('ＡＢＣ１２３')
        assert result == 'ABC123'

    def test_normalize_cjk_spacing(self):
        result = ChineseProcessor.normalize('测试test')
        assert ' ' in result

    def test_extract_dates(self):
        text = '签订日期：2026年5月10日'
        entities = ChineseProcessor.extract_entities(text)
        assert '2026年5月10日' in entities['dates']

    def test_extract_amounts(self):
        text = '费用：9,999元/月'
        entities = ChineseProcessor.extract_entities(text)
        assert '9,999元' in entities['amounts']

    def test_detect_language(self):
        result = ChineseProcessor.detect_language('中文abc')
        assert result['chinese_ratio'] > 0
        assert result['english_ratio'] > 0
