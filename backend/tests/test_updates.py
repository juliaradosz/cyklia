import unittest
from unittest.mock import patch
import tempfile
from pathlib import Path
import database as db
import pillsched
import inspiration_picker as ip
from articles_library import ARTICLES
import seed

class Updates(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.old = db.DB_PATH
        db.DB_PATH = str(Path(self.temp.name) / "test.db")
        db.init_db()
    def tearDown(self):
        db.DB_PATH = self.old
        self.temp.cleanup()
    def anchor(self, rows, day="2026-12-18"):
        with patch.object(db, "query", return_value=rows):
            return pillsched.pill_anchor(1, {"pill_start_date":"2026-11-20","pill_cycle_days":21,"pill_break_days":7}, day)
    def test_pill_shift(self):
        def row(day, kind="active", action="auto"):
            return {"date":day,"kind":kind,"schedule_action":action}
        self.assertEqual(self.anchor([row("2026-12-11")]), "2026-11-21")
        self.assertEqual(self.anchor([row("2026-12-17")]), "2026-12-17")
        self.assertEqual(self.anchor([row("2026-12-11","placebo")]), "2026-11-20")
        self.assertEqual(self.anchor([row("2026-12-11",action="restart")]), "2026-12-11")
        self.assertEqual(self.anchor([]), "2026-11-20")
    def test_seed_and_rotation(self):
        self.assertEqual(seed.seed_articles(), 53)
        self.assertEqual(seed.seed_articles(), 53)
        rows = db.query("SELECT * FROM articles")
        a=ip.select_articles(rows,"period","2026-12-18")
        b=ip.select_articles(rows,"period","2026-12-19")
        self.assertEqual(len({r["id"] for r in a}),4)
        self.assertNotEqual(a,b)
        self.assertEqual(a,ip.select_articles(rows,"period","2026-12-18"))
        self.assertTrue(any(r["phase"]=="period" for r in a))
        self.assertEqual(len({a["slug"] for a in ARTICLES}),53)
    def test_actual_phase(self):
        p={"period_length":5,"has_data":True,"ovulation_date":"2026-12-15","fertile_start":"2026-12-10","fertile_end":"2026-12-16","next_period_start":"2026-12-29"}
        self.assertEqual(ip.phase_for("2026-12-04",["2026-12-01"],["2026-12-02"],p),"follicular")
        self.assertEqual(ip.phase_for("2026-12-02",["2026-12-01"],["2026-12-02"],p),"period")
        self.assertEqual(ip.phase_for("2026-12-15",[],[],dict(p,on_pills=True)),"any")
        self.assertEqual(ip.phase_for("2026-12-26",[],[],p),"pre_period")

if __name__ == "__main__":
    unittest.main()
