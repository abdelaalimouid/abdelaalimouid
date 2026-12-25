"""Draw the stars of a repository over time: assets/stars-{light,dark}.svg, and -small versions for phones.

Usage: GITHUB_TOKEN=... python3 tools/make_stars.py [--history] [--force] [--commit]      (standard library only)
.github/workflows/stars.yml runs it every three hours. assets/stars.json holds the total at the end of each day it
changed: a workflow's token may read the total of another repository, but not when each star was given. The pictures
change when the total does, and at least once a week.
--history rebuilds stars.json from the real dates, which needs the token of the repository's owner.
--force   redraws even if nothing changed.
--commit  saves the files through GitHub's API, which signs the commit.
"""
import base64
import json
import os
import re
import subprocess
import sys
import urllib.request
from datetime import datetime, timedelta, timezone

REPO = "abdelaalimouid/tellgis"
NOTES = {"v1.3.0": "1.3", "v2.0.0": "2.0, renamed tellgis"}      # releases to name on the plot
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")
FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
THEMES = {"light": {"fg": "#1f2328", "muted": "#59636e", "grid": "#d8dee4", "line": "#008a7a", "back": "#ffffff"},
          "dark": {"fg": "#f0f6fc", "muted": "#9198a1", "grid": "#30363d", "line": "#1aa58f", "back": "#0d1117"}}
SIZES = {"": (846, 250), "-small": (400, 250)}
TOP, BOTTOM = 62, 34
FRESH = 7                                                          # days before a redraw with the same count


def when(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def ask(query, **variables):
    body = json.dumps({"query": query, "variables": variables}).encode()
    head = {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "make_stars"}
    answer = json.load(urllib.request.urlopen(urllib.request.Request("https://api.github.com/graphql", body, head), timeout=30))
    if "errors" in answer:
        raise SystemExit(answer["errors"])
    return answer["data"]


def read(path):
    head = {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "make_stars"}
    return json.load(urllib.request.urlopen(urllib.request.Request(f"https://api.github.com/repos/{REPO}{path}", None, head), timeout=30))


def history():
    """[[day, total at the end of it], ...] from the date of every star."""
    owner, name = REPO.split("/")
    total, after = {}, None
    while True:
        r = ask("""query($o:String!,$n:String!,$a:String){repository(owner:$o,name:$n){
                   stargazers(first:100,after:$a,orderBy:{field:STARRED_AT,direction:ASC}){
                   edges{starredAt} pageInfo{hasNextPage endCursor}}}}""", o=owner, n=name, a=after)["repository"]["stargazers"]
        for e in r["edges"]:
            day = e["starredAt"][:10]
            total[day] = total.get(day, max(total.values(), default=0)) + 1
        after = r["pageInfo"]["endCursor"]
        if not r["pageInfo"]["hasNextPage"]:
            return [list(x) for x in total.items()]


def ticks(top):
    step = next(s for s in (5, 10, 20, 25, 50, 100, 200, 250, 500, 1000, 2000, 5000, 10000) if top / s <= 4.5)
    return list(range(0, top + 1, step))


def days(start, end, most):
    """At most this many round dates."""
    span = (end - start).days
    step = next(s for s in (7, 14, 28, 61, 91, 183, 365, 730, 1825) if span / s <= most)
    first = datetime(start.year, start.month, start.day, tzinfo=timezone.utc) + timedelta(days=1)
    if step >= 28:                                                 # month starts
        months = [datetime(y, m, 1, tzinfo=timezone.utc) for y in range(first.year, end.year + 1) for m in range(1, 13)]
        return [d for d in months if first <= d <= end][::max(1, round(step / 30))]
    first += timedelta(days=(7 - first.weekday()) % 7)             # Mondays
    return [first + timedelta(days=i) for i in range(0, max(1, (end - first).days + 1), step)]


def draw(theme, size, start, totals, releases, now):
    c, (W, H) = THEMES[theme], SIZES[size]
    count = totals[-1][1]
    top = max(10, max(n for _, n in totals) * 1.08)
    LEFT, RIGHT = 14 + 8 * len(f"{ticks(int(top))[-1]:,}"), 24 + 14 * len(f"{count:,}")      # room for the numbers
    x = lambda d: LEFT + (W - LEFT - RIGHT) * ((d - start) / (now - start))      # noqa: E731
    y = lambda n: H - BOTTOM - (H - TOP - BOTTOM) * n / top                      # noqa: E731
    text = lambda px, py, s, size, fill, more="": (f'<text x="{px:.1f}" y="{py:.1f}" font-family="{FONT}" '   # noqa: E731
                                                   f'font-size="{size}" fill="{fill}" {more}>{s}</text>')
    out = []
    for n in ticks(int(top)):
        out.append(f'<line x1="{LEFT}" x2="{W - RIGHT}" y1="{y(n):.1f}" y2="{y(n):.1f}" stroke="{c["grid"]}"/>')
        out.append(text(LEFT - 8, y(n) + 4, f"{n:,}", 12, c["muted"], 'text-anchor="end"'))
    year = start.year != now.year
    for d in days(start, now, 4 if size else 6):
        out.append(text(x(d), H - 12, f"{d.day} {d:%b}" + (f" {d:%Y}" if year and d.month == 1 else ""), 12, c["muted"],
                        'text-anchor="middle"'))
    last = -99
    for tag, words in NOTES.items():
        words = words.split(",")[0] if size else words
        if tag in releases:
            px, right = x(releases[tag]), x(releases[tag]) > W * .75
            if px - last < 40:
                continue
            last = px
            out.append(f'<line x1="{px:.1f}" x2="{px:.1f}" y1="{TOP - 8}" y2="{y(0):.1f}" stroke="{c["muted"]}" stroke-opacity=".55"/>')
            out.append(text(px - 6 if right else px + 6, TOP - 2, words, 12, c["muted"], 'text-anchor="end"' if right else ""))
    path = f"M{x(start):.1f} {y(0):.1f}"
    for day, n in totals:
        d = min(now, max(start, when(day + "T12:00:00Z")))
        path += f"H{x(d):.1f}V{y(n):.1f}"
    path += f"H{x(now):.1f}"
    out.append(f'<path d="{path}V{y(0):.1f}Z" fill="{c["line"]}" fill-opacity=".1"/>')
    out.append(f'<path d="{path}" fill="none" stroke="{c["line"]}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>')
    out.append(f'<circle cx="{x(now):.1f}" cy="{y(count):.1f}" r="5" fill="{c["line"]}" stroke="{c["back"]}" stroke-width="2"/>')
    out.append(text(x(now) + 12, y(count) + 7, f"{count:,}", 22, c["fg"], 'font-weight="600"'))
    title = f"{count:,} " + ("stars" if size else "people have starred tellgis") + f" since {start:%B %Y}"
    out.append(text(0, 20, title, 17, c["fg"], 'font-weight="600"'))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
            f'aria-label="{title}." data-stars="{count}" data-day="{now:%Y-%m-%d}">\n  ' + "\n  ".join(out) + "\n</svg>\n")


def outdated(path, count, now):
    try:
        with open(path) as f:
            n, day = re.search(r'data-stars="(\d+)" data-day="([\d-]+)"', f.read()).groups()
    except (OSError, AttributeError):
        return True
    return int(n) != count or (now.date() - datetime.fromisoformat(day).date()).days >= FRESH


def commit(files, message):
    head = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    ask("mutation($i:CreateCommitOnBranchInput!){createCommitOnBranch(input:$i){commit{oid}}}", i={
        "branch": {"repositoryNameWithOwner": os.environ["GITHUB_REPOSITORY"], "branchName": os.environ["GITHUB_REF_NAME"]},
        "message": {"headline": message}, "expectedHeadOid": head,
        "fileChanges": {"additions": [{"path": p, "contents": base64.b64encode(s.encode()).decode()} for p, s in files.items()]}})


if __name__ == "__main__":
    store = os.path.join(OUT, "stars.json")
    now = datetime.now(timezone.utc)
    repo = read("")
    if "--history" in sys.argv:
        totals = history()
    else:
        with open(store) as f:
            totals = json.load(f)
    count = repo["stargazers_count"]
    if totals[-1][1] != count:
        today = f"{now:%Y-%m-%d}"
        totals = [x for x in totals if x[0] != today] + [[today, count]]
    if not outdated(os.path.join(OUT, "stars-light.svg"), count, now) and not {"--force", "--history"} & set(sys.argv):
        raise SystemExit(print(count, "stars, nothing new"))
    releases = {r["tag_name"]: when(r["published_at"]) for r in read("/releases?per_page=100")}
    files = {f"assets/stars{s}-{t}.svg": draw(t, s, when(repo["created_at"]), totals, releases, now) for t in THEMES for s in SIZES}
    files["assets/stars.json"] = "[\n " + ",\n ".join(json.dumps(x) for x in totals) + "\n]\n"
    for name, text in files.items():
        with open(os.path.join(os.path.dirname(OUT), name), "w") as f:
            f.write(text)
    if "--commit" in sys.argv:
        commit(files, f"Star plot: {count} stars")
    print(count, "stars, pictures drawn")
