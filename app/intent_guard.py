from dataclasses import dataclass


DOMAIN_KEYWORDS = {
    "profit_analysis": {
        "weight": 2,
        "keywords": [
        "利润",
        "亏损",
        "净利",
        "毛利",
        "退款",
        "广告费",
        "gmv",
        "roi",
        "成本",
        ],
    },
    "inventory_analysis": {
        "weight": 2,
        "keywords": [
        "库存",
        "补货",
        "断货",
        "可售",
        "周转",
        "还能卖几天",
        "sku",
        ],
    },
    "channel_diagnosis": {
        "weight": 1,
        "keywords": [
        "抖音",
        "天猫",
        "渠道",
        "投放",
        "流量",
        "转化",
        "广告",
        "campaign",
        ],
    },
    "ticket_action": {
        "weight": 2,
        "keywords": [
        "工单",
        "通知",
        "派单",
        "确认",
        "运营",
        "供应链",
        "飞书",
        ],
    },
    "data_ops": {
        "weight": 1,
        "keywords": [
        "巡检",
        "扫描",
        "预警",
        "数据预览",
        "erp",
        "数据源",
        "dashboard",
        "看板",
        ],
    },
}


REJECTION_MESSAGE = (
    "我只回答与电商经营分析相关的问题，当前支持的范围包括："
    "利润分析、库存风险、渠道异常、数据巡检、ERP/SKU 查询和工单处理建议。"
    "请围绕这些场景继续提问。"
)


@dataclass
class IntentGuardResult:
    allowed: bool
    intent: str
    matched_terms: list[str]


def normalize_message(message: str) -> str:
    return (message or "").strip().lower()


def classify_domain_message(message: str) -> IntentGuardResult:
    normalized = normalize_message(message)
    if not normalized:
        return IntentGuardResult(False, "irrelevant", [])

    matched: list[tuple[str, str]] = []
    for intent, config in DOMAIN_KEYWORDS.items():
        keywords = config["keywords"]
        for keyword in keywords:
            if keyword.lower() in normalized:
                matched.append((intent, keyword))

    if not matched:
        return IntentGuardResult(False, "irrelevant", [])

    intent_scores: dict[str, int] = {}
    matched_terms: dict[str, list[str]] = {}
    for intent, keyword in matched:
        intent_scores[intent] = intent_scores.get(intent, 0) + DOMAIN_KEYWORDS[intent]["weight"]
        matched_terms.setdefault(intent, []).append(keyword)

    final_intent = max(intent_scores, key=intent_scores.get)
    return IntentGuardResult(True, final_intent, matched_terms[final_intent])
