"""Build the 2026 Glide tables from weekly_scores_2026.csv + h2h_schedule.csv.

data/season_2026.csv  one row per team: points, place, move vs last week,
                      H2H W-L, streak, form, PF/PA, next opponent.
data/schedule_2026.csv one row per game, weeks after the last rolled week.
data/weeks_2026.csv   one row per team per played week (Home week stepper, Standings side).
data/games_2026.csv   one row per played game (Home week stepper, Head to head side).
Run after every roll, then re-import both into Glide (delete rows, Import).
Written with a UTF-8 BOM: without it Glide reads the arrows and dots as Latin-1.
"""
import csv
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "data")
SHORT = {"Lincoln Hawk": "Boo", "Maverick": "Chris S", "Miwok Indians": "Brandon", "FANTASY KING": "Chris K",
         "SHOW ME THE $$$$": "CJ", "FOTY*": "Dave", "u got pzzzed": "Tone", "Umbertos": "Rob",
         "dontmindme": "Seth", "Mooseknuckle's": "Brian"}


MONO = "font-family:'Share Tech Mono',Menlo,monospace"


def row_html(team, manager, w, l, pts, leader, lead):
    """One standings row for the Home custom collection (Glide Rich Text keeps inline styles).
    Left: team, manager, points back. Right: points + PTS, H2H record colored by result."""
    col = "#4CD37B" if w > l else "#FF5C5C" if w < l else "#C9D1DE"
    back = "leader" if leader else f"{lead - pts} back"
    return (
        '<div style="display:flex;align-items:flex-start">'
        '<div style="flex:1;min-width:0">'
        f'<div style="font-weight:700;font-size:16px;color:#F2F2F0;line-height:1.15;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">{team}</div>'
        f'<div style="font-size:13px;color:#A3A9B3;margin-top:2px">{manager}</div>'
        f'<div style="font-size:12px;margin-top:2px;color:#6B717A;{MONO}">{back}</div></div>'
        '<div style="text-align:right;padding-left:8px">'
        f'<div style="{MONO};color:#FFB454;font-size:22px;line-height:1;text-shadow:0 0 8px rgba(255,180,84,.5)">{pts}'
        '<span style="font-size:9px;color:#6B717A;letter-spacing:.18em;margin-left:5px;text-shadow:none">PTS</span></div>'
        f'<div style="font-size:13px;margin-top:5px;color:{col};{MONO}">H2H {w}-{l}</div></div></div>'
    )


BADGE = "https://sethnobmann.github.io/petalocos-live/img/rk/{}-{}.png"


def h2h_html(team, manager, w, l, streak, pf, pa, pts, leader_w, wins_back):
    """One Head to head row: team, manager, streak / PF / PA on the left; W-L and points on the right."""
    col = "#4CD37B" if w > l else "#FF5C5C" if w < l else "#C9D1DE"
    back = "leader" if leader_w else f"{wins_back} back"
    return (
        '<div style="display:flex;align-items:flex-start">'
        '<div style="flex:1;min-width:0">'
        f'<div style="font-weight:700;font-size:16px;color:#F2F2F0;line-height:1.15;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">{team}</div>'
        f'<div style="font-size:13px;color:#A3A9B3;margin-top:2px">{manager} \u00b7 {streak}</div>'
        f'<div style="font-size:12px;margin-top:2px;color:#6B717A;{MONO}">{back} \u00b7 PF {pf} \u00b7 PA {pa}</div></div>'
        '<div style="text-align:right;padding-left:8px">'
        f'<div style="{MONO};color:{col};font-size:22px;line-height:1">{w}-{l}'
        '<span style="font-size:9px;color:#6B717A;letter-spacing:.18em;margin-left:5px">H2H</span></div>'
        f'<div style="font-size:13px;margin-top:5px;color:#FFB454;{MONO}">{pts} PTS</div></div></div>'
    )


def ordinal(n):
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def week_html(team, manager, pts, result, opp_short, opp_pts, season_pts, place):
    """One row of a week's scores: team, manager, result vs opponent; week points and season line."""
    col = {"W": "#4CD37B", "L": "#FF5C5C"}.get(result, "#C9D1DE")
    return (
        '<div style="display:flex;align-items:flex-start">'
        '<div style="flex:1;min-width:0">'
        f'<div style="font-weight:700;font-size:16px;color:#F2F2F0;line-height:1.15;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">{team}</div>'
        f'<div style="font-size:13px;color:#A3A9B3;margin-top:2px">{manager}</div>'
        f'<div style="font-size:12px;margin-top:2px;color:{col};{MONO}">{result} vs {opp_short} {opp_pts}</div></div>'
        '<div style="text-align:right;padding-left:8px">'
        f'<div style="{MONO};color:#FFB454;font-size:22px;line-height:1;text-shadow:0 0 8px rgba(255,180,84,.5)">{pts}'
        '<span style="font-size:9px;color:#6B717A;letter-spacing:.18em;margin-left:5px;text-shadow:none">PTS</span></div>'
        f'<div style="font-size:12px;margin-top:5px;color:#6B717A;{MONO}">{season_pts} \u00b7 {ordinal(place)}</div></div></div>'
    )


def game_html(away, a_short, a_rec, a_pts, home, h_short, h_rec, h_pts):
    """One game: away line, home line, margin. Winner lit, loser dim."""
    def side(t, short, rec, p, win):
        name_col = "#F2F2F0" if win else "#A3A9B3"
        pts_col = "#4CD37B" if win else "#6B717A"
        return (
            '<div style="display:flex;align-items:center;justify-content:space-between">'
            f'<div style="min-width:0"><div style="font-weight:{700 if win else 600};font-size:15px;color:{name_col};line-height:1.15;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">{t}</div>'
            f'<div style="font-size:12px;color:#A3A9B3">{short} \u00b7 {rec}</div></div>'
            f'<div style="{MONO};color:{pts_col};font-size:22px;padding-left:8px">{p}</div></div>'
        )
    if a_pts == h_pts:
        mar = "tie"
    else:
        mar = f"{a_short if a_pts > h_pts else h_short} by {abs(a_pts - h_pts)}"
    return (
        '<div style="display:flex;flex-direction:column;gap:4px">'
        + side(away, a_short, a_rec, a_pts, a_pts > h_pts)
        + side(home, h_short, h_rec, h_pts, h_pts > a_pts)
        + f'<div style="text-align:right;font-size:10px;color:#6B717A;letter-spacing:.08em;{MONO}">{mar}</div></div>'
    )


def main():
    wk = list(csv.DictReader(open(os.path.join(D, "weekly_scores_2026.csv"), newline="")))
    sched = list(csv.DictReader(open(os.path.join(D, "h2h_schedule.csv"), newline="")))
    mgr = {r["team"]: r["manager"] for r in csv.DictReader(open(os.path.join(D, "managers.csv"), newline=""))}
    pts = {}
    for r in wk:
        pts.setdefault(r["Team Name"], {})[int(r["Week"])] = (int(r["Points"]), int(r["Week Rank"]))
    done = sorted({int(r["Week"]) for r in wk})
    last = done[-1] if done else 0
    res = {t: [] for t in mgr}  # (week, 'W'/'L'/'T', opp, own, theirs)
    for g in sched:
        week = int(g["week"])
        if week > last:
            continue
        h, a = g["home"], g["away"]
        hp, ap = pts[h][week][0], pts[a][week][0]
        hr = "W" if hp > ap else "L" if hp < ap else "T"
        ar = "W" if ap > hp else "L" if ap < hp else "T"
        res[h].append((week, hr, a, hp, ap))
        res[a].append((week, ar, h, ap, hp))
    nxt = {}
    for g in sched:
        if int(g["week"]) == last + 1:
            nxt[g["home"]] = g["away"]
            nxt[g["away"]] = g["home"]
    season = {t: sum(v[0] for v in pts[t].values()) for t in mgr}
    prev = {t: season[t] - pts[t].get(last, (0, 0))[0] for t in mgr}
    order = sorted(mgr, key=lambda t: -season[t])
    prev_order = sorted(mgr, key=lambda t: -prev[t])
    place = {t: i + 1 for i, t in enumerate(order)}
    prev_place = {t: i + 1 for i, t in enumerate(prev_order)}
    lead = season[order[0]]

    def wl(t, upto):
        g = [x for x in res[t] if x[0] <= upto]
        return tuple(sum(1 for x in g if x[1] == k) for k in "WLT")

    def wins(t, upto):  # a tie counts as half a win
        w, _, tie = wl(t, upto)
        return w + tie / 2

    h_key = {t: wins(t, last) * 2 * 10000 + season[t] for t in mgr}
    h_prev_key = {t: wins(t, last - 1) * 2 * 10000 + prev[t] for t in mgr}
    h_order = sorted(mgr, key=lambda t: -h_key[t])
    h_prev_order = sorted(mgr, key=lambda t: -h_prev_key[t])
    h_place = {t: i + 1 for i, t in enumerate(h_order)}
    h_prev_place = {t: i + 1 for i, t in enumerate(h_prev_order)}
    top_w = wins(h_order[0], last)
    rows = []
    for t in order:
        r = sorted(res[t])
        W = sum(1 for x in r if x[1] == "W")
        L = sum(1 for x in r if x[1] == "L")
        T = sum(1 for x in r if x[1] == "T")
        streak = ""
        if r:
            k = r[-1][1]
            n = 0
            for x in reversed(r):
                if x[1] == k:
                    n += 1
                else:
                    break
            streak = f"{k}{n}"
        d = prev_place[t] - place[t]
        move = f"▲{d}" if d > 0 else f"▼{-d}" if d < 0 else "–"
        code = f"u{d}" if d > 0 else f"d{-d}" if d < 0 else "s"
        rec = f"{W}-{L}" + (f"-{T}" if T else "")
        hd = h_prev_place[t] - h_place[t]
        hcode = f"u{hd}" if hd > 0 else f"d{-hd}" if hd < 0 else "s"
        lp, lr = pts[t].get(last, (0, 0))
        rows.append({
            "Season": 2026, "Team Name": t, "Manager": mgr[t], "Short": SHORT[t], "Points": season[t],
            "Place": place[t], "Prev Place": prev_place[t], "Move": move, "Move code": code,
            "Back": season[t] - lead, "Back text": "" if season[t] == lead else f"-{lead - season[t]}",
            "H2H W": W, "H2H L": L, "H2H T": T, "H2H key": int((W + T / 2) * 2 * 10000 + season[t]), "Streak": streak,
            "Form": "".join(x[1] for x in r[-5:]), "PF": season[t], "PA": sum(x[4] for x in r),
            "Last Week": last, "Last Week Pts": lp, "Last Week Rank": lr, "Next Opp": nxt.get(t, ""),
            "Through Week": last, "Record text": rec,
            "Row html": row_html(t, mgr[t], W, L, season[t], season[t] == lead, lead),
            "H2H place": h_place[t], "H2H prev place": h_prev_place[t],
            "H2H badge": BADGE.format(h_place[t], hcode),
            "H2H html": h2h_html(t, mgr[t], W, L, streak, season[t], sum(x[4] for x in r), season[t], W + T / 2 == top_w, f"{top_w - W - T / 2:g}"),
        })
        print(f"{place[t]:2d} {move:3s} {t:18s} {season[t]:4d}  {rec:5s} {streak:3s} next: {nxt.get(t, '')}")
    out = os.path.join(D, "season_2026.csv")
    with open(out, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print("wrote", out)

    recs = {r["Team Name"]: r["Record text"] for r in rows}
    srows = []
    for g in sched:
        week = int(g["week"])
        if week <= last:
            continue
        h, a = g["home"], g["away"]
        srows.append({
            "Week": week, "Week label": f"Week {week}" + (" · this week" if week == last + 1 else ""),
            "Home": h, "Away": a, "Game": f"{a} at {h}",
            "Line": f"{SHORT[a]} {recs[a]} · {SHORT[h]} {recs[h]}",
            "Is next": "true" if week == last + 1 else "false",
        })
    out2 = os.path.join(D, "schedule_2026.csv")
    with open(out2, "w", newline="", encoding="utf-8-sig") as f:
        # after the last regular-season week there are no games left: still write the header
        w = csv.DictWriter(f, fieldnames=list(srows[0].keys()) if srows else
                           ["Week", "Week label", "Home", "Away", "Game", "Line", "Is next"])
        w.writeheader()
        w.writerows(srows)
    print("wrote", out2, len(srows), "games")

    # Week stepper tables: per team per week, and per game, with standings as of that week.
    wrows, grows = [], []
    for week in done:
        cum = {t: sum(p for wk_, (p, _) in pts[t].items() if wk_ <= week) for t in mgr}
        cum_order = sorted(mgr, key=lambda t: -cum[t])
        cum_place = {t: i + 1 for i, t in enumerate(cum_order)}
        rec = {t: wl(t, week) for t in mgr}
        for t in mgr:
            g = next((x for x in res[t] if x[0] == week), None)
            if not g:
                continue
            _, r_, o, own, theirs = g
            p, rank = pts[t][week]
            pr = pts[t].get(week - 1, (0, rank))[1]
            d = pr - rank
            code = f"u{d}" if d > 0 else f"d{-d}" if d < 0 else "s"
            if week == done[0]:
                code = "s"
            wrows.append({
                "Week": week, "Team Name": t, "Manager": mgr[t], "Points": p, "Week Rank": rank,
                "Prev Week Rank": pr, "Badge": BADGE.format(rank, code), "Opp": o, "Opp pts": theirs, "Result": r_,
                "Season pts": cum[t], "Place": cum_place[t], "Sort": week * 100 + rank,
                "Week html": week_html(t, mgr[t], p, r_, SHORT[o], theirs, cum[t], cum_place[t]),
            })
        for g in sched:
            if int(g["week"]) != week:
                continue
            h, a = g["home"], g["away"]
            hp, ap = pts[h][week][0], pts[a][week][0]
            a_rec = f"{rec[a][0]}-{rec[a][1]}"
            h_rec = f"{rec[h][0]}-{rec[h][1]}"
            grows.append({
                "Week": week, "Away": a, "Away pts": ap, "Home": h, "Home pts": hp,
                "Winner": a if ap > hp else h if hp > ap else "", "Margin": abs(ap - hp),
                "Sort": week * 100 + (1000 - max(ap, hp)) / 1000,
                "Game html": game_html(a, SHORT[a], a_rec, ap, h, SHORT[h], h_rec, hp),
            })
    for name, data in (("weeks_2026.csv", wrows), ("games_2026.csv", grows)):
        outp = os.path.join(D, name)
        with open(outp, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=list(data[0].keys()))
            w.writeheader()
            w.writerows(data)
        print("wrote", outp, len(data), "rows")


if __name__ == "__main__":
    main()
