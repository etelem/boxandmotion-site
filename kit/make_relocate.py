"""Build a "give it up and relocate" catch-and-shoot animation for a scouting report from a move config.
Usage (from the repo root): python3 kit/make_relocate.py kit/moves/<id>.json  ->  src/anim/<out>
Config: out, team, number, name, title, build {tall, ape, mass, ...look keys if approved}, kit {jersey, number}, steps
[[n, title, line] x3], aria, sub (optional dated line under the title in the Short), kicker (optional).
Copied from make_overtop.py (same figure, palette, controls, ?short=1 and ?embed=1 modes, window.__A, reduced motion,
height postMessage). The move: he passes to a teammate inside the arc, his defender turns to watch the ball and sags
toward it, he sprints away into open space behind the three-point line, gets it back and shoots before the late closeout.
His trait motion is that he never stops moving: afterimages trail his sprint, and "The space" opens between him and his
defender. An original drawn illustration, not traced from footage and not to scale."""
import os, sys, json
import html as _h
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from make_reel import team_palette
base = open(os.path.join(HERE, 'base-reel.html')).read().split('\n')
start = next(i for i, l in enumerate(base) if l.startswith('  const POSES = {'))
end = next(i for i in range(start, len(base)) if base[i] == '  }' and i > start + 12)
FIGURE = '\n'.join(base[start:end + 1])
FIGURE_REAL = open(os.path.join(HERE, 'figure-real.js')).read()
CFG = json.load(open(sys.argv[1]))
BUILD = CFG['build']
PAL = team_palette(CFG['team'])
# page head, CSS and controls are shared with the step-back report so every scouting-report animation looks the same
sb = open(os.path.join(HERE, 'make_stepback.py')).read()
HEAD = sb[sb.index('HTML = r"""') + 11: sb.index('__FIGURE__\n') + len('__FIGURE__\n')]

BODY = r"""  POSES.run1 = {head: [26, -222], neck: [20, -198], hip: [0, -122], lk: [30, -70], lf: [22, 0], rk: [-20, -62], rf: [-46, -12], le: [-4, -162], lh: [6, -130], re: [36, -160], rh: [54, -110]};
  POSES.run2 = {head: [26, -222], neck: [20, -198], hip: [0, -122], lk: [-20, -62], lf: [-46, -12], rk: [30, -70], rf: [22, 0], le: [-4, -162], lh: [6, -130], re: [36, -160], rh: [54, -110]};
  // ball at the chest, squared up
  POSES.hold = {head: [4, -230], neck: [2, -206], hip: [0, -126], lk: [10, -66], lf: [6, 0], rk: [20, -64], rf: [26, 0], le: [18, -170], lh: [36, -164], re: [14, -166], rh: [36, -160]};
  // chest pass: both arms out in front
  POSES.pass = {head: [8, -228], neck: [6, -204], hip: [0, -124], lk: [16, -66], lf: [20, 0], rk: [4, -64], rf: [-14, 0], le: [36, -186], lh: [68, -180], re: [34, -184], rh: [66, -178]};
  // planted after the sprint, turned to the ball, hands up as a target
  POSES.ready = {head: [2, -222], neck: [0, -198], hip: [-2, -118], lk: [12, -62], lf: [4, 0], rk: [18, -60], rf: [24, 0], le: [26, -182], lh: [38, -204], re: [22, -176], rh: [36, -200]};
  POSES.land = {head: [0, -214], neck: [-2, -190], hip: [-6, -112], lk: [12, -60], lf: [-4, 0], rk: [16, -58], rf: [20, 0], le: [20, -170], lh: [28, -190], re: [16, -156], rh: [30, -150]};
__FIGURE_REAL__
  const BUILD = __BUILD__;
  const svg = document.getElementById('sv');
  const steps = __STEPS__;
  const TOTAL = 6.6;                                  // one pass of the move (site loop)
  const t = {pass: 0.35, arrive: 0.85, go: 0.8, plant: 1.85, back: 2.05, catch: 2.5, rise: 2.56, rel: 2.82, make: 3.95, close: 2.1};
  // the Short: full speed once, then a slow breakdown of the three beats with their captions
  const P_END = 4.6, B0 = 4.8, SEGS = [[0.2, 0.95, .4], [0.85, 2.15, .45], [2.1, 3.6, .5]];
  const segT = []; { let acc = B0; SEGS.forEach(([a, b, sp]) => { segT.push([acc, acc + (b - a) / sp, a, sp]); acc += (b - a) / sp; }); }
  const S_CUT = segT[segT.length - 1][1] + .55, S_TOTAL = S_CUT + .2;
  let L = null, built = null;

  const short = /[?&]short=1/.test(location.search);
  if (short) document.documentElement.classList.add('short');
  function build() {
    const portrait = short || (svg.clientWidth > 0 && svg.clientWidth < 620);
    const W = short ? 900 : portrait ? 800 : 1280, H = short ? 1600 : portrait ? 980 : 760, M = short ? 56 : portrait ? 44 : 56;
    svg.setAttribute('viewBox', `0 0 ${W} ${H}`); svg.replaceChildren();
    const defs = S('defs', {}, svg);
    const glow = S('filter', {id: 'glow', x: '-50%', y: '-50%', width: '200%', height: '200%'}, defs);
    S('feGaussianBlur', {stdDeviation: 6, result: 'b'}, glow);
    const mg = S('feMerge', {}, glow); S('feMergeNode', {in: 'b'}, mg); S('feMergeNode', {in: 'SourceGraphic'}, mg);
    const k = short ? 1.2 : portrait ? 0.92 : 1.05;
    const floor = short ? H - 520 : portrait ? H - 290 : H - 190;
    const hoopX = W - M - (short ? 10 : portrait ? 20 : 60);
    const rimY = floor - 240 * k * 1.62, rimR = 30 * k;
    // spots (not to scale): teammate inside the arc, the three-point line, where he starts and where he relocates to
    const xT = short ? 640 : portrait ? 560 : 880, xLine = short ? 440 : portrait ? 390 : 620;
    const xS0 = xLine - 34 * k, xS1 = short ? 170 : portrait ? 140 : 330;
    const xD0 = xS0 + 88 * k, xD1 = short ? 540 : portrait ? 470 : 740, xC = xS1 + (short ? 150 : 130) * k;
    // header
    const hy = short ? 100 : M + 6;
    const kSize = short ? 28 : portrait ? 22 : 18, kNode = T(svg, M, hy, __KICKERJS__, 'k', kSize);
    const fitK = () => { kNode.style.fontSize = kSize + 'px'; const w = kNode.getComputedTextLength(), max = W - 2 * M; if (w > max) kNode.style.fontSize = (kSize * max / w).toFixed(2) + 'px'; };
    fitK(); if (document.fonts && document.fonts.ready) document.fonts.ready.then(fitK);
    T(svg, M, hy + (short ? 76 : portrait ? 56 : 48), __TITLEJS__, 'd', short ? 68 : portrait ? 52 : 44);
    if (short && __SUBJS__) T(svg, M, hy + 128, __SUBJS__, 'b', 34).style.fontWeight = 600;
    if (short) { T(svg, M, H - 70, 'BOX & MOTION HOOPS', 'd', 36); T(svg, W - M, H - 70, 'boxandmotion.com', 'b m', 28, 'end'); }
    const slowTag = S('g', {opacity: 0}, svg);
    if (short) { S('rect', {x: W - M - 250, y: hy + 160, width: 250, height: 52, rx: 26, fill: 'none', stroke: 'var(--red)', 'stroke-width': 2.5}, slowTag); T(slowTag, W - M - 125, hy + 195, 'SLOW MOTION', 'k', 24, 'middle').style.fill = 'var(--red)'; }
    // court: the floor line, the three-point line, the stanchion, board, rim and net
    const court = S('g', {class: 's-silver', 'stroke-width': 3, 'stroke-linecap': 'round', opacity: .9}, svg);
    S('line', {x1: M - 30, x2: W + 30, y1: floor, y2: floor, opacity: .5}, court);
    S('line', {x1: xLine, x2: xLine, y1: floor - 6, y2: floor + 22, 'stroke-width': 5}, court);
    T(svg, xLine + 10, floor + (short ? 44 : portrait ? 34 : 32), '3-point line', 'b m', short ? 24 : portrait ? 18 : 15);
    S('line', {x1: hoopX + 40 * k, x2: hoopX + 40 * k, y1: rimY - 120 * k, y2: floor}, court);
    S('rect', {x: hoopX + 26 * k, y: rimY - 150 * k, width: 12 * k, height: 170 * k, rx: 3, fill: 'var(--silver)'}, svg);
    S('line', {x1: hoopX - rimR, x2: hoopX + 26 * k, y1: rimY, y2: rimY, class: 's-red', 'stroke-width': 6, 'stroke-linecap': 'round'}, svg);
    const net = S('g', {class: 's-silver', 'stroke-width': 2, opacity: .8}, svg);
    const netL = Array.from({length: 5}, () => S('line', {}, net));
    const drawNet = (snap) => netL.forEach((l, i) => { const Ln = 44 * k * (1 + .55 * snap), tp = hoopX - rimR + i * rimR / 2, bt = hoopX - rimR * (.55 - .2 * snap) + i * rimR * (1.1 - .4 * snap) / 4; l.setAttribute('x1', tp); l.setAttribute('y1', rimY); l.setAttribute('x2', bt); l.setAttribute('y2', rimY + Ln); });
    drawNet(0);
    // his trait: he never stops moving. "Eyes on the ball" over the defender while he watches the pass, then "The space"
    // opens on the floor between them
    const eyes = T(svg, 0, 0, 'Eyes on the ball', 'b', short ? 28 : portrait ? 20 : 18, 'middle'); eyes.style.fontWeight = 600; eyes.style.opacity = 0;
    const gap = S('g', {opacity: 0}, svg);
    const gl = S('line', {stroke: 'var(--red)', 'stroke-width': 3.5}, gap);
    const ge0 = S('line', {stroke: 'var(--red)', 'stroke-width': 3.5}, gap), ge1 = S('line', {stroke: 'var(--red)', 'stroke-width': 3.5}, gap);
    const gT = T(gap, 0, 0, 'The space', 'b', short ? 32 : portrait ? 22 : 20, 'middle'); gT.style.fontWeight = 700; gT.style.fill = 'var(--red)';
    // figures: the teammate (plain, no name), afterimages of his sprint, the defender, the star
    const figs = S('g', {}, svg);
    const mate = figure(figs, 'phi', k); mate.g.querySelectorAll('[filter]').forEach((n) => n.removeAttribute('filter')); mate.g.setAttribute('opacity', .55);
    const ghosts = [0, 1, 2, 3].map(() => { const gh = figureReal(figs, 'phi', k, __NUM__, BUILD); gh.g.style.opacity = 0; return gh; }).reverse();
    const defender = figure(figs, 'opp', k); defender.g.setAttribute('opacity', .85);
    const star = figureReal(figs, 'phi', k, __NUM__, BUILD);
    const trailG = S('g', {}, svg);
    const ball = S('circle', {r: 13 * k, class: 'f-ink', filter: 'url(#glow)'}, svg);
    const rings = [0, 1, 2].map(() => S('ellipse', {cx: hoopX, cy: rimY + 4, rx: 0, ry: 0, fill: 'none', stroke: 'var(--blue-text)', 'stroke-width': 4, opacity: 0}, svg));
    const plus = T(svg, hoopX - rimR - 10, rimY - 64 * k, '+3', 'd', portrait ? 72 : 64, 'end');
    // step cards
    const cards = steps.map((s, i) => {
      const g = S('g', {class: 'step'}, svg);
      if (short) {
        const y = floor + 250;
        T(g, M, y, s[0], 'd', 64).setAttribute('fill', 'var(--red)');
        const t1 = T(g, M + 64, y - 12, s[1], 'b', 48); t1.style.fontWeight = 600;
        T(g, M + 64, y + 40, s[2], 'b m', 34);
        g.classList.add('solo');
      } else if (portrait) {
        const y = floor + 112 + i * 54;
        T(g, M, y, s[0], 'd', 34).setAttribute('fill', 'var(--red)');
        const t1 = T(g, M + 40, y, s[1], 'b', 26); t1.style.fontWeight = 600;
        T(g, M + 40 + 170, y, s[2], 'b m', 20);
      } else {
        const cw = (W - 2 * M) / 3, x = M + i * cw, y = floor + 124;
        T(g, x, y, s[0], 'd', 38).setAttribute('fill', 'var(--red)');
        const t1 = T(g, x + 38, y - 8, s[1], 'b', 23); t1.style.fontWeight = 600;
        T(g, x + 38, y + 20, s[2], 'b m', 18);
      }
      return g;
    });
    T(svg, M, short ? hy + 268 : portrait ? M + 96 : M + 84, 'Original illustration · not traced from footage, not to scale', 'b m', short ? 24 : portrait ? 18 : 15);
    // release point and the jumper's arc
    const relPt = () => { const at = star.draw(POSES.rise, xS1, floor - 30 * k, k, 1); return [(at('lh')[0] + at('rh')[0]) / 2 + 4 * k, (at('lh')[1] + at('rh')[1]) / 2 - 16 * k]; };
    const rel = relPt();
    const peak = short ? 260 : portrait ? 190 : 150;
    const arcAt = (u) => [lerp(rel[0], hoopX, u), lerp(rel[1], rimY - 6, u) - 4 * peak * u * (1 - u)];
    const trail = S('path', {d: 'M' + Array.from({length: 61}, (_, i) => arcAt(i / 60)).map(([x, y]) => `${x.toFixed(1)} ${y.toFixed(1)}`).join('L'), stroke: 'var(--blue-text)', fill: 'none', 'stroke-width': 4, 'stroke-dasharray': '0 1', pathLength: 1, opacity: .9, filter: 'url(#glow)'}, trailG);
    built = {portrait};
    // the star: [pose, x, lift, dir]
    const starAt = (lt) => {
      if (lt < t.pass) return [POSES.hold, xS0, 0, 1];
      if (lt < t.go) { const u = prog(lt, t.pass, .22); return [mixPose(POSES.hold, POSES.pass, u), xS0, 0, 1]; }
      if (lt < t.plant) { const u = clamp((lt - t.go) / (t.plant - t.go)), c = Math.sin(lt * 11) * .5 + .5; return [mixPose(POSES.run1, POSES.run2, c), lerp(xS0, xS1, 1 - Math.pow(1 - u, 2.2)), 0, -1]; }
      if (lt < t.catch) { const u = prog(lt, t.plant, .25); return [mixPose(POSES.run1, POSES.ready, u), xS1, 0, 1]; }
      if (lt < t.rel + .28) { const u = prog(lt, t.rise, t.rel + .1 - t.rise); return [mixPose(POSES.ready, POSES.rise, ease(u)), xS1, 30 * ease(u), 1]; }
      const d = clamp((lt - t.rel - .28) / .55); return [mixPose(POSES.rise, POSES.land, ease(d)), xS1, 30 * (1 - d * d), 1];
    };
    // the defender: on him, then turns to the pass and sags toward it, then a late closeout
    const defAt = (lt) => {
      if (lt < t.pass + .15) return [POSES.guard, xD0, 0, -1];
      if (lt < t.close) { const u = prog(lt, t.pass + .15, 1.2); return [POSES.guard, lerp(xD0, xD1, u), 0, 1]; }
      if (lt < t.rel + .25) { const u = clamp((lt - t.close) / (t.rel + .25 - t.close)), c = Math.sin(lt * 11) * .5 + .5;
        return [u < .7 ? mixPose(POSES.run1, POSES.run2, c) : mixPose(POSES.run1, POSES.contest, prog(u, .7, .3)), lerp(xD1, xC, 1 - Math.pow(1 - u, 2)), u > .7 ? 14 * (u - .7) / .3 : 0, -1]; }
      const b = prog(lt, t.rel + .25, .6); return [mixPose(POSES.contest, POSES.guard, ease(b)), xC, 14 * (1 - b), -1];
    };
    const mateAt = (lt) => {
      if (lt > t.back - .25 && lt < t.back + .4) return [mixPose(POSES.set, POSES.pass, prog(lt, t.back - .25, .25)), -1];
      return [POSES.set, -1];
    };
    L = (lt, slow) => {
      const [pose, x, lift, dir] = starAt(lt), [dp, dx, dl, ddir] = defAt(lt), [mp, mdir] = mateAt(lt);
      const mAt = mate.draw(mp, xT, floor, k, mdir);
      // afterimages on the sprint
      const ghosting = lt > t.go + .05 && lt < t.plant + .25;
      ghosts.forEach((gh, i) => {
        if (!ghosting) { gh.g.style.opacity = 0; return; }
        const [gp, gx, gl2, gd] = starAt(Math.max(t.go, lt - (i + 1) * .08));
        gh.draw(gp, gx, floor - gl2 * k, k, gd);
        gh.g.style.opacity = ((.36 - i * .08) * (1 - prog(lt, t.plant, .25))).toFixed(2);
      });
      const at = star.draw(pose, x, floor - lift * k, k, dir);
      const dAt = defender.draw(dp, dx, floor - dl * k, k, ddir);
      const fade = 1 - prog(lt, TOTAL - .7, .5);
      // labels: the defender watching the ball, then the space that opens
      const hd = dAt('head');
      eyes.setAttribute('x', hd[0]); eyes.setAttribute('y', hd[1] - (short ? 44 : 34) * k);
      eyes.style.opacity = (prog(lt, t.pass + .25, .25) * (1 - prog(lt, t.close - .05, .2))).toFixed(2);
      const gy = floor + (short ? 80 : portrait ? 48 : 50), gx0 = x + 30 * k, gx1 = dx - 30 * k;
      gl.setAttribute('x1', gx0); gl.setAttribute('x2', gx1); gl.setAttribute('y1', gy); gl.setAttribute('y2', gy);
      [[ge0, gx0], [ge1, gx1]].forEach(([n, ex]) => { n.setAttribute('x1', ex); n.setAttribute('x2', ex); n.setAttribute('y1', gy - 12); n.setAttribute('y2', gy + 12); });
      gT.setAttribute('x', (gx0 + gx1) / 2); gT.setAttribute('y', gy + (short ? 42 : portrait ? 24 : 26));
      gap.setAttribute('opacity', (prog(lt, t.go + .4, .3) * (1 - prog(lt, t.rel, .25)) * (gx1 - gx0 > 60 ? 1 : 0)).toFixed(2));
      // ball: at his chest, the pass to the teammate, back out to him, then the jumper
      const chest = (a) => [(a('lh')[0] + a('rh')[0]) / 2, (a('lh')[1] + a('rh')[1]) / 2 - 6 * k];
      let bx, by;
      const p1 = [t.pass + .12, t.arrive], p2 = [t.back, t.catch];
      if (lt < p1[0]) [bx, by] = chest(at);
      else if (lt < p1[1]) { const u = clamp((lt - p1[0]) / (p1[1] - p1[0])), A = [xS0 + 60 * k, floor - 180 * k], B = chest(mAt); bx = lerp(A[0], B[0], u); by = lerp(A[1], B[1], u) - 110 * k * Math.sin(Math.PI * u); }
      else if (lt < p2[0]) [bx, by] = chest(mAt);
      else if (lt < p2[1]) { const u = clamp((lt - p2[0]) / (p2[1] - p2[0])), A = chest(mAt), B = [xS1 + 34 * k, floor - 190 * k]; bx = lerp(A[0], B[0], u); by = lerp(A[1], B[1], u) - 40 * k * Math.sin(Math.PI * u); }
      else if (lt < t.rel) { const c = chest(at); bx = c[0] + 4 * k; by = c[1] - 10 * k; }
      else if (lt < t.make) { const u = inout(clamp((lt - t.rel) / (t.make - t.rel))); [bx, by] = arcAt(u); trail.setAttribute('stroke-dasharray', `${u.toFixed(3)} 1`); }
      else { const d = clamp((lt - t.make) / .6); bx = hoopX - 4; by = lerp(rimY - 6, floor - 13 * k, d * d); }
      if (lt < t.rel) trail.setAttribute('stroke-dasharray', '0 1');
      trail.style.opacity = (.9 * fade).toFixed(2);
      ball.setAttribute('cx', bx); ball.setAttribute('cy', by);
      // the make: net snaps, rings off the rim, +3
      const di = lt - t.make;
      drawNet(di > 0 && di < .45 ? Math.sin(Math.PI * di / .45) : 0);
      rings.forEach((r, i) => { const a = di - i * .12; if (a < 0 || a > 1) { r.setAttribute('opacity', 0); return; } const e = ease(a); r.setAttribute('rx', rimR + 150 * e); r.setAttribute('ry', 10 + 36 * e); r.setAttribute('opacity', (1 - a).toFixed(2)); });
      plus.style.opacity = di > 0 ? prog(lt, t.make, .3) * fade : 0;
      const phase = lt < t.go ? 0 : lt < t.catch ? 1 : 2;
      if (!short) { cards.forEach((g, i) => g.classList.toggle('on', i === phase && lt > .15)); buttons.forEach((b, i) => b.classList.toggle('on', i === phase && lt > .15)); }
      slowTag.setAttribute('opacity', slow ? 1 : 0);
    };
    // the Short's timeline: once at full speed, then the three beats slowed down with their captions
    window.__RS = (tt) => {
      let lt = Math.min(tt, P_END), slow = false, step = -1;
      if (tt >= B0) { lt = SEGS[SEGS.length - 1][1]; segT.forEach(([s0, s1, a, sp], i) => { if (tt >= s0 && tt < s1) { lt = a + (tt - s0) * sp; slow = true; step = i; } }); }
      L(lt, slow);
      cards.forEach((g, i) => g.classList.toggle('on', i === step));
    };
  }

"""
TAIL = open(os.path.join(HERE, 'make_overtop.py')).read()
TAIL = TAIL[TAIL.index('TAIL = r"""') + 11: TAIL.index('"""', TAIL.index('TAIL = r"""') + 11)]
HTML = HEAD + BODY + TAIL
def short_title(title):
    s = title[4:] if title.startswith('The ') else title
    return s[:1].upper() + s[1:]
JUMPS = ''.join(f'<button class="jump" data-t="{t}" type="button">{n} · {_h.escape(short_title(title))}</button>' for t, (n, title, _) in zip(('0.2', '0.8', '2.1'), CFG['steps']))
KIT = CFG.get('kit') or {}
KITCSS = (f".fig-kit-phi{{stroke:{KIT['jersey']};fill:{KIT['jersey']}}}\n.fig-num{{fill:{KIT['number']}}}\n.fig-band{{stroke:{KIT['number']}}}" if KIT else '')
out = (HTML.replace('__KITCSS__', KITCSS).replace('__JUMPS__', JUMPS).replace('__NAME__', _h.escape(CFG['name'])).replace('__TITLE__', _h.escape(CFG['title']))
       .replace('__ARIA__', _h.escape(CFG['aria'])).replace('__STEPS__', json.dumps(CFG['steps'], ensure_ascii=False))
       .replace('__NAMEJS__', json.dumps(CFG['name'], ensure_ascii=False)).replace('__KICKERJS__', json.dumps(CFG.get('kicker') or 'Scouting report · ' + CFG['name'], ensure_ascii=False)).replace('__TITLEJS__', json.dumps(CFG['title'], ensure_ascii=False))
       .replace('__SUBJS__', json.dumps(CFG.get('sub') or '', ensure_ascii=False)).replace('__NUM__', json.dumps(CFG['number']))
       .replace('__PAL__', PAL).replace('__FIGURE__', FIGURE).replace('__FIGURE_REAL__', FIGURE_REAL).replace('__BUILD__', json.dumps(BUILD)))
os.makedirs(os.path.join(ROOT, 'src', 'anim'), exist_ok=True)
dst = os.path.join(ROOT, 'src', 'anim', CFG['out'])
open(dst, 'w').write(out)
print('wrote', os.path.relpath(dst, ROOT))
