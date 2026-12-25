import unittest
from pathlib import Path
from skills.offerpilot.scripts.boss_adapter import (
    normalize_card, dedupe_cards, load_dom_snapshot, load_detail_snapshot,
    scan_page, open_details, validate_card, validate_detail, extract_detail_page,
)


class _Locator:
    def __init__(self, text=""):
        self.text = text
    def inner_text(self):
        return self.text
    def count(self):
        return 0


class _SecurityPage:
    url = "https://www.zhipin.com/_security_check"
    def locator(self, selector):
        return _Locator("安全验证")


class _FailedDetail:
    def goto(self, *args, **kwargs):
        raise RuntimeError("fixture load failed")
    def close(self):
        self.closed = True


class _Context:
    def new_page(self):
        return _FailedDetail()


class _PageWithFailedDetail:
    context = _Context()


class _LiveDetailLocator:
    def __init__(self, attrs, text=""):
        self.attrs = attrs
        self.text = text
    def count(self):
        return 1
    def get_attribute(self, name):
        return self.attrs.get(name)
    def inner_text(self):
        return self.text


class _LiveDetailPage:
    def __init__(self):
        self.root = _LiveDetailLocator({
            "data-job-id": "fixture-001",
            "data-person-id": "boss:fixture-recruiter",
            "data-person-name": "虚构招聘人",
            "data-history": "false",
            "data-continued": "false",
            "data-auto-greeting-enabled": "true",
            "data-auto-greeting-confirmed": "true",
            "data-page-status": "ok",
            "data-required": '["每周到岗 5 天"]',
            "data-responsibilities": '["整理反馈"]',
            "data-skills": '["Excel"]',
            "data-duration": "6个月",
        })
    def locator(self, selector):
        return self.root if selector == "[data-offerpilot-detail]" else _Locator("页面正文")


class _CardNode:
    def __init__(self, title, href):
        self.title, self.href = title, href
    def get_attribute(self, name):
        return self.href if name == "href" else None
    def inner_text(self):
        return self.title


class _ListLocator:
    def __init__(self, nodes):
        self.nodes = nodes
    def count(self):
        return len(self.nodes)
    def inner_text(self):
        return " ".join(node.inner_text() for node in self.nodes)
    def nth(self, index):
        return self.nodes[index]


class _ListPage:
    url = "https://www.zhipin.com/web/geek/jobs"
    def __init__(self):
        self.cards = _ListLocator([
            _CardNode("虚构科技 AI 产品实习生", "/job_detail/fixture-001"),
            _CardNode("示例公司 运营实习生", "/job_detail/fixture-002"),
        ])
    def locator(self, selector):
        if selector == "li.job-card-wrapper":
            return self.cards
        return _ListLocator([])

class AdapterTest(unittest.TestCase):
    def test_normalize(self):
        card = normalize_card({"job_id": "abc", "title": "AI 产品", "url": "https://www.zhipin.com/job_detail/abc.html"})
        self.assertEqual(card["job_id"], "boss:abc")

    def test_dedupe(self):
        cards = [normalize_card({"job_id": "a"}), normalize_card({"job_id": "a"}), normalize_card({"job_id": "b"})]
        self.assertEqual([card["job_id"] for card in dedupe_cards(cards)], ["boss:a", "boss:b"])

    def test_recorded_dom_snapshot_is_offline_and_deduplicated(self):
        cards = load_dom_snapshot(Path(__file__).parent / "fixtures" / "boss_job_list.html")
        self.assertEqual([card["job_id"] for card in cards], ["boss:fixture-001", "boss:fixture-002"])
        self.assertEqual(cards[0]["person_hint"], "boss:fixture-recruiter")
        self.assertEqual(cards[1]["status"], "continued")

    def test_detail_snapshot_has_protocol_fields_and_page_signals(self):
        detail = load_detail_snapshot(
            Path(__file__).parent / "fixtures" / "boss_job_detail.html",
            card={"company": "虚构科技", "title": "AI 产品实习生"},
        )
        self.assertEqual(detail["job_id"], "boss:fixture-001")
        self.assertEqual(detail["required"], ["每周到岗 5 天", "持续 6 个月"])
        self.assertEqual(detail["responsibilities"], ["整理用户反馈", "协助需求分析"])
        self.assertEqual(detail["skills"], ["用户研究", "Excel"])
        self.assertEqual(detail["duration"], "6个月")
        self.assertEqual(detail["person_id"], "boss:fixture-recruiter")
        self.assertTrue(detail["auto_greeting_enabled"])
        self.assertTrue(detail["auto_greeting_confirmed"])
        self.assertIn("虚构科技 AI 产品实习生", detail["raw_text"])

    def test_security_page_stops_without_retry(self):
        with self.assertRaises(RuntimeError):
            scan_page(_SecurityPage())

    def test_detail_load_failure_is_recorded_once(self):
        result = open_details(_PageWithFailedDetail(), [{"job_id": "boss:fixture-001", "url": "https://example.invalid/job"}])
        self.assertEqual(len(result), 1)
        self.assertIn("load_failed", result[0])

    def test_detail_contract_reports_unknown_identity_and_history(self):
        issues = validate_detail({
            "job_id": "boss:fixture-003", "required": [],
            "responsibilities": [], "skills": [], "duration": "3个月",
            "raw_text": "虚构岗位", "person_id": "",
            "history": None, "continued": None,
            "auto_greeting_confirmed": None,
        })
        self.assertIn("招聘人身份待核对", issues)
        self.assertIn("历史沟通状态待核对", issues)
        self.assertIn("自动招呼状态待核对", issues)

    def test_card_contract_rejects_unknown_status(self):
        issues = validate_card({"job_id": "boss:1", "status": "sending"})
        self.assertIn("岗位状态不在协议范围内", issues)

    def test_live_detail_path_uses_same_contract_fields(self):
        detail = extract_detail_page(_LiveDetailPage(), {"job_id": "boss:fixture-001", "company": "虚构科技"})
        self.assertEqual(detail["required"], ["每周到岗 5 天"])
        self.assertEqual(detail["person_id"], "boss:fixture-recruiter")
        self.assertEqual(detail["duration"], "6个月")

    def test_live_list_path_extracts_cards_without_opening_details(self):
        cards = scan_page(_ListPage(), limit=10)
        self.assertEqual([item["job_id"] for item in cards], ["boss:fixture-001", "boss:fixture-002"])
        self.assertTrue(all(item["url"].startswith("https://www.zhipin.com/") for item in cards))

if __name__ == "__main__":
    unittest.main()
