"""Build the Box & Motion Hoops static site from data/*.json into dist/.
Nov 13 2026 revamp (the owner): white Swish-inspired look, "headline first" game cards (team chips in both team colors),
game pages = scroll story -> the play of the game (our drawing) -> full game highlights and postgame interviews.
Team-color fills only for the visitor's followed teams (site.js). No logos, no nba.com/espn.com links."""
import json, os, re, shutil, datetime
from html import escape as E
from urllib.parse import quote_plus

T = json.load(open("data/teams.json"))
S = json.load(open("data/season.json"))
# hand-picked featured games (game of the week candidates) before nightly write-ups are merged in
FEATURED_KEYS = set(S["featured"])
# nightly text recaps written from each fact-checked reel config (kit/make_writeup.py)
S.setdefault("linescores", {})
if os.path.isdir("data/writeups"):
    for fn in sorted(os.listdir("data/writeups")):
        if fn.endswith(".json"):
            _k = fn[:-5]; _w = json.load(open(f"data/writeups/{fn}"))
            S["featured"].setdefault(_k, _w)
            if _w.get("linescore") and _k not in S["linescores"]: S["linescores"][_k] = _w["linescore"]
O = json.load(open("data/odds.json"))
NEWSLETTER = "https://boxandmotion.beehiiv.com/subscribe"
OUT = "dist"
WEEKDAY = lambda d: datetime.date.fromisoformat(d).strftime("%a, %b %-d")
SHORTDAY = lambda d: datetime.date.fromisoformat(d).strftime("%b %-d")

def ordinal(n): return f"{n}{'th' if 11<=n%100<=13 else {1:'st',2:'nd',3:'rd'}.get(n%10,'th')}"
def rec(c): w, l = S["standings"][c]; return f"{w}–{l}"
def seed(c): return f"{ordinal(S['seeds'][c])} in the {T[c]['conf']}"
def chg(n): return "—" if n == 0 else (f"+{n}%" if n > 0 else f"−{abs(n)}%")
def chgcls(n): return "up" if n > 0 else "down" if n < 0 else "dim"

# ---- games with running records ----
before = {k: list(v) for k, v in S["standings"].items()}
for d, a, sa, h, sh, _ in S["games"]:
    w, l = (a, h) if sa > sh else (h, a); before[w][0] -= 1; before[l][1] -= 1
run = {k: list(v) for k, v in before.items()}
GAMES = []
for d, a, sa, h, sh, ot in S["games"]:
    w, l = (a, h) if sa > sh else (h, a)
    run[w][0] += 1; run[l][1] += 1
    key = f"{d}-{a}-{h}"
    GAMES.append(dict(date=d, away=a, home=h, as_=sa, hs=sh, ot=ot, win=w, lose=l, key=key,
                      slug=f"{d}-{T[a]['slug']}-at-{T[h]['slug']}",
                      rec={a: f"{run[a][0]}–{run[a][1]}", h: f"{run[h][0]}–{run[h][1]}"},
                      featured=key in S["featured"], video=None))
LAST_DATE = max(g["date"] for g in GAMES)
LAST = [g for g in GAMES if g["date"] == LAST_DATE]
_ld = datetime.date.fromisoformat(LAST_DATE)
WEEK_START = (_ld - datetime.timedelta(days=_ld.weekday())).isoformat()
VIDEOS = S.get("videos", {})
def video_id(key):
    # a YouTube id written by the morning recap run (reels/<key>/youtube.txt) or set by hand in season.json
    f = f"reels/{key}/youtube.txt"
    if os.path.isfile(f):
        v = open(f).read().strip()
        if v: return v
    return VIDEOS.get(key) or S["featured"].get(key, {}).get("video")
REELS = {d for d in (os.listdir("reels") if os.path.isdir("reels") else []) if os.path.isfile(f"reels/{d}/index.html")}
for _g in GAMES: _g["video"] = video_id(_g["key"]); _g["reel"] = _g["key"] in REELS

def team_games(c): return [g for g in reversed(GAMES) if c in (g["away"], g["home"])]
def result_for(g, c):
    me, opp = (g["as_"], g["hs"]) if c == g["away"] else (g["hs"], g["as_"])
    o = g["home"] if c == g["away"] else g["away"]
    where = "at" if c == g["away"] else "vs."
    return ("W" if me > opp else "L"), f"{max(me,opp)}–{min(me,opp)}", f"{where} {T[o]['name']}"
def last_line(c):
    g = team_games(c)[0]; r, sc, opp = result_for(g, c); return f"{r} {sc} {opp}"
def next_game(c):
    for day, tm, a, h, *tv in S["upcoming"]:
        if c in (a, h): return f"{day}, {'vs.' if c == h else 'at'} {T[h if c == a else a]['name']}, {tm} ET" + (f" · {tv[0]}" if tv and tv[0] else "")
    return ""
def yt(g):
    day = datetime.date.fromisoformat(g["date"]).strftime("%B %-d %Y")
    q = f"{T[g['away']]['name']} vs {T[g['home']]['name']} highlights {day}"
    return "https://www.youtube.com/@NBA/search?query=" + quote_plus(q)

LINKS = json.load(open("data/links.json")) if os.path.isfile("data/links.json") else {}

def _cfg_for(key):
    p = f"kit/configs/{key[:10]}-{key[11:14]}-at-{key[15:18]}.json"
    return json.load(open(p)) if os.path.isfile(p) else None

def ot_label(g):
    if not g["ot"]: return ""
    c = _cfg_for(g["key"]); m = re.search(r"\b([2-9])OT\b", json.dumps(c)) if c else None
    return f"{m.group(1)}OT" if m else "OT"

def ot_words(g):
    return {"": "", "OT": " in overtime", "2OT": " in double overtime", "3OT": " in triple overtime"}.get(ot_label(g), f" in {ot_label(g)}")

LOGO = '<svg width="28" height="28" viewBox="0 0 100 100" aria-hidden="true"><rect x="9" y="9" width="82" height="82" rx="9" fill="none" stroke="#111214" stroke-width="8"/><path d="M24 24L40 40M40 24L24 40" stroke="#111214" stroke-width="8" stroke-linecap="round"/><path d="M33 50C34 62 42 69 53 69" fill="none" stroke="#FF5A1F" stroke-width="6.5" stroke-linecap="round" stroke-dasharray="0 10.5"/><circle cx="68" cy="68" r="9.5" fill="none" stroke="#FF5A1F" stroke-width="7.5"/></svg>'
FAVICON = "data:image/svg+xml," + quote_plus(LOGO.replace('width="28" height="28" ', '').replace('aria-hidden="true"', 'xmlns="http://www.w3.org/2000/svg"')).replace("+", "%20")
MARK = LOGO.replace('width="28" height="28"', 'width="16" height="16"')

# ---- team colors: both of a team's colors, always (the owner, Nov 13: "Lakers are purple AND gold") ----
_LIGHT = {"#FFFFFF", "#C4CED4", "#B8C4CA", "#A1A1A4", "#EEE1C6", "#C4CED3", "#BEC0C2"}
def c2_of(c):
    """A team's second color for the two-tone dot; very light ones (white, silver, cream) fall back to the dark shade."""
    t = T[c]; return t["dark"] if t["c2"].upper() in _LIGHT else t["c2"]
def dot2(c): return f"background:linear-gradient(135deg,{T[c]['c1']} 55%,{c2_of(c)} 55%)"
def ball(c, px=64, ring="#fff"):
    """The team's two-color basketball: main color and second color split on the diagonal, with seams. No logos."""
    a, b, k = T[c]['c1'], c2_of(c), f"bc{c}{px}"
    return (f'<svg class="tball" width="{px}" height="{px}" viewBox="0 0 100 100" role="img" aria-label="{E(T[c]["name"])} colors">'
            f'<defs><clipPath id="{k}"><circle cx="50" cy="50" r="46"/></clipPath></defs><g clip-path="url(#{k})">'
            f'<rect width="100" height="100" fill="{a}"/><path d="M100 0V100H0Z" fill="{b}"/>'
            f'<g fill="none" stroke="rgba(10,10,12,.55)" stroke-width="3.5"><path d="M50 0V100M0 50H100M17 8Q42 50 17 92M83 8Q58 50 83 92"/></g></g>'
            f'<circle cx="50" cy="50" r="46" fill="none" stroke="{ring}" stroke-width="4"/></svg>')
def grad(c): return f"linear-gradient(90deg,{c2_of(c)} 0 7px,transparent 7px),linear-gradient(120deg,{T[c]['c1']} 0%,{T[c]['dark']} 100%)"
def tchip(c, score, lose=False, name=None):
    return (f'<span class="tchip{" lo" if lose else ""}"><i style="{dot2(c)}"></i>{E(name or T[c]["name"])}'
            + (f' <b>{score}</b>' if score is not None else '') + '</span>')

HDNAV = [("Last night’s games", "last-night/index.html"), ("Your teams", "teams/index.html#yours"), ("Film Room", "learn/index.html"),
         ("Playoff odds", "odds/index.html")]   # header buttons on computers/tablets (owner, Nov 15, nav option B)
HDACT = {"Last Night": "Last night’s games", "Teams": "Your teams", "Your Team": "Your teams", "Learn": "Film Room", "Odds": "Playoff odds"}
# bottom tab bar on phones (owner, Nov 15, option B): Games · Teams · Learn · Odds; About lives in the footer
TABS = [("Games", "Last night’s games", "last-night/index.html", '<path d="M4 6h16M4 12h16M4 18h10"/>'),
        ("Teams", "Your teams", "teams/index.html#yours", '<circle cx="12" cy="12" r="8"/><path d="M4 12h16M12 4c2.5 2.5 2.5 13.5 0 16M12 4c-2.5 2.5-2.5 13.5 0 16"/>'),
        ("Film Room", "Film Room", "learn/index.html", '<path d="M6 6l4 4M10 6l-4 4"/><circle cx="17" cy="17" r="3"/><path d="M9 14c1 3 3 4 5 4" stroke-dasharray="1 2.4"/>'),
        ("Odds", "Playoff odds", "odds/index.html", '<path d="M4 19h16M7 16v-4M12 16V8M17 16v-7"/>')]
def _hhref(R, h): return h if h.startswith("http") else R + h
# ---- Google Search Console (Dec 26): canonical link on every page, sitemap.xml + robots.txt written at the end of the build.
# Paste the content="..." value of Search Console's HTML tag here; it goes on the home page only. Empty = no tag.
SITE = "https://boxandmotion.com/"
GOOGLE_SITE_VERIFICATION = "pSpaVH5s5vvsdlTWMwrEYW_7EDnxhauJLkb3ezE-R7I"
SITEMAP = []  # canonical addresses of every indexable page, filled by page()
def canon_url(path): return SITE + (path[:-len("index.html")] if path.endswith("index.html") else path)

def page(path, title, body, active=None, desc="Every NBA game, more than the box score: the story, the play that decided it, drawn in motion.", band="", canonical=None, index=True):
    depth = path.count("/"); R = "/" if path == "404.html" else "../" * depth
    # canonical: the page's own clean address (trailing slash, no index.html); a page that copies another points at that one
    if path == "404.html": seo = '<meta name="robots" content="noindex">'
    elif not index: seo = '<meta name="robots" content="noindex,follow">'
    else:
        cu = canon_url(canonical or path); seo = f'<link rel="canonical" href="{cu}">'
        if canonical is None: SITEMAP.append(cu)
    if path == "index.html" and GOOGLE_SITE_VERIFICATION:
        seo += f'<meta name="google-site-verification" content="{E(GOOGLE_SITE_VERIFICATION)}">'
    # header buttons on computers and tablets (owner, Nov 15): same pill style as "Get The Sunday Box"
    hdpills = "".join(f'<a class="pill sm{" on" if HDACT.get(active) == n else ""}" href="{_hhref(R, h)}">{n}</a>' for n, h in HDNAV)
    nav = [("Games", "last-night/index.html"), ("Teams", "teams/index.html"), ("Learn", "learn/index.html")]
    active = {"Last Night": "Games", "Your Team": "Teams", "Odds": "Teams"}.get(active, active)
    links = "".join(f'<a href="{R}{h}"{" aria-current=page" if n == active else ""}>{n}</a>' for n, h in nav)
    tabbar = "".join(f'<a class="tab{" on" if HDACT.get(active) == full else ""}" href="{R}{h}"{" aria-current=page" if HDACT.get(active) == full else ""}><svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true">{ic}</svg><span>{n}</span></a>' for n, full, h, ic in TABS)
    html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}">
{seo}
<link rel="icon" href="{FAVICON}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,100..900&family=Albert+Sans:wght@400;600;700&display=swap">
<link rel="stylesheet" href="{R}assets/site.css"></head>
<body data-root="{R}"><div class="pg">
<header class="top"><div class="w hd">
<a class="brand" href="{R}index.html"><span class="mark">{LOGO}</span><span class="word">Box &amp; Motion <span>Hoops</span></span></a>
<nav class="gnav" aria-label="Main">{links}</nav>
<span class="sp"></span>
<nav class="hdpills" aria-label="Sections">{hdpills}</nav>
<a class="sbx" href="{NEWSLETTER}">The Sunday Box</a>
</div></header>
<nav class="tabbar" aria-label="Sections">{tabbar}</nav>
{band}
<main class="w">{body}</main>
<footer class="w foot"><span class="word">Box &amp; Motion <span>Hoops</span></span>
<div class="fl"><a href="{R}last-night/index.html">Last Night</a><a href="{R}teams/index.html#yours">Your Teams</a><a href="{R}learn/index.html">Film Room</a><a href="{R}odds/index.html">Odds</a><a href="{R}teams/index.html">Teams</a><a href="{R}newsletter/index.html">The Sunday Box</a><a href="https://www.youtube.com/@boxandmotion" target="_blank" rel="noopener">YouTube</a><a href="{R}about/index.html">About</a></div>
<div class="legal">Unofficial fan site. Not affiliated with or endorsed by the NBA or any team. Drawings are original, not traced from footage; no logos. Video plays from official uploads only. Updated {S['updated']}.</div></footer>
</div><script src="{R}assets/data.js"></script><script src="{R}assets/site.js"></script></body></html>"""
    full = os.path.join(OUT, path); os.makedirs(os.path.dirname(full) or OUT, exist_ok=True)
    open(full, "w").write(html)
    return R

# the logo's play (X, dotted orange path, orange O) across the top of the Sunday Box band (owner's call, Nov 15)
CLOSER_PLAY = ('<svg class="play" viewBox="0 0 600 60" aria-hidden="true">'
               '<path d="M8 8L36 36M36 8L8 36" stroke="#111214" stroke-width="7" stroke-linecap="round"/>'
               '<path d="M60 22C150 22 170 46 260 46S420 22 540 30" fill="none" stroke="#FF5A1F" stroke-width="6" stroke-linecap="round" stroke-dasharray="0 14"/>'
               '<circle cx="568" cy="30" r="15" fill="none" stroke="#FF5A1F" stroke-width="7"/></svg>')
# ---- Sources toggle (the owner, Nov 17: "I like this sources toggle at the bottom, add this ongoing"): one closed "+ Sources" bar at the
# bottom of every page that has numbers. items = [[label, url, used_for]] (url and used_for may be empty); paras = plain paragraphs
# (older game recaps, whose sources are written into the config's notes with no links).
def sources_toggle(items=None, paras=None, sub="where every number comes from", note=""):
    items = [list(i) + ["", ""][: 3 - len(i)] for i in (items or [])]; paras = [p for p in (paras or []) if p.strip()]
    if not items and not paras: return ""
    lis = "".join('<li>' + (f'<a href="{E(u)}" target="_blank" rel="noopener">{E(l)}</a>' if u else f'<b>{E(l)}</b>')
                  + (f'<span class="dim">Used for: {E(w)}</span>' if w else '') + '</li>' for l, u, w in items)
    head = f'{len(items)} source{"" if len(items) == 1 else "s"} · {sub}' if items else sub[:1].upper() + sub[1:]
    body = (f'<ol>{lis}</ol>' if lis else '') + "".join(f'<p class="srcp">{E(p)}</p>' for p in paras) + (f'<p class="dim wc-foot">{E(note)}</p>' if note else '')
    return (f'<section class="wc-src"><details><summary><span>Sources</span><span class="dim">{E(head)}</span></summary>{body}</details></section>')

def closer(R):
    return (f'<section class="closer logo">{CLOSER_PLAY}<div><h2 class="h2">The week, in one <em>box.</em></h2><p>The Sunday Box: the games that mattered and the plays behind them. Free, every Sunday.</p></div>'
            f'<a class="pill wht" href="{NEWSLETTER}">Get The Sunday Box →</a></section>')

# ---- story score: which game leads the night ----
def story_score(g):
    """Facts the recap already verified, never guessed (Nov 13).
    Close finish (<=3 or OT +3, 4-6 +2), comeback (winner down 15+ +3, 10-14 +2), big night (40+ or a triple-double +2,
    50+ +3), upset (winner's record clearly worse: 3+ fewer net wins +2), milestone in the verified headline (streak,
    season/career high +1). Ties: the game that got a YouTube Short, then the closer finish."""
    margin = abs(g["as_"] - g["hs"]); pts = 3 if (margin <= 3 or g["ot"]) else 2 if margin <= 6 else 0
    c = _cfg_for(g["key"]); D = c["D"] if c else ""
    def num(k):
        m = re.search(rf"\b{k}: *(\d+)", D); return int(m.group(1)) if m else 0
    if c:
        deficit = num("leadThem") if c.get("team") == g["win"] else num("leadUs")
        pts += 3 if deficit >= 15 else 2 if deficit >= 10 else 0
        stats = {k: int(v) for k, v in re.findall(r"\['(Points|Rebounds|Assists|Steals|Blocks)', (\d+)", D)}
        sp = stats.get("Points", 0); tens = sum(1 for v in stats.values() if v >= 10)
        pts += 3 if sp >= 50 else 2 if (sp >= 40 or tens >= 3) else 0
    def net(t):
        w, l = (int(x) for x in re.split(r"[-–]", g["rec"][t])); return w - l
    if net(g["win"]) <= net(g["lose"]) - 3: pts += 2
    head = ((S["featured"].get(g["key"]) or {}).get("headline") or "").lower()
    if any(w in head for w in ("straight", "streak", "season-high", "season high", "career-high", "career high")): pts += 1
    return (pts, 1 if g["video"] else 0, -margin)

# ---- game card: headline first (the owner's pick, Nov 13) ----
def headline(g):
    f = S["featured"].get(g["key"])
    if f and f.get("headline"): return f["headline"].rstrip(".")
    ws, lsc = max(g["as_"], g["hs"]), min(g["as_"], g["hs"])
    return f"{T[g['win']]['name']} beat the {T[g['lose']]['name']} {ws}–{lsc}{ot_words(g)}"
def meta(g): return f"Final{' · ' + ot_label(g) if g['ot'] else ''} · {WEEKDAY(g['date'])} · {T[g['home']]['city']}"

def hf_card(g, R, big=False, top=False, extra_attr=""):
    w, l = g["win"], g["lose"]
    ws, lsc = (g["as_"], g["hs"]) if w == g["away"] else (g["hs"], g["as_"])
    href = f"{R}games/{g['slug']}/index.html"
    split = ""
    if big:
        f = S["featured"].get(g["key"]) or {}
        bits = []
        if f.get("top"):
            n, tm, note, p = f["top"][0]; bits.append(f"<span><b>{E(n)} {p}</b> · {E(note)}</span>")
        if f.get("battle"):
            k, v1, v2 = f["battle"][0]; la, lb = f.get("battle_labels", ["", ""])
            bits.append(f"<span><b>{E(k)}</b> {E(la)} {v1}, {E(lb)} {v2}</span>")
        if bits: split = f'<div class="hfsplit">{"".join(bits)}</div>'
    flags = (f'<span class="flag top-flag">Top game</span>' if top else '') + '<span class="flag mine">★ Your team</span>'
    return (f'<a class="hf{" hfbig" if big else ""}" href="{href}" data-teams="{g["away"]} {g["home"]}" data-key="{g["key"]}"{extra_attr}>'
            f'<div class="hftop">{tchip(w, ws)}{tchip(l, lsc, lose=True)}{flags}</div>'
            f'<div class="hfh">{E(headline(g))}</div>{split}<div class="hfmeta">{E(meta(g))}</div></a>')

def ranked(games): return sorted(games, key=story_score, reverse=True)

def games_block(games, R, show_top=True, three=False):
    """A night's games, best story first; site.js moves a visitor's followed teams to the front and labels them."""
    gs = ranked(games)
    if os.environ.get("BM_DEBUG"): print([(g["key"], story_score(g)) for g in gs])
    cards = "".join(hf_card(g, R, top=(show_top and i == 0)) for i, g in enumerate(gs))
    return f'<div class="hfgrid{" three" if three else ""}" data-games>{cards}</div>'

def star_btn(c, label="Follow"):
    return f'<button type="button" class="pill sm star" data-team="{c}" aria-pressed="false">★ <span class="lbl">{label}</span></button>'

# ---- Learn: deep dives (coach's boards, signature moves, X's and O's, trend boards, scouting reports) ----
DD = json.load(open("data/deepdives.json")) if os.path.isfile("data/deepdives.json") else {"boards": []}
BOARDS = []
for b in DD["boards"]:
    cfg = json.load(open(b["config"]))
    BOARDS.append(dict(b, **{k: cfg[k] for k in ("team", "coach", "title", "situation", "beats", "sources", "final", "game")}))
BOARDS.sort(key=lambda b: b["published"], reverse=True)
COACH_PAGES = {}   # team code -> (coach name, page path, latest board)
for b in BOARDS:
    COACH_PAGES.setdefault(b["team"], (b["coach"], f'coaches/{b["coach_slug"]}/index.html', b))
COACH_PAGES.setdefault("LAL", ("JJ Redick", "coaches/jj-redick/index.html", None))
MOVES = []
for m in DD.get("moves", []):
    cfg = json.load(open(m["config"]))
    MOVES.append(dict(m, steps=cfg.get("steps", []), number=cfg.get("number", "")))
MOVES.sort(key=lambda m: m["published"], reverse=True)
XO = []
for x in DD.get("xo", []):
    cfg = json.load(open(x["config"]))
    XO.append(dict(x, title=cfg["title"], sub=cfg["situation"], beats=cfg["beats"]))
XO.sort(key=lambda x: x["published"], reverse=True)
TRENDS = sorted(DD.get("trends", []), key=lambda x: x["published"], reverse=True)
PLAYERS = []
if os.path.isdir("data/players"):
    for fn in sorted(os.listdir("data/players")):
        if fn.endswith(".json"): PLAYERS.append(json.load(open(f"data/players/{fn}")))
PLAYERS.sort(key=lambda x: x["published"], reverse=True)
WHY = []   # "What changed" pieces (owner, Nov 17): why a team is playing well or badly, told through the coach's decisions
if os.path.isdir("data/whatchanged"):
    for fn in sorted(os.listdir("data/whatchanged")):
        if fn.endswith(".json"): WHY.append(json.load(open(f"data/whatchanged/{fn}")))
WHY.sort(key=lambda x: x["published"], reverse=True)
ONOFF = []   # "With him / without him" (Dec 30): one star, 100 shots by zone, what moves when he leaves the floor (kit/make_onoff.py)
if os.path.isdir("data/onoff"):
    for fn in sorted(os.listdir("data/onoff")):
        if fn.endswith(".json"): ONOFF.append(json.load(open(f"data/onoff/{fn}")))
ONOFF.sort(key=lambda x: x["published"], reverse=True)

def _thumb(anim):
    j = os.path.splitext(anim)[0] + ".jpg"
    for d in ("learn-v", "learn"):   # tall 9:16 covers first (kit/learn_posters.js, Nov 15), else the old 2:1 ones
        if os.path.isfile(f"src/posters/{d}/{j}"): return f"posters/{d}/{j}"
    return None
# (published, kind, title, meta line, href, thumbnail)
LEARN = ([("2026-11-07", "report", "Luka Dončić: 40 a night", "Scouting report · Lakers", "players/luka-doncic/index.html", _thumb("luka-stepback.html")),
          ("2026-11-07", "board", "JJ Redick: how they closed at Utah", "Coach's board · Lakers", "coaches/jj-redick/index.html", _thumb("lakers-utah-close.html"))]
         + [(b["published"], "board", f'{b["coach"]}: {b["title"]}', f"Coach's board · {T[b['team']]['name']}", f'coaches/{b["coach_slug"]}/index.html', _thumb(b["anim"])) for b in BOARDS]
         + [(m["published"], "move", m["title"], f"Signature move · {m['player']}", f'moves/{m["slug"]}/index.html', _thumb(m["anim"])) for m in MOVES]
         + [(x["published"], "xo", x["title"], "X's & O's · the playbook", f'xo/{x["slug"]}/index.html', _thumb(x["anim"])) for x in XO]
         + [(P["published"], "report", P["name"], f"Scouting report · {T[P['team']]['name']}", f'players/{P["slug"]}/index.html', _thumb(P["move"]["anim"])) for P in PLAYERS]
         + [(x["published"], "trend", x["title"], f"Trend board · {T[x['team']]['name']}", f'trends/{x["slug"]}/index.html', _thumb(x["anim"])) for x in TRENDS]
         + [(x["published"], "why", x["title"], f"What changed · {T[x['team']]['name']}", f'changed/{x["slug"]}/index.html', _thumb(x["anim"]) if x.get("anim") else None) for x in WHY]
         + [(x["published"], "onoff", x["title"], f"With / without · {T[x['team']]['name']}", f'without/{x["slug"]}/index.html', _thumb(x["anim"])) for x in ONOFF])
LEARN.sort(key=lambda x: x[0], reverse=True)
KINDS = [("all", "All"), ("onoff", "With / without"), ("move", "Moves"), ("xo", "X’s & O’s"), ("board", "Coach’s board"), ("trend", "Trends"), ("why", "What changed"), ("report", "Scouting reports")]
# the library as a feed on home (owner, Nov 15): each piece is its own section with its animation playing (?short=1 = the vertical cut)
FEED_INFO = {}   # href -> (anim file, one line)
for m in MOVES: FEED_INFO[f'moves/{m["slug"]}/index.html'] = (m["anim"], m.get("dek", ""))
for x in XO: FEED_INFO[f'xo/{x["slug"]}/index.html'] = (x["anim"], x.get("dek", ""))
for x in TRENDS: FEED_INFO[f'trends/{x["slug"]}/index.html'] = (x["anim"], x.get("dek", "") or "One team, one question, one reason.")
for b in BOARDS: FEED_INFO.setdefault(f'coaches/{b["coach_slug"]}/index.html', (b["anim"], b.get("dek", "")))
for P in PLAYERS: FEED_INFO[f'players/{P["slug"]}/index.html'] = (P["move"]["anim"], P.get("dek", ""))
for x in WHY:
    if x.get("anim"): FEED_INFO[f'changed/{x["slug"]}/index.html'] = (x["anim"], x.get("dek", ""))
for x in ONOFF: FEED_INFO[f'without/{x["slug"]}/index.html'] = (x["anim"], x.get("dek", ""))
FEED_INFO.setdefault("players/luka-doncic/index.html", ("luka-stepback.html", "40 a night, and the step-back three that gets him there."))
KIND_WORD = {"onoff": "Take him off", "move": "Watch the move", "xo": "Break down the play", "board": "See the play", "trend": "See the answer", "why": "See what changed", "report": "Read the report"}
def feed_item(R, item):
    pub, kind, title, sub, href, img = item
    anim, dek = FEED_INFO.get(href, (None, ""))
    if not anim: return ""
    return (f'<article class="feed-item"><a class="feed-vid" href="{R}{href}" aria-label="{E(title)}">'
            f'<iframe data-lazy="{R}anim/{anim}?short=1&embed=1" title="{E(title)}" tabindex="-1" loading="lazy"></iframe></a>'
            f'<div class="feed-tx"><p class="k">{E(sub)}</p><h3 class="h2">{E(title)}</h3>' + (f'<p class="lead">{E(dek)}</p>' if dek else "")
            + f'<a class="pill sm" href="{R}{href}">{KIND_WORD.get(kind, "Open")} →</a></div></article>')

def learn_card(R, item):
    pub, kind, title, sub, href, img = item
    pic = f'<img src="{R}{img}" alt="" loading="lazy">' if img else '<span class="noimg"></span>'
    return f'<a class="lc" href="{R}{href}" data-kind="{kind}">{pic}<div class="tx"><b>{E(title)}</b><span>{E(sub)}</span></div></a>'

def anim_frame(R, file, label, music=None):
    """An animation page in an iframe that sizes itself (the page posts its height); optional 'Play with sound'."""
    btn = (f'<button type="button" class="pill sm snd" data-snd="{R}{music}" style="align-self:flex-start">▶ Play with sound</button>' if music else '')
    return (f'<div class="anim-wrap" style="display:flex;flex-direction:column;gap:10px">'
            f'<iframe class="anim" src="{R}anim/{file}?embed=1" title="{E(label)}" loading="lazy" style="width:100%;border:0;display:block;height:560px"></iframe>'
            f'{btn}</div>')
YT_SUB = "https://www.youtube.com/@boxandmotion?sub_confirmation=1"
def sub_btn(cls="pill sm"): return f'<a class="{cls} ytsub" href="{YT_SUB}" target="_blank" rel="noopener">Subscribe</a>'
def short_btn(v): return (f'<span class="ytpair"><a class="pill or" href="https://youtube.com/shorts/{v}" target="_blank" rel="noopener">▶ Watch on YouTube</a>{sub_btn("pill")}</span>' if v else "")
def learn_crumbs(R, *rest): return f'<nav aria-label="Breadcrumb" class="crumbs"><a href="{R}learn/index.html">Film Room</a>' + "".join(f"<span>/</span>{x}" for x in rest) + '</nav>'

# ---- output dir, copied media, client data ----
shutil.rmtree(OUT, ignore_errors=True)  # start clean so removed pages disappear
if os.path.isdir("reels"): shutil.copytree("reels", f"{OUT}/reels")
if os.path.isdir("src/anim"): shutil.copytree("src/anim", f"{OUT}/anim")
if os.path.isdir("src/posters"): shutil.copytree("src/posters", f"{OUT}/posters")
if os.path.isdir("src/audio"): shutil.copytree("src/audio", f"{OUT}/audio")
os.makedirs(f"{OUT}/assets", exist_ok=True)

# "The play of the game" for games without a Short (the owner, Nov 13): the reel loops just its play scene with ?clip=play.
# window.__bmRestart() replays the clip in place, so the story cards never reload the frame (a reload blinks; Nov 14).
CLIP_OK = set()
PLAY_HEAD = {}   # reel key -> (The moment's headline, its line), shown as page text in the story
FLOW_HEAD = {}   # reel key -> (Game of runs headline, its line), shown as page text in the story
for key in REELS:
    p = f"{OUT}/reels/{key}/index.html"; src = open(p).read()
    a1 = "let t = still ? TOTAL : 0, playing = !still, last = null, shownScene = -1;"
    a2 = "t = Math.max(0, Math.min(TOTAL, t));"
    if a1 in src and a2 in src and "id: 'play'" in src:
        src = src.replace(a1, a1 + " const _cm = location.search.match(/[?&]clip=([a-z]+)/), HOLD = /[?&]hold=1/.test(location.search); const CLIP = _cm ? SCENES.find((s) => s.id === _cm[1]) : null; if (CLIP) { t = CLIP.t0; playing = true; } window.__bmRestart = function () { if (!CLIP) return; t = CLIP.t0; playing = true; last = null; jumped(); sync(); };", 1)
        src = src.replace(a2, a2 + " if (CLIP && t < CLIP.t0) { t = CLIP.t0; jumped(); } if (CLIP && t >= CLIP.t1 - (HOLD ? 0.35 : 0)) { if (HOLD) { t = CLIP.t1 - 0.35; playing = false; } else { t = CLIP.t0; jumped(); } }", 1)
        src = src.replace('<script>if (/[?&]embed=1/.test(location.search)) document.documentElement.classList.add("embed");</script>',
                          '<script>if (/[?&]embed=1/.test(location.search)) document.documentElement.classList.add("embed");if (/[?&]clip=/.test(location.search)) document.documentElement.classList.add("clip");</script>'
                          '<style>html.clip .transport,html.clip .chips{display:none!important}</style>'
                          # White-card mode for the story cards (the owner, Nov 13): ?light=1&c=<fill hex>&ct=<text hex>
                          '<script>(function(){var q=location.search;if(!/[?&]light=1/.test(q))return;var r=document.documentElement;r.classList.add("light");'
                          'var c=q.match(/[?&]c=([0-9a-fA-F]{6})/),ct=q.match(/[?&]ct=([0-9a-fA-F]{6})/);'
                          'if(c)r.style.setProperty("--blue","#"+c[1]);if(ct)r.style.setProperty("--blue-text","#"+ct[1]);'
                          'var sw=q.match(/[?&]sw=([a-z]+)\\.([a-z]+)/);if(sw)document.addEventListener("DOMContentLoaded",function(){var v=document.getElementById("reel"),a=" in "+sw[1],b=" in "+sw[2],'
                          'fix=function(){v.querySelectorAll("text,tspan").forEach(function(n){if(!n.children.length&&n.textContent.indexOf(a)>=0)n.textContent=n.textContent.split(a).join(b);});};'
                          'new MutationObserver(fix).observe(v,{childList:true,subtree:true});fix();});})();</script>'
                          '<style>html.light{--navy:#ffffff;--navy-mid:#f1f3f7;--navy-lift:#ffffff;--ink:#0b1a38;--muted:#5d6678;--silver:#8d95a3;'
                          '--red-text:#c2410c;--hairline:rgba(11,26,56,.14);--track:rgba(11,26,56,.08);color-scheme:light}'
                          'html.light .stage{background:#fff!important}html.light body{background:#fff}</style>', 1)
        # story mode (?bare=1, the owner, Nov 14): the scroll-down game story shows scenes without their scoreline header and court
        # lines, in the site's Archivo; Game of runs headlines start with the team ("Clippers up 13 at the half").
        b1 = "built.court.style.opacity = lerp(0.2, 0.06, clamp((t - 3.4) / 0.8));"
        b2 = "built.header.style.opacity = prog(t, SCENES[1].t0, 0.6);"
        if b1 in src and b2 in src:
            src = src.replace("window.__bmRestart = function () {", "const BARE = /[?&]bare=1/.test(location.search); window.__bmRestart = function () {", 1)
            src = src.replace(b1, "built.court.style.opacity = BARE ? 0 : lerp(0.2, 0.06, clamp((t - 3.4) / 0.8));", 1)
            src = src.replace(b2, "built.header.style.opacity = BARE ? 0 : prog(t, SCENES[1].t0, 0.6);", 1)
            # Final score in the winner's color in the story (owner, Nov 15): the winner's number and name, not ink
            src = src.replace("const us = T(g, cx - gap, base, '0', 'd', size, 'end');",
                              "const us = T(g, cx - gap, base, '0', /[?&]bare=1/.test(location.search) ? 'd g' : 'd', size, 'end');", 1)
            src = src.replace("T(labels, cx - gap, base + fs.b * 1.5, D.usName, 'b w', fs.b, 'end');",
                              "const _un = T(labels, cx - gap, base + fs.b * 1.5, D.usName, 'b w', fs.b, 'end'); if (/[?&]bare=1/.test(location.search)) _un.style.fill = 'var(--blue-text)';", 1)
            src = src.replace("family=Albert+Sans:wght@400;500;600&family=Fraunces", "family=Albert+Sans:wght@400;500;600&family=Archivo:wght@400;500&family=Fraunces", 1)
            src = src.replace('<script>if (/[?&]embed=1/.test(location.search))',
                              '<script>if (/[?&]bare=1/.test(location.search)) document.documentElement.classList.add("bare");</script>'
                              '<style>html.bare{--font-display:\'Archivo\',system-ui,sans-serif}html.bare .d{letter-spacing:-.03em;font-weight:500}</style>'
                              '<script>if (/[?&]embed=1/.test(location.search))', 1)
        mn = re.search(r"usName: '([^']+)'", src); fl = src.find("function sceneFlow(")
        if mn and fl >= 0:
            mh = re.compile(r"heading\(L, g, P \? \['([^']*)'(.*?)\] : \['([^']*)'").search(src, fl)
            VERB = r"^(Up|Down|Led|Trailed|Won|Lost|Tied|Never|Ahead|Behind|Held|Built|Blew|Pulled|Closed|Opened|Scored|Outscored|Answered|Rallied|Survived|Took|Trailing|Leading)\b"
            if mh and mh.start() - fl < 400 and re.match(VERB, mh.group(1)):
                nm = mn.group(1); pre = lambda t: t if t.startswith(nm) or not re.match(VERB, t) else nm + " " + t[0].lower() + t[1:]
                src = src[:mh.start()] + f"heading(L, g, P ? ['{pre(mh.group(1))}'{mh.group(2)}] : ['{pre(mh.group(3))}'" + src[mh.end():]
        # Game of runs headline as page text in the story (owner, Nov 15: it was smaller than the other parts' headlines):
        # the reel skips drawing it when bare=1, and flow_story prints the same words as the part's h3 and line.
        fl = src.find("function sceneFlow(")
        if fl >= 0 and "const heading = (L, g, lines) => {" in src:
            end = src.find("\n  function ", fl + 10)
            body = src[fl:end if end > 0 else len(src)]
            jsl = lambda t: [x.replace("\\'", "'") for x in re.findall(r"'((?:[^'\\]|\\.)*)'", t)]
            mh = re.search(r"heading\(L, g, P \? \[(.*?)\] :", body); ms = re.search(r"subline\(L, g, head\.y, P \? \[(.*?)\] :", body)
            if mh and ms and jsl(mh.group(1)):
                FLOW_HEAD[key] = (" ".join(jsl(mh.group(1))), " ".join(jsl(ms.group(1))))
                body2 = body.replace("heading(L, g,", "_hdB(L, g,", 1).replace("subline(L, g, head.y,", "_sbB(L, g, head.y,", 1)
                src = src[:fl] + body2 + src[fl + len(body):]
                src = src.replace("  const subline = (L, g, y, lines) => {",
                                  "  const _BARE = /[?&]bare=1/.test(location.search);\n"
                                  "  const _hdB = (L, g, l) => _BARE ? {nodes: [], y: L.M - L.fs.s * 1.35} : heading(L, g, l);\n"
                                  "  const _sbB = (L, g, y, l) => _BARE ? y : subline(L, g, y, l);\n"
                                  "  const subline = (L, g, y, lines) => {", 1)
        # Game of runs legend on wide screens: "Biggest lead" sat at a fixed spot and ran into long names ("Timberwolves"); measure and right-align
        src = re.sub(r"(    const leads = T\(g, P \? M : lx \+ 350, [^\n]*\n)",
                     lambda m: m.group(1) + "    if (!P) { const _tl = legend.lastChild.getComputedTextLength(), _ll = leads.getComputedTextLength(), _x0 = W - M - (172 + _tl + 36 + _ll); legend.setAttribute('transform', `translate(${_x0 - lx},0)`); leads.setAttribute('x', _x0 + 172 + _tl + 36); }\n", src, count=1)
        # bigger text in the game story (owner, Nov 15: "Bulls improve to 3-9" and The moment's text were too small on phones):
        # only the final score scene and the play scene, only when bare=1 (the chart labels stay as they are)
        big = ("const {W, H, M, P} = L; const fs = /[?&]bare=1/.test(location.search) ? "
               "Object.assign({}, L.fs, {s: L.fs.s * 1.45, b: L.fs.b * 1.4, h: L.fs.h * 1.25}) : L.fs;")
        for fn in ("function sceneFinal(L, g) {\n    ", "function scenePlay(L, g, defs) {\n    "):
            src = src.replace(fn + "const {W, H, M, fs, P} = L;", fn + big, 1)
        # The moment's caption under the play: with the bigger story text a long line ran off phones (owner, Nov 21:
        # "Grimes' step-back three. Lakers by 3." cut off). In story mode each caption line shrinks to fit the width,
        # again once the web font has loaded.
        pi0 = src.find("function scenePlay(")
        if pi0 >= 0 and "const caption = S('g', {}, g);" in src[pi0:pi0 + 9000]:
            sl = src.find("    const slowmo = T(g,", pi0)
            if sl > 0:
                src = src[:sl] + ("    if (/[?&]bare=1/.test(location.search)) { const _fitCap = () => [...caption.childNodes].forEach((n) => { "
                                  "n.style.fontSize = n._size + 'px'; fitAll([n], W - M - (+n.getAttribute('x') || M)); }); _fitCap(); "
                                  "if (document.fonts) document.fonts.ready.then(_fitCap); }\n") + src[sl:]
        src = src.replace("    const qClock = T(board, bx + 306, by + 76, '', 'd', 46, 'end');",
                          "    const qClock = T(board, bx + 306, by + 76, '', 'd', 46, 'end');\n    if (/[?&]bare=1/.test(location.search)) { const _bw = S('g', {transform: `translate(${bx} ${by}) scale(1.35) translate(${-bx} ${-by})`}, board); [...board.childNodes].filter((n) => n !== _bw).forEach((n) => _bw.appendChild(n)); }", 1)
        # The moment's headline as page text, like the other parts (owner, Nov 15): the play scene skips its own
        # kicker/headline/line when bare=1 and moves the clock box up; flow_story prints the headline and line
        pi = src.find("function scenePlay(")
        if pi >= 0:
            pb = src[pi:pi + 4000]
            jsl = lambda t: t.replace("\\'", "'")
            mh = re.search(r"const head = fitAll\(\[T\(g, M, L\.top \+ fs\.h \* 1\.1, '((?:[^'\\]|\\.)*)', 'd', fs\.h\)\]", pb)
            ms = re.search(r"const sub = T\(g, M, L\.top \+ fs\.h \* 1\.1 \+ fs\.s \* 1\.5, P \? '((?:[^'\\]|\\.)*)' :[^\n]*\n", pb)
            ob = "const bx = M, by = L.top + fs.h * 1.1 + fs.s * (P ? 3.4 : 3.6);"
            ok = "const kicker = T(g, M, L.top + 6, 'Play of the game', 'k', fs.k);"
            if mh and ms and ob in pb and ok in pb:
                PLAY_HEAD[key] = (jsl(mh.group(1)), jsl(ms.group(1)))
                pb2 = pb.replace(ms.group(0), ms.group(0) + "    if (/[?&]bare=1/.test(location.search)) [kicker, head, sub].forEach((n) => { n.style.visibility = 'hidden'; });\n", 1)
                pb2 = pb2.replace(ob, "const bx = M, by = /[?&]bare=1/.test(location.search) ? L.M : L.top + fs.h * 1.1 + fs.s * (P ? 3.4 : 3.6);", 1)
                src = src[:pi] + pb2 + src[pi + len(pb):]
        open(p, "w").write(src); CLIP_OK.add(key)

def _lum(h):
    h = h.lstrip("#"); ch = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    ch = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in ch]
    return 0.2126 * ch[0] + 0.7152 * ch[1] + 0.0722 * ch[2]

def _toward_ink(h, need):
    """Mix a team color toward the site navy until it reaches the contrast ratio `need` on white."""
    h = h.lstrip("#"); a = [int(h[i:i + 2], 16) for i in (0, 2, 4)]; b = (11, 26, 56)
    for k in range(0, 101, 4):
        m = "".join(f"{round(x + (y - x) * k / 100):02x}" for x, y in zip(a, b))
        if 1.05 / (_lum(m) + 0.05) >= need: return m
    return "0b1a38"

def reel_light_q(key, g):
    """Query string that puts a reel scene on a white card. Keeps the reel's own team color (its captions name it, e.g. "Warriors in gold"),
    deepened just enough to show on white: bars at 1.7:1, text at 4.5:1."""
    p = f"reels/{key}/index.html"
    m = re.search(r"--blue:#([0-9a-fA-F]{6})", open(p).read()) if os.path.isfile(p) else None
    if not m: return "&light=1"
    col = m.group(1)
    if _lum(col) > 0.8:  # a white kit vanishes on a white card: draw it in black and say so in the captions
        return "&light=1&c=1b1b1f&ct=1b1b1f&sw=white.black"
    return f"&light=1&c={_toward_ink(col, 1.7)}&ct={_toward_ink(col, 4.5)}"

def reel_scenes(key):
    """Scene id -> (t0, t1) from the game's recap reel; empty when the game has no reel."""
    p = f"reels/{key}/index.html"
    if key not in CLIP_OK or not os.path.isfile(p): return {}
    return {m.group(1): (float(m.group(2)), float(m.group(3)))
            for m in re.finditer(r"\{id: '([a-z]+)', name: '[^']*', t0: ([\d.]+), t1: ([\d.]+)\}", open(p).read())}

def play_scene(key):
    """The reel's play scene name and the config's one-line description of it (already fact-checked)."""
    p = f"reels/{key}/index.html"
    name = None
    if os.path.isfile(p):
        m = re.search(r"\{id: 'play', name: '([^']+)'", open(p).read()); name = m.group(1) if m else None
    c = _cfg_for(key); desc = None
    pl = (c or {}).get("play")
    if isinstance(pl, str):
        m = re.search(r"""['"]comment['"]:\s*(['"])(.+?)\1""", pl); pl = {"comment": m.group(2)} if m else {}
    if isinstance(pl, dict):
        name = pl.get("head") or name
        s = (pl.get("comment") or "").split(" An original illustration")[0].strip()
        if s: desc = s.rstrip(".") + "."
    return name, desc

client = {"teams": {c: {"name": T[c]["name"], "city": T[c]["city"], "slug": T[c]["slug"], "c1": T[c]["c1"], "c2": c2_of(c), "dark": T[c]["dark"],
          "conf": T[c]["conf"], "rec": rec(c), "seed": seed(c), "top6": O[c]["top6"], "chg": chg(O[c]["chg"]), "wins": O[c]["wins"],
          "last": last_line(c), "next": next_game(c)} for c in T}}
open(f"{OUT}/assets/data.js", "w").write("window.BM=" + json.dumps(client, ensure_ascii=False) + ";")
shutil.copy("src/site.css", f"{OUT}/assets/site.css"); shutil.copy("src/site.js", f"{OUT}/assets/site.js")
if ONOFF: open(f"{OUT}/assets/onoff.js", "w").write("(()=>{\n" + open("src/onoff-ink.js").read() + open("src/onoff.js").read() + "})();\n")

# ---- home ----
R = ""
LAST_R = ranked(LAST)
tabs = "".join(f'<button class="gtab{" on" if i == 0 else ""}" type="button" data-hero-tab="{i}">{g["win"]} {max(g["as_"],g["hs"])} · {g["lose"]} {min(g["as_"],g["hs"])}</button>' for i, g in enumerate(LAST_R))
heroes = "".join(hf_card(g, R, big=True, top=(i == 0), extra_attr=f' data-hero="{i}"' + ('' if i == 0 else ' hidden')) for i, g in enumerate(LAST_R))
# the 50-point nights: verified top-scorer lines from the recaps
BIG = []
for g in GAMES:
    for n, tm, note, p in (S["featured"].get(g["key"]) or {}).get("top", [])[:1]:
        if p >= 50: BIG.append((g["date"], tm, n, p, note, g))
BIG = sorted(BIG, key=lambda x: x[0], reverse=True)[:3]
# each card opens its game; a player with a signature move (or a scouting report with his move) also gets a "His move" pill
HIS_MOVE = {"Luka Dončić": "players/luka-doncic/index.html"}
HIS_MOVE.update({P["name"]: f'players/{P["slug"]}/index.html' for P in PLAYERS})
HIS_MOVE.update({m["player"]: f'moves/{m["slug"]}/index.html' for m in MOVES})
def big_card(i, d, tm, n, p, note, g):
    mv = HIS_MOVE.get(n)
    pill = f'<a class="mv" href="{mv}">▶ His move</a>' if mv else ""
    return (f'<div class="stat"><div class="row"><span class="ab">{tm}</span><small>{SHORTDAY(d)}</small></div>'
            f'<div><div class="n"{" style=color:var(--warm)" if i == 1 else ""}>{p}</div>'
            f'<a class="who go" href="games/{g["slug"]}/index.html" aria-label="{E(n)}: {p} points, see the game">{E(n.split(" ")[0])}</a>'
            f'<small>{E(note)}</small>{pill}</div></div>')
big_cards = "".join(big_card(i, *x) for i, x in enumerate(reversed(BIG)))
TONIGHT_DAY = S["upcoming"][0][0] if S["upcoming"] else None
tonight = "".join(f'<a class="tn" href="teams/{T[h]["slug"]}/index.html" data-teams="{a} {h}"><span class="tt">{tm}</span><span class="tmid"><span class="tteams"><span><i class="dot" style="{dot2(a)}"></i>{E(T[a]["name"])}</span><span class="at">at</span><span><i class="dot" style="{dot2(h)}"></i>{E(T[h]["name"])}</span></span>{f'<span class="tv">{E(tv[0])}</span>' if tv and tv[0] else ''}</span></a>'
                  for day, tm, a, h, *tv in S["upcoming"] if day == TONIGHT_DAY)
home = f'''<section class="lastn"><div class="sh2"><p class="k">Last night in the NBA · {WEEKDAY(LAST_DATE)}</p></div><h2 class="h2">Last night’s games.</h2><div class="gtabs" role="tablist">{tabs}</div>{heroes}<a class="pill sec-more" href="last-night/index.html">All {len(LAST_R)} games from last night →</a></section>
{f"""<section class="sec"><div class="sh2"><p class="k">Tonight · {E(TONIGHT_DAY)} · times ET</p></div><h2 class="h2">On the schedule.</h2>
<div class="tonight">{tonight}</div><a class="pill sec-more" href="odds/index.html">Current playoff odds →</a></section>""" if tonight else ""}
<section class="sec"><div class="sh2"><p class="k">Film Room · new this week</p></div><h2 class="h2">New in the Film Room.</h2>
<div class="feed">{"".join(feed_item(R, x) for x in [y for y in LEARN if FEED_INFO.get(y[4])][:4])}</div><div class="ytband"><span class="ytlogo" aria-hidden="true"><svg viewBox="0 0 24 24" width="22" height="22"><path d="M9 7.5v9l7.5-4.5z" fill="currentColor"/></svg></span><div class="ytt"><b>New every week on YouTube</b><span>@boxandmotion · Shorts of every move, play and board</span></div>{sub_btn("pill")}</div>
<a class="pill feed-all" href="learn/index.html">See all {len(LEARN)} in the Film Room →</a></section>
{f"""<section class="fifty"><div><p class="k">The 50-point nights</p><h2 class="h2">Big nights and<br>signature moves.</h2><p class="lead">Tap a card for the game he went off in, or ▶ for his signature move.</p></div>
<div class="stack">{big_cards}</div></section>""" if BIG else ""}
{closer(R)}'''
page("index.html", "Box & Motion Hoops: every NBA game, more than the box score", home)

# ---- last night ----
def calendar(R, sel=None):
    counts = {}
    for g in GAMES: counts[g["date"]] = counts.get(g["date"], 0) + 1
    months = sorted({d[:7] for d in counts}, reverse=True)
    out = []
    for ym in months:
        y, m = map(int, ym.split("-"))
        first = datetime.date(y, m, 1)
        nxt = datetime.date(y + (m == 12), m % 12 + 1, 1)
        cells = ['<span></span>'] * first.weekday()
        for day in range(1, (nxt - first).days + 1):
            d = f"{ym}-{day:02d}"; n = counts.get(d)
            cls = ' class="on"' if d == sel else ''
            cells.append(f'<a{cls} href="{R}days/{d}/index.html" title="{WEEKDAY(d)}: {n} game{"s" if n != 1 else ""}">{day}<i></i></a>' if n else f'<span class="off">{day}</span>')
        out.append(f'<div class="card pad cal"><p class="k">{first.strftime("%B %Y")}</p><div class="cal-g">{"".join(f"<b>{w}</b>" for w in "MTWTFSS")}{"".join(cells)}</div></div>')
    return f'<section class="sec" id="archive"><div><p class="k">Archive</p><h2 class="h2">Every game day.</h2><p class="lead">Pick a date to see that day’s results.</p></div><div class="cal-row">{"".join(out)}</div></section>'

R = "../"
top_g = LAST_R[0]
earlier = sorted({g["date"] for g in GAMES if g["date"] != LAST_DATE and g["date"] >= WEEK_START}, reverse=True)
ear = "".join(f'<section class="sec"><p class="k">{WEEKDAY(d)}</p>{games_block([g for g in GAMES if g["date"]==d], R, show_top=False, three=True)}</section>' for d in earlier)
body = f'''<section><p class="k">{WEEKDAY(LAST_DATE)} · {len(LAST)} games</p><h1 class="h1">Last night’s games.</h1>
<p class="lead">The top game up front, your teams next, then the rest. Tap any game for the full story.</p>
<div class="tabs" style="margin-top:18px"><button class="pill" data-mode="mine">Your teams</button><button class="pill" data-mode="all">All games</button><a class="pill" href="#archive">Archive</a></div></section>
<p class="dim nofav-note hidden" style="margin:12px 0 0">You're not following any teams yet. <a class="pill sm" href="{R}teams/index.html">Pick your teams</a></p>
<section data-topgame><p class="k" style="margin-bottom:10px">Top game of the night</p>{hf_card(top_g, R, big=True, top=True)}</section>
<section><p class="k" style="margin-bottom:12px" data-mine-label="Your teams last night">The rest of the night</p>{games_block([g for g in LAST if g is not top_g], R, show_top=False, three=True)}
<p class="dim none-note hidden" style="margin:10px 0 0">None of your teams played last night. <button class="pill sm" data-mode="all">Show all games</button></p></section>
{'<section class="sec"><h2 class="h2">Earlier this week.</h2>' + ear + '</section>' if ear else ''}
{calendar(R)}'''
page("last-night/index.html", "Last night · Box & Motion Hoops", body, active="Last Night")

# ---- archive: one page per game date ----
DATES = sorted({g["date"] for g in GAMES})
for i, d in enumerate(DATES):
    R = "../../"
    prev_l = f'<a class="pill sm" href="{R}days/{DATES[i-1]}/index.html">← {WEEKDAY(DATES[i-1])}</a>' if i > 0 else ''
    next_l = f'<a class="pill sm" href="{R}days/{DATES[i+1]}/index.html">{WEEKDAY(DATES[i+1])} →</a>' if i + 1 < len(DATES) else ''
    day_games = [g for g in GAMES if g["date"] == d]
    body = f'''<nav aria-label="Breadcrumb" class="crumbs"><a href="{R}last-night/index.html">Games</a><span>/</span><span>{WEEKDAY(d)}</span></nav>
<section><p class="k">{len(day_games)} game{'s' if len(day_games) != 1 else ''}</p><h1 class="h1">{WEEKDAY(d)}.</h1><div class="row">{prev_l}{next_l}</div></section>
<section>{games_block(day_games, R, three=True).replace(" data-games", "")}</section>
{calendar(R, d)}'''
    page(f"days/{d}/index.html", f"NBA games, {WEEKDAY(d)} · Box & Motion Hoops", body, active="Last Night",
         desc=f"Every NBA result from {WEEKDAY(d)}, with the story and the play that decided it.")

# ---- game pages: scroll story -> the play of the game -> full game highlights and postgame interviews ----
ORD = ["first", "second", "third", "fourth"]
def got_away(lq, wq, ot):
    """One line, from the losing team's side, on where the game got away. Uses only the line score."""
    n = len(lq); m = [a - b for a, b in zip(lq, wq)]
    name = lambda i: f"the {ORD[i]} quarter" if i < 4 else ("overtime" if i == 4 else f"the {i - 3}{'nd' if i == 5 else 'rd' if i == 6 else 'th'} overtime")
    after3 = sum(m[:3])
    if ot: return f"Forced overtime, then lost {name(n - 1)} {lq[-1]}–{wq[-1]}."
    if after3 >= 0:
        lead = f"Led by {after3} after three quarters" if after3 > 0 else "Tied after three quarters"
        return f"{lead}, then lost the fourth {lq[3]}–{wq[3]}."
    k = min(range(n), key=lambda i: m[i])
    if k == 3 and after3 >= -5: return f"Within {-after3} after three quarters, then lost the fourth {lq[3]}–{wq[3]}."
    rl, rw = sum(lq[k + 1:]), sum(wq[k + 1:])
    if k < n - 1 and rl - rw >= 5: return f"Lost {name(k)} {lq[k]}–{wq[k]}, then won the rest of the game {rl}–{rw}."
    if all(x < 0 for x in m): return f"Trailed in every quarter; the biggest gap was {name(k)}, {lq[k]}–{wq[k]}."
    return f"Lost {name(k)} {lq[k]}–{wq[k]}, the stretch that decided it."

def period_names(g, n):
    if n <= 4: return ["Q1", "Q2", "Q3", "Q4"][:n]
    if n == 5: return ["Q1", "Q2", "Q3", "Q4", "OTs" if ot_label(g) not in ("", "OT") else "OT"]
    return ["Q1", "Q2", "Q3", "Q4"] + ["OT" if i == 0 else f"{i+1}OT" for i in range(n - 4)]

def _rgb(c): c = c.lstrip("#"); return tuple(int(c[i:i+2], 16) for i in (0, 2, 4))
def _dist(a, b): return sum((x - y) ** 2 for x, y in zip(_rgb(a), _rgb(b))) ** 0.5
def pair_colors(w, l):
    """Colors for winner vs loser in charts: each team's main color, unless they look alike; then the loser's second color."""
    cw, cl = T[w]["c1"], T[l]["c1"]
    if _dist(cw, cl) < 140:
        alt = c2_of(l)
        cl = alt if _dist(cw, alt) >= 140 else "#8a8c92"
    return cw, cl

def lead_chart(g, wq, lq, hi=None):
    """Winner's lead after each period: bars up in the winner's color, down in the loser's; a ring for a tie. Bars grow in when shown."""
    w, l = g["win"], g["lose"]; cw, cl = pair_colors(w, l); leads = []; sw = sl = 0
    for x, y in zip(wq, lq): sw += x; sl += y; leads.append(sw - sl)
    mx = max(1, max(abs(v) for v in leads)); names = period_names(g, len(leads)); cols = ""
    for i, v in enumerate(leads):
        up = round(v / mx * 88) if v > 0 else 0; dn = round(-v / mx * 88) if v < 0 else 0
        cols += (f'<div class="lcol{" hi" if hi == i else ""}{" dim" if hi is not None and hi != i else ""}" style="--i:{i}"><div class="lup"><span class="lv">{("+" + str(v)) if v > 0 else ("Tied" if v == 0 else "")}</span>'
                 + ('<span class="ltie"></span>' if v == 0 else '') + f'<span class="lbar" style="height:{up}px;background:{cw}"></span></div>'
                 f'<div class="ldn"><span class="lbar" style="height:{dn}px;background:{cl}"></span><span class="lv">{("+" + str(-v)) if v < 0 else ""}</span></div>'
                 f'<span class="lq">{names[i]}</span></div>')
    return (f'<div class="lleg"><span style="color:{cw}">↑ {E(T[w]["name"])} ahead</span><span style="color:{cl}">{E(T[l]["name"])} ahead ↓</span></div>'
            f'<div class="lchart"><span class="zero"></span>{cols}</div>')

def half_board(g, wq, lq):
    """Part 1: the first-half scoreboard, quarter by quarter. Nothing from the second half (no spoilers)."""
    w, l = g["win"], g["lose"]; cw, cl = pair_colors(w, l)
    row = lambda c, col, q: (f'<tr><td><i class="dot" style="{dot2(c)}"></i>{E(T[c]["name"])}</td><td>{q[0]}</td><td>{q[1]}</td>'
                             f'<td class="hb" style="color:{col}"><span data-countto="{q[0] + q[1]}">{q[0] + q[1]}</span></td></tr>')
    first, second = (w, l) if g["away"] == w else (l, w)
    qa, qb = (wq, lq) if first == w else (lq, wq)
    return (f'<div class="hboard"><table><tr><th></th><th>Q1</th><th>Q2</th><th>Half</th></tr>'
            f'{row(first, cw if first == w else cl, qa)}{row(second, cw if second == w else cl, qb)}</table></div>')

def turn_period(g, wq, lq):
    """The period the winner won by the most, and a plain sentence about it, from the line score only."""
    n = len(wq); k = max(range(n), key=lambda i: (wq[i] - lq[i], -i))
    pn = (["first quarter", "second quarter", "third quarter", "fourth quarter"][k] if k < 4
          else ("overtime" if ot_label(g) in ("", "OT") else "the two overtimes" if ot_label(g) == "2OT" else "the overtimes"))
    name = pn if pn.startswith("the") else "the " + pn
    W, L = T[g["win"]]["name"], T[g["lose"]]["name"]
    bw, bl = sum(wq[:k]), sum(lq[:k]); aw, al = bw + wq[k], bl + lq[k]
    when = ["", "after one quarter", "at the half", "after three quarters", "after four quarters"][k] if k <= 4 else "after the first overtime"
    if k == 0: before = "From the opening tip"
    elif bw == bl: before = f"Tied {bw}–{bl} {when}"
    elif bw > bl: before = f"Up {bw - bl} {when}"
    else: before = f"Down {bl - bw} {when}"
    if aw > al: after = f"to lead {aw}–{al}" if k < n - 1 else f"to win {aw}–{al}"
    elif aw == al: after = f"to tie it {aw}–{al}"
    else: after = f"to cut it to {al - aw}"
    title = f"Won {name} {wq[k]}–{lq[k]}"
    return k, title, f"{before}, the {W} won {name} {wq[k]}–{lq[k]} {after}."

def score_after(g, wq, lq, n):
    w, l = g["win"], g["lose"]; sw, sl = sum(wq[:n]), sum(lq[:n])
    if sw == sl: return f"Tied {sw}–{sl}"
    return f"{T[w]['name'] if sw > sl else T[l]['name']} {max(sw, sl)}–{min(sw, sl)}"

def _last(n):
    parts = n.replace(".", ". ").split()
    while len(parts) > 1 and parts[-1].rstrip(".") in ("Jr", "Sr", "II", "III", "IV"): parts.pop()
    return parts[-1].strip()

def _join(xs): return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]

def star_stats(key):
    """The recap's verified star line (kit/configs/<date>-<AWAY>-at-<HOME>.json, D.star): name and three stats."""
    d, a, h = key[:10], key[11:14], key[15:18]
    fn = f"kit/configs/{d}-{a}-at-{h}.json"
    if not os.path.exists(fn): return None
    m = re.search(r"star:\s*\{name:\s*'([^']+)',\s*stats:\s*(\[\[.*?\]\])\}", json.load(open(fn)).get("D", ""))
    if not m: return None
    try: stats = json.loads(m.group(2).replace("'", '"'))
    except Exception: return None
    return m.group(1), stats

def star_pane(name, team, stats, color):
    rows = ""
    for i, (lbl, v, mx) in enumerate(stats):
        mm = re.match(r"^(.*?) made of (\d+)$", lbl)
        if mm: lbl, shown, frac = mm.group(1), f"{v}/{mm.group(2)}", v / int(mm.group(2))
        else: shown, frac = str(v), (min(1, v / mx) if mx else 1)
        c = 2 * 3.14159 * 40
        rows += (f'<div class="st" style="--i:{i}"><div class="stg"><svg viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="50" r="40" class="sttrack"/>'
                 f'<circle cx="50" cy="50" r="40" class="stfill" stroke="{color}" stroke-dasharray="{c:.1f}" style="--off:{c * (1 - frac):.1f};--c:{c:.1f}"/></svg>'
                 f'<span class="stv">{E(shown)}</span></div><span class="stl">{E(lbl)}</span></div>')
    return (f'<div class="starp"><div class="k" style="margin:0 0 6px;text-align:center">{E(name.upper())} · {E(T[team]["name"].upper())}</div>'
            f'<div class="stcol">{rows}</div></div>')

def scorers_pane(team, total, rows, color, k):
    """'73 of 144 by Cunningham and Jenkins' and a bar per scorer (from the writeup's verified top lines)."""
    if not rows: return ""
    lead = rows[:k]; s = sum(r[3] for r in lead); mx = max(r[3] for r in rows)
    bars = "".join(f'<div class="sc{"" if i < k else " rest"}" style="--i:{i}"><div class="scn"><b>{E(n)}</b><span>{E(note)}</span></div>'
                   f'<div class="scb"><span style="width:{max(4, round(p / mx * 100))}%;background:{color if i < k else "#c3c5ca"}"></span></div><span class="scp" style="color:{color if i < k else "var(--dim)"}">{p}</span></div>'
                   for i, (n, tm, note, p) in enumerate(rows))
    return (f'<div class="scorers"><div class="sch"><span class="hn" style="color:{color}"><span data-countto="{s}">{s}</span></span>'
            f'<span class="hc">of {total} by {E(_join([_last(r[0]) for r in lead]))}</span></div>{bars}</div>')

def meant_pane(w, l, cw, cl):
    def row(c, col):
        ch = O[c]["chg"]; chs = f'{"+" if ch > 0 else "−" if ch < 0 else ""}{abs(ch)}% this week' if ch else "no change this week"
        return (f'<div class="mt"><div class="mth"><span><i class="dot" style="{dot2(c)}"></i><b>{E(T[c]["name"])}</b> {rec(c)}</span><span class="dim">{seed(c)}</span></div>'
                f'<div class="mtb"><span style="width:{max(2, O[c]["top6"])}%;background:{col}"></span></div>'
                f'<div class="mtf"><b style="color:{col}">{O[c]["top6"]}%</b> top-6 odds · <span class="{chgcls(ch)}">{chs}</span></div></div>')
    return f'<div class="meant">{row(w, cw)}{row(l, cl)}</div>'

def scroll_story(g, f, ls, R):
    a, h, w, l = g["away"], g["home"], g["win"], g["lose"]
    wq, lq = (ls["away"], ls["home"]) if w == a else (ls["home"], ls["away"])
    ws, lsc = sum(wq), sum(lq)
    q1w, q1l, hw, hl = wq[0], lq[0], sum(wq[:2]), sum(lq[:2])
    def lead_txt(n, when):
        sw, sl = sum(wq[:n]), sum(lq[:n])
        if sw == sl: return f"tied {sw}–{sl} {when}"
        lead = T[w]["name"] if sw > sl else T[l]["name"]
        return f"the {lead} led {max(sw,sl)}–{min(sw,sl)} {when}"
    s1 = (lead_txt(1, "after one quarter") + ". At the half, " + lead_txt(2, "").strip() + ".").replace(" .", ".")
    s1 = s1[0].upper() + s1[1:]
    three = f.get("three") or []
    top = (f.get("top") or [None])[0]
    panes, steps = [], []
    cw, cl = pair_colors(w, l)
    W, L = T[w]["name"], T[l]["name"]
    # 1 · how it went: the lead after every period, the deciding one lit up; words from the line score
    k, ttitle, ttext = turn_period(g, wq, lq)
    panes.append(lead_chart(g, wq, lq, hi=k))
    steps.append(("How it went", ttitle, ttext))
    # 2 · the star: his verified line from the recap (points, and the two numbers that told his night)
    st = star_stats(g["key"])
    if st:
        sname, sstats = st
        panes.append(star_pane(sname, w, sstats, cw))
        h3, txt = (three[0][0], three[0][1]) if three else (sname, "")
        steps.append(("The star", h3, txt))
    # 3 · who carried it: the winner's scorers ("73 of 144 by Cunningham and Jenkins")
    wtop = [r for r in (f.get("top") or []) if r[1] == w]
    if wtop:
        panes.append(scorers_pane(w, ws, wtop, cw, 2))
        lead, rest = wtop[:2], wtop[2:]
        h3 = f"{_join([_last(r[0]) for r in lead])}: {sum(r[3] for r in lead)} of {ws}."
        if len(rest) == 1: txt = f"{_last(rest[0][0])} added {rest[0][3]}."
        elif rest: txt = "Then " + ", ".join(f"{_last(r[0])} {r[3]}" for r in rest) + "."
        else: txt = f"The {W}' top two scorers."
        steps.append(("Who carried it", h3, txt))
    # 3 · the other side: the loser's scorers, and where it got away
    ltop = [r for r in ((f.get("loser") or {}).get("top") or []) if r[1] == l]
    if ltop:
        panes.append(scorers_pane(l, lsc, ltop, cl, len(ltop)))
        steps.append((f"The {L}’ side", f"From the {L}’ side.", got_away(lq, wq, g["ot"])))
    # 4 · where it was won: the writeup's stat bars
    if len(three) > 2 and f.get("battle"):
        la, lb = f.get("battle_labels", [w, l])
        col = lambda c: cw if c == w else cl if c == l else "#8a8c92"
        ca, cb = col(la), col(lb)
        rows = "".join(f'<div class="tw" style="--i:{j}"><span class="lbl">{E(k2)}</span><span class="v" style="color:{ca}">{v1}</span><div class="tr"><span class="ta" style="flex:{max(v1,0.5)};background:{ca}"></span><span class="tb" style="flex:{max(v2,0.5)};background:{cb}"></span></div><span class="v" style="color:{cb};text-align:right">{v2}</span></div>' for j, (k2, v1, v2) in enumerate(f["battle"]))
        nm = lambda c: E(T[c]["name"]) if c in T else E(c)
        panes.append(f'<div class="battle"><div class="lleg"><span style="color:{ca}">{nm(la)}</span><span style="color:{cb}">{nm(lb)}</span></div>{rows}</div>')
        steps.append(("Where it was won", three[2][0], three[2][1]))
    # 5 · what it meant: records, seeds and top-6 odds now
    panes.append(meant_pane(w, l, cw, cl))
    steps.append(("What it meant", f"{W} {ws}, {L} {lsc}" + (f" ({ot_label(g)})" if g["ot"] else "") + ".",
                  f"The {W} move to {rec(w)}, {seed(w)}. The {L} fall to {rec(l)}, {seed(l)}."))
    n = len(steps)
    dots = "".join(f'<button type="button" data-go="{i}" aria-label="Part {i+1}"{" class=on" if i == 0 else ""}><i></i></button>' for i in range(n))
    pane_html = "".join(f'<div class="pane{" on" if i == 0 else ""}" data-pane-i="{i}">{p}</div>' for i, p in enumerate(panes))
    step_html = "".join(
        f'<div class="step{" on" if i == 0 else ""}" data-step="{i}"><span class="sk">{i+1} of {n} · {E(k)}</span><h3>{E(h3)}</h3>'
        + (txt if txt.startswith("<") else f"<p>{E(txt)}</p>") + '</div>' for i, (k, h3, txt) in enumerate(steps))
    nav = ('<div class="snav"><span class="shint" data-hint>Scroll to keep going</span>'
           '<button type="button" class="pill sm snext" data-next>Next <span aria-hidden="true">↓</span></button>'
           '<a class="pill or snext" href="#play" data-done hidden>See the play <span aria-hidden="true">↓</span></a></div>')
    spacers = "".join(f'<div class="sspace" data-space="{i}"></div>' for i in range(n))
    return (f'<div class="sr" data-story><div class="stick"><div class="top stop"><span>THE STORY · SCROLL</span><span class="dots">{dots}</span></div>'
            f'<div class="steps">{step_html}</div><div class="vis">{pane_html}</div>{nav}</div><div class="spaces">{spacers}</div></div>')


# ---- game story cards (the owner, Nov 13): swipe/tap like Instagram stories; order "why first" ----
def _cfg_rows(D, key):
    m = re.search(key + r":\s*\[(.*?)\],\s*\n", D, flags=re.S)
    if not m: return []
    out = []
    for r in re.finditer(r"\{label:\s*'([^']+)',\s*us:\s*(-?[\d.]+),\s*them:\s*(-?[\d.]+)(?:,\s*unit:\s*'([^']*)')?\}", m.group(1)):
        num = lambda s: int(float(s)) if float(s).is_integer() else float(s)
        out.append((r.group(1), num(r.group(2)), num(r.group(3)), r.group(4) or ""))
    return out

def _cfg_num(D, k):
    m = re.search(rf"\b{k}:\s*(\d+)", D); return int(m.group(1)) if m else None

def _ord(i): return ["first", "second", "third", "fourth"][i] if i < 4 else "overtime"

def _lead_k(rows):
    """Top two scorers, plus anyone tied with the second (Sarr and Davis both had 30)."""
    if len(rows) <= 2: return len(rows)
    k = 2
    while k < len(rows) and rows[k][3] == rows[1][3]: k += 1
    return k

def card_verdict(g, f, c, cw, cl):
    w, l = g["win"], g["lose"]; W, L = T[w]["name"], T[l]["name"]
    won, lost = [], []
    if c:
        D = c.get("D", ""); edges, gaps = _cfg_rows(D, "edges"), _cfg_rows(D, "gaps")
        if c.get("team") == w: won, lost = edges, gaps
        else: won, lost = [(a, y, x, u) for a, x, y, u in gaps], [(a, y, x, u) for a, x, y, u in edges]
    if not [r for r in won if not re.search(r"quarter|half|overtime|\bOT\b", r[0], re.I)] and f.get("battle"):
        la = (f.get("battle_labels") or [w, l])[0]
        won = [(k, (a if la == w else b), (b if la == w else a), "") for k, a, b in f["battle"]]
    # quarter / half / overtime scoring belongs to "How it went", not the verdict (the owner, Nov 13)
    _per = re.compile(r"quarter|half|overtime|\bOT\b", re.I)
    won = [r for r in won if not _per.search(r[0])]; lost = [r for r in lost if not _per.search(r[0])]
    if not won: return None
    def row(lbl, a, b, u, flip, i):
        ca, cb = ("#c9d3e6" if flip else cw), (cl if flip else "#d7d8db")
        return (f'<div class="cs-tw{" flip" if flip else ""}" style="--i:{i}"><span class="lbl">{E(lbl)}</span>'
                f'<span class="v" style="color:{cw}">{a}{u}</span><div class="bar"><span style="flex:{max(a, .5)};background:{ca}"></span>'
                f'<span style="flex:{max(b, .5)};background:{cb}"></span></div><span class="v r" style="color:{cl}">{b}{u}</span></div>')
    html = f'<div class="cs-grp"><h4>Where the {E(W)} won</h4>' + "".join(row(*r, False, i) for i, r in enumerate(won[:4])) + '</div>'
    if lost:
        html += f'<div class="cs-grp"><h4>Where the {E(L)} won</h4>' + "".join(row(*r, True, i + 4) for i, r in enumerate(lost[:2])) + '</div>'
    three = f.get("three") or []
    h3, txt = (three[2][0] + ".", three[2][1]) if len(three) > 2 and not _per.search(three[2][0]) else (f"How the {W} won.", "")
    return ("The verdict", h3, txt, html)

def card_flow(g, wq, lq, c, cw, cl):
    w, l = g["win"], g["lose"]; W, L = T[w]["name"], T[l]["name"]
    n = len(wq); names = period_names(g, n); ws, lsc = sum(wq), sum(lq)
    run, s = [], 0
    for x, y in zip(wq, lq): s += x - y; run.append(s)
    D = c.get("D", "") if c else ""
    us = c.get("team") == w if c else True
    lead_w = _cfg_num(D, "leadUs" if us else "leadThem"); lead_l = _cfg_num(D, "leadThem" if us else "leadUs")
    mx_lead = lead_w if lead_w is not None else max([0] + run)
    deficit = lead_l if lead_l is not None else max([0] + [-r for r in run])
    k, ttitle, _ = turn_period(g, wq, lq)
    peak = max(range(n), key=lambda i: run[i])
    if mx_lead >= 15 and any(r <= 0 for r in run[peak + 1:]): title = f"A {mx_lead}-point lead, gone."
    elif deficit >= 15: title = f"Down {deficit}, all the way back."
    elif ws - lsc >= 20: title = f"Won by {ws - lsc}."
    else: title = ttitle + "."
    when = ["after one", "at the half", "after three", "after four"]
    bits = []
    for i in range(min(n, 4)):
        r = run[i]; st = "tied" if r == 0 else (f"up {r}" if r > 0 else f"down {-r}")
        bits.append(f"{st} {when[i]}")
    if n > 4: bits.append(f"won {'overtime' if n == 5 and ot_label(g) in ('', 'OT') else 'the overtimes'} {sum(wq[4:])}–{sum(lq[4:])}")
    else: bits[-1] = f"won {ws}–{lsc}"
    if title.startswith("Down "): txt = f"Down as many as {deficit}, the {W} came back: " + ", ".join(bits) + "."
    elif title.startswith("A ") and "lead, gone" in title: txt = f"Up as many as {mx_lead}, the {W} let it slip: " + ", ".join(bits) + "."
    else: txt = f"The {W}: " + ", ".join(bits) + "."
    worst = max(range(n), key=lambda i: lq[i] - wq[i]); hi = worst if lq[worst] - wq[worst] >= 8 else k
    mxp = max(max(wq), max(lq), 1)
    cols = ""
    for i in range(n):
        d = wq[i] - lq[i]; cls = "up" if d > 0 else "dn" if d < 0 else "ev"
        cols += (f'<div class="cs-vq{" hi" if i == hi else ""}" style="--i:{i}"><div class="cs-vb">'
                 f'<div class="cs-vbar"><b>{wq[i]}</b><span style="height:{round(wq[i] / mxp * 150)}px;background:{cw}"></span></div>'
                 f'<div class="cs-vbar"><b class="m">{lq[i]}</b><span style="height:{round(lq[i] / mxp * 150)}px;background:{cl};opacity:.55"></span></div></div>'
                 f'<span class="cs-vl">{names[i]}</span><span class="cs-vm {cls}" style="{"color:" + cw if d > 0 else ""}">{("+" if d > 0 else "−" if d < 0 else "") + str(abs(d)) if d else "Even"}</span></div>')
    leads = (f'<p class="cs-note">Biggest leads: {E(W)} {lead_w}, {E(L)} {lead_l}.</p>' if lead_w is not None and lead_l is not None else "")
    html = (f'<div class="cs-vleg"><span><i style="background:{cw}"></i>{E(W)}</span><span><i style="background:{cl};opacity:.55"></i>{E(L)}</span>'
            f'<span class="dim">points per period · won or lost by, underneath</span></div><div class="cs-vrow">{cols}</div>{leads}')
    return ("How it went", title, txt, html)

def card_moment(g, clip, pname, pdesc, v):
    if not clip: return None
    short = (f'<span class="ytpair cs-short"><a class="pill sm" href="https://youtube.com/shorts/{v}" target="_blank" rel="noopener">▶ Watch on YouTube</a>{sub_btn()}</span>' if v else "")
    html = (f'<div class="cs-phone"><iframe data-src="{clip}" title="The play of the game, drawn" allow="autoplay"></iframe></div>'
            f'<p class="cs-fine">Original illustration from written accounts; not traced from footage, not to scale.</p>{short}')
    return ("The moment", (pname or "The play") + ".", pdesc or "", html)

def card_star(g, f, cw):
    st = star_stats(g["key"])
    if not st: return None
    three = f.get("three") or []
    h3, txt = (three[0][0] + ".", three[0][1]) if three else (st[0] + ".", "")
    return ("The star", h3, txt, star_pane(st[0], g["win"], st[1], cw))

def card_help(g, f, cw):
    w = g["win"]; ws = max(g["as_"], g["hs"])
    wtop = [r for r in (f.get("top") or []) if r[1] == w]
    if not wtop: return None
    k = _lead_k(wtop); lead, rest = wtop[:k], wtop[k:]
    h3 = f"{_join([_last(r[0]) for r in lead])}: {sum(r[3] for r in lead)} of {ws}."
    if len(rest) == 1: txt = f"{_last(rest[0][0])} added {rest[0][3]}."
    elif rest: txt = "Then " + ", ".join(f"{_last(r[0])} {r[3]}" for r in rest) + "."
    else: txt = ""
    return ("The help", h3, txt, scorers_pane(w, ws, wtop, cw, k))

def card_other(g, f, wq, lq, cl):
    l = g["lose"]; L = T[l]["name"]; lsc = min(g["as_"], g["hs"])
    ltop = [r for r in ((f.get("loser") or {}).get("top") or []) if r[1] == l]
    if not ltop: return None
    k = _lead_k(ltop)
    return (f"The {L}’ side", f"{_join([_last(r[0]) for r in ltop[:k]])}: {sum(r[3] for r in ltop[:k])} of {lsc}.",
            got_away(lq, wq, g["ot"]), scorers_pane(l, lsc, ltop, cl, k))

def card_now(g, cw, cl):
    w, l = g["win"], g["lose"]; W, L = T[w]["name"], T[l]["name"]
    def block(c, col):
        ch = O[c]["chg"]; chs = f'{"+" if ch > 0 else "−" if ch < 0 else ""}{abs(ch)}% this week' if ch else "no change this week"
        nx = next_game(c)
        return (f'<div class="sb"><div class="sbh"><span class="sbn"><i class="dot" style="{dot2(c)}"></i>{E(T[c]["name"])}</span>'
                f'<span class="sbr">{rec(c)}</span></div><div class="sbs">{E(seed(c))}</div>'
                f'<div class="sbbar"><span style="width:{max(2, O[c]["top6"])}%;background:{col}"></span></div>'
                f'<div class="sbo"><b style="color:{col}">{O[c]["top6"]}%</b> chance of a top-6 seed · <span class="{chgcls(ch)}">{chs}</span></div>'
                + (f'<div class="sbx"><span>Next</span> {E(nx)}</div>' if nx else '') + '</div>')
    html = f'<div class="stand">{block(w, cw)}{block(l, cl)}</div>'
    return ("Where they stand", f"{W} {rec(w)}. {L} {rec(l)}.", f"Records and playoff odds as of today ({S['updated_short']}).", html)

def story_cards(g, f, ls, R, clip, pname, pdesc, v):
    w, l = g["win"], g["lose"]
    wq, lq = (ls["away"], ls["home"]) if w == g["away"] else (ls["home"], ls["away"])
    cw, cl = pair_colors(w, l); c = _cfg_for(g["key"])
    cards = [x for x in (card_verdict(g, f, c, cw, cl), card_flow(g, wq, lq, c, cw, cl), card_moment(g, clip, pname, pdesc, v),
                         card_star(g, f, cw), card_help(g, f, cw), card_other(g, f, wq, lq, cl), card_now(g, cw, cl)) if x]
    sc = reel_scenes(g["key"])
    if "final" in sc:  # the recap's counting-up final score opens the story (the owner, Nov 13)
        hs, lo = max(g["as_"], g["hs"]), min(g["as_"], g["hs"])
        cards.insert(0, ("Final", f"{T[w]['name']} {hs}, {T[l]['name']} {lo}{' (OT)' if len(wq) > 4 else ''}", "", ""))
    SCENE_FOR = {"Final": "final", "The verdict": "edge", "How it went": "flow", "The moment": "play", "The star": "triple", "The help": "scorers"}
    # the play fills the card like the other recap scenes (Nov 13: the Short in a phone frame was too small); Short link + note underneath
    short_link = (f'<span class="ytpair cs-short"><a class="pill sm" href="https://youtube.com/shorts/{v}" target="_blank" rel="noopener">▶ Watch on YouTube</a>{sub_btn()}</span>' if v else "")
    MOMENT_FOOT = f'<div class="cs-rfoot"><p class="cs-fine">Original illustration from written accounts; not traced from footage, not to scale.</p>{short_link}</div>'
    lq_ = reel_light_q(g["key"], g) if sc else ""
    n = len(cards); out = ""
    for i, (k, h3, txt, viz) in enumerate(cards):
        sid = SCENE_FOR.get(k)
        if sid and sid in sc:
            t0, t1 = sc[sid]
            src = f"{R}reels/{g['key']}/index.html?embed=1&clip={sid}&hold=1{lq_}"
            out += (f'<section class="cs-card reel{" on" if i == 0 else ""}" data-card="{i}" data-dur="{int((t1 - t0) * 1000) + 600}">'
                    f'<div class="cs-kick">{i + 1} of {n} · {E(k)}</div><h3 class="sr-only">{E(h3)}</h3>'
                    f'<div class="cs-reel"><iframe data-src="{src}" title="{E(k)}: {E(h3)}" tabindex="-1"></iframe></div>{MOMENT_FOOT if sid == "play" else ""}</section>')
            continue
        out += (f'<section class="cs-card{" on" if i == 0 else ""}" data-card="{i}"><div class="cs-kick">{i + 1} of {n} · {E(k)}</div>'
                f'<h3>{E(h3)}</h3>{f"<p>{E(txt)}</p>" if txt else ""}<div class="cs-viz">{viz}</div></section>')
    return (f'<div class="cs" data-cards data-snd="{R}audio/courtside-breakbeat.mp3"><div class="cs-bars">{"<span><i></i></span>" * n}</div>{out}'
            '<button type="button" class="cs-tap prev" aria-label="Back"></button><button type="button" class="cs-tap next" aria-label="Next"></button>'
            '<div class="cs-foot"><span class="l"><button type="button" class="cs-btn ghost ic" data-fs aria-label="Full screen">⤢</button>'
            '<button type="button" class="cs-btn ghost ic" data-sound aria-pressed="false" aria-label="Music on">♪</button>'
            '<button type="button" class="cs-btn ghost" data-play>▶\ufe0e<span class="pt"> Play</span></button><span class="cs-ct" data-ct>1 of ' + str(n) + '</span></span>'
            '<span class="r"><button type="button" class="cs-btn ghost" data-back hidden aria-label="Back">←</button>'
            '<button type="button" class="cs-btn" data-go>Next →</button><a class="cs-btn" href="#watch" data-done hidden>Highlights ↓</a></span></div></div>')

# ---- game story as one scroll-down page (the owner, Nov 14; replaces the swipe cards) ----
# Order: Final score · Game of runs · How the <winner> won it · <Star>'s night · The moment · The <loser>'s side · Where they stand.
# Colors: the winner in its main color everywhere (recap scenes too); the loser grey in the winner's parts, its own color in its
# own section and in Where they stand. Every number comes from the game's verified recap config or writeup; a part is skipped
# when its data is missing, never guessed.
def poss(n): return n + ("’" if n.endswith("s") else "’s")
ZONE = {"Threes made": "three", "Free throws made": "ft", "Points in the paint": "paint"}
ZONE_KEYS = {"three": r"three|\b3s\b|from deep|outside|the arc|long range", "ft": r"\bline\b|free throw|foul", "paint": r"paint|inside|interior|\brim\b"}
EXTRA = {"Rebounds": ("rebounds", "on the boards", r"board|rebound|glass"), "Offensive rebounds": ("offensive rebounds", "on the offensive glass", r"offensive|glass|second"),
         "Assists": ("assists", "on assists", r"assist|passing|ball movement"), "Fast-break points": ("fast-break pts", "in transition", r"fast break|fast-break|transition|\bbreak\b|\bin the open floor"),
         "Bench points": ("bench pts", "off the bench", r"bench"), "Steals": ("steals", "on steals", r"steal"), "Blocks": ("blocks", "on blocks", r"block"),
         "Turnovers forced": ("turnovers forced", "on turnovers", r"turnover"), "Points off turnovers": ("pts off turnovers", "off turnovers", r"turnover"),
         "Second-chance points": ("second-chance pts", "on second chances", r"second chance|second-chance|offensive")}
ZONE_WORD = {"three": "from three", "ft": "at the line", "paint": "inside"}
ZONE_PLACE = {"three": "outside the arc", "ft": "at the line", "paint": "in the paint"}

def _sides(g, c):
    """(won, lost) stat rows from the recap config, each as (label, team's value, other team's value), from the winner's side and the loser's."""
    w = g["win"]
    if not c: return [], []
    D = c.get("D", ""); edges, gaps = _cfg_rows(D, "edges"), _cfg_rows(D, "gaps")
    if c.get("team") != w: edges, gaps = gaps, edges
    per = re.compile(r"quarter|half|overtime|\bOT\b|percentage", re.I)
    won = [(lb, a, b) for lb, a, b, u in edges if a > b and not u and not per.search(lb)]
    lost = [(lb, b, a) for lb, a, b, u in gaps if b > a and not u and not per.search(lb)]
    return won, lost

def _zone_label(z, a, b, tt):
    d = a - b
    if z == "three":
        return (f'<div class="ct-lab three ph" style="--d:.8s"><span class="ct-n">+{3 * d} pts from 3</span>'
                f'<span class="ct-s">({3 * a} vs {3 * b}) · {a} threes to {b}</span></div>')
    if z == "ft":
        return (f'<div class="ct-lab ft ph" style="--d:1.3s"><span class="ct-n sm">+{d} pts</span><span class="ct-s">at the line<br>({a} vs {b})</span></div>')
    return (f'<div class="ct-lab paint ph" style="--d:1.0s"><span class="ct-n sm">+{d} pts</span><span class="ct-s">in the paint<br>({a} vs {b})</span></div>')

def court_html(zones, other, color, other_name, lo):
    """Half court with this team's zones lit (outside the arc, the free-throw line, the paint) and a grey note where the other team won."""
    lit = {z for z, *_ in zones}; tt = _toward_ink(color, 4.5) if _lum(color.lstrip("#")) > 0.18 else color.lstrip("#")
    tt = "#" + tt.lstrip("#")
    grey, line = "#c3c5ca", "#8d95a3"
    svg = ('<svg viewBox="0 0 342 340" aria-hidden="true">'
           + (f'<rect class="ct-zone" x="0" y="0" width="342" height="330" rx="14" fill="{color}"></rect>' if "three" in lit else "")
           + '<path d="M20 330 L20 255 A151 151 0 0 1 322 255 L322 330 Z" fill="#ffffff"></path>'
           + (f'<rect class="ct-zone" x="113" y="190" width="116" height="140" fill="{color}"></rect>' if "paint" in lit else "")
           + f'<path class="{"ct-draw" if "three" in lit else ""}" d="M20 330 L20 255 A151 151 0 0 1 322 255 L322 330" fill="none" stroke="{color if "three" in lit else grey}" stroke-width="{2.5 if "three" in lit else 2}" pathLength="1"></path>'
           + f'<rect class="{"ct-draw" if "paint" in lit else ""}" x="113" y="190" width="116" height="140" fill="none" stroke="{color if "paint" in lit else grey}" stroke-width="{2.5 if "paint" in lit else 2}" pathLength="1"></rect>'
           + f'<path d="M127 190 A44 44 0 0 1 215 190" fill="none" stroke="{color if "ft" in lit else grey}" stroke-width="2"></path>'
           + f'<line x1="0" y1="330" x2="342" y2="330" stroke="{line}" stroke-width="2"></line><line x1="150" y1="318" x2="192" y2="318" stroke="{line}" stroke-width="3"></line>'
           + '<circle cx="171" cy="305" r="9" fill="none" stroke="#FF5A1F" stroke-width="3"></circle></svg>')
    labs = "".join(_zone_label(z, a, b, tt) for z, a, b in zones)
    notes = ""
    for z in other:
        if z == "paint" and "paint" not in lit: notes += f'<div class="ct-note paint ph" style="--d:1.7s">inside: the {E(poss(other_name))} ground</div>'
        if z == "three" and "three" not in lit: notes += f'<div class="ct-note three ph" style="--d:1.7s">outside: the {E(poss(other_name))} edge</div>'
    return f'<div class="ct{" lo" if lo else ""} ph" style="--d:.3s;--tc:{color};--tt:{tt}">{svg}{labs}{notes}</div>'

def _pick(rows, text, always_extra=False):
    """Rows to show: the court zones the headline talks about (all zones when it names none) and at most one other stat."""
    zones = [(ZONE[lb], a, b) for lb, a, b in rows if lb in ZONE]
    named = [z for z in zones if re.search(ZONE_KEYS[z[0]], text or "", re.I)]
    if named: zones = named
    extras = [(lb, a, b) for lb, a, b in rows if lb in EXTRA]
    ex_named = [e for e in extras if re.search(EXTRA[e[0]][2], text or "", re.I)]
    best = sorted(extras, key=lambda e: -(e[1] - e[2]) / max(1, e[2]))
    extra = (ex_named or ([] if zones and not always_extra else best))[:1 if zones else 2]
    return zones, extra

def tiles_html(rows, color):
    tt = "#" + _toward_ink(color, 4.5).lstrip("#")
    out = ""
    for i, (lb, a, b) in enumerate(rows[:2]):
        unit = EXTRA.get(lb, (lb.lower(),))[0]; d = round(0.65 + 0.5 * i, 2)
        out += (f'<div class="sd-t ph" style="--d:{d}s"><span class="sd-n" style="color:{tt}">+<span data-countto="{a - b}" data-delay="{int(d * 1000)}">{a - b}</span></span>'
                f'<span class="sd-u">{E(unit)}</span><span class="sd-d">{a} to {b}</span></div>')
    return f'<div class="sd-g">{out}</div>'

def who_led(rows, color, d0):
    tt = "#" + _toward_ink(color, 4.5).lstrip("#")
    out = ""
    for i, (n, tm, note, pts) in enumerate(rows[:3]):
        d = round(d0 + 0.3 * (i + 1), 2)
        out += (f'<div class="sd-r ph" style="--d:{d}s"><div><b>{E(n)}</b><span>{E(note.replace(", ", " · "))}</span></div>'
                f'<span class="sd-p" style="color:{tt}"><span data-countto="{pts}" data-delay="{int(d * 1000)}">{pts}</span><small>pts</small></span></div>')
    return (f'<div class="sd-k ph" style="--d:{d0}s">Who led them</div><div class="sd-rs">{out}</div>') if out else ""

def side_section(i, kick, h3, txt, rows, color, other_rows, other_name, lo, cap_lead, scorer_rows, team_name, final_txt=""):
    zones, extra = _pick(rows, h3 + " " + txt, always_extra=lo)
    other_z = [ZONE[lb] for lb, *_ in other_rows if lb in ZONE]
    parts = [f'<section class="cs-card sd" data-card="{i}"><div class="cs-kick">{E(kick)}</div><h3 class="ph" style="--d:0s">{E(h3)}</h3>']
    if txt: parts.append(f'<p class="ph" style="--d:.1s">{E(txt)}</p>')
    d_who = 1.9
    if zones:
        parts.append(court_html(zones, other_z, color, other_name, lo))
        bits = [f"+{a - b} {EXTRA[lb][0]} ({a} vs {b})" for lb, a, b in extra]
        if cap_lead:
            places = [ZONE_PLACE[z] for z, *_ in zones]; pl = _join(places); pl = pl[0].upper() + pl[1:]
            cap = f"{pl} is where the {team_name} pulled ahead." + (f" Also {_join(bits)}." if bits else "") + (f" {final_txt}" if final_txt else "")
        else:
            cap = (f"Also {_join(bits)}." if bits else "")
        if cap: parts.append(f'<p class="ct-cap ph" style="--d:1.7s">{E(cap)}</p>')
        d_who = 2.3
    elif extra:
        parts.append(f'<div class="sd-k ph" style="--d:.45s;color:{"#" + _toward_ink(color, 4.5).lstrip("#")}">Where they did well</div>' + tiles_html(extra, color))
    parts.append(who_led(scorer_rows, color, d_who))
    return "".join(parts) + "</section>"

# official accounts only: the NBA and the 30 teams
X_BY = {"nba": "NBA", "atlhawks": "Hawks", "celtics": "Celtics", "brooklynnets": "Nets", "hornets": "Hornets", "chicagobulls": "Bulls", "cavs": "Cavaliers", "dallasmavs": "Mavericks", "nuggets": "Nuggets", "detroitpistons": "Pistons", "warriors": "Warriors", "houstonrockets": "Rockets", "pacers": "Pacers", "laclippers": "Clippers", "lakers": "Lakers", "memgrizz": "Grizzlies", "miamiheat": "Heat", "bucks": "Bucks", "timberwolves": "Timberwolves", "pelicansnba": "Pelicans", "nyknicks": "Knicks", "okcthunder": "Thunder", "orlandomagic": "Magic", "sixers": "76ers", "suns": "Suns", "trailblazers": "Trail Blazers", "sacramentokings": "Kings", "spurs": "Spurs", "raptors": "Raptors", "utahjazz": "Jazz", "washwizards": "Wizards"}
def x_post(url):
    """(post id, account name) for an official account's post on X, else None"""
    m = re.match(r"https://(?:x|twitter)\.com/(\w+)/status/(\d+)", url or "")
    return (m.group(2), X_BY[m.group(1).lower()]) if m and m.group(1).lower() in X_BY else None

def x_clip(g, L, key="star", label="STAR PLAYER HIGHLIGHTS"):
    """One X clip from links.json. "star" sits inside his night section, so the deciding play keeps its own spot."""
    p = x_post(((L or {}).get(key) or {}).get("x"))
    if not p: return ""
    t = T[g["win"]]; by = E(p[1]); of = E(poss(p[1])).replace("’", "&#39;")
    return (f'<div class="mo-x" data-xid="{p[0]}" data-by="{by}" data-fallback="">'
            f'<button type="button" class="player mo-player" style="--team-grad:linear-gradient(135deg,{t["c1"]} 0%,{t["dark"]} 70%,#111214 100%)" aria-label="Watch the clip: the {of} post on X">'
            f'{COURT}<span class="pchip">{label} · {by.upper()} ON X</span><span class="pb"><svg width="24" height="26" viewBox="0 0 24 26" aria-hidden="true"><path d="M3 2L22 13L3 24Z" fill="#111214"/></svg></span>'
            f'<span class="pcap"><b>Watch the clip</b><span>The {of} clip on X.</span></span></button></div>')

def star_section(i, g, f, color, clip=""):
    st = star_stats(g["key"])
    if not st: return ""
    name, stats = st; three = f.get("three") or []
    h3 = three[0][0] if three else f"{name}."
    m_ = re.match(r"^[A-Z][\w.'’-]*(?: [A-Z][\w.'’-]*){0,2}: ", h3)
    if m_ and len(h3) > len(m_.group(0)) + 3: h3 = h3[len(m_.group(0)):]; h3 = h3[0].upper() + h3[1:]
    h3 = h3.rstrip(".") + "."
    txt = three[0][1] if three else ""
    C = 2 * 3.14159 * 42; rings = ""
    for k, (lb, v, mx) in enumerate(stats[:3]):
        mm = re.match(r"^(.*?) made of (\d+)$", lb)
        if mm: label, frac = f"{mm.group(1).lower()}<br>({v} of {mm.group(2)})", v / max(1, int(mm.group(2)))
        else: label, frac = E(lb[0].lower() + lb[1:]), (min(1, v / mx) if mx else 1)
        d = round(0.4 + 0.4 * k, 2)
        rings += (f'<div class="gn-s ph" style="--d:{d}s"><div class="gn-g"><svg viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="50" r="42" class="gn-tr"></circle>'
                  f'<circle cx="50" cy="50" r="42" class="gn-f" style="--c:{C:.1f};--off:{C * (1 - frac):.1f};--d:{d}s"></circle></svg>'
                  + (f'<span class="gn-v"><span data-countto="{v}" data-delay="{int(d * 1000)}">{v}</span></span>' if float(v).is_integer() else f'<span class="gn-v">{v}</span>')
                  + f'</div><span class="gn-l">{label}</span></div>')
    tt = "#" + _toward_ink(color, 4.5).lstrip("#")
    return (f'<section class="cs-card gn" data-card="{i}" style="--tc:{color};--tt:{tt}"><div class="cs-kick">{E(poss(_last(name)))} night</div>'
            f'<h3 class="ph" style="--d:0s">{E(h3)}</h3>' + (f'<p class="ph" style="--d:.1s">{E(txt)}</p>' if txt else "")
            + f'<div class="gn-row">{rings}</div>{clip}</section>')

def stand_section(i, g, cw, cl):
    w, l = g["win"], g["lose"]
    def col(c, color, d):
        ch = O[c]["chg"]; chs = f'{"+" if ch > 0 else "−" if ch < 0 else ""}{abs(ch)}% this week' if ch else "no change this week"
        nx = next_game(c); nxh = ""
        if nx:
            bits = nx.split(", "); nxh = E(", ".join(bits[:2])) + "".join("<br>" + E(b) for b in bits[2:])
        tt = "#" + _toward_ink(color, 4.5).lstrip("#")
        return (f'<div class="ws-c ph" style="--d:{d}s"><div class="ws-n"><i class="dot" style="{dot2(c)}"></i>{E(T[c]["name"])}</div>'
                f'<div class="ws-r">{rec(c)}</div><div class="ws-s">{E(seed(c))}</div>'
                f'<div class="ws-o"><b style="color:{tt}">{O[c]["top6"]}%</b> top-6 odds</div><div class="ws-ch {chgcls(ch)}">{chs}</div>'
                + (f'<div class="ws-x"><span>Next</span>{nxh}</div>' if nxh else "") + '</div>')
    return (f'<section class="cs-card ws" data-card="{i}"><div class="cs-kick">Where they stand</div><p class="ws-as ph" style="--d:0s">As of {E(S["updated_short"])}</p>'
            f'<div class="ws-g">{col(w, cw, .2)}{col(l, cl, .45)}</div></section>')

def flow_story(g, f, ls, R, clip, pname, pdesc, v, links=None):
    w, l = g["win"], g["lose"]; W, L = T[w]["name"], T[l]["name"]
    wq, lq = (ls["away"], ls["home"]) if w == g["away"] else (ls["home"], ls["away"])
    cw, cl = pair_colors(w, l); c = _cfg_for(g["key"]); sc = reel_scenes(g["key"])
    ws, lsc = max(g["as_"], g["hs"]), min(g["as_"], g["hs"])
    tw = "#" + _toward_ink(cw, 4.5).lstrip("#")
    q = f"&light=1&bare=1&c={cw.lstrip('#')}&ct={tw.lstrip('#')}"
    secs = []
    def scene(kick, sid, h3, foot=""):
        if sid not in sc: return ""
        src = f"{R}reels/{g['key']}/index.html?embed=1&clip={sid}&hold=1{q}"
        return (f'<section class="cs-card reel" data-card="{{i}}"><div class="cs-kick">{E(kick)}</div><h3 class="sr-only">{E(h3)}</h3>'
                f'<div class="cs-reel"><iframe data-src="{src}" title="{E(kick)}: {E(h3)}" tabindex="-1"></iframe></div>{foot}</section>')
    def own(key, kick):
        # "game" (a package of the whole game) and "coach" (a coach speaking about this game): a card of their own, title required
        t = ((links or {}).get(key) or {}).get("title"); cl_ = x_clip(g, links, key, kick.upper()) if t else ""
        return f'<section class="cs-card" data-card="{{i}}"><div class="cs-kick">{E(kick)}</div><h3>{E(t)}</h3>{cl_}</section>' if cl_ else ""
    secs.append(scene("Final score", "final", f"{W} {ws}, {L} {lsc}"))
    secs.append(own("game", "Highlights"))
    fh = FLOW_HEAD.get(g["key"])
    fl = scene("Game of runs · score by quarter", "flow", "Score by quarter")
    if fl and fh:
        fl = fl.replace('<h3 class="sr-only">Score by quarter</h3>', f'<h3>{E(fh[0])}</h3><p>{E(fh[1])}</p>', 1)
    if not fl:
        k, title, txt, html = card_flow(g, wq, lq, c, cw, cl)
        fl = (f'<section class="cs-card" data-card="{{i}}"><div class="cs-kick">Game of runs · score by quarter</div><h3>{E(title)}</h3>'
              f'<p>{E(txt)}</p><div class="cs-viz">{html}</div></section>')
    secs.append(fl)
    won, lost = _sides(g, c)
    if not won and f.get("battle"):
        la = (f.get("battle_labels") or [w, l])[0]
        rows = [(k, (a if la == w else b), (b if la == w else a)) for k, a, b in f["battle"]]
        won = [(k, a, b) for k, a, b in rows if a > b]; lost = [(k, b, a) for k, a, b in rows if b > a]
    three = f.get("three") or []
    _per = re.compile(r"quarter|half|overtime|\bOT\b", re.I)
    h3w = (three[2][0].rstrip(".") + ".") if len(three) > 2 and not _per.search(three[2][0]) else f"How the {W} won it."
    wtop = [r for r in (f.get("top") or []) if r[1] == w]
    final_txt = f"Enough to win {ws}–{lsc}." if ws - lsc <= 5 else ""
    secs.append(side_section("{i}", f"How the {W} won it", h3w, "", won, cw, lost, L, False, True, wtop, W, final_txt))
    # a star clip goes in the page's star section; one of another player ("title" set) gets its own card, still before the moment
    st = (links or {}).get("star") or {}; sclip = x_clip(g, links)
    ss = star_section("{i}", g, f, cw, "" if st.get("title") else sclip)
    secs.append(ss)
    if sclip and st.get("title"):
        secs.append(f'<section class="cs-card" data-card="{{i}}"><div class="cs-kick">Star player highlights</div><h3>{E(st["title"])}</h3>{sclip}</section>')
    short_link = (f'<span class="ytpair cs-short"><a class="pill sm" href="https://youtube.com/shorts/{v}" target="_blank" rel="noopener">▶ Watch on YouTube</a>{sub_btn()}</span>' if v else "")
    foot = f'<div class="cs-rfoot"><p class="cs-fine">Original illustration from written accounts; not traced from footage, not to scale.</p>{short_link}</div>'
    mo = scene("The moment", "play", (pname or "The play"), foot)
    ph = PLAY_HEAD.get(g["key"])
    if mo and ph:
        mo = mo.replace(f'<h3 class="sr-only">{E(pname or "The play")}</h3>', f'<h3>{E(ph[0])}</h3><p>{E(ph[1])}</p>', 1)
    # the day's Short in one of the two new styles (Dec 24): its play as a small, silent, looping clip made by
    # kit/make_styled_short.py --clip; from Dec 30 every other game gets one too (kit/make_moment.py). No clip = the reel's drawing
    if os.path.isfile(f"reels/{g['key']}/moment.mp4"):
        hd = ph or ((pname or "The play") + ".", re.split(r" (?:Drawn|An original)\b", pdesc or "")[0])
        mo = (f'<section class="cs-card" data-card="{{i}}"><div class="cs-kick">The moment</div><h3>{E(hd[0])}</h3>' + (f'<p>{E(hd[1])}</p>' if hd[1] else "")
              + f'<div class="cs-phone"><video data-mv src="{R}reels/{g["key"]}/moment.mp4" poster="{R}reels/{g["key"]}/moment.jpg" muted loop playsinline preload="none" aria-label="The play of the game, drawn in motion"></video></div>{foot}</section>')
    m = (links or {}).get("moment")
    xm = x_post((m or {}).get("x"))
    if xm:
        # the real play: the NBA's own post on X, loaded in X's player only after a tap (nothing downloaded)
        pl = (c or {}).get("play") if isinstance((c or {}).get("play"), dict) else {}
        strip = ""
        if pl.get("m0") and pl.get("m1"):
            strip = (f'<div class="mo-strip"><span>{E(pl["m0"])}</span><span class="mo-ar" aria-hidden="true">→</span>'
                     f'<b style="color:{tw}">{E(pl["m1"])}</b>' + (f'<span class="mo-when">{E(pl["subP"])}</span>' if pl.get("subP") else "") + '</div>')
        how = f'<p class="mo-how">{E(pl["cap2"])}</p>' if pl.get("cap2") else ""
        by = xm[1]
        # "title": the clip is a highlight, not the play that decided the game. The card takes the clip's own title and the
        # deciding play stays below as text, so the page never calls another play the deciding one.
        other = m.get("title")
        if other:
            strip = ""
            how = f'<p class="mo-how" style="margin-top:14px"><b>The play that decided it:</b> {E(pl["subP"])}.' + (f' {E(pl["cap2"])}' if pl.get("cap2") else "") + '</p>' if pl.get("subP") else ""
        # "tag": the owner's clip tags (Dec 29), shown as the card's label; no tag keeps "The moment"
        kick = m.get("tag") or "The moment"
        head, chip, say = (other, "HIGHLIGHT", "Watch the clip") if other else ((pname or "The play") + ".", "THE REAL PLAY", "Watch the real play")
        # if X can't load: the inked clip when there is one (Dec 30), else the reel's drawing
        fb = (f'{R}reels/{g["key"]}/moment.mp4' if os.path.isfile(f"reels/{g['key']}/moment.mp4") else f'{R}reels/{g["key"]}/index.html?embed=1&clip=play&hold=1{q}' if "play" in sc else "")
        mo = (f'<section class="cs-card" data-card="{{i}}"><div class="cs-kick">{E(kick)}</div><h3>{E(head)}</h3>'
              f'<div class="mo-x" data-xid="{xm[0]}" data-by="{E(by)}" data-fallback="{E(fb)}"' + (f' data-fbtitle="{E((pname or "The play") + ".")}"' if other else "") + '>'
              f'<button type="button" class="player mo-player" style="--team-grad:linear-gradient(135deg,{T[w]["c1"]} 0%,{T[w]["dark"]} 70%,#111214 100%)" aria-label="{say}: the {E(poss(by)).replace("’", "&#39;")} post on X">'
              f'{COURT}<span class="pchip">{chip} · {E(by.upper())} ON X</span><span class="pb"><svg width="24" height="26" viewBox="0 0 24 26" aria-hidden="true"><path d="M3 2L22 13L3 24Z" fill="#111214"/></svg></span>'
              f'<span class="pcap"><b>{say}</b><span>The {E(poss(by)).replace("’", "&#39;")} clip on X.</span></span></button></div>'
              f'{strip}{how}' + (f'<div class="cs-rfoot">{short_link}</div>' if short_link else "") + '</section>')
    elif m and m.get("id") and m.get("start") is not None and m.get("end"):
        # the real play: the NBA's own YouTube video, cued to the moment, in YouTube's player after a tap
        pl = (c or {}).get("play") if isinstance((c or {}).get("play"), dict) else {}
        strip = ""
        if pl.get("m0") and pl.get("m1"):
            strip = (f'<div class="mo-strip"><span>{E(pl["m0"])}</span><span class="mo-ar" aria-hidden="true">→</span>'
                     f'<b style="color:{tw}">{E(pl["m1"])}</b>' + (f'<span class="mo-when">{E(pl["subP"])}</span>' if pl.get("subP") else "") + '</div>')
        how = f'<p class="mo-how">{E(pl["cap2"])}</p>' if pl.get("cap2") else ""
        mo = (f'<section class="cs-card" data-card="{{i}}"><div class="cs-kick">The moment</div><h3>{E((pname or "The play") + ".")}</h3>'
              f'<button type="button" class="player mo-player" data-yt="{E(m["id"])}" data-start="{int(m["start"])}" data-end="{int(m["end"])}" '
              f'style="--team-grad:linear-gradient(135deg,{T[w]["c1"]} 0%,{T[w]["dark"]} 70%,#111214 100%)" aria-label="Play the real play: the NBA&#39;s video of it on YouTube">'
              f'{COURT}<span class="pchip">THE REAL PLAY · NBA ON YOUTUBE</span><span class="pb"><svg width="24" height="26" viewBox="0 0 24 26" aria-hidden="true"><path d="M3 2L22 13L3 24Z" fill="#111214"/></svg></span>'
              f'<span class="pcap"><b>Watch the real play</b><span>{E(m.get("from") or "From the NBA on YouTube")}. Tap to play here.</span></span></button>'
              f'{strip}{how}' + (f'<div class="cs-rfoot">{short_link}</div>' if short_link else "") + '</section>')
    if not mo and clip:
        mo = (f'<section class="cs-card" data-card="{{i}}"><div class="cs-kick">The moment</div><h3>{E((pname or "The play") + ".")}</h3>'
              + (f'<p>{E(pdesc)}</p>' if pdesc else "") + f'<div class="cs-phone"><iframe data-src="{clip}" title="The play of the game, drawn" allow="autoplay"></iframe></div>{foot}</section>')
    secs.append(mo)
    secs.append(own("coach", "Coaches corner"))
    ltop = [r for r in ((f.get("loser") or {}).get("top") or []) if r[1] == l]
    zl, exl = _pick(lost, "", always_extra=True)
    words = [ZONE_WORD[z] for z, *_ in zl] + [EXTRA[lb][1] for lb, *_ in exl]
    ga = got_away(lq, wq, g["ot"])
    h3l, txl = (f"Won {_join(words)}.", ga) if words else (ga, "")
    if lost or ltop:
        secs.append(side_section("{i}", f"The {poss(L)} side", h3l, txl, lost, cl, won, W, True, False, ltop, L))
    secs.append(stand_section("{i}", g, cw, cl))
    secs = [x for x in secs if x]
    out = "".join(x.replace('data-card="{i}"', f'data-card="{n}"') for n, x in enumerate(secs))
    snd = (f'<button type="button" class="flow-snd" data-flowsnd="{R}audio/courtside-breakbeat.mp3" aria-pressed="false" aria-label="Turn music on">'
           '<span class="eq" aria-hidden="true"><i></i><i></i><i></i></span><span class="t">Music</span></button>')
    return f'<div class="cs flow" data-flow><span class="rail" aria-hidden="true"></span>{out}{snd}</div>'

COURT = '<svg class="pcourt" viewBox="0 0 350 197" preserveAspectRatio="xMidYMid slice" fill="none" aria-hidden="true"><g stroke="rgba(255,255,255,.14)" stroke-width="1.5"><path d="M175 0V197"/><circle cx="175" cy="98" r="34"/><rect x="0" y="62" width="62" height="72"/><rect x="288" y="62" width="62" height="72"/><path d="M0 18H24A86 86 0 0 1 24 178H0M350 18H326A86 86 0 0 0 326 178H350"/></g></svg>'
for g in GAMES:
    R = "../../"
    a, h, w, l = g["away"], g["home"], g["win"], g["lose"]
    ws, lsc = max(g["as_"], g["hs"]), min(g["as_"], g["hs"])
    margin = ws - lsc
    auto = f"{T[w]['city']} beat {T[l]['city']} {ws}–{lsc}{ot_words(g)}, a {'one-point' if margin == 1 else str(margin) + '-point'} {'road' if w == a else 'home'} win. The {T[w]['name']} move to {g['rec'][w]}; the {T[l]['name']} fall to {g['rec'][l]}."
    f = S["featured"].get(g["key"]); ls = S["linescores"].get(g["key"])
    def _words(t): return set(re.findall(r"[a-z0-9]+", t.lower())) - {"a", "an", "the", "in", "of", "it", "and", "to"}
    dek = (f or {}).get("dek") or ""
    if not dek or len(_words(headline(g)) & _words(dek)) >= 0.6 * max(1, len(_words(headline(g)))): dek = auto
    L = LINKS.get(g["key"], {})
    v = g["video"]
    # 2 · the play of the game: our Short's animation when there is one, else the reel's play scene on a loop
    clip = None
    if os.path.isfile(f"src/anim/short-{g['key']}.html"):
        clip = f"{R}anim/short-{g['key']}.html?short=1"
    elif g["key"] in CLIP_OK:
        clip = f"{R}reels/{g['key']}/index.html?embed=1&clip=play"
    pname, pdesc = play_scene(g["key"])
    nsec = 0
    story = play = ""
    if f and ls:
        story = f'<section id="story" class="cs-sec">{flow_story(g, f, ls, R, clip, pname, pdesc, v, L)}</section>'
    nsec += 1
    day = datetime.date.fromisoformat(g["date"]).strftime("%B %-d %Y")
    pg = (f'https://www.youtube.com/watch?v={L["postgame"]}' if L.get("postgame") else
          "https://www.youtube.com/results?search_query=" + quote_plus(f'{T[w]["name"]} {T[l]["name"]} postgame interviews {day}'))
    hl_url = (f'https://www.youtube.com/watch?v={L["highlights"]}' + (f'&t={int(L["start"])}s' if L.get("start") else '')) if L.get("highlights") else yt(g)
    se = (f' data-start="{int(L["start"])}"' if L.get("start") is not None else '') + (f' data-end="{int(L["end"])}"' if L.get("end") else '')
    from_txt = f'From the NBA’s nightly recap. Tap to play here.' if L.get("from") else 'Tap to play here.'
    embed = (f'<button type="button" class="player" data-yt="{E(L["highlights"])}"{se} style="--team-grad:linear-gradient(135deg,{T[w]["c1"]} 0%,{T[w]["dark"]} 58%,{T[l]["dark"]} 82%,{T[l]["c1"]} 100%)" aria-label="Play the official {E(T[a]["name"])} at {E(T[h]["name"])} highlights">'
             f'{COURT}<span class="pchip">OFFICIAL · NBA ON YOUTUBE</span><span class="pb"><svg width="24" height="26" viewBox="0 0 24 26" aria-hidden="true"><path d="M3 2L22 13L3 24Z" fill="#111214"/></svg></span>'
             f'<span class="pcap"><b>{E(T[a]["name"])} at {E(T[h]["name"])} · full game highlights</b><span>{from_txt}</span></span></button>') if L.get("highlights") else ""
    watch = f'''<section id="watch"><div class="watchsec"><p class="k">Full game highlights and postgame</p><h2 class="h2">Full game highlights.</h2>{embed}
<a class="wrow" href="{hl_url}" target="_blank" rel="noopener"><span class="ic">▶</span><span class="tx">Full game highlights on YouTube</span><span class="ar">↗</span></a>
<a class="wrow" href="{pg}" target="_blank" rel="noopener"><span class="ic">▶</span><span class="tx">Postgame interviews on YouTube</span><span class="ar">↗</span></a></div></section>'''
    top_flag = '<span class="flag" style="margin-left:8px">Top game</span>' if g in LAST_R[:1] else ''
    head = f'''<nav aria-label="Breadcrumb" class="crumbs"><a href="{R}last-night/index.html">Games</a><span>/</span><a href="{R}teams/{T[a]["slug"]}/index.html">{E(T[a]["name"])}</a><span>at</span><a href="{R}teams/{T[h]["slug"]}/index.html">{E(T[h]["name"])}</a></nav>
<section><div class="hftop">{tchip(w, ws)}{tchip(l, lsc, lose=True)}{top_flag}</div>
<h1 class="gh1">{E(headline(g))}</h1><div class="hfmeta" style="margin-bottom:10px">{E(meta(g))}</div>
<p class="lead">{E(dek)}</p></section>'''
    _c = _cfg_for(g["key"]) or {}
    _paras = [re.sub(r"drawn as a team-colou?r silhouette( in the kit)?", "drawn in the kit with our default skin tone", p) for p in (_c.get("notes") or [])
              if not p.startswith("The music")] if not _c.get("sources") else []
    srcbox = sources_toggle(_c.get("sources"), _paras, sub="box score, game stories and the drawn play")
    body = head + story + play + watch + srcbox + closer(R)
    page(f"games/{g['slug']}/index.html", f"{T[a]['name']} {g['as_']}, {T[h]['name']} {g['hs']} · Box & Motion Hoops", body, active="Last Night", desc=dek)

# ---- your team: merged into the Teams page (owner, Nov 15); the old address forwards to Teams, your teams first ----
R = "../"
body = ('<section><p class="k">Your teams</p><h1 class="h1">Your teams moved.</h1><p class="lead">They now sit at the top of '
        '<a href="../teams/index.html#yours">Teams</a>, with every team below to follow.</p></section>'
        '<script>location.replace("../teams/index.html#yours")</script>')
page("your-team/index.html", "Your teams · Box & Motion Hoops", body, active="Teams", index=False)

# ---- teams index ----
def tcard2(c, R):
    return (f'<div class="tcard2" data-team-card="{c}" style="--team-grad:{grad(c)}"><span class="tseed">{S["seeds"][c]}</span>'
            f'<a class="tinfo" href="{R}teams/{T[c]["slug"]}/index.html"><div class="tnm"><i class="dot" style="{dot2(c)}"></i>{E(T[c]["city"])} {E(T[c]["name"])}</div><div class="trc">{rec(c)} · top-6 odds {O[c]["top6"]}%</div></a>{star_btn(c)}</div>')
R = "../"
panes = "".join(f'<div class="tgrid{" hidden" if conf == "West" else ""}" data-pane="conf" data-value="{conf}">{"".join(tcard2(c, R) for c in sorted([c for c in T if T[c]["conf"] == conf], key=lambda c: S["seeds"][c]))}</div>' for conf in ("East", "West"))
body = f'''<section><p class="k">Standings · after {S['updated'].replace('after ', '')}</p><h1 class="h1">All 30 teams.</h1>
<p class="lead">Follow your teams and they show up first, here and across the site, in their colors. Saved on this device, no sign-up.</p>
<div class="row" style="margin-top:16px"><a class="pill sm" href="../odds/index.html">Playoff odds →</a></div></section>
<section id="yours" class="yours"><div class="sh2"><p class="k">Your teams</p></div><p class="dim" id="yt-empty" style="margin:8px 0 0">Tap ★ Follow on any team below and it shows up here, with its last game, next game and playoff odds.</p><div class="ytgrid" id="yt-cards" style="margin-top:12px"></div></section>
<section><div class="tabs" data-tabs="conf" style="margin-bottom:16px"><button class="pill on" data-tab="East">East</button><button class="pill" data-tab="West">West</button></div>{panes}</section>'''
page("teams/index.html", "Teams · Box & Motion Hoops", body, active="Teams")

def team_calendar(R, c):
    """A team's season as month calendars (newest first): opponent and W/L on each game day, tap for the game page."""
    by = {g["date"]: g for g in team_games(c)}
    out = []
    for ym in sorted({d[:7] for d in by}, reverse=True):
        y, m = map(int, ym.split("-"))
        first = datetime.date(y, m, 1)
        nxt = datetime.date(y + (m == 12), m % 12 + 1, 1)
        cells, w, l = ['<span></span>'] * first.weekday(), 0, 0
        for day in range(1, (nxt - first).days + 1):
            d = f"{ym}-{day:02d}"; g = by.get(d)
            if not g: cells.append(f'<span class="off">{day}</span>'); continue
            r, sc, opp = result_for(g, c); w += r == "W"; l += r == "L"
            o = ("@" + g["home"]) if c == g["away"] else g["away"]
            lab = E(f"{WEEKDAY(d)}: {r} {sc} {opp}")
            cells.append(f'<a class="{"win" if r == "W" else "loss"}" href="{R}games/{g["slug"]}/index.html" title="{lab}" aria-label="{lab}"><small>{day}</small><b class="op">{o}</b><b class="wl">{r}</b></a>')
        out.append(f'<div class="card pad cal tcal"><p class="k">{first.strftime("%B %Y")}<span>{w}–{l}</span></p><div class="cal-g">{"".join(f"<b>{x}</b>" for x in "MTWTFSS")}{"".join(cells)}</div></div>')
    return f'<div class="cal-row">{"".join(out)}</div>'

# ---- team pages ----
for c, t in T.items():
    R = "../../"
    nx = next_game(c)
    band = f'''<section class="band" style="background:radial-gradient(90% 140% at 85% 0%,{t['c1']} 0%,{t['dark']} 80%)"><div class="w">
<div class="between"><div><p class="k">{E(t['city'])} · {t['div']} division</p><div class="tname">{ball(c, 64)}<h1 class="h1" style="font-size:clamp(52px,10vw,120px);margin-bottom:0">{E(t['name'])}</h1></div></div>
<button type="button" class="pill star" data-team="{c}" aria-pressed="false">★ <span class="lbl">Follow</span></button></div>
<div class="stats"><div><span class="n">{rec(c)}</span><br><span style="opacity:.8">{seed(c)}</span></div>
<a href="{R}odds/index.html"><span class="n">{O[c]['top6']}%</span><br><span style="opacity:.8">top-6 odds · {chg(O[c]['chg']) if O[c]['chg'] else 'no change'} this week →</span></a>
<div><span class="n">{O[c]['wins']}</span><br><span style="opacity:.8">projected wins</span></div>
{f'<div><span class="n" style="font-size:22px">Next</span><br><span style="opacity:.85">{E(nx)}</span></div>' if nx else ''}</div></div></section>'''
    cards = "".join(hf_card(g, R) for g in team_games(c)[:3])
    learn = [x for x in LEARN if (x[3].endswith("· " + t["name"]) or (c == "LAL" and "Luka" in x[2]))]
    for m in MOVES:
        if m["team"] == c and not any(x[4].endswith(m["slug"] + "/index.html") for x in learn):
            learn.append((m["published"], "move", m["title"], f"Signature move · {m['player']}", f'moves/{m["slug"]}/index.html', _thumb(m["anim"])))
    learn_html = ('<div class="lib">' + "".join(learn_card(R, x) for x in learn) + '</div>') if learn else f'<div class="card pad empty"><b>Moves and plays coming</b><p class="dim" style="margin:6px 0 0">When a {E(t["name"])} player or coach does something worth seeing again, we draw it. Follow the {E(t["name"])} to see it first.</p></div>'
    body = f'''<section class="tfirst"><div class="shead"><div><p class="k">Final</p><h2 class="h2">Latest.</h2></div></div>
<div class="hfgrid latest">{cards or '<p class="dim">No games yet.</p>'}</div></section>
{f'<section id="season"><div class="shead"><div><p class="k">Game by game</p><h2 class="h2">The season.</h2><p class="lead">Tap a date for that game. @ means away. Games since {WEEKDAY(GAMES[0]["date"])}.</p></div></div>{team_calendar(R, c)}</section>' if cards else ''}
<section><div class="shead"><div><p class="k">Players and coach</p><h2 class="h2">Drawn.</h2></div></div>{learn_html}</section>'''
    page(f"teams/{t['slug']}/index.html", f"{t['city']} {t['name']} · Box & Motion Hoops", body, active="Teams",
         desc=f"{t['city']} {t['name']}: record, playoff odds, every game's story and the plays that decided them.", band=band)

# ---- odds ----
R = "../"
def otable(conf, hidden=False):
    rows = "".join(f'''<tr data-team="{c}" style="--team-grad:{grad(c)};--tc:{T[c]['c1']}"><td><a href="{R}teams/{T[c]['slug']}/index.html"><i class="dot" style="{dot2(c)}"></i><b>{E(T[c]['name'])}</b></a></td><td class="dim">{rec(c)}</td>
<td style="width:36%"><div class="bar"><span style="width:{O[c]['top6']}%"></span></div></td><td class="num"><b class="n" style="font-size:18px">{O[c]['top6']}%</b></td>
<td class="num hide-sm">{O[c]['top10']}%</td><td class="num hide-sm">{O[c]['wins']}</td><td class="num {chgcls(O[c]['chg'])}">{chg(O[c]['chg'])}</td></tr>''' for c in sorted([c for c in T if T[c]["conf"] == conf], key=lambda c: (-O[c]["top6"], -O[c]["top10"])))
    return f'<div class="tbox{" hidden" if hidden else ""}" data-pane="conf" data-value="{conf}"><div class="scroll"><table class="otable"><tr><th>Team</th><th>Record</th><th>Top-6 seed</th><th></th><th class="num hide-sm">Play-in+</th><th class="num hide-sm">Proj. wins</th><th class="num">This week</th></tr>{rows}</table></div></div>'
body = f'''<section><p class="k">Updated {S['updated']}</p><h1 class="h1">Current playoff odds <span class="h1s">(top-6 seed)</span></h1>
<p class="lead">Each team’s chance of a top-6 seed (a guaranteed playoff spot) and of the play-in or better. “This week” is the change since Monday morning. Your teams are in color.</p>
<div class="tabs" data-tabs="conf" style="margin-top:18px"><button class="pill on" data-tab="East">East</button><button class="pill" data-tab="West">West</button></div></section>
<section>{otable("East")}{otable("West", True)}</section>
<section class="card pad"><b>How the odds work</b><p class="dim" style="margin:6px 0 0">Each team starts from a projected win total and is updated with every result (the projection counts like 30 games, so early records move it but don't take over). We then simulate the rest of the 82-game season 20,000 times, with some uncertainty in every team's strength, and count how often each team finishes top six and top ten in its conference. This is model v0: it uses records only, not injuries, schedule strength or point differential.</p></section>
{sources_toggle([["FOX Sports NBA standings", "https://www.foxsports.com/nba/standings", "Wins, losses and conference rank after each night (backup: CBS Sports standings)"],
                 ["CBS Sports NBA standings", "https://www.cbssports.com/nba/standings/", "Backup standings when FOX hasn't updated yet"],
                 ["Game results: our nightly box-score feed", "", "Last night's scores, checked against the standings before anything changes"],
                 ["Box & Motion playoff model v0", "", "Projected win totals saved Oct 30, updated with every result; 20,000 simulations of the rest of the season"]])}'''
page("odds/index.html", "Current playoff odds · Box & Motion Hoops", body, active="Odds")

# ---- Learn (the old Deep dives page lives on at /deep-dives/ too) ----
R = "../"
chips = "".join(f'<button type="button" class="chip{" on" if k == "all" else ""}" data-filter="{k}">{E(lbl)}</button>' for k, lbl in KINDS if k == "all" or any(x[1] == k for x in LEARN))
learn_body = lambda R: f'''<section><p class="k">Film Room</p><h1 class="h1">Breaking down the tape.</h1>
<p class="lead">Signature moves, set plays, coach’s boards, trends and scouting reports, drawn so you can actually see them.</p></section>
<section><div class="row" style="margin-bottom:18px">{chips}</div><div class="lib" data-lib>{"".join(learn_card(R, x) for x in LEARN)}</div></section>
{closer(R)}'''
page("learn/index.html", "Film Room · Box & Motion Hoops", learn_body(R), active="Learn")
page("deep-dives/index.html", "Film Room · Box & Motion Hoops", learn_body(R), active="Learn", canonical="learn/index.html")

# ---- player: Luka ----
R = "../../"
LOG = [("Oct 21","vs. Warriors","W 127–105",28,8,7,"7–18","5–12",6,None),("Oct 23","vs. Clippers","W 125–117",23,6,7,"8–21","2–8",11,None),
       ("Oct 25","at Jazz","W 132–123",52,8,10,"17–30","8–18",4,None),("Oct 27","vs. Blazers","L 129–136",41,5,9,"12–22","6–15",2,None),
       ("Oct 28","at Clippers","W 103–87",None,None,None,None,None,None,"DNP · back tightness"),("Oct 30","at Warriors","L 95–112",37,None,None,None,None,None,None),
       ("Nov 1","vs. Raptors","W 131–125",45,15,6,"12–23","8–12",None,None),("Nov 2","vs. Heat","W 138–117",42,7,13,"14–24","6–15",2,None),
       ("Nov 4","at Kings","W 116–103",40,9,7,"11–23","6–13",6,None),("Nov 6","vs. Blazers","W 124–118",53,5,5,"17–33","5–15",3,"2026-11-06-trail-blazers-at-lakers")]
pts = [x[3] for x in LOG if x[3] is not None]; avg = sum(pts) / len(pts)
def flag(p):
    if p is None: return '<span class="tag ghost">DNP</span>'
    if p - avg >= 10: return '<span class="tag hot">Hot night</span>'
    if avg - p >= 10: return '<span class="tag ghost">Quiet night</span>'
    return ""
dash = lambda v: "—" if v is None else v
logrows = "".join(f'<tr><td>{d}</td><td>{o}</td><td>{r}</td><td class="num"><b>{"DNP" if p is None else p}</b></td><td class="num">{dash(rb)}</td><td class="num">{dash(a)}</td><td class="num">{dash(fg)}</td><td class="num">{dash(tp)}</td><td class="num">{dash(to)}</td><td>{flag(p)}</td></tr>' for d,o,r,p,rb,a,fg,tp,to,n in reversed(LOG))
hot = [x for x in LOG if x[3] is not None and x[3]-avg >= 10]
HOTS = ", ".join(str(x[3]) + " " + x[1] for x in hot)
body = f'''{learn_crumbs(R, f'<a href="{R}teams/lakers/index.html">Lakers</a>', '<span>Luka Dončić</span>')}
<section style="display:flex;flex-wrap:wrap;gap:32px;align-items:flex-end"><div class="sec" style="flex:999 1 480px;gap:12px"><p class="k">Scouting report · games through Nov 6</p>
<h1 class="h1">Luka Dončić.</h1>
<p class="lead" style="font-size:20px;max-width:34em">The league's leading scorer. He makes defenses choose between the drive and the step-back, then punishes whichever they pick. He has scored 40 or more in six of his last seven games.</p>
<p class="dim" style="margin:0">No. 77 · Lakers · 6′8″ · 9th NBA season</p></div>
<div style="flex:1 1 280px;display:grid;grid-template-columns:1fr 1fr;gap:12px">
<div class="card pad"><span class="n" style="font-size:44px;color:#552583">{avg:.1f}</span><br><span class="dim">points per game</span></div>
<div class="card pad"><span class="n" style="font-size:44px">{len(pts)}</span><br><span class="dim">games played</span></div>
<div class="card pad"><span class="n" style="font-size:44px">53</span><br><span class="dim">season high</span></div>
<div class="card pad"><span class="n" style="font-size:44px">{rec('LAL')}</span><br><span class="dim">Lakers record</span></div></div></section>
<section class="movesec rev"><div class="mvtext"><p class="k">Signature move</p><h2 class="h2">The step-back three.</h2>
<p class="lead">He sells the drive with a hard jab, crosses the ball back between his legs to his left as he hops back off both feet, and rises before the defender recovers. At 6-foot-8 he releases over most guards, so a late contest rarely bothers the shot.</p>
<div class="row">{short_btn("5FgwWO0aF8s")}</div></div>
<div class="mvanim">{anim_frame(R, "luka-stepback.html", "Animated illustration of Luka Dončić's step-back three", "reels/soundtrack.mp3")}</div></section>
<section class="sec"><h2 class="h2">Game log.</h2>
<div class="tbox"><div class="scroll"><table class="otable" style="min-width:720px"><tr><th>Date</th><th>Game</th><th>Result</th><th class="num">Pts</th><th class="num">Reb</th><th class="num">Ast</th><th class="num">FG</th><th class="num">3PT</th><th class="num">TO</th><th>Flag</th></tr>{logrows}</table></div></div>
<p class="dim" style="margin:0;font-size:14px">Flags are automatic: any game 10 or more points from his season average ({avg:.1f}). Hot nights so far: {HOTS}. A dash means the stat isn't in our feed yet.</p></section>
{sources_toggle([["Our nightly box-score feed", "", "Every game in the log, his season average and the hot/quiet flags"]], sub="where the game log comes from")}'''
page("players/luka-doncic/index.html", "Luka Dončić scouting report · Box & Motion Hoops", body, active="Learn",
     desc=f"Luka Dončić: {avg:.1f} points per game, game log, hot and quiet nights, and the step-back.")

# ---- player reports from data/players/<slug>.json (the weekly hot-player report) ----
for P in PLAYERS:
    c = P["team"]; t = T[c]
    stats = "".join(f'<div class="card pad"><span class="n" style="font-size:44px{";color:" + t["c1"] if i == 0 else ""}">{E(v)}</span><br><span class="dim">{E(l)}</span></div>' for i, (v, l) in enumerate(P["stats"]))
    # His week (the owner, Nov 21): his points sit right after the game so phones see them without scrolling,
    # and each game links to our recap when we have one (matched by date and team, never guessed)
    def wk_game(r):
        try: d = datetime.datetime.strptime(f'{r[0]} {P["published"][:4]}', "%b %d %Y").date().isoformat()
        except ValueError: return None
        return next((x for x in GAMES if x["date"] == d and c in (x["home"], x["away"])), None)
    def wk_row(r):
        g = wk_game(r); gm = E(r[1])
        if g: gm = f'<a href="{R}games/{g["slug"]}/index.html">{gm} →</a>'
        rest = "".join(f'<td class="num hide-sm">{E("—" if v is None else str(v))}</td>' for v in r[4:])
        return f'<tr><td>{E(r[0])}</td><td>{gm}</td><td class="num"><b>{E(str(r[3]))}</b></td><td>{E(r[2])}</td>{rest}</tr>'
    logrows = "".join(wk_row(r) for r in P["log"])
    steps = "".join(f'<li><b>{E(a)}.</b> {E(b2)}</li>' for a, b2 in P["move"]["steps"])
    body = f'''{learn_crumbs(R, f'<a href="{R}teams/{t["slug"]}/index.html">{E(t["name"])}</a>', f'<span>{E(P["name"])}</span>')}
<section style="display:flex;flex-wrap:wrap;gap:32px;align-items:flex-end"><div class="sec" style="flex:999 1 480px;gap:12px"><p class="k">Scouting report · {E(P['week'])}</p>
<h1 class="h1">{E(P['name'])}.</h1><p class="lead" style="font-size:20px">{E(P['lede'])}</p><p class="dim" style="margin:0">{E(P['bio'])}</p></div>
<div style="flex:1 1 280px;display:grid;grid-template-columns:1fr 1fr;gap:12px">{stats}</div></section>
<section class="movesec rev"><div class="mvtext"><p class="k">{E(P['move'].get('kicker', 'Signature move'))}</p><h2 class="h2">{E(P['move']['title'])}.</h2><p class="lead">{E(P['move']['text'])}</p>
<ol class="beats">{steps}</ol><div class="row">{short_btn(P["move"].get("youtube"))}</div></div>
<div class="mvanim">{anim_frame(R, P['move']['anim'], P['name'] + ': ' + P['move']['title'], "reels/soundtrack.mp3")}</div></section>
<section class="sec"><h2 class="h2">His week.</h2>
<div class="tbox"><div class="scroll"><table class="otable wk"><tr><th>Date</th><th>Game</th><th class="num">Pts</th><th>Result</th><th class="num hide-sm">Reb</th><th class="num hide-sm">Ast</th><th class="num hide-sm">FG</th><th class="num hide-sm">3PT</th></tr>{logrows}</table></div></div></section>
{sources_toggle(P["sources"], note=P.get("note"))}'''
    page(f"players/{P['slug']}/index.html", f"{P['name']} scouting report · Box & Motion Hoops", body, active="Learn", desc=P["lede"])

# ---- signature moves ----
for m in MOVES:
    t = T[m["team"]]
    steps = "".join(f'<li><b>{E(a)}.</b> {E(b2)}</li>' for a, b2 in (st[-2:] for st in m["steps"]))
    body = f'''{learn_crumbs(R, f'<a href="{R}teams/{t["slug"]}/index.html">{E(t["name"])}</a>', f'<span>{E(m["player"])}</span>')}
<section><p class="k">Signature move · {E(t['city'])} {E(t['name'])}{' · No. ' + E(m['number']) if m['number'] else ''}</p>
<h1 class="h1">{E(m['title'])}.</h1><p class="lead" style="font-size:20px">{E(m['dek'])}</p></section>
<section class="movesec"><div class="mvanim">{anim_frame(R, m['anim'], m['player'] + ': ' + m['title'], "reels/soundtrack.mp3")}</div>
<div class="mvtext"><ol class="beats">{steps}</ol>
<div class="row">{short_btn(m.get("youtube"))}<a class="pill" href="{R}teams/{t['slug']}/index.html">{E(t['name'])} page →</a></div></div></section>
{closer(R)}'''
    page(f"moves/{m['slug']}/index.html", f"{m['player']}: {m['title']} · Box & Motion Hoops", body, active="Learn", desc=m["dek"])

# ---- X's and O's explainers ----
for x in XO:
    body = f'''{learn_crumbs(R, "<span>X’s &amp; O’s</span>")}
<section><p class="k">X’s &amp; O’s · the playbook</p><h1 class="h1">{E(x['title'])}</h1><p class="lead" style="font-size:20px">{E(x['sub'])}.</p></section>
<section class="sec">{anim_frame(R, x['anim'], x['title'])}
<div class="row">{short_btn(x.get("youtube"))}<a class="pill" href="{R}learn/index.html">More in the Film Room →</a></div></section>
{closer(R)}'''
    page(f"xo/{x['slug']}/index.html", f"{x['title']} · Box & Motion Hoops", body, active="Learn", desc=f"{x['title']} {x['sub']}, explained in motion.")

# ---- trend boards ----
def _trend_src(x):
    try: return json.load(open(x["config"])).get("sources", "")
    except Exception: return ""
for x in TRENDS:
    t = T[x["team"]]
    body = f'''{learn_crumbs(R, f'<a href="{R}teams/{t["slug"]}/index.html">{E(t["name"])}</a>', "<span>Trend board</span>")}
<section><p class="k">Trend board · good, lucky or in trouble?</p><h1 class="h1">{E(x['title'])}</h1><p class="lead" style="font-size:20px">{E(x['dek'])}</p></section>
<section class="movesec"><div class="mvanim">{anim_frame(R, x['anim'], x['title'], "reels/soundtrack.mp3")}</div>
<div class="mvtext"><div class="row">{short_btn(x.get("youtube"))}<a class="pill" href="{R}teams/{t['slug']}/index.html">{E(t['name'])} page →</a></div></div></section>
{sources_toggle(paras=[_trend_src(x)], sub="where every number comes from")}
{closer(R)}'''
    page(f"trends/{x['slug']}/index.html", f"{x['title']} · Box & Motion Hoops", body, active="Learn", desc=x["dek"])

# ---- "What changed" (data/whatchanged/*.json): one team's turn, explained through the coach's decisions, with a Sources footnote ----
# Same feel as the game-page scroll story (Nov 17): a rail down the left that fills as you read, a dot per part that turns orange,
# numbers that count up and rows/bars that phase in one at a time when the part comes into view (site.js [data-wc]).
import re as _re
def wc_num(s):
    m = _re.fullmatch(r"([+−-]?)(\d+(?:\.\d+)?)(%?)", str(s))
    if not m: return E(str(s))
    pre, v, suf = m.groups(); dec = len(v.split(".")[1]) if "." in v else 0
    return f'<span class="wc-n" data-to="{v}" data-dec="{dec}" data-pre="{E(pre)}" data-suf="{suf}">{E(str(s))}</span>'
def wc_rec(s):
    a, _, c = str(s).partition("-")
    return f"{wc_num(a)}-{wc_num(c)}" if c else wc_num(s)

def why_part(P, t):
    c = t["c1"]; h = ""; d = [0.45]
    def nd(): d[0] += 0.35; return f'{d[0] - 0.35:.2f}s'
    if P.get("lineup"):
        L = P["lineup"]; keep = "".join(f'<li class="ph" style="--d:{nd()}">{E(n)}</li>' for n in L["keep"])
        h += (f'<div class="wc-lu"><div class="ph" style="--d:{nd()}"><p class="k">Out</p><p class="wc-out">{E(L["out"])}</p></div><span class="wc-arr ph" style="--d:{d[0]:.2f}s" aria-hidden="true">→</span>'
              f'<div class="ph" style="--d:{nd()}"><p class="k">In</p><p class="wc-in" style="color:{c}">{E(L["in"])}</p></div></div>'
              f'<p class="k ph" style="margin-top:14px;--d:{d[0]:.2f}s">Still starting</p><ul class="wc-keep">{keep}</ul>')
    if P.get("stats"):
        h += '<div class="wc-stats">' + "".join(f'<div class="ph" style="--d:{nd()}"><span class="n" style="color:{c if i == 0 else "var(--ink)"}">{wc_num(v)}</span><span class="dim">{E(l)}</span></div>' for i, (v, l) in enumerate(P["stats"])) + '</div>'
    if P.get("bars"):
        B = P["bars"]; h += f'<p class="k ph" style="margin-top:6px;--d:{nd()}">{E(B["label"])}</p><div class="wc-bars">' + "".join(
            f'<div class="wc-bar ph" style="--d:{nd()}"><span>{E(l)}</span><i><b style="--w:{v / B["max"] * 100:.1f}%;background:{c if j == len(B["rows"]) - 1 else "#c9ccd2"}"></b></i><em>{wc_num(lab)}</em></div>' for j, (l, v, lab) in enumerate(B["rows"])) + '</div>'
    if P.get("foot"): h += f'<p class="dim wc-foot ph" style="--d:{nd()}">{E(P["foot"])}</p>'
    if P.get("verdict"): h += f'<p class="wc-verdict ph" style="--d:{nd()}"><span class="k">Verdict</span>{E(P["verdict"])}</p>'
    return (f'<section class="wc-part"><p class="k" style="color:var(--or-ink)">{E(P["kicker"])}</p><h2 class="h2">{E(P["title"])}</h2>'
            f'<p class="lead wc-tx">{E(P["text"])}</p>{h}</section>')

for x in WHY:
    t = T[x["team"]]; C = x["compare"]; k = [0.3]
    def kd(): k[0] += 0.3; return f'{k[0] - 0.3:.2f}s'
    cols = "".join(f'<div class="wc-col ph{" hot" if col.get("hot") else ""}" style="--d:{0.2 + 0.5 * ci:.2f}s' + (f';--tc:{t["c1"]}' if col.get("hot") else "") + f'"><p class="k">{E(col["label"])}</p><p class="wc-rec">{wc_rec(col["rec"])}</p>'
                   + "".join(f'<div class="wc-row"><span>{E(a)}</span><b>{wc_num(v)}</b></div>' for a, v in col["rows"]) + '</div>' for ci, col in enumerate(C["cols"]))
    cmp_part = (f'<section class="wc-part wc-cmp"><p class="k" style="color:var(--or-ink)">{E(C["kicker"])}</p><div class="wc-cols">{cols}</div>'
                f'<p class="dim wc-foot ph" style="--d:1.2s">{E(C["note"])}</p></section>')
    body = f'''{learn_crumbs(R, f'<a href="{R}teams/{t["slug"]}/index.html">{E(t["name"])}</a>', "<span>What changed</span>")}
<section class="wc-head"><p class="k">What changed · {E(t['city'])} {E(t['name'])} · through {E(x['through'])}</p><h1 class="h1">{E(x['headline'][0])}<br><b>{E(x['headline'][1])}</b></h1>
<p class="lead" style="font-size:20px;max-width:52ch">{E(x['lede'])}</p></section>
<div class="wc-story" data-wc><span class="rail" aria-hidden="true"></span>{cmp_part}{"".join(why_part(P, t) for P in x["parts"])}</div>
{sources_toggle(x["sources"], note=f"Season splits from CBS Sports run through Nov 14; everything else through {x['through']}. Where the sources don't give a number, we leave it out.")}
<div class="row">{short_btn(x.get("youtube"))}<a class="pill" href="{R}teams/{t['slug']}/index.html">{E(t['name'])} page →</a><a class="pill" href="{R}learn/index.html">More in the Film Room →</a></div>
{closer(R)}'''
    page(f"changed/{x['slug']}/index.html", f"{x['title']} · Box & Motion Hoops", body, active="Learn", desc=x["dek"])

# ---- "With him / without him" (data/onoff/*.json): the interactive court (src/onoff.js) plus what changed, in words and big numbers ----
OO_ARR = '<svg viewBox="0 0 26 14" aria-label="to"><path d="M1 7h22M17 1l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2.4"/></svg>'
OO_ZONES = ["At the rim", "Short midrange", "Long midrange", "Corner threes", "Threes above the break"]
for x in ONOFF:
    t = T[x["team"]]; a, b = x["shots"]["def"]["on"], x["shots"]["def"]["off"]; r0 = lambda v: int(v + .5)
    pay = json.dumps({k: x[k] for k in ("player", "through", "figure", "margin", "shots")} | {"nick": t["name"]}, ensure_ascii=False).replace("</", "<\\/")
    ch = "".join(f'<div><p class="oo-pair"><s>{E(q["on"])}</s>{OO_ARR}<em>{E(q["off"])}</em></p><p class="dim oo-lab">{E(q["label"])}</p><h3>{E(q["title"])}</h3><p class="dim">{E(q["text"])}</p></div>' for q in x["changes"])
    Y = x["seasons"]; top = max(v for _, v in Y["rows"])
    yr = "".join(f'<div class="oo-row"><span>{E(y)}</span><div class="oo-bar" style="width:{v / top * 100:.1f}%">+{v}</div></div>' for y, v in Y["rows"])
    tb = "".join(f'<tr><td>{z}</td><td>{r0(a["f"][i])} → <b>{r0(b["f"][i])}</b></td><td>{r0(a["a"][i])} → <b>{r0(b["a"][i])}</b></td></tr>' for i, z in enumerate(OO_ZONES))
    body = f'''{learn_crumbs(R, f'<a href="{R}teams/{t["slug"]}/index.html">{E(t["name"])}</a>', "<span>With / without</span>")}
<section class="oo" data-onoff><script type="application/json">{pay}</script>
<div class="oo-head"><div class="oo-top"><p class="k">With him / without him</p><button type="button" class="oo-snd" data-k="snd" data-src="{R}audio/courtside-breakbeat.mp3" aria-pressed="false" aria-label="Turn music on"><span class="eq" aria-hidden="true"><i></i><i></i><i></i></span><span class="t">Music</span></button></div>
<h1 class="h1">{E(x["headline"][0])}<br><b>{E(x["headline"][1])}</b></h1><p class="lead">{E(x["lede"])}</p></div>
<div class="oo-stage"><canvas role="img" aria-label="Inked half court with 100 shots drawn by zone. {E(x["player"])} stands at the rim and runs off when you choose Without him. Data: Cleaning the Glass."></canvas></div>
<div class="oo-ctl"><div class="oo-sw" role="group" aria-label="{E(x["last"])} on or off the floor"><button type="button" data-k="on" aria-pressed="true">With him</button><button type="button" data-k="off" aria-pressed="false">Without him</button></div>
<div class="oo-sw min" role="group" aria-label="Whose shots"><button type="button" data-k="def" aria-pressed="true">Opponents’ shots</button><button type="button" data-k="ofn" aria-pressed="false">{E(t["name"])}’ shots</button></div>
<p class="oo-say" data-k="say" aria-live="polite"></p>
<p class="oo-key dim"><span><i></i>Goes in</span><span><i class="m"></i>Misses</span><span>Numbers = shots out of 100 from each zone</span></p>
<p class="oo-credit">Data: <a href="{E(x["sources"][0][1])}" target="_blank" rel="noopener">Cleaning the Glass</a>, through {E(x["through"])}</p></div></section>
<section><h2 class="h2">What changes when he sits.</h2><div class="oo-ch">{ch}</div></section>
<section class="oo-yr"><div><h2 class="h2">{E(Y["title"])}.</h2><p>{E(Y["text"])}</p></div><div>{yr}</div></section>
<section class="oo-two"><div><h2 class="h2">{E(x["caveat"]["title"])}</h2>{"".join(f"<p>{E(p)}</p>" for p in x["caveat"]["text"])}</div>
<div><h2 class="h2">Zone by zone.</h2><table class="oo-tb"><thead><tr><th>Opponents’ shots,<br>with him → <b>without</b></th><th>Share of<br>shots, %</th><th>Go in, %</th></tr></thead><tbody>{tb}</tbody></table></div></section>
{sources_toggle(x["sources"], note=f"Regular season through {x['through']}, without garbage time. Cleaning the Glass lists his on-court numbers and the on/off difference, so most “without” numbers here are one minus the other. Original illustration, not to scale: each ball is in the right zone, and its exact spot there is ours.")}
<div class="row">{short_btn(x.get("youtube"))}<a class="pill" href="{R}teams/{t['slug']}/index.html">{E(t['name'])} page →</a><a class="pill" href="{R}learn/index.html">More in the Film Room →</a></div>
{closer(R)}<script defer src="{R}assets/onoff.js"></script>'''
    page(f"without/{x['slug']}/index.html", f"{x['player']} on/off: {x['title']} · Box & Motion Hoops", body, active="Learn", desc=x["dek"] + " Data: Cleaning the Glass.")

# ---- coach: Redick ----
body = f'''{learn_crumbs(R, f'<a href="{R}teams/lakers/index.html">Lakers</a>', "<span>JJ Redick</span>")}
<section><p class="k">Coach’s board</p><h1 class="h1">JJ Redick.</h1>
<p class="lead">Lakers head coach since 2024. The Lakers are {rec('LAL')}, {seed('LAL')}.</p></section>
<section class="sec"><div><p class="k">From the games · Lakers at Jazz, Oct 25</p><h2 class="h2">How they closed at Utah.</h2>
<p class="lead">Down three with 4:17 left, the Lakers closed on a 19–7 run to win 132–123, with Luka Dončić scoring 52. Every possession of the finish, on the board.</p></div>
{anim_frame(R, "lakers-utah-close.html", "Whiteboard breakdown of the Lakers' last 4:17 at Utah", "audio/film-room.mp3")}</section>
{closer(R)}'''
page("coaches/jj-redick/index.html", "JJ Redick coach's board · Box & Motion Hoops", body, active="Learn")

# ---- coach's boards (one page per coach, newest board first) ----
R = "../../"
by_coach = {}
for b in BOARDS: by_coach.setdefault(b["coach_slug"], []).append(b)
for cslug, bl in by_coach.items():
    b = bl[0]; c = b["team"]; t = T[c]
    g = next((x for x in GAMES if x["slug"] == b["game"]), None)
    steps = "".join(f'<li><b>{E(x["title"])}.</b> {E(x["text"])}</li>' for x in b["beats"])
    more = "".join(f'<li>{E(x["title"])} ({E(x["situation"])})</li>' for x in bl[1:])
    recap = short_btn(b.get("youtube")) + (f'<a class="pill" href="{R}games/{g["slug"]}/index.html">Game recap →</a>' if g else "")
    body = f'''{learn_crumbs(R, f'<a href="{R}teams/{t["slug"]}/index.html">{E(t["name"])}</a>', f'<span>{E(b["coach"])}</span>')}
<section><p class="k">Coach’s board · {E(t['city'])} {E(t['name'])}</p><h1 class="h1">{E(b['coach'])}.</h1>
<p class="lead">{E(t['name'])} head coach since {E(b['since'])}. The {E(t['name'])} are {rec(c)}, {seed(c)}.</p></section>
<section class="sec"><div><p class="k">{E(b['situation'])}</p><h2 class="h2">{E(b['title'])}.</h2><p class="lead">{E(b['dek'])}</p></div>
{anim_frame(R, b["anim"], b["coach"] + ": " + b["title"])}
<ol class="beats">{steps}</ol><div class="row">{recap}</div></section>
{sources_toggle(b["sources"], sub="where every action on the board comes from", note="Where the game stories don't say where a player stood, the spot is our illustration.")}
{f'<section class="sec"><h2 class="h2">Earlier boards.</h2><ul>{more}</ul></section>' if more else ''}'''
    page(f"coaches/{cslug}/index.html", f"{b['coach']}: {b['title']} · Box & Motion Hoops", body, active="Learn",
         desc=f"{b['coach']}'s {b['title'].lower()}: {b['dek']}")

# ---- newsletter ----
R = "../"
body = f'''<section class="closer logo nlhero" style="grid-template-columns:minmax(0,1fr)">{CLOSER_PLAY}<div><p class="k">The newsletter · free · every Sunday</p>
<h1 class="h1" style="margin-bottom:10px">The Sunday <em>Box.</em></h1>
<p style="font-size:19px">The week in basketball, in one email you can read with your coffee: the games that mattered, the plays behind them, and what to watch next.</p>
<div class="ctas" style="margin-top:22px"><a class="pill wht" href="{NEWSLETTER}" target="_blank" rel="noopener">Subscribe free →</a></div>
<p style="font-size:14px">Unsubscribe anytime.</p></div></section>
<section class="nums">
<div class="num"><div class="t"><span>01</span></div><div><b>The games that mattered</b><p>Not every score. The few that changed something, and why.</p></div></div>
<div class="num"><div class="t"><span>02</span></div><div><b>One play, drawn</b><p>The week’s best play as a drawing you can follow step by step.</p></div></div>
<div class="num"><div class="t"><span>03</span></div><div><b>The trend board</b><p>One team’s hot or cold start, checked against the numbers.</p></div></div>
<div class="num"><div class="t"><span>04</span></div><div><b>What to watch</b><p>The games worth your time this week, with what’s at stake.</p></div></div>
</section>'''
page("newsletter/index.html", "The Sunday Box newsletter · Box & Motion Hoops", body, active="Sunday Box")

# ---- about + 404 ----
body = f'''<section style="max-width:46em"><p class="k">About Box &amp; Motion</p>
<h1 class="h1">More than the<br><b style="color:var(--or)">box score.</b></h1>
<p class="lead hp" style="font-size:20px;max-width:none"><b>Every NBA game, every night.</b> We show you how the game was won: the run, the matchup, the play that decided it. Plus the <a href="{R}learn/index.html">Film Room</a> and <a href="{NEWSLETTER}">The Sunday Box</a>.</p></section>
<section class="grid g2">
<div class="card pad" style="display:flex;flex-direction:column;gap:8px"><p class="k">Who we are</p><b class="d" style="font-size:30px">Fans with a day job in data</b>
<p style="margin:0">Our team has a background in analytics and AI enablement. We love basketball, and we don’t have time to watch every game anymore. We still want to know what actually happened.</p></div>
<div class="card pad" style="display:flex;flex-direction:column;gap:8px"><p class="k">What we make</p><b class="d" style="font-size:30px">The story of the game, in motion</b>
<p style="margin:0">Every game, told through the numbers and simple X’s and O’s: where it was won, who carried it, and the play that decided it, drawn so you can see it in about a minute.</p></div></section>
<section class="nums">
<a class="num" href="{R}last-night/index.html"><div class="t"><span>01</span><span>↗</span></div><div><b>Every game</b><p>The story, the play that decided it, and the official highlights.</p></div></a>
<a class="num" href="{R}odds/index.html"><div class="t"><span>02</span><span>↗</span></div><div><b>Playoff odds</b><p>Our own model, updated every morning.</p></div></a>
<a class="num" href="{R}learn/index.html"><div class="t"><span>03</span><span>↗</span></div><div><b>Film Room</b><p>Moves, plays, coach’s boards and trends, drawn.</p></div></a>
<a class="num" href="{NEWSLETTER}"><div class="t"><span>04</span><span>↗</span></div><div><b>The Sunday Box</b><p>The week in one email. Free.</p></div></a></section>
<section style="max-width:46em" class="sec"><h2 class="h2">How we make it.</h2>
<p style="margin:0">Scores and records come from league stats, and every number in a recap is checked against the box score or a named game story. The plays are original illustrations drawn from written accounts, not traced from footage and not to scale. We use AI tools to help draw and publish it all, and we skip anything we can’t verify rather than guess.</p>
<p class="dim" style="margin:0">Box &amp; Motion is unofficial fan coverage and is not affiliated with the NBA or any team. Team names are used to identify teams; we don’t use team logos. Official video plays from the league’s own uploads; we never re-upload it.</p>
<p style="margin:0">Contact: <a href="mailto:boxandmotionhoops@gmail.com">boxandmotionhoops@gmail.com</a></p></section>'''
page("about/index.html", "About · Box & Motion Hoops", body, active="About", desc="We want more out of our box scores: every NBA game, told through the numbers and simple X’s and O’s, in motion.")
page("404.html", "Not found · Box & Motion Hoops", '<section><h1 class="h1">Air ball.</h1><p class="lead">That page doesn\'t exist. <a href="/">Back to the home page</a>.</p></section>')

# ---- sitemap.xml + robots.txt (Dec 26): every indexable page, rebuilt each run; /reels/ and /anim/ are embedded pieces, left out ----
with open(f"{OUT}/sitemap.xml", "w") as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
    for u in sorted(set(SITEMAP), key=lambda u: (u != SITE, u)): f.write(f"<url><loc>{E(u)}</loc></url>\n")
    f.write("</urlset>\n")
with open(f"{OUT}/robots.txt", "w") as f:
    f.write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n")

n = sum(len(fs) for _, _, fs in os.walk(OUT))
print("built", n, "files")
