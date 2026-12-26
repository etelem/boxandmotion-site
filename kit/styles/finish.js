// How a finish at the rim ends. Layups, finger rolls and Euro steps: one unbroken side shot (STAY, set up in game.js).
// Dunks: the camera sits under the net and looks up (UNDER). Jump shots, floaters and reverses keep the front view in ink.js / xray.js.
// ---------- the side hoop in two halves, so the ball can drop between them, with a net that moves ----------
function netS(by,v){const q=v-.17,wh=q>0?Math.exp(-q*4.2)*Math.sin(q*15):0;return(i,r,b,n=7)=>{const a=Math.PI*(1-i/n);let w=lerp(28,15,E.out(r));if(by!=null&&by>-6&&by<60)w=Math.max(w,15.2*Math.exp(-(((r*48-by)/17)**2)));w*=1+wh*.35*r;return[-29+w*Math.cos(a)+wh*7*r*r,r*48*(1-wh*.5)+(b?-1:1)*Math.sin(Math.PI*i/n)*lerp(6,3,r)]}}
function hoopHalf(part,x,y,k,o={}){const N=7,pt=netS(o.by,o.v??-1),st=(col,w)=>{c.strokeStyle=col;c.lineWidth=w;c.stroke()},ink=o.st=='ink',xr=o.st=='xr';c.save();c.translate(x,y);c.scale(k,k);c.lineJoin=c.lineCap='round';
 const net=b=>{c.beginPath();for(let i=0;i<=N;i++)for(const d of[1,-1]){c.moveTo(...pt(i,0,b));for(let q=1;q<=4;q++){let j=i+d*(q%2);if(j<0||j>N)j=i;c.lineTo(...pt(j,q/4,b))}}};
 const rim=b=>{c.beginPath();c.ellipse(-29,0,29,6.5,0,b?Math.PI:0,b?TAU:Math.PI)};
 if(part=='back'){const arms=()=>{c.beginPath();c.moveTo(13,-60);c.lineTo(230,-22);c.moveTo(13,0);c.lineTo(230,40)};arms();if(ink){st(INK,9);arms();st('#4a5568',5)}else st(xr?`rgba(${TH.hoop},.5)`:'#2b3a3a',xr?2:9);
  net(1);if(ink){st('rgba(255,255,255,.5)',1.6)}else st(xr?`rgba(215,240,240,.3)`:'rgba(255,252,245,.35)',1.3);
  const bd=poly([[6,-92],[14,-96],[14,14],[6,18]]);if(ink){c.strokeStyle=INK;c.lineWidth=7;c.stroke(bd);c.fillStyle='#eef3ff';c.fill(bd)}else if(xr){c.strokeStyle=`rgba(${TH.hoop},.95)`;c.lineWidth=2;c.stroke(bd)}else{c.fillStyle='rgba(225,240,235,.8)';c.fill(bd);c.strokeStyle='#fff';c.lineWidth=2.2;c.stroke(bd)}
  c.fillStyle=xr?'rgba(255,130,50,.6)':'#d24a17';c.fillRect(-2,-3,9,9);rim(1);if(ink){st(INK,8.5);rim(1);st('#d9481a',4.4)}else st(xr?'rgba(255,130,50,.6)':'#8a2f10',xr?2:4)}
 else{net(0);if(ink){st(INK,4.6);net(0);st('#fff',2.2)}else st(xr?'rgba(215,240,240,.8)':'rgba(255,252,245,.92)',1.3);rim(0);if(ink){st(INK,8.5);rim(0);st('#ff5a1f',4.4)}else st(xr?'#ff9a4a':'#ff6a2a',xr?2.6:4.6)}
 c.restore()}
// ---------- under the net, looking up: a real camera, in the figure's own units (rim radius 29) ----------
const U_=(()=>{const C=[78,-116,-150],L=Math.hypot(...C),f=C.map(q=>-q/L),r0=Math.hypot(f[0],f[1]),r=[-f[1]/r0*-1,0,0];r[0]=f[1]/r0;r[1]=-f[0]/r0;const u=[r[1]*f[2]-r[2]*f[1],r[2]*f[0]-r[0]*f[2],r[0]*f[1]-r[1]*f[0]],K=205*L/29,at=[715,730];
 const pr=p=>{const d=[p[0]-C[0],p[1]-C[1],p[2]-C[2]],w=d[0]*f[0]+d[1]*f[1]+d[2]*f[2],k=K/Math.max(4,w);return[at[0]+(d[0]*r[0]+d[1]*r[1])*k,at[1]-(d[0]*u[0]+d[1]*u[1]+d[2]*u[2])*k,k]};
 return{C,at,pr,az:Math.atan2(C[1],C[0]),k0:K/L}})();
const flexU=v=>v<0?0:17*Math.exp(-v*3.4)*Math.cos(v*21);
const ringU=(a,r,z,fl)=>{const y=Math.sin(a)*r;return[Math.cos(a)*r,y,z-fl*(35-y)/64]};
function underHoop(part,v,st0,V=U_,B3=null){const fl=V===U_?flexU(v):0,N=12,ink=st0=='ink',xr=st0=='xr',st=(col,w)=>{c.strokeStyle=col;c.lineWidth=w;c.stroke()},by=B3?B3[2]:v>=0?ballU(v)[2]:9,q=v-.17,wh=q>0&&V.C[2]!==0?Math.exp(-q*3.6)*Math.sin(q*15):0;c.save();c.lineJoin=c.lineCap='round';
 const path=(ps,cl_)=>{c.beginPath();ps.forEach((p,i)=>{const z=V.pr(p);i?c.lineTo(z[0],z[1]):c.moveTo(z[0],z[1])});if(cl_)c.closePath()};
 const near=a=>Math.cos(a-V.az)>=-.02,node=(i,r)=>{const a=V.az+i*TAU/N;let w=lerp(28.4,16.5,E.out(r));if(by<4&&by>-62)w=Math.max(w,15.4*Math.exp(-(((-r*48-by)/17)**2)));w*=1+wh*.5*r;const p=ringU(a,w,-r*48*(1-wh*.75),fl);p[1]+=wh*9*r*r;return p};
 const net=nr=>{c.beginPath();for(let i=0;i<N;i++)for(const d of[1,-1]){let on=false;for(let q=0;q<=5;q++){const j=i+d*(q%2),a=V.az+j*TAU/N,p=V.pr(node(j,q/5));if(near(a)==nr){on?c.lineTo(p[0],p[1]):c.moveTo(p[0],p[1]);on=true}else on=false}}
  for(let i=0;i<N;i++){const a=V.az+(i+.5)*TAU/N;if(near(a)!=nr)continue;const p=V.pr(node(i,1)),z=V.pr(node(i+1,1));c.moveTo(p[0],p[1]);c.lineTo(z[0],z[1])}};
 const rim=nr=>{c.beginPath();for(let i=0;i<=24;i++){const a=V.az+(nr?-1:1)*Math.PI/2+i/24*Math.PI,p=V.pr(ringU(a,29,0,fl));i?c.lineTo(p[0],p[1]):c.moveTo(p[0],p[1])}};
 if(part=='board'){const sq=(x,z0,z1)=>[[-x,35,z0],[x,35,z0],[x,35,z1],[-x,35,z1]],B=()=>path(sq(72.5,4,94),1),S=()=>path(sq(22,24,62),1);
  for(const s of[-1,1]){path([[s*26,37,18],[s*20,120,70]]);if(ink){st(INK,34);path([[s*26,37,18],[s*20,120,70]]);st('#4a5568',18)}else st(xr?`rgba(${TH.hoop},.35)`:'#1d2830',xr?4:22)}
  B();if(ink){st(INK,34);c.fillStyle='rgba(150,175,245,.55)';c.fill();c.save();c.clip();c.fillStyle='rgba(255,255,255,.2)';for(const[a,b]of[[-60,-34],[-22,-12]]){path([[a,35,94],[b,35,94],[b+34,35,4],[a+34,35,4]],1);c.fill()}c.restore();B();st('#fff',16);S();st('#fff',12)}else if(xr){st(`rgba(${TH.hoop},.95)`,6);S();st(`rgba(${TH.hoop},.8)`,4.5)}else{c.fillStyle='rgba(170,190,225,.2)';c.fill();st('rgba(225,232,245,.95)',12);S();st('rgba(255,255,255,.85)',8)}
  path([[-10,35,-3-fl*.0],[10,35,-3],[8,28,-2-fl*.1],[-8,28,-2-fl*.1]],1);if(ink)st(INK,14);c.fillStyle=xr?'rgba(255,120,40,.5)':'#d24a17';c.fill()}
 else if(part=='far'){net(false);ink?(st('rgba(20,10,50,.55)',9),net(false),st('rgba(228,222,250,.85)',5)):st(xr?'rgba(90,150,255,.4)'.replace('90,150,255',TH.hoop):'rgba(200,195,225,.45)',3.5);if(B3&&OVER){c.restore();return}rim(false);ink?(st(INK,38),rim(false),st('#d9481a',20)):st(xr?'rgba(255,120,40,.65)':'#8d3212',xr?7:19)}
 else{net(true);ink?(st(INK,18),net(true),st('#fff',9)):st(xr?'rgba(215,240,240,.9)':'rgba(255,251,246,.97)',5);if(B3&&OVER){rim(false);ink?(st(INK,42),rim(false),st('#ff5a1f',23)):st(xr?'#ff9a4a':'#e2551c',xr?9:22)}rim(true);if(ink){c.lineCap='butt';st(INK,42);c.lineCap='round'}ink?(rim(true),st('#ff5a1f',23)):st(xr?'#ff9a4a':'#e2551c',xr?9:22);if(!xr){c.save();c.translate(0,-5);c.beginPath();for(let i=0;i<=12;i++){const a=V.az-.7+i/12*1.1,p=V.pr(ringU(a,29,0,fl));i?c.lineTo(p[0],p[1]):c.moveTo(p[0],p[1])}st('rgba(255,205,160,.85)',6);c.restore()}}
 c.restore()}
// the ball after the slam: through the net, then straight at the lens
const ballU=v=>{const z=v<.15?lerp(0,-46,v/.15):-46-(v-.15)*150-(v-.15)**2*420,q=cl((v-.15)/.22);if(v<.15)return[0,0,z];const e=q**1.35,G_=U_.C.map(a=>a*.88);G_[2]-=7;return[G_[0]*e,G_[1]*e,lerp(-46,G_[2],e)]};
const ballUs=v=>{const p=U_.pr(ballU(v));return[p[0],p[1],13.4*p[2]]};
// the dunker, seen from below: hands small and far, legs big and close. FLAT = where he is drawn before the strips are stretched.
const FLAT={s:6.4,x:330,y:2140,h:2150};
const poseU=(()=>{if(!MV.dunk)return null;const HG={...MV.pose(LM),head:[-2,-232],neck:[3,-206],hip:[0,-126],re:[14,-240],rh:[34,-276],rw:-.9,le:[26,-166],lh:[36,-128],lw:.9,lk:[20,-76],lf:[-4,-26],la:.8,rk:[30,-86],rf:[6,-40],ra:.8,ht:-.1,fs:.3},top=G.style=='xray'?q=>up(q):q=>q,end=top(MV.pose(LM)).b;
 return t=>{const v=t-LM;let p=v<0?MV.pose(LM-(LM-t)*.62):mixA(MV.pose(LM),HG,E.io(cl((v-.02)/.24)));p=top(p);let o;if(v<0){const u=(t-LC)/(LM-LC);o=[-20*(1-u)**1.3,14*(1-u)**1.5]}else{const g=E.io(cl(v/.24)),h0=top(MV.pose(LM)).rh,fl=flexU(v)*.55;o=[lerp(h0[0],end[0]-25,g)-p.rh[0],lerp(h0[1],end[1]-4,g)-p.rh[1]+fl];p=turnP(p,-.3*Math.sin(Math.max(0,v-.05)*4.6)*Math.exp(-v*.9),p.rh)}const m={...p};for(const j of J)m[j]=[p[j][0]+o[0],p[j][1]+o[1]];return{p:m,end}}})();
const W_U={a:.0021,F:.84,kx:.2,s0:U_.k0*1.02};
// flat pose units -> screen
const mapU=(x,y,e)=>{const d=y-e[1],s=W_U.s0*(1+W_U.a*d);return[U_.at[0]+(x-e[0])*s+W_U.kx*W_U.s0*Math.max(0,d),U_.at[1]+W_U.F*W_U.s0*(d+W_U.a/2*d*d),s]};
