// Shared drawing engine for the two Short styles: maths, shapes, ink, the house player, type. No footage, no logos, blank faces.
const W=1080,H=1920,TAU=Math.PI*2;
const cv=document.getElementById('c');cv.width=W;cv.height=H;
let c=cv.getContext('2d',{willReadFrequently:true});
const cl=(x,a=0,b=1)=>x<a?a:x>b?b:x, lerp=(a,b,u)=>a+(b-a)*u;
const E={lin:u=>u,io:u=>u*u*(3-2*u),in:u=>u*u,in3:u=>u*u*u,out:u=>1-(1-u)*(1-u),out3:u=>1-(1-u)**3,
 out5:u=>1-(1-u)**5,back:u=>{const s=2.2;u-=1;return u*u*((s+1)*u+s)+1},hold:u=>u<1?0:1,
 el:u=>u<=0?0:u>=1?1:Math.pow(2,-9*u)*Math.sin((u*9-.75)*TAU/3)+1,io5:u=>u<.5?16*u**5:1-(-2*u+2)**5/2};
const seg=(t,a,b,e=E.io)=>e(cl((t-a)/(b-a)));
const kf=(t,k)=>{if(t<=k[0][0])return k[0][1];for(let i=1;i<k.length;i++)if(t<k[i][0]){const a=k[i-1],b=k[i];return lerp(a[1],b[1],(b[2]||E.io)((t-a[0])/(b[0]-a[0])))}return k[k.length-1][1]};
const h=(i,s=0)=>{let x=Math.imul((i|0)+1,374761393)+Math.imul((s|0)+7,668265263);x=Math.imul(x^(x>>>13),1274126177);return((x^(x>>>16))>>>0)/4294967296};
const INK='#0c0720',BALL='#f57c1f',ORG='#FF5A1F';let BASE=new DOMMatrix(),MIR=0;
let T=0,BOIL=0,BOILA=.9;
const smooth=(pts,k=1,p=new Path2D())=>{const n=pts.length;p.moveTo(pts[0][0],pts[0][1]);for(let i=0;i<n;i++){const a=pts[(i-1+n)%n],b=pts[i],d=pts[(i+1)%n],e=pts[(i+2)%n];p.bezierCurveTo(b[0]+(d[0]-a[0])/6*k,b[1]+(d[1]-a[1])/6*k,d[0]-(e[0]-b[0])/6*k,d[1]-(e[1]-b[1])/6*k,d[0],d[1])}p.closePath();return p};
const poly=pts=>{const p=new Path2D();pts.forEach((q,i)=>i?p.lineTo(q[0],q[1]):p.moveTo(q[0],q[1]));p.closePath();return p};
const circ=(x,y,r,ry=r,a=0)=>{const p=new Path2D();p.ellipse(x,y,r,ry,a,0,TAU);return p};
function limb(a,b,d,wa,wb,wc){const q=[2*b[0]-(a[0]+d[0])/2,2*b[1]-(a[1]+d[1])/2],L=[],R=[],N=9;
 for(let i=0;i<=N;i++){const u=i/N,v=1-u,x=v*v*a[0]+2*u*v*q[0]+u*u*d[0],y=v*v*a[1]+2*u*v*q[1]+u*u*d[1];
  let tx=2*v*(q[0]-a[0])+2*u*(d[0]-q[0]),ty=2*v*(q[1]-a[1])+2*u*(d[1]-q[1]);const l=Math.hypot(tx,ty)||1;tx/=l;ty/=l;
  const w=u<.5?lerp(wa,wb,E.io(u*2)):lerp(wb,wc,E.io(u*2-1));
  if(i==0)for(const s of[.5,.85])L.push([x-tx*w*s-0*ty,y-ty*w*s]);
  L.push([x-ty*w,y+tx*w]);R.push([x+ty*w,y-tx*w]);if(i==N)L.push([x+tx*w*.85,y+ty*w*.85])}
 L.splice(1,1);return smooth(L.concat(R.reverse()),1)}
function ik(a,b,l1,l2,s){const dx=b[0]-a[0],dy=b[1]-a[1],d=Math.hypot(dx,dy)||1,D=Math.min(d,l1+l2-.01),x=(D*D+l1*l1-l2*l2)/(2*D),y=Math.sqrt(Math.max(0,l1*l1-x*x)),k=d>D?d/D:1;return[a[0]+dx/d*x*k-dy/d*y*s,a[1]+dy/d*x*k+dx/d*y*s]}
let LT={dx:-1,dy:-.8,shade:'rgba(84,20,92,.24)',rim:'rgba(255,214,140,.0)'};
function part(g,p,f,o={}){g.push({p,f,...o})}
const BIG=new Path2D('M-3000-3000h6000v6000h-6000z');
function shadePart(q,flip,k){const a=(q.sh||26)*k;const mk=(dx,dy,col)=>{if(!col)return;const pp=new Path2D(BIG);pp.addPath(q.p,new DOMMatrix([1,0,0,1,dx,dy]));c.fillStyle=col;c.fill(pp,'evenodd')};
 c.save();c.clip(q.p);mk(LT.dx*flip*a,LT.dy*a,LT.shade);if(LT.rim&&!LT.rim.endsWith('.0)'))mk(-LT.dx*flip*a*.32,-LT.dy*a*.32,LT.rim);c.restore()}
function burst(t,t0,x,y,n,o={}){const u=(t-t0)/(o.d||.6);if(u<0||u>=1)return;c.save();for(let i=0;i<n;i++){const a=(o.a0??0)+h(i,o.seed||1)*(o.as??TAU),v=(o.v||260)*(.4+h(i,(o.seed||1)+1)*.8),e=E.out3(u),X=x+Math.cos(a)*v*e,Y=y+Math.sin(a)*v*e+(o.g||0)*u*u,r=(o.r||22)*(.5+h(i,3)*.8)*(o.puff?Math.sin(Math.min(1,u*1.6+.2)*Math.PI*.86):1-u);c.fillStyle=Array.isArray(o.col)?o.col[i%o.col.length]:o.col||'#fff';if(o.ink){c.strokeStyle=INK;c.lineWidth=o.ink}
  c.beginPath();if(o.shape=='star'){for(let j=0;j<8;j++){const A=j*TAU/8+a,R=j%2?r*.4:r;c.lineTo(X+Math.cos(A)*R,Y+Math.sin(A)*R)}c.closePath()}else if(o.shape=='tri'){for(let j=0;j<3;j++){const A=j*TAU/3+a+u*6*(h(i,9)-.5)*3;c.lineTo(X+Math.cos(A)*r*(1+h(i*3+j,8)),Y+Math.sin(A)*r)}c.closePath()}else c.arc(X,Y,Math.max(0,r),0,TAU);if(o.ink)c.stroke();c.fill()}c.restore()}
function lines(cx,cy,col,n,r0,seed,o={}){c.save();c.fillStyle=col;for(let i=0;i<n;i++){const a=(i+h(i,seed)*.9)/n*TAU,w=(.004+h(i,seed+1)*.022)*(o.w||1),r=r0*(.85+h(i,seed+2)*.6),R=2400;c.beginPath();c.moveTo(cx+Math.cos(a)*r,cy+Math.sin(a)*r*(o.ry||1));c.lineTo(cx+Math.cos(a-w)*R,cy+Math.sin(a-w)*R);c.lineTo(cx+Math.cos(a+w)*R,cy+Math.sin(a+w)*R);c.fill()}c.restore()}
function rays(cx,cy,a,b,n,rot){c.fillStyle=a;c.fillRect(0,0,W,H);c.fillStyle=b;for(let i=0;i<n;i++){const q=rot+i*TAU/n;c.beginPath();c.moveTo(cx,cy);c.lineTo(cx+Math.cos(q)*2600,cy+Math.sin(q)*2600);c.lineTo(cx+Math.cos(q+Math.PI/n)*2600,cy+Math.sin(q+Math.PI/n)*2600);c.fill()}}
const cam=(q,f)=>{c.save();const k=q.par??1;c.translate(W/2+(q.sx||0),H/2+(q.sy||0));if(q.r)c.rotate(q.r);const z=q.z*(q.zp??1);c.scale(z,z);c.translate(-q.x*k,-q.y*(q.pary??k));const sv=BASE;BASE=c.getTransform();f();BASE=sv;c.restore()};
const shake=(t,t0,a,d=.5)=>{const u=(t-t0)/d;if(u<0||u>1)return[0,0];const k=a*(1-u)**2,f=Math.floor(t*30);return[(h(f,3)-.5)*2*k,(h(f,4)-.5)*2*k]};
const grad=(x0,y0,x1,y1,...s)=>{const g=c.createLinearGradient(x0,y0,x1,y1);s.forEach(([o,q])=>g.addColorStop(o,q));return g};
const rgrad=(x,y,r0,r1,...s)=>{const g=c.createRadialGradient(x,y,r0,x,y,r1);s.forEach(([o,q])=>g.addColorStop(o,q));return g};
const flash=(col,a)=>{if(a<=.003)return;c.save();c.globalAlpha=cl(a);c.fillStyle=col;c.fillRect(0,0,W,H);c.restore()};
const mk=(w,hh,f)=>{const q=document.createElement('canvas');q.width=w;q.height=hh;const s=c;c=q.getContext('2d');f(c);c=s;return q};
const grain=[0,1,2].map(s=>mk(540,960,x=>{const d=x.createImageData(540,960);for(let i=0;i<540*960;i++){const v=h(i,s+50),g=v>.5?255:0,a=Math.abs(v-.5)*30;d.data.set([g,g,g*.95,a],i*4)}x.putImageData(d,0,0)}));
const vig=mk(270,480,x=>{x.fillStyle=rgrad(135,230,150,330,[0,'rgba(20,4,40,0)'],[1,'rgba(20,4,40,.42)']);x.fillRect(0,0,270,480)});
const twinkle=(x,y,r,col='#fff')=>{c.fillStyle=col;c.beginPath();for(let j=0;j<8;j++){const A=j*TAU/8,R=j%2?r*.16:r;c.lineTo(x+Math.cos(A)*R,y+Math.sin(A)*R)}c.fill()};
function paint(groups,o){const ink=o.ink||7;groups.forEach(g=>{if(typeof g=='function')return g();
 if(o.mode=='sil'){c.fillStyle=c.strokeStyle=o.sil;c.lineWidth=ink;c.lineJoin='round';for(const q of g){c.stroke(q.p);c.fill(q.p)}return}
 c.lineJoin='round';c.strokeStyle=o.inkCol||INK;c.lineWidth=ink*2;for(const q of g)if(!q.detail)c.stroke(q.p);for(const q of g){c.fillStyle=q.f;c.fill(q.p);if(q.sh!==0&&!q.detail)shadePart(q,o.flip,1)}})}
function ball(x,y,r,a=0,o={}){c.save();c.translate(x,y);const ink=o.ink??Math.max(4,r*.13);c.fillStyle=INK;c.beginPath();c.arc(0,0,r+ink,0,TAU);c.fill();c.beginPath();c.arc(0,0,r,0,TAU);c.clip();c.fillStyle=BALL;c.fillRect(-r,-r,2*r,2*r);c.save();c.rotate(a);c.strokeStyle=INK;c.lineWidth=ink*.72;c.beginPath();c.moveTo(-r,0);c.lineTo(r,0);c.moveTo(0,-r);c.lineTo(0,r);c.stroke();for(const k of[-1,1]){c.beginPath();c.arc(k*r*1.35,0,r,0,TAU);c.stroke()}c.restore();const s=new Path2D(BIG);s.arc(-r*.28,-r*.3,r*1.02,0,TAU);c.fillStyle='rgba(70,10,80,.32)';c.fill(s,'evenodd');c.fillStyle='rgba(255,255,255,.5)';c.beginPath();c.ellipse(-r*.42,-r*.5,r*.2,r*.1,-.7,0,TAU);c.fill();c.restore()}
function finish(g=1,v=1){if(MIR){c.setTransform(1,0,0,1,0,0);MIR=0}c.save();c.globalAlpha=.34*g;c.drawImage(grain[Math.floor(T*6)%3],0,0,W,H);c.imageSmoothingEnabled=true;c.globalAlpha=v;c.drawImage(vig,0,0,W,H);c.restore()}
// House player: adult proportions, team kit, blank face. Inked and cel-shaded.
const mus=(A,B,pr)=>{const dx=B[0]-A[0],dy=B[1]-A[1],L=Math.hypot(dx,dy)||1,u=[dx/L,dy/L],n=[-u[1],u[0]],l=[],r=[];for(const[t,a,b]of pr){const x=A[0]+dx*t,y=A[1]+dy*t;l.push([x+n[0]*a,y+n[1]*a]);r.push([x-n[0]*b,y-n[1]*b])}return smooth(l.concat(r.reverse()),.95)};
const J=['head','neck','hip','lk','lf','rk','rf','le','lh','re','rh','b'],Jn=['la','ra','lw','rw','ht','fs'];
const base0={head:[2,-240],neck:[0,-214],hip:[0,-130],lk:[8,-68],lf:[4,0],rk:[-2,-68],rf:[-14,0],le:[22,-172],lh:[34,-136],re:[-22,-170],rh:[-14,-132],b:[0,0],la:0,ra:0,lw:1.4,rw:1.4,ht:0,fs:.18};
const A={
 catch:{head:[18,-222],neck:[11,-197],hip:[-2,-118],lk:[28,-68],lf:[34,0],rk:[14,-62],rf:[-22,-4],ra:.4,le:[44,-168],lh:[76,-182],re:[20,-156],rh:[60,-168],lw:-.3,rw:-.2,b:[92,-182],ht:.08,fs:.3},
 dip:{head:[18,-206],neck:[10,-182],hip:[-12,-104],lk:[30,-64],lf:[18,0],rk:[20,-60],rf:[-16,0],le:[36,-146],lh:[52,-172],re:[10,-134],rh:[40,-150],lw:-.7,rw:-.5,b:[60,-180],ht:-.12,fs:.3},
 load:{head:[10,-228],neck:[5,-203],hip:[-6,-126],lk:[14,-68],lf:[6,-3],la:.35,rk:[6,-64],rf:[-20,-2],ra:.3,le:[40,-204],lh:[32,-242],re:[10,-192],rh:[24,-232],lw:-1.3,rw:-1.2,b:[34,-262],ht:-.2,fs:.3},
 hang:{head:[4,-244],neck:[1,-218],hip:[-6,-140],lk:[6,-80],lf:[-8,-20],la:.85,rk:[-8,-80],rf:[-32,-28],ra:1,le:[36,-242],lh:[26,-280],re:[8,-232],rh:[18,-272],lw:-1.35,rw:-1.3,b:[27,-302],ht:-.28,fs:.32},
 rel:{head:[4,-245],neck:[1,-219],hip:[-5,-141],lk:[4,-79],lf:[-6,-16],la:1,rk:[-8,-78],rf:[-28,-20],ra:1.05,le:[36,-258],lh:[50,-298],re:[14,-226],rh:[34,-258],lw:-.5,rw:-.9,b:[62,-322],ht:-.3,fs:.22},
 hold:{head:[4,-245],neck:[1,-219],hip:[-5,-141],lk:[6,-79],lf:[-4,-14],la:.9,rk:[-8,-78],rf:[-26,-18],ra:1,le:[34,-260],lh:[52,-300],re:[-16,-178],rh:[14,-152],lw:.95,rw:.9,ht:-.3,fs:.12},
 landh:{head:[6,-226],neck:[2,-201],hip:[-6,-118],lk:[22,-66],lf:[14,0],rk:[10,-62],rf:[-20,0],la:0,ra:0,le:[34,-240],lh:[52,-280],re:[-20,-160],rh:[8,-132],lw:1,rw:.9,ht:-.3,fs:.12},
 stare:{head:[4,-238],neck:[0,-213],hip:[-2,-129],lk:[14,-68],lf:[12,0],rk:[0,-68],rf:[-20,0],le:[34,-250],lh:[50,-291],re:[-24,-170],rh:[-14,-130],lw:1.05,rw:1.35,ht:-.22,fs:.12},
 ftset:{head:[8,-232],neck:[4,-207],hip:[-4,-126],lk:[20,-68],lf:[12,0],rk:[14,-66],rf:[-6,0],re:[26,-196],rh:[34,-236],le:[40,-196],lh:[40,-226],rw:-1.2,lw:-1.1,b:[42,-258],ht:-.18,fs:.3},
 ftfol:{head:[4,-240],neck:[2,-215],hip:[-3,-133],lk:[10,-70],lf:[10,-2],la:.4,rk:[4,-70],rf:[-8,-2],ra:.45,re:[30,-252],rh:[48,-292],le:[34,-190],lh:[52,-176],rw:1,lw:.3,ht:-.26,fs:.12},
 ctst:{head:[-2,-240],neck:[-2,-214],hip:[-8,-136],lk:[14,-80],lf:[2,-18],la:.9,rk:[-14,-78],rf:[-34,-20],ra:1,le:[18,-256],lh:[34,-300],re:[-26,-180],rh:[-44,-150],lw:-1.2,rw:2.2,ht:-.1,fs:.34},
 close:{head:[14,-216],neck:[8,-191],hip:[-6,-112],lk:[36,-76],lf:[40,-4],rk:[-6,-58],rf:[-44,-14],ra:.8,le:[34,-196],lh:[52,-230],re:[-24,-160],rh:[-10,-128],lw:-1.1,rw:1.2,ht:0,fs:.34}
};
for(const k in A)A[k]={...base0,...A[k]};
const mixA=(a,b,u)=>{const o={};for(const j of J)o[j]=[lerp(a[j][0],b[j][0],u),lerp(a[j][1],b[j][1],u)];for(const j of Jn)o[j]=lerp(a[j],b[j],u);return o};
const poseAt=(t,ks)=>{if(t<=ks[0][0])return ks[0][1];for(let i=1;i<ks.length;i++)if(t<ks[i][0])return mixA(ks[i-1][1],ks[i][1],(ks[i][2]||E.io)((t-ks[i-1][0])/(ks[i][0]-ks[i-1][0])));return ks[ks.length-1][1]};
// full sprint, from joint angles
function sprint(ph){const lean=.2,hip=[0,-124],nk=[hip[0]+Math.sin(lean)*84,hip[1]-Math.cos(lean)*84],leg=p=>{const th=.72*Math.sin(p)+.24,kn=.22+1.45*Math.max(0,Math.cos(p-.25))**1.2,k=[hip[0]+Math.sin(th)*62,hip[1]+Math.cos(th)*62],sh=th-kn;return[k,[k[0]+Math.sin(sh)*66,k[1]+Math.cos(sh)*66],Math.max(-.25,-sh*.95-.1)]};
 const R=leg(ph),L=leg(ph+Math.PI),arm=(p,sx)=>{const a=-.85*Math.sin(p)-.12,s=[nk[0]+sx,nk[1]+10],e=[s[0]+Math.sin(a)*42,s[1]+Math.cos(a)*42],f=a+1.5+.25*Math.sin(-p);return[e,[e[0]+Math.sin(f)*38,e[1]+Math.cos(f)*38],Math.PI/2-f]};
 const ra=arm(ph,-14),la=arm(ph+Math.PI,16),low=Math.max(R[1][1],L[1][1]),fl=5*Math.abs(Math.cos(ph)),dy=-low-fl,sh=q=>[q[0],q[1]+dy];
 return{head:sh([nk[0]+10,nk[1]-25]),neck:sh(nk),hip:sh(hip),rk:sh(R[0]),rf:sh(R[1]),ra:R[2],lk:sh(L[0]),lf:sh(L[1]),la:L[2],re:sh(ra[0]),rh:sh(ra[1]),rw:ra[2],le:sh(la[0]),lh:sh(la[1]),lw:la[2],b:[0,0],ht:.05,fs:.12}}
const KIT={DEF:{j:'#3a4660',j2:'#8793ad',n:'#fff',s:'#3a4660',ac:'#8793ad'}};
function athlete(p,o={}){const s=o.s||1,dir=o.dir||1,K=o.kit||KIT.DEF,sk=o.skin||'#6b4430',W_=o.mass||1,ink=o.ink||2.1,m=o.sil?'sil':'color';
 const hd=p.head,N=p.neck,H_=p.hip,ax=[N[0]-H_[0],N[1]-H_[1]],al=Math.hypot(...ax),u=[ax[0]/al,ax[1]/al],n=[-u[1],u[0]];// n points forward (right) when upright
 const at=(d,w)=>[H_[0]+u[0]*d+n[0]*w*W_,H_[1]+u[1]*d+n[1]*w*W_];
 const raise=(e,s0)=>cl((s0[1]-e[1])/45,-1,1);
 const sNb=at(al-9,-17),sF0=at(al-8,17),rr=raise(p.re,sNb),sN0=at(al-9,-17+(o.armFront?12*cl(rr*1.7,0,1):0)),rl=raise(p.le,sF0),sN=[sN0[0]+u[0]*6*Math.max(0,rr),sN0[1]+u[1]*8*Math.max(0,rr)],sF=[sF0[0]+u[0]*6*Math.max(0,rl),sF0[1]+u[1]*8*Math.max(0,rl)];
 const far=[],lf=[],ln=[],sf=[],sn=[],tor=[],hg=[],nar=[];const S1=5.5;
 const armD=(g,S,e,h,w)=>{part(g,mus(S,e,[[-.26,3.4,3.4],[-.2,7.2,7.2],[-.06,10.4,9.8],[.14,11.3,10.4],[.45,9.6,9.8],[.8,7,7.2],[1.03,5.6,5.6]].map(q=>[q[0],q[1]*W_,q[2]*W_])),sk,{sh:S1});part(g,mus(e,h,[[-.08,5.6,5.6],[.22,7.8,7.2],[.6,5.8,5.6],[1.02,4.1,4.1]].map(q=>[q[0],q[1]*W_,q[2]*W_])),sk,{sh:S1});
  if(o.collect){const eb=(A,B,t,off,l,w)=>{const d=Math.atan2(B[1]-A[1],B[0]-A[0]),L=Math.hypot(B[0]-A[0],B[1]-A[1]),x=A[0]+(B[0]-A[0])*t-Math.sin(d)*off,y=A[1]+(B[1]-A[1])*t+Math.cos(d)*off;part(g,circ(x,y,l,w,d),'bump')};eb(S,e,.12,0,13,9.5);eb(S,e,.56,-3.6,14,4.6);eb(S,e,.55,4.2,15,4.4);eb(e,h,.22,-2.6,14,4.2);eb(e,h,.3,3,15,3.6)}
  if(o.wrist&&g===far)part(g,mus([lerp(e[0],h[0],.7),lerp(e[1],h[1],.7)],[lerp(e[0],h[0],.9),lerp(e[1],h[1],.9)],[[-.2,4,4],[0,5.7,5.7],[1,5.2,5.2],[1.2,4,4]]),o.wrist,{sh:3});
  // hand
  const hk=o.handK||1,c0=Math.cos(w),s0=Math.sin(w),Q=(x,y)=>[h[0]+(x*c0-y*s0)*hk,h[1]+(x*s0+y*c0)*hk];const sp=p.fs;
  for(let i=0;i<4;i++){const a=(i-1.5)*sp,b=[8,(i-1.5)*3.3],l=[12,14,13.4,10.5][i],e2=[b[0]+Math.cos(a)*l,b[1]+Math.sin(a)*l+1.4*(sp<.2?1:0)];part(g,limb(Q(...b),Q((b[0]+e2[0])/2,(b[1]+e2[1])/2),Q(...e2),2.6,2.4,1.9),sk,{sh:2})}
  part(g,limb(Q(2,3),Q(7,8+sp*8),Q(12,9+sp*14),3,2.6,2),sk,{sh:2});part(g,smooth([Q(-3,-4),Q(4,-6),Q(11,-5.6),Q(12,4.6),Q(4,6),Q(-3,4)]),sk,{sh:3})};
 const legD=(g,sg,k,f,fa,w,fw)=>{const hp=at(-2,fw);part(g,mus(hp,k,[[.3,14,14],[.6,12,12],[.9,8.6,8.4],[1.05,7.4,7]].map(q=>[q[0],q[1]*W_,q[2]*W_])),sk,{sh:S1});
  // foot: f = ankle-to-floor contact point; fa rotates heel up
  const c0=Math.cos(fa),s0=Math.sin(fa),toe=[17,0],sk0=o.shoeK||1,Q=(x,y)=>{const X=(x-toe[0])*sk0,Y=y*sk0;return[f[0]+toe[0]*(1)+X*c0-Y*s0-0,f[1]+X*s0*1+Y*c0]};
  part(g,mus(k,Q(-1,-11),[[-.09,6.6,7],[.08,7.6,7.6],[.3,9.6,7.4],[.6,7,6],[.9,4.8,4.6],[1.03,4.8,4.6]].map(q=>[q[0],q[1]*W_,q[2]*W_])),sk,{sh:S1});
  if(o.sleeve&&g===lf){const an=Q(-1,-11),l=u=>[lerp(k[0],an[0],u),lerp(k[1],an[1],u)];part(g,mus(l(.04),l(.86),[[0,7.9,7.9],[.1,8.4,8.4],[.3,10.2,8],[.62,7.6,6.6],[1,5.4,5.2]]),o.sleeve,{sh:5})}
  {const an=Q(-1,-11);part(g,mus([k[0]+(an[0]-k[0])*.72,k[1]+(an[1]-k[1])*.72],an,[[0,5,5],[.5,5.2,5],[1,5.8,5.6]]),'#fff',{sh:3})}
  part(g,smooth([Q(-9,-1),Q(-10,-9),Q(-8,-20),Q(5,-21),Q(9,-13),Q(20,-9),Q(27,-5),Q(27,0),Q(10,1)],.85),'#fbfaf6',{sh:4});part(g,poly([Q(-10,-2.8),Q(27,-2.8),Q(27.5,1.8),Q(-9.5,1.8)]),K.ac,{detail:1});part(g,poly([Q(-9.6,-9),Q(-8.6,-16),Q(-4.6,-16.4),Q(-5,-8.6)]),K.j,{detail:1});part(g,poly([Q(-9.4,-5.4),Q(22,-5.4),Q(23.5,-3.6),Q(-9.6,-3.6)]),'#d9d5e6',{detail:1});
  if(o.collect){const an=Q(-1,-11),eb=(A,B,t,off,l,w)=>{const d=Math.atan2(B[1]-A[1],B[0]-A[0]),x=A[0]+(B[0]-A[0])*t-Math.sin(d)*off,y=A[1]+(B[1]-A[1])*t+Math.cos(d)*off;part(g,circ(x,y,l,w,d),'bump')};eb(k,an,-.02,-1.5,7.5,5.4);eb(k,an,.3,4.6,17,5);eb(k,an,.36,-3,20,3.4);eb(k,an,.9,0,5,3.4);(o.ank=o.ank||[]).push(an)}
  // shorts leg
  const dx=k[0]-hp[0],dy=k[1]-hp[1],L=Math.hypot(dx,dy),v=[dx/L,dy/L],q=[-v[1],v[0]],sw=(o.sway||0),P_=(t,w2)=>[hp[0]+v[0]*L*t+q[0]*w2*W_+sw*t*t*6*(-1),hp[1]+v[1]*L*t+q[1]*w2*W_];
  const se=o.shortK||.8;part(sg,smooth([P_(-.12,15),P_(.3,18),P_(se,19.5),P_(se+.04,8),P_(se+.01,-6),P_(se+.05,-19.5),P_(.3,-18),P_(-.12,-16)],.8),K.s,{sh:7});
  part(sg,poly([P_(.0,-4+w),P_(.0,3+w),P_(se,5+w),P_(se,-4+w)]),K.j2,{detail:1})};
 legD(lf,sf,p.lk,p.lf,p.la,4,4);legD(ln,sn,p.rk,p.rf,p.ra,-2,-4);
 armD(far,sF,p.le,p.lh,p.lw);
 // torso under + jersey
 part(tor,smooth([at(al-1,-9),at(al-7,-21),at(al-24,-22),at(al*.45,-17),at(0,-17),at(-6,-17),at(-6,16),at(0,16),at(al*.45,17),at(al-24,22),at(al-7,20),at(al-1,9)],.8),sk,{sh:6});
 part(tor,smooth([at(al-2,-10),at(al-5,-14.5),at(al-18,-14.8),at(al-30,-21.5),at(al*.42,-18.5),at(-8,-19),at(-9,0),at(-8,18.5),at(al*.42,18.5),at(al-30,22),at(al-18,15.6),at(al-5,14),at(al-2,10),at(al-13,1)],.72),K.j,{sh:9});
 part(tor,poly([at(al-32,-21),at(al-34,-16),at(-7,-14),at(-7,-19)]),K.j2,{detail:1});part(tor,poly([at(-4,-19),at(-8,-19),at(-8,18.6),at(-4,18.6)]),K.j2,{detail:1});
 const nk=[(hd[0]*.6+N[0]*.4),(hd[1]*.6+N[1]*.4)];part(hg,mus([N[0]-1,N[1]+6],[hd[0]-2,hd[1]+4],[[0,11.5,11],[.35,8.4,8.2],[1,7.6,7.6]]),sk,{sh:5});
 const c1=Math.cos(p.ht),s1=Math.sin(p.ht),h1=1,hk=o.headK||1,Q=(x,y)=>[hd[0]+(x*c1-y*s1)*hk,hd[1]+(x*s1+y*c1)*hk];
 // blank head: skull + jaw, ear, hair line. No features on purpose.
 part(hg,smooth([Q(-1,-17.5),Q(9,-15),Q(13,-6),Q(12.6,4),Q(10.5,13),Q(5,17.6),Q(-2,15),Q(-8,9),Q(-13.6,2),Q(-14.4,-7),Q(-9.5,-15)]),sk,{sh:6});
 const hair=o.hair||'#121010';
 if(o.hs=='swept')part(hg,smooth([Q(12.4,-7),Q(14,-13),Q(9,-20),Q(-1,-22.5),Q(-11,-19),Q(-16.5,-9),Q(-15.6,1),Q(-12.6,5),Q(-9,1),Q(-6.6,-5),Q(1,-9.6),Q(8,-9)]),hair,{sh:4});
 else if(o.hs=='tousled'){part(hg,smooth([[.98,-.28],[1.06,-.66],[.92,-.98],[.66,-1.2],[.42,-1.3],[.18,-1.44],[-.08,-1.34],[-.34,-1.42],[-.6,-1.26],[-.86,-1.12],[-1.06,-.8],[-1.16,-.38],[-1.14,.08],[-1,.42],[-.82,.36],[-.7,.06],[-.5,-.28],[-.2,-.42],[.1,-.5],[.36,-.43],[.6,-.52],[.82,-.38]].map(q=>Q(q[0]*13.6-.6,q[1]*15.6-.5))),hair,{sh:4});
  for(const[A_,B_,C_]of[[[.84,-.7],[.24,-1.12],[-.7,-1.02]],[[.6,-1.06],[0,-1.3],[-.72,-1.16]],[[.78,-.48],[.1,-.8],[-.86,-.6]]]){const z=q=>Q(q[0]*13.6-.6,q[1]*15.6-.5);part(hg,limb(z(A_),z([(A_[0]+2*B_[0]+C_[0])/4,(A_[1]+2*B_[1]+C_[1])/4]),z(C_),.3,.75,.3),o.strand||'#6a4a2e',{detail:1})}}
 else part(hg,smooth([Q(11.6,-9),Q(10,-16),Q(-1,-19.4),Q(-11,-16),Q(-15.8,-7),Q(-15,1),Q(-12,4),Q(-9,-1),Q(-6,-7),Q(2,-10.4),Q(8,-10.4)]),hair,{sh:4});
 if(o.beard)part(hg,smooth([Q(-6,3),Q(-3,9),Q(4,11),Q(11,9.5),Q(10.4,13.4),Q(5,17.4),Q(-2,15),Q(-8,8)]),o.beard,{detail:1});
 part(hg,smooth([Q(-6.6,-5),Q(-3,-6),Q(-2,-1),Q(-4,4),Q(-7,2)]),sk,{sh:2});
 armD(nar,sN,p.re,p.rh,p.rw);
 if(o.collect){tor.unshift(hg.shift());o.collect([['far',far],['lf',lf],['sf',sf],['ln',ln],['sn',sn],['tor',tor],...(o.armFront?[['hg',hg],['nar',nar]]:[['nar',nar],['hg',hg]])],{at,u,al,sN,sF,p,ank:o.ank});return}
 c.save();c.translate(o.x||0,o.y||0);c.scale(s*dir,s);if(o.rot){c.translate(0,-120);c.rotate(o.rot);c.translate(0,120)}
 const inv=f=>()=>{c.save();f();c.restore()};
 const num=()=>{if(!o.num||o.sil)return;const q=at(al*.5,1.5);c.save();c.translate(q[0],q[1]);c.rotate(Math.atan2(u[0],-u[1]));c.scale(MIR?-dir:dir,1);c.font="900 30px Archivo";c.fontStretch='condensed';c.textAlign='center';c.textBaseline='middle';c.lineWidth=3;c.lineJoin='round';c.strokeStyle=K.no||K.j2;c.strokeText(o.num,0,0);c.fillStyle=K.n;c.fillText(o.num,0,0);c.restore()};
 const fold=()=>{if(o.sil)return;c.save();c.strokeStyle='rgba(12,7,32,.35)';c.lineWidth=1.5;c.lineCap='round';for(const[a,b,d,e]of[[14,-13,8,-6],[20,14,10,9],[al-36,18,al-46,13]]){c.beginPath();c.moveTo(...at(a,b));c.quadraticCurveTo(...at((a+d)/2-2,(b+e)/2),...at(d,e));c.stroke()}c.restore()};
 const ballF=o.ball?inv(()=>o.ball(p.b)):null;
 if(o.armFront){tor.unshift(hg.shift());o={...o,headTop:0}}const seq=[far,lf,sf,ln,sn];if(ballF&&!o.ballTop)seq.splice(1,0,ballF);seq.push(tor,fold,num);if(!o.headTop)seq.push(hg);if(ballF&&o.ballTop)seq.push(ballF);seq.push(nar);if(o.headTop)seq.push(hg);
 paint(seq,{ink,flip:dir,mode:m,sil:o.sil,inkCol:o.inkCol});c.restore()}

// ---------- type ----------
const F=(s,x,y,z,col,o={})=>{c.save();c.translate(x,y);if(MIR){c.scale(-1,1);o={...o,al:{left:'right',right:'left'}[o.al]||o.al}}if(o.r)c.rotate(o.r);c.scale(o.sx||1,o.sy||1);c.font=`${o.w||900} ${z}px ${o.f||'Archivo'}`;c.fontStretch=o.f?'normal':(o.st||'extra-condensed');c.textAlign=o.al||'center';c.textBaseline=o.bl||'alphabetic';c.letterSpacing=(o.ls||0)+'px';c.lineJoin='round';if(o.max){const w=c.measureText(s).width;if(w>o.max)c.scale(o.max/w,o.max/w)}
 if(o.ext){c.strokeStyle=o.exc||INK;c.lineWidth=o.k||18;for(let i=o.ext;i>0;i-=5)c.strokeText(s,i*.5,i)}if(o.k){c.strokeStyle=o.kc||INK;c.lineWidth=o.k;c.strokeText(s,0,0)}if(col){c.fillStyle=col;c.fillText(s,0,0)}c.restore()};
const popIn=(t,a,d=.14)=>{const u=(t-a)/d;return u<=0?0:u<1?lerp(2.1,1,E.in(u)):1+.05*Math.exp(-(t-a-d)*10)*Math.sin((t-a)*50)};
const slamF=(s,x,y,z,col,t,a,o={})=>{const k=popIn(t,a);if(!k)return;c.save();c.globalAlpha=cl((t-a)*18);F(s,x,y,z,col,{r:-.045,k:24,ext:26,...o,sx:k,sy:k});c.restore()};
const MONO=(s,x,y,z,col,o={})=>F(s.toUpperCase(),x,y,z,col,{f:'Mono',w:500,ls:z*.12,...o});
// ---------- lit style: hand every body part to Python as its own mask ----------
const cq=document.createElement('canvas'),cx=cq.getContext('2d'),lq=document.createElement('canvas');lq.width=170;lq.height=290;const lx=lq.getContext('2d',{willReadFrequently:true});
const up=(p,n=15,kn=9)=>{const q={...p};for(const j of['head','neck','hip','le','lh','re','rh','b'])q[j]=[p[j][0],p[j][1]-n];for(const j of['lk','rk'])q[j]=[p[j][0],p[j][1]-kn];return q};
function grabFig(pose,o){const out=[];let meta;const LS=8,OF=20; // OF: low-res margin so parts just off screen still count
 const put=(name,i,f,d,draw)=>{lx.setTransform(1,0,0,1,0,0);lx.clearRect(0,0,170,290);lx.setTransform(1/LS,0,0,1/LS,OF,OF);draw(lx);const D_=lx.getImageData(0,0,170,290).data;let x0=999,x1=-1,y0=999,y1=-1;for(let y=0;y<290;y++)for(let x=0;x<170;x++)if(D_[(y*170+x)*4+3]>4){if(x<x0)x0=x;if(x>x1)x1=x;if(y<y0)y0=y;if(y>y1)y1=y}if(x1<0)return;
  const X=(x0-1-OF)*LS,Y=(y0-1-OF)*LS,w=(x1-x0+3)*LS,hh=(y1-y0+3)*LS;cq.width=w;cq.height=hh;cx.setTransform(1,0,0,1,-X,-Y);draw(cx);out.push({g:name,i,f,d,x:X,y:Y,m:cq.toDataURL().split(',')[1]})};
 const tf=(x)=>x.transform(o.s*(o.dir||1),0,0,o.s,o.x,o.y);
 athlete(pose,{...o,collect:(gs,m)=>{meta=m;for(const[n,g]of gs){g.forEach((r,i)=>put(n,i,r.f,!!r.detail,x=>{x.save();tf(x);x.fillStyle='#fff';x.fill(r.p);x.restore()}));if(n=='tor'&&o.num)for(const st of[1,0])put(n,98+(1-st),st?(o.numo||'#e56020'):(o.numc||'#ffffff'),true,x=>{x.save();tf(x);const t=m.at(m.al*.5,1.5);x.translate(...t);x.rotate(Math.atan2(m.u[0],-m.u[1]));x.font='900 30px Archivo';x.fontStretch='condensed';x.textAlign='center';x.textBaseline='middle';x.lineJoin='round';if(G.left)x.scale(-1,1);x.lineWidth=2.6;x.strokeStyle=x.fillStyle='#fff';st?x.strokeText(o.num,0,0):x.fillText(o.num,0,0);x.restore()})}}});
 const W_=q=>[o.x+(o.dir||1)*o.s*q[0],o.y+o.s*q[1]],j={};for(const k of J)j[k]=W_(pose[k]);j.sN=W_(meta.sN);j.sF=W_(meta.sF);j.aL=W_(meta.ank[0]);j.aR=W_(meta.ank[1]);return{p:out,j}}
const OP={headK:.88,shoeK:.86,handK:.9,shortK:.72,mass:.95};
function layer(f){const q=document.createElement('canvas');q.width=W;q.height=H;const s=c;c=q.getContext('2d');f();const r=q.toDataURL().split(',')[1];c=s;return r}
function hoopL(k,z,x,y,net,xr){const sw=net>=0?Math.sin(net*16)*Math.exp(-net*3.2):0;c.save();c.translate(x,y);c.scale(z,z);c.lineJoin='round';c.lineCap='round';
 const nt=bk=>{const N=10,ln=185*(1+sw*.32),w=1+sw*.5;const pt=(i,r)=>{const a=bk?Math.PI+Math.PI*i/N:Math.PI-Math.PI*i/N,q=lerp(120,62*w,E.out(r));return[Math.cos(a)*q,Math.sin(a)*lerp(33,17,r)+r*ln]};c.beginPath();for(let i=0;i<=N;i++)for(const d of[1,-1]){c.moveTo(...pt(i,0));for(let q=1;q<=5;q++){let j=i+d*(q%2);if(j<0||j>N)j=i;c.lineTo(...pt(j,q/5))}}c.strokeStyle=xr?(bk?'rgba(90,150,255,.35)':'rgba(170,205,255,.9)'):bk?'rgba(190,180,225,.32)':'rgba(255,250,245,.95)';c.lineWidth=bk?3:4.5;c.stroke()};
 if(k=='back'){const b=poly([[-300,-392],[300,-392],[300,-36],[-300,-36]]);if(xr){c.strokeStyle='rgba(120,170,255,.95)';c.lineWidth=5;c.stroke(b);c.lineWidth=4;c.stroke(poly([[-90,-262],[90,-262],[90,-110],[-90,-110]]))}else{const g=c.createLinearGradient(-300,-392,300,-36);g.addColorStop(0,'rgba(255,190,140,.20)');g.addColorStop(.35,'rgba(140,130,230,.10)');g.addColorStop(1,'rgba(150,130,255,.22)');c.fillStyle=g;c.fill(b);const e=c.createLinearGradient(-300,0,300,0);e.addColorStop(0,'#ffc79a');e.addColorStop(.5,'#cfc8f2');e.addColorStop(1,'#a99bff');c.strokeStyle=e;c.lineWidth=11;c.stroke(b);c.strokeStyle='rgba(255,255,255,.85)';c.lineWidth=8;c.stroke(poly([[-90,-262],[90,-262],[90,-110],[-90,-110]]));c.fillStyle='#8a2f10';c.fill(poly([[-38,-72],[38,-72],[32,2],[-32,2]]))}
  nt(1);c.strokeStyle=xr?'rgba(255,120,40,.55)':'#7d2a0e';c.lineWidth=xr?5:14;c.beginPath();c.ellipse(0,0,120,33,0,Math.PI,TAU);c.stroke()}
 else{nt(0);const g=c.createLinearGradient(-120,0,120,0);g.addColorStop(0,'#ffb27a');g.addColorStop(.35,'#e2521a');g.addColorStop(.75,'#c23f12');g.addColorStop(1,'#ff9d8a');c.strokeStyle=xr?'#ff9a4a':g;c.lineWidth=xr?7:17;c.beginPath();c.ellipse(0,0,120,33,0,0,Math.PI);c.stroke();if(!xr){c.strokeStyle='rgba(255,225,190,.8)';c.lineWidth=4;c.beginPath();c.ellipse(0,-5,120,33,0,.25,2.6);c.stroke()}}
 c.restore()}
