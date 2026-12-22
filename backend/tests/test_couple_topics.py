import unittest
import tempfile
from pathlib import Path
from datetime import date
import couples
import database as db
import localtime


class QuizTests(unittest.TestCase):
    def test_perspective(self):
        day = date(2026, 12, 23)
        for topic in ("home", "memories", "wellbeing", "team-v1"):
            quiz = couples.quiz_for(day, topic)
            a = [0] * len(quiz["questions"])
            b = [1 if q.get("person") else 0 for q in quiz["questions"]]
            self.assertEqual(couples.quiz_summary(quiz, a, b)["percent"], 100)
            self.assertEqual(couples.quiz_summary(quiz, b, a)["percent"], 100)
            for i, q in enumerate(quiz["questions"]):
                if q.get("person"):
                    self.assertFalse(couples.quiz_summary(quiz, a, a)["items"][i]["match"])
        self.assertEqual(len(couples.quiz_catalog()), 18)
        quiz = couples.quiz_for(day, "desire-v1")
        skipped = [q["skip"] for q in quiz["questions"]]
        self.assertTrue(couples.valid_answers(quiz, skipped))
        self.assertIsNone(couples.quiz_summary(quiz, skipped, skipped)["percent"])
        self.assertFalse(couples.valid_answers(quiz, [True] * len(skipped)))

    def test_legacy_question_indices(self):
        from datetime import timedelta
        for offset in range(12):
            quiz = couples.quiz_for(date(2026, 12, 23) + timedelta(days=offset))
            for q in quiz["questions"]:
                self.assertNotIn("skip", q)
            a = [0] * len(quiz["questions"])
            b = [1 if q.get("person") else 0 for q in quiz["questions"]]
            self.assertEqual(couples.quiz_summary(quiz,a,b)["percent"], 100)


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.old = db.DB_PATH
        db.DB_PATH = str(Path(self.temp.name) / "test.sqlite")
        import app
        import auth
        db.init_db()
        db.execute("INSERT INTO users (id,email,password_hash,created_at) VALUES (1,'test@example.invalid','test','2026-01-01')")
        self.client = app.app.test_client()
        self.h = {"Authorization": "Bearer " + auth.make_token(1)}
        self.day = localtime.today_iso()

    def tearDown(self):
        db.DB_PATH = self.old
        self.temp.cleanup()

    def test_endpoints_and_privacy(self):
        c,h = self.client,self.h
        for path in ("/api/health","/api/me","/api/calendar","/api/cycles","/api/entries",
                     "/api/stats","/api/inspirations","/api/articles","/api/couple","/api/partner",
                     "/api/pills","/api/patches","/api/chat/sessions"):
            with self.subTest(path=path):
                self.assertEqual(c.get(path,headers=h).status_code,200)
        r = c.post("/api/partner",json={"show_feel":False,"show_fertile":False},headers=h)
        self.assertEqual(r.status_code,200)
        token = db.query_one("SELECT token FROM partner_shares")["token"]
        public = "/api/p/" + token
        own = "/api/couple/quiz"
        quiz = c.get(own+"?topic=team-v1",headers=h).json
        a = [0] * len(quiz["questions"])
        b = [1 if q.get("person") else 0 for q in quiz["questions"]]
        payload = {"topic":"team-v1","date":self.day,"answers":a}
        self.assertEqual(c.post(own,json={**payload,"date":"2020-01-01"},headers=h).status_code,409)
        self.assertEqual(c.get(own+"?topic=missing",headers=h).status_code,400)
        self.assertIsNone(c.post(own,json=payload,headers=h).json["result"])
        waiting = c.get(public+"/quiz?topic=team-v1").json
        self.assertIsNone(waiting["mine"])
        self.assertIsNone(waiting["result"])
        self.assertTrue(waiting["other_done"])
        result = c.post(public+"/quiz",json={**payload,"answers":b}).json["result"]
        self.assertEqual(result["percent"],100)
        self.assertEqual(c.get(own+"?topic=team-v1",headers=h).json["result"]["percent"],100)
        self.assertIsNone(c.get(own+"?topic=travel",headers=h).json["mine"])
        self.assertEqual(c.put("/api/entries/"+self.day,json={"libido":"Wysokie","bleeding":["Obfite"]},headers=h).status_code,200)
        self.assertEqual(c.put("/api/couple/needs",json={"needs":["closeness","meal","no-touch"]},headers=h).status_code,200)
        view = c.get(public).json
        self.assertNotIn("libido",view)
        self.assertNotIn("fertile",view)
        self.assertNotIn("pills",view)
        self.assertNotIn("feel",view)
        self.assertEqual(view["needs"]["keys"],["closeness","meal","no-touch"])
        self.assertTrue(all(d["type"] not in ("fertile","ovulation") for d in view["week"]))
        c.delete("/api/partner",headers=h)
        self.assertEqual(c.get(public+"/quiz?topic=team-v1").status_code,404)
