"""Real clips for the game pages (the owner, Jan 1, 2027: clips first, draw the deciding play only when no clip shows it).

  python3 kit/clips.py list 2026-12-31-LAL-NOP
      prints the candidates for one game (data/clips/candidates-<date>.json), or says there are none
  python3 kit/clips.py add 2026-12-31-LAL-NOP --moment URL --star URL [--star-title "..."] --game URL "Title." --coach URL "Title." --highlights YOUTUBE_ID
      checks each link and saves the picks to data/clips/<key>.json (use only the options you need; can be run again)
  python3 kit/clips.py merge
      moves every saved pick into data/links.json. kit/push_site.sh does this; no need to run it by hand.

Checked here: the post is from @NBA or one of the two teams, and was posted between that day's noon and 2 PM ET the next day.
NOT checked here: what the clip shows. That is your call, from the post's own words and the recap's verified play (kit/PROCEDURE.md).
A clip already on a page is never replaced."""
import sys, os, re, json, glob, argparse, datetime as dt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(ROOT, "data", "clips"); LINKS = os.path.join(ROOT, "data", "links.json")
KEY = re.compile(r"^(\d{4}-\d\d-\d\d)-([A-Z]{3})-([A-Z]{3})$")
def load(p, d=None): return json.load(open(p, encoding="utf-8")) if os.path.isfile(p) else ({} if d is None else d)
def save(p, x):
    with open(p, "w", encoding="utf-8") as f: f.write(json.dumps(x, indent=1, ensure_ascii=False))

def accounts():
    m = re.search(r"^X_BY = (\{.*?\})\s*$", open(os.path.join(ROOT, "build.py"), encoding="utf-8").read(), re.M)
    return json.loads(m.group(1))

def check(url, key):
    """A clean link, or an error that says what is wrong."""
    m = re.match(r"^https://(?:x|twitter)\.com/(\w+)/status/(\d{15,20})", url or "")
    if not m: raise ValueError(f"not a link to a post on X: {url}")
    date, a, h = KEY.match(key).groups(); T = load(os.path.join(ROOT, "data", "teams.json")); by = accounts().get(m.group(1).lower())
    ok = {"NBA", T[a]["name"], T[h]["name"]}
    if by not in ok: raise ValueError(f"@{m.group(1)} is not the NBA or one of the two teams ({a}, {h})")
    t = dt.datetime.fromtimestamp(((int(m.group(2)) >> 22) + 1288834974657) / 1000, dt.timezone.utc); d = dt.datetime.fromisoformat(date + "T12:00:00-05:00")
    if not d <= t <= d + dt.timedelta(hours=26): raise ValueError(f"posted {t:%b %d %H:%M} UTC, not the night of this game: {url}")
    return f"https://x.com/{m.group(1)}/status/{m.group(2)}"

def add(a):
    new = {}
    if a.star: new["star"] = {"x": check(a.star, a.key), **({"title": a.star_title} if a.star_title else {})}
    if a.moment: new["moment"] = {"x": check(a.moment, a.key), "tag": "Key Moments"}
    for k in ("game", "coach"):
        v = getattr(a, k)
        if v: new[k] = {"x": check(v[0], a.key), "title": v[1]}
    if a.highlights:
        if not re.match(r"^[\w-]{11}$", a.highlights): raise ValueError(f"not a YouTube id: {a.highlights}")
        new["highlights"] = a.highlights
    if not new: raise ValueError("nothing to add")
    p = os.path.join(D, a.key + ".json"); cur = load(p); cur.update(new)
    seen = [v["x"] for v in cur.values() if isinstance(v, dict)]
    if len(seen) != len(set(seen)): raise ValueError("the same clip is used twice on this page: keep it in one spot")
    save(p, cur); print(f"{a.key}: {', '.join(cur)} saved" + ("; the deciding play has a real clip, so skip make_moment.py" if "moment" in cur else ""))

def merge():
    L = load(LINKS); n = 0
    for p in sorted(glob.glob(os.path.join(D, "*.json"))):
        key = os.path.basename(p)[:-5]
        if not KEY.match(key): continue
        e = L.setdefault(key, {}); used = {v["x"] for v in e.values() if isinstance(v, dict) and v.get("x")}
        for k, v in load(p).items():
            if k in e or (isinstance(v, dict) and v["x"] in used): continue
            e[k] = v; n += 1
        if not e: del L[key]
        os.remove(p)
    if n: save(LINKS, L)
    print(f"{n} clip links added to data/links.json")

def show(key):
    f = os.path.join(D, f"candidates-{KEY.match(key).group(1)}.json")
    if not os.path.isfile(f): print("no candidates file yet: git pull, and if it still isn't there carry on without clips"); return
    c = load(f).get("games", {}).get(key); print(json.dumps(c, indent=1, ensure_ascii=False) if c else f"no candidates for {key}")

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True); sub.add_parser("merge")
    l = sub.add_parser("list"); l.add_argument("key"); s = sub.add_parser("add"); s.add_argument("key")
    for o in ("star", "star-title", "moment", "highlights"): s.add_argument("--" + o)
    for o in ("game", "coach"): s.add_argument("--" + o, nargs=2, metavar=("URL", "TITLE"))
    a = ap.parse_args()
    if a.cmd != "merge" and not KEY.match(a.key): sys.exit(f"bad game key: {a.key}")
    try: merge() if a.cmd == "merge" else show(a.key) if a.cmd == "list" else add(a)
    except ValueError as e: sys.exit(f"NOT SAVED: {e}")
