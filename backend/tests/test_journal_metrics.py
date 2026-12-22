import sqlite3
import tempfile
import unittest
from pathlib import Path
import database as db


class JournalMetrics(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.old = db.DB_PATH
        db.DB_PATH = str(Path(self.temp.name) / "journal.db")

    def tearDown(self):
        db.DB_PATH = self.old
        self.temp.cleanup()

    def test_legacy_migration(self):
        with sqlite3.connect(db.DB_PATH) as c:
            c.executescript(db.SCHEMA.replace(
                "    stress_score INTEGER CHECK (stress_score BETWEEN 0 AND 100),\n", ""
            ))
            c.execute("INSERT INTO users (id,email,password_hash,created_at) VALUES (1,'test@example.invalid','test','2026-01-01')")
            c.execute("INSERT INTO entries (user_id,date,stress,sleep) VALUES (1,'2026-01-01',3,7.5)")
        db.init_db()
        db.init_db()
        row = db.query_one("SELECT * FROM entries")
        self.assertEqual(row["stress"], 3)
        self.assertIsNone(row["stress_score"])
        self.assertEqual(row["sleep"], 7.5)
        db.execute("UPDATE entries SET stress_score=0")
        self.assertEqual(db.query_one("SELECT stress_score FROM entries")["stress_score"], 0)

    def test_api_scores_sleep_and_partial_updates(self):
        import app
        import auth
        db.init_db()
        db.execute("INSERT INTO users (id,email,password_hash,created_at) VALUES (1,'test@example.invalid','test','2026-01-01')")
        client = app.app.test_client()
        headers = {"Authorization": "Bearer " + auth.make_token(1)}
        path = "/api/entries/2026-01-01"
        def put(data):
            return client.put(path, json=data, headers=headers)
        self.assertEqual(put({"stress":3,"sleep":7.5}).status_code, 200)
        for score in [0,29,30,59,60,79,80,100]:
            r = put({"stress_score":score,"sleep":7+23/60})
            self.assertEqual(r.status_code, 200)
            self.assertEqual(r.json["stress_score"], score)
            self.assertAlmostEqual(r.json["sleep"], 7+23/60)
            self.assertEqual(r.json["stress"], 3)
        for score in [-1,101,2.5,True,"12"]:
            self.assertEqual(put({"stress_score":score}).status_code, 400)
        for sleep in [-1,25,"7.5"]:
            self.assertEqual(put({"sleep":sleep}).status_code, 400)
        r = put({"sex":["test"]})
        self.assertEqual(r.json["stress_score"],100)
        self.assertAlmostEqual(r.json["sleep"],7+23/60)
        r = put({"stress_score":None,"sleep":None})
        self.assertIsNone(r.json["stress_score"])
        self.assertIsNone(r.json["sleep"])


if __name__ == "__main__":
    unittest.main()
