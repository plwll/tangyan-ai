"""
堂燕AI — 中文增强模块
叮咚软件科技（徐州）有限公司

基于RAGFlow的中文文档处理优化
"""

import re
import logging
from typing import List, Dict, Optional, Tuple

logger = logging.getLogger(__name__)


class ChineseTokenizerEnhanced:
    """增强中文分词器

    针对中文企业文档场景优化：
    - 专业术语识别（法律/财务/HR）
    - 实体识别（公司名/人名/日期）
    - 自定义词典支持
    """

    # 中文企业文档常用专业术语
    DOMAIN_TERMS = {
        "legal": [
            "甲方", "乙方", "丙方", "合同编号", "签订日期", "生效日期",
            "违约责任", "争议解决", "不可抗力", "保密条款", "知识产权",
            "解除合同", "终止合同", "赔偿金", "违约金", "定金", "订金",
            "法定代表人", "授权代表", "公章", "合同专用章",
        ],
        "finance": [
            "营业收入", "净利润", "毛利率", "净利率", "资产负债率",
            "应收账款", "应付账款", "预收账款", "预付账款",
            "固定资产", "无形资产", "流动资产", "非流动资产",
            "经营活动", "投资活动", "筹资活动", "现金流量",
            "增值税", "企业所得税", "个人所得税", "印花税",
            "发票号码", "开票日期", "价税合计", "不含税金额",
        ],
        "hr": [
            "入职日期", "离职日期", "转正日期", "试用期",
            "基本工资", "绩效工资", "社保公积金", "五险一金",
            "年假", "病假", "事假", "婚假", "产假", "陪产假",
            "劳动合同", "劳务协议", "竞业限制", "保密协议",
            "岗位职责", "绩效考核", "晋升", "调岗", "降薪",
        ],
        "general": [
            "营业执照", "统一社会信用代码", "组织机构代码",
            "税务登记号", "开户许可证", "银行账号",
            "项目名称", "项目编号", "项目负责人",
            "会议纪要", "工作汇报", "工作总结", "工作计划",
        ],
    }

    # 中文日期格式
    DATE_PATTERNS = [
        r"\d{4}年\d{1,2}月\d{1,2}日",
        r"\d{4}年\d{1,2}月",
        r"\d{4}[-/]\d{1,2}[-/]\d{1,2}",
        r"\d{4}[-/]\d{1,2}",
        r"\d{4}年",
    ]

    # 中文数字
    CN_NUMBERS = "零一二三四五六七八九十百千万亿"

    def __init__(self, custom_dict_path: Optional[str] = None):
        """初始化增强分词器

        Args:
            custom_dict_path: 自定义词典路径，每行一个词
        """
        self.custom_terms = set()
        self._load_domain_terms()
        if custom_dict_path:
            self._load_custom_dict(custom_dict_path)

    def _load_domain_terms(self):
        """加载领域术语"""
        for domain, terms in self.DOMAIN_TERMS.items():
            self.custom_terms.update(terms)
        logger.info(f"Loaded {len(self.custom_terms)} domain terms")

    def _load_custom_dict(self, path: str):
        """加载自定义词典"""
        try:
            with open(path, 'r', encoding='utf-8') as f:
                for line in f:
                    word = line.strip()
                    if word and not word.startswith('#'):
                        self.custom_terms.add(word)
            logger.info(f"Loaded custom dict from {path}")
        except Exception as e:
            logger.warning(f"Failed to load custom dict: {e}")

    def enhance_tokenize(self, text: str) -> str:
        """增强分词

        在原始分词基础上，识别专业术语和实体

        Args:
            text: 输入文本

        Returns:
            分词后的文本，空格分隔
        """
        # 先识别专业术语，用特殊标记保护
        protected = text
        term_map = {}
        for i, term in enumerate(self.custom_terms):
            if term in protected:
                placeholder = f"__TERM_{i}__"
                term_map[placeholder] = term
                protected = protected.replace(term, placeholder)

        # 识别日期
        for i, pattern in enumerate(self.DATE_PATTERNS):
            for match in re.finditer(pattern, protected):
                date_str = match.group()
                placeholder = f"__DATE_{i}_{match.start()}__"
                term_map[placeholder] = date_str
                protected = protected.replace(date_str, placeholder, 1)

        # 识别金额（如：1,234.56元 / 1234.56万元）
        money_pattern = r"[\d,]+\.?\d*[万亿]?元"
        for match in re.finditer(money_pattern, protected):
            money_str = match.group()
            placeholder = f"__MONEY_{match.start()}__"
            term_map[placeholder] = money_str
            protected = protected.replace(money_str, placeholder, 1)

        # 识别百分比
        pct_pattern = r"\d+\.?\d*%"
        for match in re.finditer(pct_pattern, protected):
            pct_str = match.group()
            placeholder = f"__PCT_{match.start()}__"
            term_map[placeholder] = pct_str
            protected = protected.replace(pct_str, placeholder, 1)

        return protected, term_map

    def restore_tokens(self, text: str, term_map: Dict[str, str]) -> str:
        """还原被保护的标记"""
        result = text
        for placeholder, original in term_map.items():
            result = result.replace(placeholder, original)
        return result


class ChineseDocumentNormalizer:
    """中文文档规范化器

    处理中文文档中的常见格式问题：
    - 全角/半角转换
    - 繁简转换
    - 标点规范化
    - 空白字符处理
    """

    # 全角到半角映射（数字和字母）
    FULL_TO_HALF = {}
    for i in range(0x21, 0x7F):
        FULL_TO_HALF[chr(i + 0xFEE0)] = chr(i)

    # 中文标点到英文标点映射（用于规范化）
    CN_TO_EN_PUNCT = {
        '，': ', ',
        '。': '. ',
        '；': '; ',
        '：': ': ',
        '？': '? ',
        '！': '! ',
        '（': '(',
        '）': ')',
        '【': '[',
        '】': ']',
        '《': '<',
        '》': '>',
        '"': '"',
        '"': '"',
        ''': "'",
        ''': "'",
    }

    @classmethod
    def normalize(cls, text: str, keep_cn_punct: bool = True) -> str:
        """规范化中文文本

        Args:
            text: 输入文本
            keep_cn_punct: 是否保留中文标点

        Returns:
            规范化后的文本
        """
        # 1. 统一换行符
        text = text.replace('\r\n', '\n').replace('\r', '\n')

        # 2. 处理多余空白
        text = re.sub(r'[ \t]+', ' ', text)
        text = re.sub(r'\n{3,}', '\n\n', text)

        # 3. 全角数字和字母转半角
        result = []
        for char in text:
            if char in cls.FULL_TO_HALF:
                result.append(cls.FULL_TO_HALF[char])
            else:
                result.append(char)
        text = ''.join(result)

        # 4. 中文标点处理
        if not keep_cn_punct:
            for cn, en in cls.CN_TO_EN_PUNCT.items():
                text = text.replace(cn, en)

        # 5. 中文和英文/数字之间加空格（提高分词准确性）
        text = re.sub(r'([一-鿿])([a-zA-Z0-9])', r'\1 \2', text)
        text = re.sub(r'([a-zA-Z0-9])([一-鿿])', r'\1 \2', text)

        return text.strip()

    @classmethod
    def extract_chinese_ratio(cls, text: str) -> float:
        """计算中文字符占比"""
        if not text:
            return 0.0
        chinese_count = sum(1 for c in text if '一' <= c <= '鿿')
        total_count = len(text.replace(' ', '').replace('\n', ''))
        return chinese_count / max(total_count, 1)


class ChinesePDFPostProcessor:
    """中文PDF后处理器

    处理解析后的中文PDF文本：
    - 修复断行
    - 合并分栏
    - 识别标题和段落
    """

    # 中文标题特征
    TITLE_PATTERNS = [
        r"^第[零一二三四五六七八九十百千]+[章节条]",
        r"^[一二三四五六七八九十]+[、.]",
        r"^\d+[、.]",
        r"^[（(]\d+[)）]",
        r"^[一-鿿]{2,20}$",  # 纯中文短行可能是标题
    ]

    @classmethod
    def fix_line_breaks(cls, text: str) -> str:
        """修复中文文本中的错误断行

        中文PDF经常在不该断行的地方断行
        """
        lines = text.split('\n')
        result = []
        buffer = ""

        for line in lines:
            line = line.strip()
            if not line:
                if buffer:
                    result.append(buffer)
                    buffer = ""
                result.append("")
                continue

            # 如果上一行不以标点结尾，且当前行不像是新段落开头
            if (buffer and
                not re.search(r'[。！？；：\.\!\?\;:]$', buffer) and
                not cls._is_title(line) and
                not re.match(r'^第[零一二三四五六七八九十]', line) and
                not re.match(r'^\d+[、.]', line)):
                # 合并到上一行
                buffer += line
            else:
                if buffer:
                    result.append(buffer)
                buffer = line

        if buffer:
            result.append(buffer)

        return '\n'.join(result)

    @classmethod
    def _is_title(cls, line: str) -> bool:
        """判断是否是标题"""
        for pattern in cls.TITLE_PATTERNS:
            if re.match(pattern, line):
                return True
        return False

    @classmethod
    def merge_columns(cls, left_col: str, right_col: str) -> str:
        """合并双栏文本

        Args:
            left_col: 左栏文本
            right_col: 右栏文本

        Returns:
            合并后的文本
        """
        left_lines = left_col.split('\n')
        right_lines = right_col.split('\n')

        result = []
        max_len = max(len(left_lines), len(right_lines))

        for i in range(max_len):
            left = left_lines[i].strip() if i < len(left_lines) else ""
            right = right_lines[i].strip() if i < len(right_lines) else ""

            if left and right:
                result.append(f"{left} {right}")
            elif left:
                result.append(left)
            elif right:
                result.append(right)

        return '\n'.join(result)


# ==================== 国产模型适配 ====================

class DeepSeekAdapter:
    """DeepSeek模型适配器"""

    API_BASE = "https://api.deepseek.com"
    MODELS = {
        "deepseek-chat": "DeepSeek-V3",
        "deepseek-reasoner": "DeepSeek-R1",
    }

    @classmethod
    def get_config(cls, api_key: str, model: str = "deepseek-chat") -> Dict:
        """获取DeepSeek配置"""
        return {
            "api_key": api_key,
            "api_base": cls.API_BASE,
            "model": model,
            "model_display": cls.MODELS.get(model, model),
        }


class QwenAdapter:
    """通义千问模型适配器"""

    API_BASE = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    MODELS = {
        "qwen-turbo": "通义千问-Turbo",
        "qwen-plus": "通义千问-Plus",
        "qwen-max": "通义千问-Max",
        "qwen-long": "通义千问-Long",
    }

    @classmethod
    def get_config(cls, api_key: str, model: str = "qwen-plus") -> Dict:
        """获取Qwen配置"""
        return {
            "api_key": api_key,
            "api_base": cls.API_BASE,
            "model": model,
            "model_display": cls.MODELS.get(model, model),
        }


class GLMAdapter:
    """智谱GLM模型适配器"""

    API_BASE = "https://open.bigmodel.cn/api/paas/v4"
    MODELS = {
        "glm-4": "GLM-4",
        "glm-4-flash": "GLM-4-Flash",
        "glm-4v": "GLM-4V",
    }

    @classmethod
    def get_config(cls, api_key: str, model: str = "glm-4") -> Dict:
        """获取GLM配置"""
        return {
            "api_key": api_key,
            "api_base": cls.API_BASE,
            "model": model,
            "model_display": cls.MODELS.get(model, model),
        }


# ==================== 使用示例 ====================

if __name__ == "__main__":
    # 测试中文分词增强
    tokenizer = ChineseTokenizerEnhanced()

    test_text = """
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
    """

    # 文档规范化
    normalized = ChineseDocumentNormalizer.normalize(test_text)
    print("=== 规范化结果 ===")
    print(normalized)
    print(f"\n中文占比: {ChineseDocumentNormalizer.extract_chinese_ratio(test_text):.1%}")

    # 分词增强
    protected, term_map = tokenizer.enhance_tokenize(test_text)
    print("\n=== 术语识别 ===")
    for placeholder, term in term_map.items():
        print(f"  {placeholder} -> {term}")
