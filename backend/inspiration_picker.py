"""Dobór artykułów: stabilny w obrębie dnia, rotujący wraz z datą."""
from datetime import date
import json
import cycle

PHASE_SYMPTOMS = {
    "period": ("ból brzucha", "ból pleców", "skurcze", "zmęczenie", "krwawienie"),
    "pre_period": ("wzdęcia", "ból piersi", "ból głowy", "pms", "trądzik"),
    "luteal": ("wzdęcia", "sen", "pms", "piersi"),
    "ovulation": ("śluz", "ból jajników", "wydzielina", "owulacja"),
    "follicular": ("cykl", "energia", "śluz"),
}
ALIASES = {"ból głowy": "migren", "ból brzucha": "skurcz", "ból jajników": "miednic", "opuchnięte piersi": "piersi", "mdłości": "nudności", "wrażliwość na światło": "migren"}

def phase_for(day, starts, ends, pred):
    if cycle.day_type_for(day, starts, ends, pred) == "period":
        return "period"
    if pred.get("on_pills") or not pred.get("has_data"):
        return "any"
    if pred.get("fertile_start") and pred["fertile_start"] <= day <= pred["fertile_end"]:
        return "ovulation"
    next_start = pred.get("next_period_start")
    if next_start and 0 <= (date.fromisoformat(next_start) - date.fromisoformat(day)).days <= 5:
        return "pre_period"
    return "follicular" if pred.get("ovulation_date") and day < pred["ovulation_date"] else "luteal"

def select_articles(rows, phase, day, symptoms=None):
    if isinstance(symptoms, str):
        try:
            symptoms = json.loads(symptoms)
        except (ValueError, TypeError):
            symptoms = []
    actual = [s.lower() for s in (symptoms or []) if isinstance(s, str)]
    terms = actual + [ALIASES[s] for s in actual if s in ALIASES]
    likely = PHASE_SYMPTOMS.get(phase, ())
    related_phases = {"pre_period": {"luteal"}, "luteal": {"pre_period"}}.get(phase, set())
    day_no = date.fromisoformat(day).toordinal()
    def text(r):
        return (r["title"] + " " + (r.get("keywords") or "") + " " + r["summary"]).lower()
    def rotate(pool, n, offset=0):
        pool = sorted(pool, key=lambda r: r["id"])
        if not pool:
            return []
        idx = (day_no + offset) % len(pool)
        return (pool[idx:] + pool[:idx])[:n]
    rows = [dict(r) for r in rows]
    picks = []
    def add(pool, n, offset=0):
        ids = {r["id"] for r in picks}
        picks.extend(rotate([r for r in pool if r["id"] not in ids], n, offset))
    if terms:
        add([r for r in rows if any(t in text(r) for t in terms)], 1)
    add([r for r in rows if r["phase"] == phase or r["phase"] in related_phases], max(0, 3-len(picks)))
    if len(picks) < 3 and likely:
        add([r for r in rows if any(t in text(r) for t in likely)], 3-len(picks))
    add([r for r in rows if r["phase"] == "any"], 4-len(picks), 7)
    if len(picks) < 4:
        add(rows, 4-len(picks))
    return picks
