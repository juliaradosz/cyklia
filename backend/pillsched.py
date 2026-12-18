# -*- coding: utf-8 -*-
"""Kotwica harmonogramu tabletek (dzień 1 bieżącego blistra)."""
from datetime import datetime, timedelta

import database as db
import localtime


def _break_days(user):
    v = user.get("pill_break_days")
    return int(v) if v is not None else 7


def pill_anchor(user_id, user, as_of=None):
    """Dzień 1 bieżącego blistra, wyliczany z faktycznie zaznaczonych tabletek.

    Zasady (przechodzimy po wpisach od najstarszego):
    - punkt wyjścia: data startu blistra z profilu (jeśli jest),
    - tabletka zaznaczona w dniu, który wg harmonogramu jest PRZERWĄ, oznacza
      rozpoczęcie nowego blistra wcześniej → nowy blister liczy się od tego dnia,
    - tabletka po dłuższej niż przerwa luce (brak wpisów) też rozpoczyna nowy
      blister (start później niż planowo),
    - tabletka w dniu aktywnym trzyma się harmonogramu (pojedynczy zapomniany
      wpis nic nie przesuwa).
    Dzięki temu okres zawsze wypada kilka dni po ostatniej tabletce z blistra.
    """
    active = int(user.get("pill_cycle_days") or 21)
    brk = _break_days(user)
    total = active + brk
    profile_start = user.get("pill_start_date") or None
    today = as_of or localtime.today().isoformat()

    anchor = None
    if profile_start:
        try:
            anchor = datetime.strptime(profile_start, "%Y-%m-%d").date()
        except ValueError:
            anchor = None

    rows = db.query(
        "SELECT date, kind, schedule_action FROM pill_logs WHERE user_id = ? AND date <= ? ORDER BY date",
        (user_id, today),
    )
    prev = None
    for r in rows:
        try:
            d = datetime.strptime(r["date"], "%Y-%m-%d").date()
        except (TypeError, ValueError):
            continue
        if r["kind"] == "placebo":
            continue
        action = r["schedule_action"]
        if anchor is None:
            anchor = d
        else:
            pos = (d - anchor).days
            if pos < 0:
                # wpis sprzed daty startu z profilu — ignorujemy
                continue
            if action == "restart":
                anchor = d
            elif action == "auto":
                pos_in_pack = pos % total
                pack_start = anchor + timedelta(days=(pos // total) * total)
                if brk and pos_in_pack == active:
                    # Faktyczny dodatkowy dzień aktywny: przesunięcie prognozy o dzień.
                    anchor = pack_start + timedelta(days=1)
                elif brk and pos_in_pack > active:
                    # Faktyczne rozpoczęcie wcześniej w trakcie przerwy.
                    anchor = d
                else:
                    anchor = pack_start
            elif brk == 0:
                anchor = anchor + timedelta(days=(pos // total) * total)
            elif prev is not None and (d - prev).days > brk + 1 and pos % total != 0:
                # dłuższa przerwa niż w schemacie → nowy blister od dziś
                anchor = d
            elif pos % total >= active:
                # tabletka w dniu przerwy → nowy blister zaczęty wcześniej
                anchor = d
            else:
                anchor = anchor + timedelta(days=(pos // total) * total)
        prev = d

    return anchor.isoformat() if anchor else None
