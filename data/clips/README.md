# Official X clips, on their way to data/links.json

- `candidates-<date>.json`: last night's clip candidates, copied from the clip list by the 6:22 AM clips run. Hints, not decisions.
- `<date>-<AWAY>-<HOME>.json`: one game's picks, written by `python3 kit/clips.py add ...`. One file per game, so runs that push
  at the same time never edit the same file. `kit/push_site.sh` moves them into `data/links.json` and deletes them.
