import unittest

from scripts.board import MARKER, render


def card(n, *labels, **props):
    return dict({"number": n, "state": "open", "title": f"[{n:02d}] 测试",
                 "labels": [{"name": key} for key in labels]}, **props)


def board(*cards):
    return render(cards, 19, "example/project")


class BoardTest(unittest.TestCase):
    def test_scope_and_markup(self):
        text = board(card(19), card(1, pull_request={}), card(2, title="| <img> @name [link](url)"))
        self.assertTrue(text.startswith(MARKER))
        self.assertIn("待整理 (1)", text)
        for unsafe in ("[#19]", "[#1]", "<img>", "@name", "[link]"):
            self.assertNotIn(unsafe, text)

    def test_dependencies(self):
        a = card(2, "flow:ready", body="**前置任务**　#1")
        b = card(3, "flow:doing", issue_dependencies_summary={"blocked_by": 1})
        c = card(4, "flow:review", pending_dependencies=True)
        for blocker in (card(1), card(1, state="closed", state_reason="not_planned")):
            text = board(blocker, a, b, c)
            self.assertIn("待依赖 (3)", text)
            self.assertIn("可领取 (0)", text)
            self.assertEqual(text.count("前置任务未完成"), 3)
        text = board(card(1, state="closed", state_reason="completed"), a)
        self.assertIn("可领取 (1)", text)

    def test_all_predecessors_and_issue_form(self):
        a = card(1, state="closed", state_reason="completed")
        b = card(2, state="closed", state_reason="completed")
        c = card(3, "flow:backlog", body="### 前置任务\r\n\r\n#1、#2\r\n\r\n### 目标\r\n#99")
        self.assertIn("待依赖 (1)", board(a, card(2), c))
        self.assertIn("可领取 (1)", board(a, b, c))

    def test_premature_closure_does_not_release_chain(self):
        middle = card(2, state="closed", state_reason="completed", native_deps=[1])
        tail = card(3, "flow:ready", native_deps=[2])
        self.assertIn("待依赖 (2)", board(card(1), middle, tail))
        self.assertIn("可领取 (0)", board(card(1, state="closed", native_deps=[2]), middle, tail))

    def test_unlimited_and_blocked(self):
        tasks = [card(i, "flow:ready") for i in range(1, 6)]
        text = board(*tasks, card(6, "blocked", "flow:ready"), card(7, "flow:doing", "blocked"),
                     card(8, "flow:review"), card(9, "flow:backlog"))
        self.assertIn("可领取 5** · 在制 2 · 受阻 2", text)
        self.assertIn("待整理 (2)", text)
        self.assertNotIn("⚠️", text)
