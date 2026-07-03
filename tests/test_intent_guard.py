import os
import sys
import unittest

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.intent_guard import REJECTION_MESSAGE, classify_domain_message


class IntentGuardTests(unittest.TestCase):
    def test_rejects_irrelevant_question(self):
        result = classify_domain_message("你喜欢什么电影？")

        self.assertFalse(result.allowed)
        self.assertEqual(result.intent, "irrelevant")
        self.assertEqual(result.matched_terms, [])

    def test_allows_profit_question(self):
        result = classify_domain_message("帮我分析一下抖音渠道亏损和广告费问题")

        self.assertTrue(result.allowed)
        self.assertEqual(result.intent, "profit_analysis")
        self.assertIn("亏损", result.matched_terms)

    def test_rejection_message_mentions_supported_scope(self):
        self.assertIn("利润分析", REJECTION_MESSAGE)
        self.assertIn("库存风险", REJECTION_MESSAGE)


if __name__ == "__main__":
    unittest.main()
