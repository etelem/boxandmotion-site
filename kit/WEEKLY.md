# Box & Motion Hoops: the weekly deep dives and The Sunday Box

Every Saturday morning this run makes the week's two deep dives and drafts Sunday's newsletter. **Nothing goes public until
the owner approves.** The run builds everything, sends him previews and waits in the same session for his reply.

The house rules in PROCEDURE.md still apply: every number checked against a box score or a named written source; no logos and
no traced footage; never espn.com or nba.com as a source; never the owner's personal name anywhere; skip rather than guess. Figures
follow the figure style rule at the top of PROCEDURE.md: the recap silhouette drawn to the player's build, plus ONE motion that
shows his signature trait.

## The week
- Deep dives (scouting report, board): the games from last Saturday through Friday night.
- The Sunday Box: the games from last **Sunday** through Friday night, drafted here. Saturday night's games are added on Sunday
  morning by the Sunday top-up (section 5 below), so each game appears in exactly one issue.
Every game in `data/season.json` dated in those windows. Pull before starting; the nightly update keeps that file current.

## 1. Scouting report: the week's hottest player
1. **Pick him.** Use fetch_sports_data (game_stats for the week's games) to rank players by the week: points per game (2+ games),
   plus 50-point nights, triple-doubles and game-winners. Skip anyone with a report in the last 4 weeks (`data/players/`, and Luka
   Dončić's hand-built page). If two are close, take the team that hasn't had a deep dive yet.
2. **His week, verified.** For each game: date, opponent, result, pts, reb, ast, FG, 3PT. Use the feed's box score and check
   the points against at least one written recap. Bio line: listed height and weight, position, season number (Basketball-Reference
   or RealGM). Build: tall = height_in/78, ape = wingspan/height (1.0 if none reported), mass = sqrt((lb/height_in)/(215/78)).
3. **Signature move.** Find his signature move described in writing (scouting pieces, team beat coverage, The Ringer, Yahoo, SI).
   Two sources should agree. Write three short steps for it.
   - Step-back three: copy `kit/moves/luka-stepback.json` to `kit/moves/<slug>-<move>.json`, edit it, then run
     `python3 kit/make_stepback.py kit/moves/<file>.json`.
   - Any other move: write `kit/make_<move>.py` modeled on make_stepback.py. Keep its features: the same figure and palette,
     `?embed=1` and `?short=1` modes, `window.__A = {render, build, total}`, the height postMessage, controls, reduced motion,
     a "not traced from footage, not to scale" note and an aria label. Add his trait motion (speed = afterimage trail).
   Check frames at 1100 px and 400 px wide and in `?short=1`; fix any overlap. (This animation stays on the site page.)
   - **The Short is drawn in the inked style (the owner, Dec 30, 2026).** Which style goes where: a SCOUTING REPORT is inked (who's hot, and why: his week);
     a SIGNATURE MOVE is X-ray (how he does it: footwork, balance, release). Make sure he has a look in `kit/looks.json` first; a new one is "proposed" and
     goes to the owner with the preview. Then, after step 4 below:
     `python3 kit/make_scout_short.py data/players/<slug>.json kit/moves/<file>.json --stills 1,2.2,3.4,7,8.4,9.2,10.2,11,12,13.4,14.2,16.6,18.6 kit/out/scout.jpg`
     and look: each step's picture has to show what its caption says, his man is where the words say he is, nothing overlaps, every number matches the page.
     Then `... --out kit/out/<file>-short.mp4` (about 1 minute). Keys for the move file (`styled`, `hip`, `range`, `windows`, `styled_steps`) are in the script's header.
     Exit code 3, or a step the drawing can't show (a post-up, a relocation, a block) = make the Short from the old animation (section 3) and say so.
4. **Write `data/players/<slug>.json`** (example fields):
   ```json
   {"slug": "jalen-brunson", "name": "Jalen Brunson", "team": "NYK", "published": "2026-11-14", "week": "Week of Nov 8",
    "lede": "One sentence on why he's the hottest player in the league this week.",
    "bio": "No. 11 · Knicks · 6-2 · 8th NBA season", "card": "38.5 points a game this week",
    "stats": [["38.5", "points per game"], ["4", "games"], ["47", "week high"], ["7–2", "Knicks record"]],
    "move": {"title": "The step-back three", "text": "Two sentences on how it works.", "anim": "jalen-brunson-stepback.html",
             "steps": [["The jab", "..."], ["The hop back", "..."], ["The rise", "..."]]},
    "log": [["Nov 8", "vs. Celtics", "W 120–112", 41, 5, 8, "15–27", "5–11"]],
    "sources": [["Label", "https://..."]]}
   ```
   Log rows are newest first. Use `null` for a stat the feed doesn't have (it shows as a dash).

## 2. Coach's board: the week's best drawn-up play (only if one qualifies)
1. **Find it.** Start with this week's files in `kit/boards/candidates/` (logged by the nightly recap runs), then search the
   week's game stories for after-timeout plays and sets with a written description: "out of a
   timeout", "drew up", "inbounds play", "play call", game-winners. It qualifies only if at least two sources describe the
   actions (who screened, who cut, who passed, where the shot came from), with the clock and the score. If nothing qualifies,
   skip the board this week and say so. Never invent an action.
2. **Draw it.** Copy `kit/boards/2026-11-04-MIA-at-LAC.json` to `kit/boards/<date>-<AWAY>-at-<HOME>.json` and edit it.
   - Offense: numbered circles; name only players the sources name.
   - Defense: X's.
   - Actions: move (`key: true` for the main cutter), screen, pass, shot. Coordinates are in feet: x from -25 (offense's left)
     to 25, y from the baseline (0) to half court (47).
   - Keep the note saying the spots are illustrative.
   - The clock freezes until the catch, then runs to the release.
   Run `python3 kit/make_board.py kit/boards/<file>.json src/anim/<slug>.html`, then check the frames in all three layouts.
3. **Add it to `data/deepdives.json`** under `boards` (newest first): config, anim, published, coach_slug, since (the year he
   became head coach), dek.

## 3. Shorts and the newsletter draft
1. The scouting report's Short comes from `kit/make_scout_short.py` (section 1). For the board, and for a report that script can't draw: `bash kit/short_mp4.sh src/anim/<file>.html kit/out/<file>-short.mp4` (the house standard: opens on the first action, ends on the 3-second Box & Motion end card (YouTube handle, site, newsletter), then blends back into its first frame so it loops).
   Copy it to `src/anim/<file>.mp4` for the YouTube step below.
2. **Draft the issue in beehiiv** (publication "Box & Motion", The Sunday Box). Duplicate the newest Sunday Box post and keep
   its design. Title: "The Sunday Box: <hook>". Sections:
   - The week in one line.
   - Game of the week, with its recap Short link.
   - Playoff race movers, from `data/odds.json`.
   - Deep dives: the scouting report and the board, each with a link to its page on boxandmotion.com.
   - Games to watch this week.
   Every number comes from the site data or the sources above. Send a test email to boxandmotionhoops@gmail.com. Do not
   schedule it yet.
3. **Build on a branch:** create `weekly-<date>`, run `python3 build.py`, commit and push the branch (not main). Main is
   unchanged, so nothing is public yet.

## 4. Ask the owner, then publish
Send with SendUserFile: both Shorts MP4s. Then a SendUserMessage with:
- the hot player and why, his week's line, and the move;
- the board: play, clock, score and the sources;
- the newsletter's title and subject line, and that a test email went to the brand inbox;
- "Reply **approve** to publish everything, or tell me what to change."

Then wait for his reply in this session. Change whatever he asks and send new previews.
**On approve:**
1. Merge the branch into main, then `python3 build.py`, commit, and push. Use the same retry loop as kit/push_site.sh.
2. **Don't post the Shorts yourself (the owner, Dec 24: one Short a day on YouTube and X; a deep dive goes out on a morning with no
   games or no standout game).**
   Keep each Short's MP4 hosted at `src/anim/<file>.mp4` and add one entry per Short to `data/shorts-queue.json` (same fields as
   the entries there: kind, added, mp4, mp4_path, page, id_file, id_field, title, description, x_text, hashtags), scouting report
   first. Titles: "<Player>'s <move>, explained | Box & Motion scouting report" and "<Coach>'s <play>, on the board | <Team> vs <Opp>".
   Recap run 1 posts the first entry on the next such morning (to YouTube and X), writes the video id and removes the MP4
   (PROCEDURE.md "The morning's one Short"). Commit the queue with the merge.
3. The Shorts aren't posted yet, so the newsletter links the deep-dive pages only. Schedule it for Sunday 9:00 AM ET (or the time the owner gave), then report the
   scheduled time. beehiiv's free plan refuses `schedule_post` (Nov 29): if it's refused, send the owner the post's editor link
   to schedule it by hand. (9:00, not earlier, so the Sunday top-up can add Saturday's games first.)
Before ending your turn, use send_later to remind yourself in this session at Sunday 7:30 AM ET. If he still hasn't
replied by then, publish nothing and send him one reminder.

## 5. Sunday top-up: add Saturday night (its own scheduled run, Sundays 8:13 AM ET)
The issue is drafted on Saturday morning, before Saturday's games. This run adds them before the 9:00 AM send.
1. Clone the repo (`--depth 1`). Check `data/season.json`: `updated_short` must be Saturday's date. If it isn't, pull again
   every 10 minutes until 8:45 AM ET. Still missing at 8:45: change nothing, send a PushNotification ("Sunday Box: Saturday's
   games weren't in by 8:45, the issue goes out without them") and stop. If there were no games on Saturday, change nothing
   and stop with one line.
2. Find this week's issue in beehiiv (publication "Box & Motion"): the newest post titled "The Sunday Box: ...", either a draft
   or scheduled for today. None: tell the owner the weekly draft is missing and stop. Call `learn_post_authoring` before editing.
3. Edit it, in one save, using only site data (`data/season.json`, `data/odds.json`, `data/writeups/`, `reels/<key>/youtube.txt`):
   - Add **Saturday night** right after "The week in one line": one line per Saturday game, "<Winner> <pts>, <Loser> <pts>",
     plus the recap headline from `data/writeups/<date>-<key>.json` when it's published, linked to the game page on
     boxandmotion.com, and "Watch the Short" when `reels/<key>/youtube.txt` has an id.
   - Game of the week: keep it, unless a Saturday game beats it on build.py's `story_score`; then swap it and say so in the report.
   - Playoff race movers: refresh every number from the latest `data/odds.json`.
   - "The week in one line": change it only if Saturday changed the story.
   Skip any line you can't fill from the data; never guess.
4. Keep the post's status: if it's scheduled, keep the scheduled time; if it's still a draft (not approved yet), leave it a draft.
   Send a new test email to boxandmotionhoops@gmail.com.
5. End with a SendUserMessage: the Saturday lines added, whether the game of the week changed, and whether the issue is scheduled
   (and when) or still waiting for "approve". If an edit fails, leave the issue exactly as it was and say what failed.

## Sources toggle (the owner, Nov 17)
Every deep dive (scouting report, coach's board, trend board, What changed) ends with the same closed "+ Sources" bar
(build.py `sources_toggle`). Save sources as `[[label, url, used_for]]`; trend boards keep their one `sources` line in the
config. The Sunday Box can't hold a toggle: until a per-issue sources page exists, keep the short sources line at the bottom.
