// Turns the nightly Short config (kit/shorts/<key>.json) and the recap config into everything the scenes need. Only what the files say.
const D=G.recap?new Function(G.recap+';return D')():null,CF=G.cfg,TH=G.theme,HI=TH.accent;
const MV={...MOVES[G.move]},T0=MV.t0,THREE=!!CF.three||CF.score_make[0]-CF.score_before[0]==3;
KIT.STAR=G.kit;
const LKS=G.look,STAR={...{armFront:1},kit:KIT.STAR,num:G.number,numc:G.kit.n,numo:G.kit.no,skin:LKS.skin,hair:LKS.hairColor||'#121010',hs:LKS.hair||'crop',beard:G.beard||undefined,wrist:LKS.wristband,sleeve:LKS.legSleeve,mass:cl(CF.build?.mass||1,.92,1.1)},TALL=cl(CF.build?.tall||1,.93,1.1);
const HOOK=CF.hook.map(s=>s.toUpperCase()),BEAT=(CF.beat||CF.ft_line||[]).map(s=>s.toUpperCase()),NAMED=HOOK.join(' ').includes(CF.player.toUpperCase());
const SB=CF.score_before,SM=CF.score_make,SH=CF.score_ft||SM,[QTR,CLK]=(CF.clock+' · ').split(' · ');
const ST=CF.star,SAME=ST.name==CF.player,FN=CF.final,OT=/OT/i.test(FN.label||'')||(D&&D.quarters.length>4);
// how the game went, straight from the period scores
const ARC=(()=>{if(CF.arc)return CF.arc;if(!D)return null;let a=0,b=0;const m=[];D.quarters.forEach(([u,v])=>{a+=u;b+=v;m.push(a-b)});if(a!=D.us||b!=D.them)m.push(D.us-D.them);const nm=['Q1','HALF','Q3',m.length>4?'REG':'FINAL'],lab=m.map((_,i)=>i<4?nm[i]:i==m.length-1?'FINAL':'OT'+(i-3));const pre=m.slice(0,-1),lo=Math.min(...pre),i=pre.indexOf(lo),at=['AFTER ONE.','AT THE HALF.','AFTER THREE.','AFTER FOUR.'][i];
 const title=lo<0?[`DOWN ${-lo}`,at]:lo>0?['LED AFTER','EVERY QUARTER.']:['TIED',at||'EARLY.'];return{type:'quarters',m,lab,title,slam:OT?'WON IN OT.':`WON BY ${m[m.length-1]}.`}})();
const REC=D&&/^\d+–\d+$/.test(D.record||'')?`NOW ${D.record}.`:'';const CLOSE=CF.close||(REC?[FN.us.toUpperCase(),REC]:[]);
const MN={Jan:1,Feb:1,Mar:1,Apr:1,May:1,Jun:1,Jul:1,Aug:1,Sep:1,Oct:1,Nov:1,Dec:1},DAY=(CF.kicker||'').split(' · ').pop().trim(),WHEN=`${DAY} ${CF.home?'vs':'at'} ${FN.them}`;
// ---------- fitted type ----------
const wid=(s,z,o={})=>{c.save();c.font=`${o.w||900} ${z}px ${o.f||'Archivo'}`;c.fontStretch=o.f?'normal':(o.st||'extra-condensed');const w=c.measureText(s).width;c.restore();return w};
// break a long line in two so it stays big, then size it to the frame
function fit(s,z,max,min=.7){const w=wid(s,z);if(w<=max)return[[s,z]];if(max/w>=min||!s.includes(' '))return[[s,z*max/w]];let best=null;const q=s.split(' ');for(let i=1;i<q.length;i++){const a=q.slice(0,i).join(' '),b=q.slice(i).join(' '),m=Math.max(wid(a,z),wid(b,z))*(/[,.:]$/.test(a)?.8:1);if(!best||m<best[0])best=[m,a,b]}const k=Math.min(1,max/Math.max(wid(best[1],z),wid(best[2],z)));return[[best[1],z*k],[best[2],z*k]]}
// stack lines up from a baseline; returns [text,size,y,index of the source line]
function stack(ls,bottom,max,gap=.96){const r=[];ls.forEach(([s,z],i)=>fit(s,z,max).forEach(q=>r.push([...q,0,i])));let y=bottom;for(let i=r.length-1;i>=0;i--){r[i][2]=y;y-=r[i][1]*gap}return r}
function stackTop(ls,top,max,gap=.92,min=.7){const r=[];let y=top;ls.forEach(([s,z],i)=>fit(s,z,max,min).forEach(q=>{y+=q[1]*gap*(r.length?1:.74);r.push([...q,y,i])}));return r}
if(G.cut&&G.move=='fadeaway'){MV.pass=1.0;MV.from=-1;MV.ball=null;MV.snd={...MV.snd,bounce:[]}}
if(G.cut&&MV.rim){MV.pass=1.07;MV.snd={...MV.snd,bounce:[]}}
// where everything stands at time t: the star (feet), the hoop, the defender. Dunks push in on the rim at the end.
const zoomAt=t=>MV.dunk&&t>=LC?1.62+.1*E.io(cl((t-LC)/(LM-LC))):1;
const bodyAt=t=>{const slow=t>=LX,u=cl((t-LX)/(LC-LX)),sb=MV.s*(1+(MV.rim?.02:.03)*seg(t,T0,2.4))+(slow?(MV.rim?.2:.42)*E.io(u):0),sl=slow?(MV.rim?44:56)*u:0,g0=(MV.g0||(MV.rim?1800:1790))+sl,z=MV.z?MV.z(t):0,s=sb*TALL*(1+.07*z),lf=MV.lift(t)-(MV.dunk?(TALL-1)*285*sb*cl(MV.lift(t)/300):0),hx=988+1140-MV.w(t)+(MV.hoopdx||0),hy=g0-372*sb,d=MV.def(t),dz=MV.dz?MV.dz(t):0,k=zoomAt(t),P=(x,y)=>k==1?[x,y]:[655+(x-(hx-29*sb))*k,760+(y-hy)*k],b0=P(MV.x(t),g0-lf+62*z),f0=P(0,g0),y0=P(0,g0+62*z),h0=P(hx,hy),e0=P(d.dx,g0+22+62*dz-d.dl);
 return{raw:MV.pose(t),p:up(MV.pose(t)),s:s*k,sb:sb*k,x:b0[0],y:b0[1],gy:f0[1],fy:y0[1],sl,dir:MV.dir?MV.dir(t):1,hoop:h0,def:{...d,x:e0[0],y:e0[1],s:sb*k*.98*(1+.07*dz)},k}};
const QB=ARC&&ARC.type=='quarters'?(()=>{const n=ARC.m.length,w=948/n,mx=Math.max(8,...ARC.m.map(Math.abs));return ARC.m.map((m,i)=>({m,lab:ARC.lab[i],x:66+w*(i+.5),w:w*.62,h:Math.abs(m)/mx*330,a:i==n-1?2.42:.15+i*2.1/(n-1)}))})():[];

// where a banked layup touches the glass, and the path seen from the front: up to the square, off it, down through
const BKT=.5,TOUCH=LC+BKT*(LM-LC);
const glassAt=(hx,hy,sb)=>MV.frontal?[hx+44*sb*.245,hy-196*sb*.245]:[hx-7*sb,hy-60*sb];
const bankPath=(hx,hy,z)=>{const d=MV.frontal?1:-1,bx=hx+d*50*z,by=hy-205*z;return a=>{if(a<BKT){const q=a/BKT;return[lerp(540+d*300,bx,E.out(q)),lerp(1390,by,E.out(q)),lerp(182,60*z,E.out(q))]}const q=(a-BKT)/(1-BKT);return[lerp(bx,hx,q),by+(hy-14-by)*q*q-34*z*4*q*(1-q)*.5,lerp(60*z,74*z,q)]}};
