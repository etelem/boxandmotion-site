"""A scouting-report Short in the inked style, straight from the approved report's own files.

  python3 kit/make_scout_short.py data/players/<slug>.json kit/moves/<id>.json --out out.mp4   [--stills t,t out.jpg]

22 s: the move at full speed, three slow steps, his week game by game (two to four games), his average. Every word and number comes
from the report. Optional keys in the move file: "styled" (the shot to draw, when the script can't tell; the ten moves in
make_styled_short.py), "hip": true (his man starts on his hip and runs past; outlined in step 1), "range": "15–17 ft" (step 2 pulls back and
measures it to the rim), "windows": [a,b,c] (step 1 shows seconds a to b of the move, step 2 b to c), "styled_steps" (shorter captions).
LOOK AT THE STILLS: each step's picture has to show what its caption says. If one can't (a post-up, a relocation), keep the old animation.
Exit code 3 = no inked drawing fits this move."""
import sys,os,json,re,subprocess,tempfile,argparse,time
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); import make_styled_short as M
MOVE={'riseup':'pullup','pullup':'pullup','midrange':'pullup','stepback':'stepback','floater':'floater','eurostep':'eurostep'}   # the report's animation -> the shot it is drawn with
ap=argparse.ArgumentParser(); ap.add_argument('player'); ap.add_argument('move'); ap.add_argument('--out'); ap.add_argument('--stills',nargs=2); ap.add_argument('--part',nargs=3); a=ap.parse_args()
P,V=json.load(open(a.player)),json.load(open(a.move)); mv=V.get('styled') or MOVE.get(V['out'].rsplit('-',1)[1].split('.')[0])
if not mv: print('SKIP: no inked drawing fits this move yet. Set "styled" in the move file if one of the ten does, or keep the old animation.'); sys.exit(3)
log=P['log'][::-1]; pts=[r[3] for r in log]; avg=f'{sum(pts)/len(pts):.1f}'; assert avg==P['stats'][0][0],(avg,P['stats'][0]); assert 2<=len(log)<=4,'the week scene fits two to four games'
fg=[tuple(map(int,r[6].split('–'))) for r in log if r[6]]; ok=len(fg)==len(log); m,n=sum(x for x,_ in fg),sum(y for _,y in fg); wins=sum(r[2].startswith('W') for r in log)
extra=lambda r: f'{r[5]} assists' if (r[5] or 0)>=10 else '' if not r[6] else f"{r[6].split('–')[0]} of {r[6].split('–')[1]} shooting"
week=[[str(r[3]),r[1].replace('vs.','vs'),('Won ' if r[2][0]=='W' else 'Lost ')+r[2].split(' ')[1],extra(r)] for r in log]
when=re.search(r'[A-Z][a-z]{2} \d+(?:–| to )(?:[A-Z][a-z]{2} )?\d+',V['sub']).group(0)
G0=dict(steps=V['styled_steps'] if 'styled_steps' in V else V['steps'],range=V.get('range'),hip=bool(V.get('hip')),mark=bool(V.get('hip')),windows=V.get('windows'),week=week,when=when,avg=avg,unit='points a game',stamp2='3 steps',lines=[[f'{len(log)} games',f'{wins} win'+('' if wins==1 else 's')]]+([[f'{round(100*m/n)}%','from the field']] if ok else []))
M.TEAMS['---']=dict(name='Defense',c1='#5b6678',c2='#8792a6')
cfg=dict(team=P['team'],us=P['team'],them='---',home=False,number=V['number'],player=P['name'],hook=[P['name'],V['title']],beat=['',''],clock='Q4 · 0:00',score_before=[0,0],score_make=[2,0],stamp="HERE'S HOW",move=mv,build={k:V['build'][k] for k in('tall','mass')},final=dict(label='',us='',them='',us_pts=0,them_pts=0),star=dict(name='',big=0,big_label='',lines=[]),kicker='')
G,h=M.page(cfg,{},'inked'); h=h.replace('const G={','const G={"scout":'+json.dumps(G0)+',',1)+'<script>'+open(os.path.join(HERE,'styles','scout.js')).read()+'</script>'
if a.part: M.part(h,'inked',G,int(a.part[0]),int(a.part[1]),a.part[2]); sys.exit()
if a.stills:
    import cv2,numpy as np; S=[]
    M.frames(h,'inked',G,[round(float(x)*30) for x in a.stills[0].split(',')],lambda o:S.append(cv2.resize(cv2.imdecode(np.frombuffer(o,np.uint8),1),(405,720),interpolation=3))); cv2.imwrite(a.stills[1],np.hstack(S),[1,90]); sys.exit()
T=time.time(); wd=tempfile.mkdtemp(); f0,f1=0 if mv=='stepback' else 19,round(M.END*30); cut=(f0+f1)//2
ps=[subprocess.Popen([sys.executable,os.path.abspath(__file__),a.player,a.move,'--part',str(x),str(y),f'{wd}/{i}.mp4']) for i,(x,y) in enumerate(((f0,cut),(cut,f1)))]
if any([p.wait() for p in ps]): sys.exit('render failed')
subprocess.run([sys.executable,os.path.join(M.ST,'sound.py'),mv,'scout','4',f'{wd}/mix.wav','0'],check=True); open(f'{wd}/l.txt','w').write(f"file '{wd}/0.mp4'\nfile '{wd}/1.mp4'\n")
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',f'{wd}/l.txt','-i',f'{wd}/mix.wav','-map','0:v','-map','1:a','-c:v','copy','-af','loudnorm=I=-14:TP=-2:LRA=12,alimiter=limit=0.8:level=false,aresample=48000','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',a.out],check=True)
print(f'{a.out}  {os.path.getsize(a.out)/1e6:.1f} MB  built in {time.time()-T:.0f}s')
