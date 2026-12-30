// "With him / without him" (Film Room, Dec 30). One star, 100 shots, and what moves when he leaves the floor.
// Built from data/onoff/<date>-<player>.json. The figure and ink come from src/onoff-ink.js (copied out of kit/styles/engine.js by
// kit/make_onoff.py). build.py joins the two into assets/onoff.js; the vertical clip page inlines the same code, so both always match.
// Every ball sits in its true zone (Cleaning the Glass shares); its exact spot inside the zone is illustrative.
const ZN = ['At the rim', 'Short midrange', 'Long midrange', 'Corner threes', 'Threes above the break'];
const SW = 400, SH0 = 438, CX = 200, CY = 240, KY = .8, R = [60, 106, 146, 152, 222], FY = 214, HO = [200, 70], HX = 284, HYF = 236;
const LAB = [[CX, CY + 3], [CX, CY + 84 * KY], [CX, CY + 126 * KY], [27, FY + 48], [CX, CY + 190 * KY]];
const zoneAt = (x, y) => { if (y < FY - 2) return -1; const dx = x - CX, dy = (y - CY) / KY, r = Math.hypot(dx, dy);
  if (r < R[0]) return 0; if (Math.abs(dx) > R[3] && y < CY + 44) return 3; if (r < R[1]) return 1; if (r < R[2] + 3) return 2; return 4; };
const inZone = (z, x, y) => { if (x < 10 || x > SW - 10 || y < FY + 8 || y > SH0 - 14) return false;
  const dx = x - CX, dy = (y - CY) / KY, r = Math.hypot(dx, dy), g = 8, L = z == 3 ? [LAB[3], [SW - 27, FY + 48]] : [LAB[z]];
  if (L.some((l) => Math.abs(x - l[0]) < 20 && Math.abs(y - l[1]) < 14)) return false;   // keep the numbers clear
  return z == 0 ? r < R[0] - g + 2 : z == 1 ? r > R[0] + g - 1 && r < R[1] - g + 1 : z == 2 ? r > R[1] + g - 1 && r < R[2] - g + 2
    : z == 3 ? Math.abs(dx) > R[3] + g && y < CY + 38 : r > R[3] + g + 2 && r < R[4] && y > CY + 50; };
const mixc = (a, b, u) => { const p = (s) => [1, 3, 5].map((i) => parseInt(s.slice(i, i + 2), 16)), x = p(a), y = p(b); return `rgb(${x.map((v, i) => Math.round(lerp(v, y[i], u)))})`; };

function BMOnoff(cv, D, o = {}) {
  const TALL = !!o.tall, DY = TALL ? 202 : 0, VH = TALL ? 711 : SH0, FH = VH - DY, still = !!o.still, FG = D.figure, S = FG.scale;
  const S_ = {};   // whole shots out of 100 per zone (largest remainder), and how many go in
  for (const m in D.shots) { S_[m] = {}; for (const s in D.shots[m]) { const d = D.shots[m][s], n = d.f.map(Math.floor); const left = 100 - n.reduce((a, b) => a + b);
    d.f.map((v, i) => [v % 1, i]).sort((a, b) => b[0] - a[0]).slice(0, left).forEach((q) => n[q[1]]++); S_[m][s] = {...d, n, m: n.map((v, i) => Math.round(v * d.a[i] / 100))}; } }
  const most = [0, 1, 2, 3, 4].map((z) => Math.max(...Object.values(S_).flatMap((q) => Object.values(q).map((d) => d.n[z]))));
  let sd = 11; const rnd = () => { sd = (sd * 16807) % 2147483647; return sd / 2147483647; };
  const SLOT = most.map((n, z) => { const p = []; while (p.length < n) { let best = null, bd = -1; for (let i = 0; i < 260; i++) { const x = rnd() * SW, y = FY + rnd() * (SH0 - FY); if (!inZone(z, x, y)) continue;
    const d = p.length ? Math.min(...p.map((q) => Math.hypot(q[0] - x, (q[1] - y) * 1.1))) : 1; if (d > bd) { bd = d; best = [x, y]; } } p.push([...best, rnd()]); } return p; });
  const goesIn = (m, s, z, i) => SLOT[z].slice(0, S_[m][s].n[z]).map((q, j) => [q[2], j]).sort((a, b) => a[0] - b[0]).findIndex((q) => q[1] == i) < S_[m][s].m[z];

  let mode, st, chg, nxt, num, from, balls, nEv, touched = false, sel = 0;
  const place = (t) => { const n = S_[mode][st].n, have = [0, 1, 2, 3, 4].map(() => []), spare = []; let k = 0;
    balls.forEach((b) => { if (b.i < n[b.z] && !have[b.z][b.i]) have[b.z][b.i] = b; else spare.push(b); });
    for (let z = 0; z < 5; z++) for (let i = 0; i < n[z]; i++) { let b = have[z][i]; const p = SLOT[z][i];
      if (!b) { b = spare.pop(); if (b) { b.fx = b.x; b.fy = b.y; b.t = t + .25 + .045 * k++; b.d = .62; } else { b = {id: balls.length, x: p[0], y: p[1], t: -99, d: 1}; balls.push(b); } b.z = z; b.i = i; b.tx = p[0]; b.ty = p[1]; }
      const g = goesIn(mode, st, z, i); if (g != b.g) { b.g0 = b.g; b.g = g; b.gt = b.t > t ? b.t + b.d * .6 : b.g0 == null ? -99 : t + .35 + h(b.id, nEv + 40) * .7; } } };
  const reset = () => { mode = 'def'; st = 'on'; chg = -9; nxt = 1e9; nEv = 0; balls = []; num = {m: D.margin.on, p: S_.def.on.pts, h: S_.def.on.heat}; from = {...num}; place(-99); };
  const change = (m, s, t) => { const run = s != st; from = {...num}; mode = m; st = s; nEv++; chg = run || still ? t : t - 1; place(t); };
  const EV = o.events || [];
  const seek = (t) => { const want = EV.filter((e) => e[0] <= t).length; if (want < nEv) reset();
    while (nEv < want) { const e = EV[nEv]; balls.forEach((b) => { b.x = b.tx; b.y = b.ty; }); num = {m: D.margin[st], p: S_[mode][st].pts, h: S_[mode][st].heat}; change(e[1], e[2], e[0]); }
    nxt = EV[nEv] ? EV[nEv][0] : 1e9; };

  // ---------- drawing ----------
  let K = 1, bg = null, SP = {};
  const off = (w, hh, f) => { const q = document.createElement('canvas'); q.width = w * K; q.height = hh * K; const s = c; c = q.getContext('2d'); c.scale(K, K); f(); c = s; return q; };
  const size = (px, dpr) => { cv.width = Math.round(px * dpr); cv.height = Math.round(px * dpr * VH / SW); K = cv.width / SW; bg = null; const B = 6.1;
    SP.in = off(16, 16, () => ball(8, 8, B, .5, {ink: 1.5}));
    SP.out = off(16, 16, () => { c.globalAlpha = .62; c.fillStyle = '#f8e8cc'; c.strokeStyle = INK; c.lineWidth = 1.5; c.beginPath(); c.arc(8, 8, B - .9, 0, TAU); c.fill(); c.stroke(); });
    SP.sh = off(16, 16, () => { c.fillStyle = 'rgba(40,12,20,.3)'; c.beginPath(); c.ellipse(8, 8, 6, 2.6, 0, 0, TAU); c.fill(); }); };
  const spr = (s, x, y, k = 1) => c.drawImage(SP[s], x - 8 * k, y - 8 * k, 16 * k, 16 * k);
  const rays = (cx, cy, a, b, n, rot) => { c.save(); c.beginPath(); c.rect(0, -DY, SW, DY + FY + 4); c.clip(); c.fillStyle = a; c.fillRect(0, -DY, SW, DY + FY + 4); c.fillStyle = b;
    for (let i = 0; i < n; i++) { const q = rot + i * TAU / n; c.beginPath(); c.moveTo(cx, cy); c.lineTo(cx + Math.cos(q) * 700, cy + Math.sin(q) * 700); c.lineTo(cx + Math.cos(q + Math.PI / n) * 700, cy + Math.sin(q + Math.PI / n) * 700); c.fill(); } c.restore(); };
  const ZP = [0, 1, 2, 3, 4].map((z) => { const p = new Path2D(), e = (r) => p.ellipse(CX, CY, r, r * KY, 0, 0, TAU);
    if (z < 3) { e(R[z]); if (z) e(R[z - 1]); } else if (z == 3) { p.rect(0, FY, CX - R[3], CY + 44 - FY); p.rect(CX + R[3], FY, CX - R[3], CY + 44 - FY); }
    else { p.rect(0, CY + 44, SW, FH); p.moveTo(CX + R[3], CY + 44); p.lineTo(CX + R[3], CY); p.ellipse(CX, CY, R[3], R[3] * KY, 0, 0, Math.PI); p.lineTo(CX - R[3], CY + 44); } return p; });
  const court = () => { const g = c.createLinearGradient(0, FY, 0, FH); g.addColorStop(0, '#c98548'); g.addColorStop(.3, '#e2a062'); g.addColorStop(1, '#c67d42'); c.fillStyle = g; c.fillRect(0, FY, SW, FH - FY);
    c.strokeStyle = 'rgba(90,40,20,.26)'; c.lineWidth = 1; for (let i = -16; i <= 16; i++) { c.beginPath(); c.moveTo(CX + i * 17, FY); c.lineTo(CX + i * (17 + 8 * (FH - FY) / (SH0 - FY)), FH); c.stroke(); }
    c.save(); c.beginPath(); c.rect(0, FY, SW, FH); c.clip();
    for (const [w, col] of [[6, INK], [2.6, '#fff']]) { c.strokeStyle = col; c.lineWidth = w; c.lineJoin = 'round'; c.beginPath(); c.moveTo(0, FY + 1); c.lineTo(SW, FY + 1); c.stroke();
      c.beginPath(); c.moveTo(CX - R[3], FY); c.lineTo(CX - R[3], CY); c.ellipse(CX, CY, R[3], R[3] * KY, 0, Math.PI, 0, true); c.lineTo(CX + R[3], FY); c.stroke();
      c.beginPath(); c.moveTo(CX - 54, FY); c.lineTo(CX - 60, CY + R[1] * KY); c.lineTo(CX + 60, CY + R[1] * KY); c.lineTo(CX + 54, FY); c.stroke(); }
    c.setLineDash([5, 6]); c.lineWidth = 1.6; c.strokeStyle = 'rgba(255,255,255,.75)'; for (const r of [R[0], R[1]]) { c.beginPath(); c.ellipse(CX, CY, r, r * KY, 0, 0, TAU); c.stroke(); } c.restore(); };
  const hoop = (t, hit) => { const [x, y] = HO, b = poly([[x - 54, y - 60], [x + 54, y - 60], [x + 54, y + 4], [x - 54, y + 4]]); c.lineJoin = c.lineCap = 'round'; c.strokeStyle = INK; c.lineWidth = 7; c.stroke(b); c.fillStyle = '#eef3ff'; c.fill(b);
    c.strokeStyle = ORG; c.lineWidth = 3; c.strokeRect(x - 17, y - 34, 34, 26); c.fillStyle = '#4a5568'; c.fillRect(x - 5, y - 3, 10, 8);
    const w = t - hit, sw = w > 0 && w < 1 ? Math.sin(w * 20) * Math.exp(-w * 5) * 5 : 0; c.beginPath();
    for (let i = 0; i <= 6; i++) for (const d of [1, -1]) { const P = (i, r) => [x + lerp(20, 11, r) * Math.cos(Math.PI * (1 - i / 6)) + sw * r, y + 8 + r * 28]; c.moveTo(...P(i, 0)); for (let q = 1; q <= 4; q++) { let j = i + d * (q % 2); if (j < 0 || j > 6) j = i; c.lineTo(...P(j, q / 4)); } }
    c.strokeStyle = INK; c.lineWidth = 3; c.stroke(); c.strokeStyle = '#fff'; c.lineWidth = 1.3; c.stroke();
    for (const [a, l] of [[INK, 7], [ORG, 3.6]]) { c.strokeStyle = a; c.lineWidth = l; c.beginPath(); c.ellipse(x, y + 8, 21, 5.5, 0, 0, TAU); c.stroke(); } };
  const LOOK = {kit: FG.kit, skin: FG.skin, hs: FG.hs, hair: FG.hair, strand: FG.strand, num: FG.num, mass: FG.mass, headK: .86, shoeK: .88, handK: .95, shortK: .72, ink: 2.4};
  const guard = {...A.stare, lh: [56, -296], le: [38, -250], lw: -.9, fs: .3, re: [-30, -196], rh: [-48, -168], rw: 2.2}, score = {...A.rel, lf: [-6, -16]};
  const breathe = (p, t) => { const q = {...p}, b = still ? 0 : Math.sin(t * 2.4) * 1.5; for (const j of ['head', 'neck', 'le', 'lh', 're', 'rh', 'b']) q[j] = [p[j][0], p[j][1] + b]; return q; };
  const tag = (s, x, y, k) => { c.save(); c.translate(x, y); c.scale(k, k); c.font = '700 14px Archivo'; c.fontStretch = 'normal'; const w = c.measureText(s).width + 20; c.beginPath(); c.roundRect(-w / 2, -13, w, 26, 13); c.fillStyle = '#fff'; c.strokeStyle = INK; c.lineWidth = 3; c.stroke(); c.fill(); c.fillStyle = INK; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(s, 0, 1); c.restore(); };
  const star = (t) => { const v = t - chg, lift = mode == 'def' ? 0 : 15 + (still ? 0 : Math.sin(t * 2) * 2); let x = HX, p, dir = -1, y = HYF - lift, run = 0;
    if (st == 'off') { if (v > 1.05 || still) { c.save(); c.globalAlpha = .2; athlete(guard, {x: HX, y: HYF, s: S, dir: -1, sil: '#fff', ink: 1}); c.restore(); if (!TALL) tag('Bring him back', HX + 34, HYF - 146, 1); return; } run = Math.max(v, .001); x = HX + 170 * E.in(cl(v / 1.05)); dir = 1; }
    else if (v < .95 && chg > 0 && !still) { run = Math.max(v, .001); x = HX + 170 * (1 - E.out(cl(v / .95))); }
    if (run) { p = sprint(run * 13); y = HYF; } else p = breathe(mode == 'def' ? guard : score, t);
    c.save(); c.globalAlpha = .24; c.beginPath(); c.rect(0, FY, SW, FH); c.clip(); c.translate(x, HYF); c.transform(1, 0, .85, -.62, 0, 0); athlete(p, {x: 0, y: 0, s: S, dir, sil: '#200a14', ink: .1}); c.restore();
    LT = {dx: -.6, dy: -1, shade: 'rgba(20,8,50,.3)', rim: 'rgba(255,240,215,.75)'};
    athlete(p, {...LOOK, x, y, s: S, dir, ball: !run && mode == 'ofn' ? (b) => ball(b[0], b[1], 14, still ? 0 : t, {ink: 3}) : null, ballTop: 1});
    if (!TALL && st == 'on' && !run && !touched) tag('Tap him', HX + 22, HYF - 150 - lift, still ? 1 : 1 + .05 * Math.sin(t * 5)); };
  // the shots in the air at time t: one leaves every .42 s, always the same ones, so any frame can be drawn on its own
  const flying = (t) => { const out = []; if (still) return out; const k1 = Math.floor(t / .42); for (let k = k1 - 3; k <= k1; k++) { const s = k * .42, i = Math.floor(h(k + 5000, 77) * 100); if (s < chg + 2.2 || s + 1.41 > nxt || t - s >= 1.4 || out.some((q) => q.i == i)) continue; const b = balls[i]; if (t - s < .85 + (b.g ? .35 : .55)) out.push({i, b, q: (t - s) / .85, s}); } return out; };
  const draw = (t) => { const u = still ? 1 : E.io(cl((t - chg) / 1.3)), d = S_[mode][st], cur = {m: lerp(from.m, D.margin[st], u), p: lerp(from.p, d.pts, u), h: lerp(from.h, d.heat, u)}; num = cur; T = t;
    c = cv.getContext('2d'); c.setTransform(K, 0, 0, K, 0, 0); c.translate(0, DY);
    rays(HO[0], HO[1] + 20, mixc('#1d3566', '#d63f12', cur.h), mixc('#27437c', '#ea5a1c', cur.h), 22, still ? 0 : t * .05);
    for (let i = 0; i < 26; i++) for (let j = 0; j < 3; j++) { c.fillStyle = 'rgba(12,7,32,.3)'; c.beginPath(); c.arc(i * 16 + (j % 2) * 8, FY - 8 - j * 11, 9 - j, Math.PI, TAU); c.fill(); }
    if (!bg) bg = off(SW, FH, court); c.drawImage(bg, 0, 0, SW, FH);
    c.save(); c.beginPath(); c.rect(0, FY + 2, SW, FH); c.clip(); c.fillStyle = 'rgba(255,246,205,.42)'; c.fill(ZP[sel], 'evenodd'); c.restore();
    const air = flying(t), made = air.filter((s) => s.b.g && s.q >= 1).map((s) => s.s + .85); hoop(t, made.length ? Math.max(...made) : t - .4 - 9);
    const L = {al: 'left'}, sm = {...L, st: 'normal', w: 650, k: 3};
    F(st == 'on' ? 'WITH HIM' : 'WITHOUT HIM', 14, 30, 17, '#fff', {...L, st: 'condensed', w: 800, k: 4}); F((cur.m < 0 ? '−' : '+') + Math.abs(cur.m).toFixed(1), 12, 84, 60, '#fff', {...L, k: 7, ext: 5, max: 118});
    F(`${D.nick}’ margin per`, 14, 111, 13.5, '#fff', sm); F('100 possessions', 14, 126, 13.5, '#fff', sm); F(mode == 'def' ? 'They allow' : 'They score', 14, 157, 13.5, '#fff', sm); F(cur.p.toFixed(1), 13, 185, 29, '#ffd9a8', {...L, k: 5});
    F(`Data: Cleaning the Glass, through ${D.through}`, SW / 2, (TALL ? 451 : SH0) - 9, 12.5, '#fff', {st: 'normal', w: 650, k: 3});
    star(t);
    balls.forEach((b, i) => { const q = cl((t - b.t) / b.d); let z = 0; if (q < 1 && q > 0) { const e = E.io(q); b.x = lerp(b.fx, b.tx, e); b.y = lerp(b.fy, b.ty, e); z = Math.sin(q * Math.PI) * 58; } else if (q >= 1) { b.x = b.tx; b.y = b.ty; } else { b.x = b.fx; b.y = b.fy; }
      if (air.some((s) => s.i == i)) return; const g = t < b.gt ? b.g0 : b.g, pop = !still && t > b.gt && t < b.gt + .3 ? 1 + .5 * Math.sin((t - b.gt) / .3 * Math.PI) : 1; if (z) spr('sh', b.x, b.y + 5); spr(g ? 'in' : 'out', b.x, b.y - z, pop * (z ? 1.15 : 1)); });
    LAB.forEach((l, z) => F('' + d.n[z], l[0], l[1] + 8, sel == z ? 27 : 22, '#fff', {k: 6, st: 'condensed'}));
    air.forEach(({b, q}) => { const X = HO[0], Y = HO[1] + 6; if (q < 1) { spr('sh', lerp(b.x, X, q), lerp(b.y, CY, q) + 4); spr('in', lerp(b.x, X + (b.g ? 0 : 9), q), lerp(b.y, Y, q) - 248 * q * (1 - q), 1.25); }
      else { const w = (q - 1) * .85; if (b.g) spr('in', X, Y + w * 130, 1.2); else { const e = w / .55, dx = b.i % 2 ? 1 : -1; spr('in', X + 9 + dx * 46 * e, Y - 26 * Math.sin(e * 2.4) + e * e * 90, 1.2); } } });
    if (TALL) for (const [a, z, l1, l2] of o.beats || []) { if (t < a || t >= z) continue; const k = t < a + .16 ? lerp(1.12, 1, E.out((t - a) / .16)) : 1, al = cl((z - t) / .12) * cl((t - a) / .08); c.save(); c.globalAlpha = al; c.translate(SW / 2, -86); c.scale(k, k);
      F(D.player + ' · ' + D.nick, 0, -70, 15, '#fff', {st: 'normal', w: 700, k: 4}); F(l1, 0, -10, 60, '#fff', {k: 9, ext: 7, max: 372}); F(l2, 0, 44, 60, '#ffd23f', {k: 9, ext: 7, max: 372}); c.restore(); } };
  reset();
  return {draw, seek, size, change, zoneAt, data: S_, get mode() { return mode; }, get st() { return st; }, get sel() { return sel; }, set sel(z) { sel = z; }, touch() { touched = true; }, HX, FY, SH: SH0, SW};
}

// ---------- the page ----------
document.querySelectorAll('[data-onoff]').forEach((box) => {
  const D = JSON.parse(box.querySelector('script[type="application/json"]').textContent), cv = box.querySelector('canvas'), $ = (k) => box.querySelector(`[data-k="${k}"]`);
  const still = matchMedia('(prefers-reduced-motion:reduce)').matches, X = BMOnoff(cv, D, {still}); let t0 = performance.now(), raf = 0, vis = true;
  const now = () => (performance.now() - t0) / 1000, tick = () => { X.draw(now()); raf = vis && !still ? requestAnimationFrame(tick) : 0; }, kick = () => { if (!raf) raf = requestAnimationFrame(tick); };
  const fit = () => { X.size(cv.clientWidth || 360, Math.min(2.5, devicePixelRatio || 1)); kick(); };
  const say = () => { const a = X.data[X.mode][X.st], o = X.data[X.mode][X.st == 'on' ? 'off' : 'on'], z = X.sel, b = document.createElement('b'); b.textContent = ZN[z];
    $('say').replaceChildren(b, `${X.mode == 'def' ? 'Opponents' : 'The ' + D.nick} take ${a.n[z]} of every 100 shots here, and ${Math.round(a.a[z])}% go in. ${X.st == 'on' ? 'Without' : 'With'} him: ${o.n[z]} shots, ${Math.round(o.a[z])}%.`); };
  const set = (m, s) => { X.touch(); if (m != X.mode || s != X.st) X.change(m, s, now()); for (const [k, v] of [['on', s == 'on'], ['off', s == 'off'], ['def', m == 'def'], ['ofn', m == 'ofn']]) $(k).setAttribute('aria-pressed', v); say(); kick(); };
  $('on').onclick = () => set(X.mode, 'on'); $('off').onclick = () => set(X.mode, 'off'); $('def').onclick = () => set('def', X.st); $('ofn').onclick = () => set('ofn', X.st);
  cv.onclick = (e) => { const r = cv.getBoundingClientRect(), x = (e.clientX - r.left) / r.width * X.SW, y = (e.clientY - r.top) / r.height * X.SH;
    if (y < X.FY + 18 && x > X.HX - 50) return set(X.mode, X.st == 'on' ? 'off' : 'on'); const z = X.zoneAt(x, y); if (z >= 0) { X.sel = z; say(); kick(); } };
  say(); fit(); new ResizeObserver(fit).observe(cv);
  new IntersectionObserver((es) => { vis = es[0].isIntersecting; if (vis) kick(); }).observe(cv);
  document.fonts.load('900 40px Archivo').then(fit);
  // music: same rules as the game pages (off until tapped, remembered, fades), but the button sits at the top so it never covers the switch
  const b = $('snd'); if (!b) return; let a = null, on = false, seen = true, ft = 0; try { on = localStorage.getItem('bm_flowmusic') === 'on'; } catch (e) {}
  const fade = (to, done) => { clearInterval(ft); const f = a.volume; let n = 0; ft = setInterval(() => { n++; try { a.volume = cl(f + (to - f) * n / 12); } catch (e) {} if (n >= 12) { clearInterval(ft); if (done) done(); } }, 35); };   // iPhones ignore volume: count steps, always finish
  const play = () => { if (!a) { a = new Audio(b.dataset.src); a.loop = true; a.volume = 0; a.onplaying = () => b.classList.add('live'); a.onpause = () => b.classList.remove('live'); } const p = a.play(); if (p) p.catch(() => {}); fade(.55); };
  const stop = () => { if (a && !a.paused) fade(0, () => a.pause()); }, sync = () => (on && seen && !document.hidden ? play() : stop());
  const show = () => { b.setAttribute('aria-pressed', on); b.setAttribute('aria-label', on ? 'Turn music off' : 'Turn music on'); b.classList.toggle('on', on); b.querySelector('.t').textContent = on ? 'Music on' : 'Music'; };
  b.onclick = () => { on = !on; try { localStorage.setItem('bm_flowmusic', on ? 'on' : 'off'); } catch (e) {} show(); if (!on && a) { clearInterval(ft); a.pause(); } else sync(); };
  box.addEventListener('pointerup', (e) => { if (on && seen && (!a || a.paused) && !b.contains(e.target)) play(); });
  new IntersectionObserver((es) => { seen = es[0].isIntersecting; if (a) sync(); }, {threshold: .08}).observe(box); document.addEventListener('visibilitychange', () => { if (a) sync(); }); show();
  box.__music = () => a && [a.paused, a.currentTime];
});
