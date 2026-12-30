"""Build the day's Short in one of the two styles (the owner, Dec 24, 2026) straight from the usual game files.

  python3 kit/make_styled_short.py kit/shorts/<date>-<AWAY>-at-<HOME>.json                 -> kit/out/<key>-short.mp4
     --style auto|xray|inked   auto (default) follows the rules below
     --late                    data came in late: use the fast inked style
     --clip reels/<key>/moment.mp4  also cut the play as a small silent loop for the game page (plus moment.jpg)
     --moves sampler.mp4       every move once on an unnamed figure in our own colours (no game, no names): for checking the drawings
     --stills 1.5,4.2 out.jpg  draw a few frames instead of the video (check these first)

X-RAY  = the shot that decided the game: it tied the game or took the lead in the last 5 minutes of the 4th or in overtime,
         or it is stamped GAME-WINNER, BUZZER-BEATER or DAGGER. Also any player with no look on file (he stays in X-ray throughout).
INKED  = a big night with no single deciding shot.
Moves: drive (layup), fingerroll, floater, eurostep, reverse, dunk, pullup, stepback, catch, fadeaway. The script picks one from the
recap's own sentence about the play. "cut": true = he catches a pass on the way to the rim instead of dribbling.
Optional keys in the Short config: "style", "move" (any of the above), "cut", "hand": "left",
"close": [line, big line], and "arc" for the middle section (default: the lead at every quarter break):
  {"type": "comeback", "down": 6, "title": ["DOWN 6.", "1:07 LEFT."], "steps": [[0.12, 82, 88, "1:07 left"], ...], "slam": "OVERTIME.", "slam2": "..."}
  {"type": "streak", "n": 9, "mark": "L", "title": ["9 STRAIGHT LOSSES", "TO THE THUNDER."], "slam": "SNAPPED."}
Only put facts there that the recap's sources give. Exit code 3 = this play can't be drawn honestly (a lob, tip-in, putback or hook):
use make_playshort.py for that game instead."""
import sys, os, json, re, subprocess, time, colorsys, tempfile, argparse
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE); ST=os.path.join(HERE,'styles'); sys.path[:0]=[HERE,ST]
from looks import look_for, kit_for, DEFAULT_SKIN, DEFAULT_HAIR, TEAMS
LX,FPS,END=2.5,30,22.7
# Players who finish and shoot left-handed: the whole play is mirrored for them.
LEFT={'Jalen Brunson','James Harden','Julius Randle','Zion Williamson',"De'Aaron Fox",'Domantas Sabonis','RJ Barrett',"D'Angelo Russell",'Miles Bridges','Mike Conley','Isaiah Hartenstein','Baylor Scheierman','Dylan Harper','Kelly Oubre Jr.','Kevin Porter Jr.','Brandin Podziemski','Luke Kennard'}
ACCENT={'MIL':'#35c274','BKN':'#dbe4ee','SAS':'#cfdae6'}

def rgb(h): h=h.lstrip('#'); return [int(h[i:i+2],16)/255 for i in(0,2,4)]
def hx(c): return '#'+''.join(f'{int(round(max(0,min(1,v))*255)):02x}' for v in c)
def tint(h,l,s=None):
    a,b,c=colorsys.rgb_to_hls(*rgb(h)); return hx(colorsys.hls_to_rgb(a,l,c if s is None else max(c,s) if c>.08 else c))
def lum(h): r=[v**2.2 for v in rgb(h)]; return .2126*r[0]+.7152*r[1]+.0722*r[2]
def sat(h): return colorsys.rgb_to_hls(*rgb(h))[2]
def hue(h): return colorsys.rgb_to_hls(*rgb(h))[0]*360
def accent(t):
    if t in ACCENT: return ACCENT[t]
    c1,c2=TEAMS[t]['c1'],TEAMS[t]['c2']; b=c1 if lum(c1)>=.055 or sat(c2)<.3 or c2.upper()=='#FFFFFF' else c2
    if hue(b)>328 or hue(b)<14: return '#ff5a4a' if hue(b)>345 or hue(b)<14 else '#ff5560'   # reds go warm when brightened, never pink
    return tint(b,.62,.72)
def theme(us,them,kit):
    a,o=accent(us),accent(them); d=abs(hue(a)-hue(o)); d=min(d,360-d)
    if (d<38 and sat(a)>.2) or (sat(o)<.2 and sat(a)<.2): o='#8ea4c4' if sat(a)>.2 else '#ff7a5c'
    L=lambda h,k=1.: [v**2.2*k for v in rgb(h)]
    def pure(h,k=1.,w=.05): v=L(h); m=max(v); return [(x/m*(1-w)+w)*k for x in v]
    A,O=pure(a),pure(o); neutral=sat(a)<.2
    if neutral: A=[.62,.80,1.]
    gray=max(rgb(a))-min(rgb(a))<.15   # silver or white teams (SAS, BKN): brightening a near-gray turns it blue, so the inked style keeps it silver
    c1=TEAMS[us]['c1']; mix=lambda p,q,k: [x*(1-k)+y*k for x,y in zip(p,q)]
    oc=TEAMS[them]['c1']; oc=oc if abs(lum(oc)-lum(c1))>.04 or min(abs(hue(oc)-hue(c1)),360-abs(hue(oc)-hue(c1)))>30 else (TEAMS[them]['c2'] if .03<lum(TEAMS[them]['c2'])<.6 else '#2b3140')
    b=c1 if sat(c1)>.2 else '#3b4658'; ink=dict(us=tint(c1,max(.26,min(.42,colorsys.rgb_to_hls(*rgb(c1))[1]))),them=oc,hi='#b9c4cf' if gray else tint(a,.68,.8),ra='#4b5058' if gray else tint(a,.36,.62),rb='#5d636c' if gray else tint(a,.43,.62),
        da=tint(b,.15),db=tint(b,.21),bg=[tint(b,.07),tint(b,.16),tint(b,.27)],crowd=[tint(b,v) for v in(.20,.15,.26,.18)],crowd2=[tint(b,v) for v in(.30,.24,.36,.21)]+[tint(TEAMS[us]['c2'],.3) if sat(TEAMS[us]['c2'])>.2 else tint(b,.33)],sil=tint(oc if sat(oc)>.2 else '#2b3140',.18),opA=tint(oc,.22),opB=tint(oc,.28))
    return dict(ink=ink,accent=a,opp=o,c1=c1,oc=oc,
        hoop=','.join(str(int(255*(v*.55+.45)**.8)) for v in A),
        crowd=[[v*.16 for v in A],[v*.20+.02 for v in mix(A,[.4,.45,.6],.5)],[.13,.14,.15],[.10,.06,.04]],
        dark=[.002+.004*A[0],.002+.004*A[1],.004+.005*A[2]],beam=mix(A,[1,1,1],.18),mid=mix(A,[1,1,1],.6),haze=[.02+.045*v for v in A],
        xdark=[.0012+.0018*v for v in A],xglow=[.003+.021*v for v in A],grid=[.06+.42*v for v in A],arc=[.65+.45*v for v in A],ring=[.25+1.4*v for v in A],
        K1=[((-.85,-.75,-.12),[1,.84,.6],2.6,3.4),((.95,-.55,-.12),mix(A,[1,1,1],.25),2.6,3.4),((-.8,-.65,.35),[1,.88,.74],.66,'key'),((.8,-.6,.3),mix(A,[.8,.85,.9],.6),.24,'key'),((0,-.2,1),[.95,.9,.86],.10,'key')],
        KD=[((1,-.5,-.15),O,4.6,3.),((-.8,-.7,-.1),[v*.8+.08 for v in O],3.,3.6)],damb=[.012+.01*v for v in O],dalb=[.025+.05*v for v in O],
        XC=[[v*.92+.03 for v in A],mix(A,[1,1,1],.72)],XD=[[v*.92 for v in O],mix(O,[1,1,1],.35)],kit=kit['j'])

def recap_for(path,cfg):
    f=os.path.join(HERE,'configs',os.path.basename(path)); return json.load(open(f)) if os.path.isfile(f) else {}
def pick_move(cfg,rc):
    """the shot type, read from the recap's own sentence about this play (not the plays around it)"""
    if cfg.get('move'): return cfg['move']
    head=re.split(r' that | which |, (?:right )?after |, his |\. |; ',(rc.get('play') or {}).get('comment',''))[0].lower()
    own=' '.join([*cfg['hook'],*(cfg.get('beat') or cfg.get('ft_line') or [])[:1],cfg.get('stamp','')]).lower()
    if re.search(r'\balley|\blob\b|\btip-?in|\btipped|put-?back|\bhook\b',head): sys.exit('SKIP: a lob, tip-in, putback or hook shot is not drawn by this kit yet; use make_playshort.py')
    feed=bool(re.search(r"\bpass\b|\bfeed|\bfound\b|\bcut|\binbound",head)) and not re.search(r'\bdriv|\brunning|pull-?up|step-?back',head)
    for k,rx in(('dunk',r'\bdunk|\bslam'),('eurostep',r'euro-?\s?step'),('fingerroll',r'finger-?\s?roll'),('reverse',r'\breverse'),('floater',r'floater|\brunner\b|teardrop'),('fadeaway',r'fade-?\s?away|\bfading|turn-?around')):
        if re.search(rx,head) or (not head and re.search(rx,own)):
            if k!='floater' and feed: cfg['cut']=True   # he caught a pass on the move: no dribble is drawn
            return k
    if cfg.get('play_type')=='drive':
        if feed: cfg['cut']=True
        return 'drive'
    for text in(head,own):
        for k,rx in(('stepback',r'step-?back|steps back'),('pullup',r'pull-?up|pulls up|off the dribble'),('catch',r"\bpass\b|catch|\bfeed|\bfound\b|kick-?out|corner|assist|inbound")):
            if re.search(rx,text): return k
    return 'catch' if cfg.get('three') else 'pullup'
def deciding(cfg):
    q,_,c=cfg['clock'].partition(' · '); u0,t0=cfg['score_before']; u1,t1=cfg.get('score_ft') or cfg['score_make']
    try: s=float(c.split(':')[0])*60+float(c.split(':')[1]) if ':' in c else float(c)
    except ValueError: s=999
    late=q.upper().startswith('OT') or 'OT' in q.upper() or (q.upper()=='Q4' and s<=300)
    return late and ((u0<=t0 and u1>=t1) or any(w in cfg.get('stamp','').upper() for w in('GAME-WINNER','BUZZER','DAGGER')))
def pick_style(cfg,known,late):
    if cfg.get('style'): return cfg['style']
    if late: return 'inked'
    if deciding(cfg): return 'xray'
    return 'inked' if known else 'xray'

def page(cfg,rc,style):
    look,status,_=look_for(cfg['player']); known=bool(look); look={**look}; skin=look.setdefault('skin',DEFAULT_SKIN); hair=look.setdefault('hairColor',DEFAULT_HAIR); look.setdefault('hair','crop')
    k=kit_for(cfg['team'],cfg.get('home',True)); c1,c2=TEAMS[cfg['team']]['c1'],TEAMS[cfg['team']]['c2']; white=lum(k['jersey'])>.8
    trim=k['number'] if white or k['number'].upper()!='#FFFFFF' else (c2 if lum(c2)>lum(c1)+.03 or sat(c2)>.4 else '#FFFFFF')
    j='#f3f5f1' if white else k['jersey']; kit=dict(j=j,j2=trim,n=k['number'],no='#ffffff' if not white else '#dfe6df',s=j,ac=trim)
    if kit['n'].upper()=='#FFFFFF': kit['no']=trim if trim.upper()!='#FFFFFF' else '#cfd6df'
    beard=None
    if look.get('beard'): a=look.get('stubble',1)*.85; beard=hx([x*(1-a)+y*a for x,y in zip(rgb(skin),rgb(hair))])
    th=theme(cfg['us'],cfg['them'],kit); th['gear']=[look[x] for x in('wristband','legSleeve') if look.get(x)]
    left=cfg.get('hand')=='left' or (cfg.get('hand')!='right' and cfg['player'] in LEFT)
    G=dict(cfg=cfg,recap=rc.get('D'),theme=th,kit=kit,look=look,beard=beard,number=str(cfg['number']),move=pick_move(cfg,rc),cut=bool(cfg.get('cut')),noLook=not known and style=='xray',left=left,style=style)
    font=lambda n,f,x='': f"@font-face{{font-family:{n};src:url(file://{ST}/fonts/{f}.woff2);{x}}}"
    ar='font-weight:100 900;font-stretch:62% 125%;'
    css=font('Archivo','archivo',ar)+font('Archivo','archivo-ext',ar+'unicode-range:U+0100-02AF;')+font('Mono','mono')+font('Sans','sans')
    js=[open(os.path.join(ST,f)).read() for f in('engine.js','moves.js','game.js','parts.js','finish.js','views.js',style.replace('inked','ink')+'.js')]
    return G,'<!DOCTYPE html><meta charset="utf-8"><style>'+css+'body{margin:0}</style><canvas id="c"></canvas><script>const G='+json.dumps(G).replace('</','<\\/')+';</script>'+''.join(f'<script>{x}</script>' for x in js)

ENC=['-c:v','libx264','-preset','veryfast','-crf','19','-maxrate','9M','-bufsize','14M','-g','60','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv']
def frames(html,style,G,fr,sink):
    """draw the listed frames in one browser and hand each finished picture to sink"""
    from playwright.sync_api import sync_playwright
    import cv2, numpy as np
    cv2.setNumThreads(1); err=[]
    if style=='xray':
        import light as Lt
        Lt.TH.update({k:(np.array(v,np.float32) if isinstance(v,list) and v and isinstance(v[0],float) else v) for k,v in G['theme'].items()}); Lt.make_crowd(); Lt.PE=6.2 if G['move']=='dunk' else 4.35
    with sync_playwright() as p:
        b=p.chromium.launch(args=['--allow-file-access-from-files']); pg=b.new_page(); pg.on('pageerror',lambda e:err.append(str(e)))
        f=tempfile.NamedTemporaryFile('w',suffix='.html',delete=False,encoding='utf-8'); f.write(html); f.close(); pg.goto('file://'+f.name)
        pg.evaluate("Promise.all(['900 40px Archivo','800 40px Archivo','40px Mono','600 40px Sans'].map(f=>document.fonts.load(f,'Aač7–')))")
        if err: raise RuntimeError(err[0])
        t0=pg.evaluate('T0'); first=None; import base64
        for i in fr:
            if style=='xray':
                r=pg.evaluate('t=>frameX(t)',i/FPS); o=Lt.frame(r,i,G['left'])
                if r.get('loop'):
                    if first is None: j=round(t0*FPS); first=Lt.frame(pg.evaluate('t=>frameX(t)',j/FPS),j,G['left'])
                    o=cv2.addWeighted(o,1-r['loop'],first,r['loop'],0)
                sink(o)
            else: sink(base64.b64decode(pg.evaluate("t=>{render(t);return cv.toDataURL('image/jpeg',.94)}",i/FPS).split(',')[1]))
            if err: raise RuntimeError(err[0])
        b.close(); os.unlink(f.name); return t0
def part(html,style,G,a,b,out):
    src=['-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920'] if style=='xray' else ['-f','image2pipe','-c:v','mjpeg']
    vf='scale=out_color_matrix=bt709:out_range=tv,format=yuv420p'
    ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error',*src,'-framerate',str(FPS),'-i','-','-vf',vf,*ENC,out],stdin=subprocess.PIPE)
    frames(html,style,G,range(a,b),lambda o: ff.stdin.write(o.tobytes() if style=='xray' else o)); ff.stdin.close(); assert ff.wait()==0

def sampler(out):
    """one clip per move: our own colours, no player, no team, no score"""
    TEAMS['B&M']=dict(name='Box & Motion',c1='#2a2e38',c2='#FF5A1F'); TEAMS['---']=dict(name='Defense',c1='#5b6678',c2='#8792a6')
    L=[('drive','LAYUP'),('fingerroll','FINGER ROLL'),('floater','FLOATER'),('eurostep','EURO STEP'),('reverse','REVERSE LAYUP'),('dunk','DUNK'),('catch','CATCH AND SHOOT'),('pullup','PULL-UP'),('stepback','STEP-BACK'),('fadeaway','FADEAWAY')]
    ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-framerate','30','-i','-','-stream_loop','-1','-i',os.path.join(HERE,'music','courtside-breakbeat.mp3'),'-map','0:v','-map','1:a','-shortest','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',*ENC,'-crf','23','-maxrate','5M','-c:a','aac','-b:a','160k','-movflags','+faststart',out],stdin=subprocess.PIPE)
    for mv,name in L:
        cfg=dict(team='B&M',us='B&M',them='---',home=False,number='',player=name.title(),hook=[name.title(),''],beat=['',''],clock='Q4 · 0:00',score_before=[0,0],score_make=[2,0],stamp=name,move=mv,final=dict(label='FINAL',us='',them='',us_pts=0,them_pts=0),star=dict(name='x',big=0,big_label='',lines=[]),kicker='')
        G,html=page(cfg,{},'inked'); G['demo']=name; html=re.sub(r'const G=\{',lambda m:'const G={"demo":'+json.dumps(name)+',',html,count=1)
        t,fr=(0 if mv=='stepback' else 19/30),[]
        while t<(7.4 if mv in('dunk','drive','fingerroll','eurostep','floater','reverse') else 5): fr.append(t*FPS); t+=(1.7 if 2.6<t<4.0 else 1)/FPS
        frames(html,'inked',G,fr,ff.stdin.write); print(name,len(fr),flush=True)
    ff.stdin.close(); assert ff.wait()==0

if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('config',nargs='?'); ap.add_argument('--moves'); ap.add_argument('--style',default='auto'); ap.add_argument('--late',action='store_true'); ap.add_argument('--stills',nargs=2); ap.add_argument('--out'); ap.add_argument('--part',nargs=3); ap.add_argument('--clip'); a=ap.parse_args()
    if a.moves: sampler(a.moves); sys.exit()
    cfg=json.load(open(a.config)); rc=recap_for(a.config,cfg); known=bool(look_for(cfg['player'])[0])
    miss=[k for k in('player','hook','clock','us','them','score_before','score_make','stamp','final','star','number') if not cfg.get(k) and cfg.get(k)!=0]
    if miss: print('SKIP: the Short file has no',', '.join(miss),'- use make_playshort.py'); sys.exit(3)
    style=a.style if a.style!='auto' else pick_style(cfg,known,a.late)
    try: G,html=page(cfg,rc,style)
    except SystemExit as e: print(e); sys.exit(3)
    key=os.path.basename(a.config)[:-5]; out=a.out or os.path.join(HERE,'out',key+'-short.mp4')
    if a.part: part(html,style,G,int(a.part[0]),int(a.part[1]),a.part[2]); sys.exit()
    print(f"{key}: {cfg['player']} · {style} · {G['move']}{' · left-handed' if G['left'] else ''}{'' if known else ' · no look on file'}",flush=True)
    if a.stills:
        import cv2, numpy as np
        S=[]; dec=lambda o: o if style=='xray' else cv2.imdecode(np.frombuffer(o,np.uint8),1)[...,::-1]
        frames(html,style,G,[round(float(x)*FPS) for x in a.stills[0].split(',')],lambda o:S.append(cv2.resize(dec(o),(405,720),interpolation=cv2.INTER_AREA)))
        cv2.imwrite(a.stills[1],np.hstack(S)[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,88]); sys.exit()
    os.makedirs(os.path.dirname(os.path.abspath(out)),exist_ok=True); T=time.time(); wd=tempfile.mkdtemp(); f0=0 if G['move']=='stepback' else 19; f1=round(END*FPS)
    cut=175 if style=='xray' else (f0+f1)//2; ps=[]
    for i,(x,y) in enumerate(((f0,cut),(cut,f1))): ps.append(subprocess.Popen([sys.executable,os.path.abspath(__file__),a.config,'--style',style,'--part',str(x),str(y),f'{wd}/{i}.mp4']))
    if any([p.wait() for p in ps]): sys.exit('render failed')
    subprocess.run([sys.executable,os.path.join(ST,'sound.py'),('floater' if G['move']=='drive' and cfg.get('floater') else G['move'])+('+cut' if G['cut'] else ''),(cfg.get('arc') or {}).get('type','quarters'),str(len(re.findall(r'\[\d+, ?\d+\]',re.search(r'quarters: (.*)',G['recap'] or 'quarters: ').group(1)))+(1 if 'OT' in cfg['final'].get('label','') else 0) or 4),f'{wd}/mix.wav',str((cfg.get('arc') or {}).get('down') or (cfg.get('arc') or {}).get('n') or 0)],check=True)
    open(f'{wd}/l.txt','w').write(f"file '{wd}/0.mp4'\nfile '{wd}/1.mp4'\n"); tmp=out+'.tmp.mp4'
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',f'{wd}/l.txt','-i',f'{wd}/mix.wav','-map','0:v','-map','1:a','-c:v','copy','-af','loudnorm=I=-14:TP=-2:LRA=12,alimiter=limit=0.8:level=false,aresample=48000','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',tmp],check=True); os.replace(tmp,out)
    n=int(subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames','-of','csv=p=0',out],capture_output=True,text=True).stdout.strip().strip(',')); assert n==f1-f0,(n,f1-f0)
    if a.clip:   # the play only, up to the made basket; no sound
        os.makedirs(os.path.dirname(os.path.abspath(a.clip)),exist_ok=True); d=7.5-f0/FPS
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i',out,'-t',f'{d:.3f}','-an','-vf','scale=432:768:flags=area','-c:v','libx264','-preset','veryfast','-crf','29','-pix_fmt','yuv420p','-movflags','+faststart',a.clip],check=True)
        subprocess.run(['ffmpeg','-y','-loglevel','error','-ss',f'{4.2-f0/FPS:.3f}','-i',out,'-frames:v','1','-vf','scale=540:960:flags=area','-q:v','4',a.clip[:-4]+'.jpg'],check=True)
        print(f"{a.clip}  {os.path.getsize(a.clip)/1e6:.2f} MB")
    print(f"{out}  {n/FPS:.1f}s  {os.path.getsize(out)/1e6:.1f} MB  built in {time.time()-T:.0f}s  thumbnail offset {int(6950-f0/FPS*1000)} ms")
