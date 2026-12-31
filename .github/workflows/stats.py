import json, os, urllib.request
from datetime import date

USER = os.environ.get("GH_USER", "MuhammadIbrahim2005")
QUERY = """query($u:String!){user(login:$u){
 followers{totalCount}
 repositories(ownerAffiliations:OWNER,privacy:PUBLIC,first:100){totalCount nodes{stargazerCount}}
 contributionsCollection{totalCommitContributions
  contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"""

def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": QUERY, "variables": {"u": USER}}).encode(),
        {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"]})
    res = json.load(urllib.request.urlopen(req))
    if res.get("errors"):
        raise SystemExit(res["errors"])
    return res["data"]["user"]

def text(x, y, s, size=14, fill="#4a6076", extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" {extra}>{s}</text>'

def chart(x, title, total, labels, values):
    out = [text(x, 190, title, 16), text(x + 350, 190, f"Total: {total:,}", 15, "#17191c", 'text-anchor="end"')]
    top = max(values) or 1
    pts = [(x + 8 + i * 334 / (len(values) - 1), 330 - v / top * 105) for i, v in enumerate(values)]
    line = " ".join(f"{a:.1f},{b:.1f}" for a, b in pts)
    out.append(f'<polygon points="{x+8},330 {line} {x+342},330" fill="url(#g)"/>')
    out.append(f'<polyline points="{line}" fill="none" stroke="#333840" stroke-width="1.2"/>')
    for i, (a, b) in enumerate(pts):
        out.append(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="2.5" fill="#fff" stroke="#333840"/>')
        if i % 2 == 0:
            out.append(text(f"{a:.1f}", 352, labels[i], 11, "#8a9bad", 'text-anchor="middle"'))
    return "".join(out)

def render(u):
    cal = u["contributionsCollection"]["contributionCalendar"]
    months = {}
    for w in cal["weeks"]:
        for d in w["contributionDays"]:
            key = d["date"][:7]
            months[key] = months.get(key, 0) + d["contributionCount"]
    keys = sorted(months)[-12:]
    labels = [date.fromisoformat(k + "-01").strftime("%b") for k in keys]
    monthly = [months[k] for k in keys]
    running = [sum(monthly[:i + 1]) for i in range(len(monthly))]
    stats = [("Contributions", cal["totalContributions"]),
             ("Commits", u["contributionsCollection"]["totalCommitContributions"]),
             ("Public repos", u["repositories"]["totalCount"]),
             ("Active months", sum(v > 0 for v in monthly))]
    body = "".join(text(30 + i * 200, 45, n, 15) + text(30 + i * 200, 100, f"{v:,}", 34, "#17191c")
                   for i, (n, v) in enumerate(stats))
    body += text(30, 138, "Figures cover the last 12 months (repos: all time)", 11, "#8a9bad")
    body += chart(30, "Growth", sum(monthly), labels, running)
    body += chart(430, "Monthly activity", sum(monthly), labels, monthly)
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 810 375" width="810" '
            'font-family="Segoe UI,Helvetica,Arial,sans-serif">'
            '<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1">'
            '<stop offset="0" stop-color="#9aa0a8" stop-opacity=".55"/>'
            '<stop offset="1" stop-color="#c9d4e0" stop-opacity=".2"/></linearGradient></defs>'
            f'<rect width="810" height="375" rx="10" fill="#f4f4f5"/>{body}</svg>')

if __name__ == "__main__":
    open("stats.svg", "w").write(render(fetch()))
