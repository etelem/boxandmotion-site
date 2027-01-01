"""The deciding play in the inked style, for every game page (the owner, Dec 30, 2026: the inked drawing replaces the old one as the backup
to real clips; from Jan 1, 2027 only for games with no clip of that play, see PROCEDURE.md "Real clips first"). Reads only the recap config, so it needs no extra file and says nothing the recap doesn't.

  python3 kit/make_moment.py 2026-12-29-SAS-MEM [more keys]     -> reels/<key>/moment.mp4 + moment.jpg   (about 20 seconds a game)
     --stills out.jpg   a few frames of each game in one picture instead (look at these)
     --force            redo a game that already has one (the day's Short makes its own: leave that alone)

Skipped, so the page keeps the reel's drawing: free throws, blocks, steals, lobs, tip-ins, putbacks, hooks, or a play whose shot isn't named.
Wrong hand or shot type? Add to the recap config's "play": {"hand": "left"} or {"move": "stepback"} (see make_styled_short.py for the moves)."""
import sys,os,json,re,subprocess,argparse
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE); sys.path.insert(0,HERE); import make_styled_short as M

def config(key):
    y,mo,d,aw,ho=key.split('-'); f=os.path.join(HERE,'configs',f'{y}-{mo}-{d}-{aw}-at-{ho}.json'); rc=json.load(open(f)); p,fig=rc['play'],rc.get('figure') or {}
    s=os.path.join(HERE,'shorts',os.path.basename(f)); sh=json.load(open(s)) if os.path.isfile(s) else {}
    name=fig.get('player'); head=re.split(r' that | which |, (?:right )?after |, his |\. |; ',p.get('comment',''))[0]; low=head.lower()
    if not name or not p.get('num'): raise ValueError('no player or number in the recap')
    if sh.get('player')!=name: sh={}
    if name.split()[-1].rstrip('.').lower() not in low and name.split()[-2 if name.endswith('Jr.') else -1].lower() not in low: raise ValueError('the recap sentence is about someone else')
    shot=re.search(r'layup|dunk|slam|floater|runner|teardrop|euro|finger|reverse|jumper|three|pull-?up|step-?back|fade|turn-?around|\d+-foot',low); no=re.search(r'free throw|\bblock|\bsteal|\bturnover',low)
    if no and not (shot and shot.start()<no.start()): raise ValueError('not a shot')
    if not (p.get('move') or shot): raise ValueError("the shot isn't named")
    three=bool(re.search(r'\bthree\b(?!-point play)|3-pointer',low)); drive=bool(re.search(r'layup|dunk|slam|floater|runner|teardrop|euro|finger|\breverse',low))
    # what he did and when, in the recap's own words: "Oubre in the corner, 6.7 left" -> IN THE CORNER, 6.7 LEFT
    own={w.lower() for w in re.split(r'[ ]',name)}; w=p.get('subP','').split(' ')
    while w and w[0].lower().rstrip(',') in own: w=w[1:]
    when=re.sub(r'(?<![:\d.])(\d{1,2}(?:\.\d)?) left',r'\1 seconds left',' '.join(w))
    say=[x.strip() for x in re.split(r'(?<=[.!])\s+',p.get('cap1','')) if x.strip()]; stamp=say[-1].rstrip('.') if say and re.search(r'\bby \d|\+\d|\btied\b|\d–\d',say[-1],re.I) else ''
    sc=re.match(r'(\d{1,3}–\d{1,3})\b',p.get('cap2','')) or re.search(r'(\d{1,3}–\d{1,3})',' '.join(say)); sc=sc.group(1) if sc and sc.group(1) not in stamp else ''
    team=rc['team']; cfg=dict(team=team,us=team,them=ho if team==aw else aw,home=bool(fig.get('home')),number=str(p['num']),player=name,hook=[name,when],beat=['',''],clock='',score_before=[0,0],score_make=[3 if three else 2,0],
        three=three,play_type='drive' if drive else 'jumper',stamp=stamp,build={k:fig.get(k,1) for k in('tall','mass')},final=dict(label='',us='',them='',us_pts=0,them_pts=0),star=dict(name='',big=0,big_label='',lines=[]),kicker='')
    for k in('move','cut','hand','floater'):
        v=p.get(k,sh.get(k)); 
        if v is not None: cfg[k]=v
    # nothing in the recap about a pass or a move: the house's plain pull-up (PROCEDURE.md step 2), so no pass is made up
    if not drive and 'move' not in cfg:
        if re.search(r"\bfrom [A-Z][\w’'.-]+ [A-Z]",head): cfg['move']='catch' if not re.search(r'step-?back|pull-?up|fade|turn-?around',low) else M.pick_move(dict(cfg),{'play':p})
        elif not re.search(r'pass|catch|feed|found|kick|corner|assist|inbound|step-?back|steps back|pull-?up|pulls up|fade|fading|turn-?around|off the dribble|dunk|alley|lob|tip|put-?back|hook',low): cfg['move']='pullup'
    if 'left-handed' in low: cfg.setdefault('hand','left')
    return cfg,{'play':p},sc
def page(key):
    cfg,rc,sc=config(key); G,h=M.page(cfg,rc,'inked'); return cfg,G,h.replace('const G={','const G={"moment":'+json.dumps({'s2':sc})+',',1)
ENC=['-c:v','libx264','-preset','veryfast','-crf','32','-pix_fmt','yuv420p','-movflags','+faststart']
def build(key):
    cfg,G,h=page(key); out=os.path.join(ROOT,'reels',key); f0,f1=0 if G['move']=='stepback' else 19,225; os.makedirs(out,exist_ok=True); mp4,jpg=os.path.join(out,'moment.mp4'),os.path.join(out,'moment.jpg')
    ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-framerate','30','-i','-','-vf','scale=432:768:flags=area:out_color_matrix=bt709:out_range=tv,format=yuv420p',*ENC,mp4+'.tmp.mp4'],stdin=subprocess.PIPE)
    one=[]; n=[f0]
    def sink(o):
        if n[0]==126: one.append(o)   # the picture shown before it plays
        n[0]+=1; ff.stdin.write(o)
    M.frames(h,'inked',G,range(f0,f1),sink); ff.stdin.close(); assert ff.wait()==0; os.replace(mp4+'.tmp.mp4',mp4)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-i','-','-frames:v','1','-vf','scale=540:960:flags=area','-q:v','4',jpg],input=one[0],check=True)
    return cfg,G,os.path.getsize(mp4)/1e3
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('keys',nargs='+'); ap.add_argument('--stills'); ap.add_argument('--force',action='store_true'); a=ap.parse_args(); rows=[]; bad=0
    for k in a.keys:
        try:
            if a.stills:
                import cv2,numpy as np; cfg,G,h=page(k); S=[]; M.frames(h,'inked',G,[round(x*30) for x in(1.0,1.9,3.6,5.4,6.6,7.3)],lambda o:S.append(cv2.resize(cv2.imdecode(np.frombuffer(o,np.uint8),1),(270,480),interpolation=3))); rows.append(np.hstack(S)); kb=0
            elif os.path.isfile(os.path.join(ROOT,'reels',k,'moment.mp4')) and not a.force: print(f'{k}: already has one, left alone'); continue
            else: cfg,G,kb=build(k)
            print(f"{k}: {cfg['player']} · {G['move']}{' off a pass' if G['cut'] else ''}{' · left-handed' if G['left'] else ''} · {' / '.join(x for x in cfg['hook'] if x)} · {cfg['stamp'] or '-'}"+(f' · {kb:.0f} KB' if kb else ''),flush=True)
        except (ValueError,KeyError,SystemExit,FileNotFoundError) as e: print(f'{k}: SKIP, keeps the old drawing ({e})',flush=True)
        except Exception as e: bad=1; print(f'{k}: FAILED, keeps the old drawing ({type(e).__name__}: {e})',flush=True)
    if a.stills and rows: cv2.imwrite(a.stills,np.vstack(rows),[1,86])
    sys.exit(bad)
