"""Build a change-of-pace floater animation for a player's scouting report from a move config.
Usage (from the repo root): python3 kit/make_floater.py kit/moves/<id>.json  ->  src/anim/<out>
Config: out, team, number, name, title, build {tall, ape, mass, ...look keys if approved}, kit {jersey, number}, steps
[[n, title, line] x3], aria, sub (optional dated line under the title in the Short), kicker (optional).
Modeled on make_eurostep.py / make_stepback.py: same figure, palette, page head and controls, ?embed=1 and ?short=1 modes,
window.__A, reduced motion, height postMessage.
The move: downhill at full speed while the big drops back to protect the rim, then the brakes (he stops on a dime), then a
slow rise into a high, soft one-hand floater over the big's late reach. His trait motion is the change of pace: afterimages
while he is at full speed that bunch up and vanish when he brakes, skid marks where he stops, and a pace meter that drops
from "Full speed" to "Brakes".
An original drawn illustration, not traced from footage and not to scale."""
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
# the player loop, controls and postMessage are shared with the Euro-step report
es = open(os.path.join(HERE, 'make_eurostep.py')).read()
TAIL = es[es.index('TAIL = r"""') + 11: es.index('"""\nHTML = HEAD')]

BODY = r"""  POSES.run1 = {head: [26, -222], neck: [20, -198], hip: [0, -122], lk: [30, -70], lf: [22, 0], rk: [-20, -62], rf: [-46, -12], le: [-4, -162], lh: [6, -130], re: [36, -160], rh: [54, -110]};
  POSES.run2 = {head: [26, -222], neck: [20, -198], hip: [0, -122], lk: [-20, -62], lf: [-46, -12], rk: [30, -70], rf: [22, 0], le: [-4, -162], lh: [6, -130], re: [36, -160], rh: [54, -110]};
  // the brakes: low, feet split wide, weight back, ball picked up into both hands at the hip
  POSES.brake = {head: [4, -196], neck: [0, -172], hip: [-10, -100], lk: [26, -54], lf: [44, 0], rk: [-30, -50], rf: [-50, 0], le: [22, -146], lh: [34, -128], re: [28, -142], rh: [42, -126]};
  // the float: off one foot, right arm extended high, a soft push over the reach
  POSES.float = {head: [6, -246], neck: [2, -222], hip: [-4, -140], lk: [24, -110], lf: [16, -62], rk: [-8, -74], rf: [-12, -6], le: [14, -218], lh: [26, -232], re: [22, -266], rh: [34, -312]};
  POSES.land = {head: [0, -214], neck: [-2, -190], hip: [-6, -112], lk: [12, -60], lf: [-4, 0], rk: [16, -58], rf: [20, 0], le: [20, -170], lh: [28, -190], re: [16, -156], rh: [30, -150]};
  // the big in drop coverage: backpedals, then a late reach straight up
  POSES.back1 = {head: [-6, -222], neck: [-4, -198], hip: [0, -120], lk: [-14, -64], lf: [-26, 0], rk: [18, -62], rf: [22, 0], le: [-30, -170], lh: [-44, -150], re: [26, -170], rh: [42, -150]};
__FIGURE_REAL__
  const BUILD = __BUILD__;
  const svg = document.getElementById('sv');
  const steps = __STEPS__;
  const TOTAL = 6.0;                                  // one pass of the move (site loop)
  const t = {brake: 1.35, stop: 1.72, rel: 2.62, make: 3.5};
  // the Short: full speed once, then a slow breakdown of the three beats with their captions
  const P_END = 4.4, B0 = 4.6, SEGS = [[.55, 1.4, .42], [1.3, 1.95, .3], [1.9, 3.7, .5]];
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
    const k = short ? 1.4 : portrait ? .95 : 1.05, kB = k * 1.1;   // the big is drawn a size up
    const floor = short ? H - 520 : portrait ? H - 290 : H - 190;
    const hoopX = W - M - (short ? 10 : portrait ? 20 : 60);
    const rimY = floor - 240 * k * 1.62, rimR = 30 * k;
    const xFin = hoopX - (short ? 330 : portrait ? 300 : 360) * k, xS = xFin - 20 * k;
    const brakeLen = 70 * k, xB = xS - brakeLen, x0 = short ? M - 60 : Math.max(M - 20, xB - 520 * k);
    const v0 = (xB - x0) / t.brake;                   // full speed, so the brake distance matches: v0 * dur / 2 = brakeLen
    const xD0 = hoopX - 215 * k, xD1 = hoopX - 150 * k;   // the big starts up at the level of the screen and backpedals toward the rim
    // header
    const hy = short ? 100 : M + 6;
    // the kicker shrinks to fit the width when a long name would run off the edge (re-fit once the fonts load)
    const kSize = short ? 28 : portrait ? 22 : 18, kNode = T(svg, M, hy, __KICKERJS__, 'k', kSize);
    const fitK = () => { kNode.style.fontSize = kSize + 'px'; const w = kNode.getComputedTextLength(), max = W - 2 * M; if (w > max) kNode.style.fontSize = (kSize * max / w).toFixed(2) + 'px'; };
    fitK(); if (document.fonts && document.fonts.ready) document.fonts.ready.then(fitK);
    T(svg, M, hy + (short ? 76 : portrait ? 56 : 48), __TITLEJS__, 'd', short ? 68 : portrait ? 52 : 44);
    if (short && __SUBJS__) T(svg, M, hy + 128, __SUBJS__, 'b', 34).style.fontWeight = 600;
    if (short) { T(svg, M, H - 70, 'BOX & MOTION HOOPS', 'd', 36); T(svg, W - M, H - 70, 'boxandmotion.com', 'b m', 28, 'end'); }
    const slowTag = S('g', {opacity: 0}, svg);
    if (short) { S('rect', {x: W - M - 250, y: hy + 160, width: 250, height: 52, rx: 26, fill: 'none', stroke: 'var(--red)', 'stroke-width': 2.5}, slowTag); T(slowTag, W - M - 125, hy + 195, 'SLOW MOTION', 'k', 24, 'middle').style.fill = 'var(--red)'; }
    // court: the floor line, the stanchion, board, rim and net
    const court = S('g', {class: 's-silver', 'stroke-width': 3, 'stroke-linecap': 'round', opacity: .9}, svg);
    S('line', {x1: M - 30, x2: W + 30, y1: floor, y2: floor, opacity: .5}, court);
    S('line', {x1: hoopX + 40 * k, x2: hoopX + 40 * k, y1: rimY - 120 * k, y2: floor}, court);
    S('rect', {x: hoopX + 26 * k, y: rimY - 150 * k, width: 12 * k, height: 170 * k, rx: 3, fill: 'var(--silver)'}, svg);
    S('line', {x1: hoopX - rimR, x2: hoopX + 26 * k, y1: rimY, y2: rimY, class: 's-red', 'stroke-width': 6, 'stroke-linecap': 'round'}, svg);
    const net = S('g', {class: 's-silver', 'stroke-width': 2, opacity: .8}, svg);
    const netL = Array.from({length: 5}, () => S('line', {}, net));
    const drawNet = (snap) => netL.forEach((l, i) => { const Ln = 44 * k * (1 + .55 * snap), tp = hoopX - rimR + i * rimR / 2, bt = hoopX - rimR * (.55 - .2 * snap) + i * rimR * (1.1 - .4 * snap) / 4; l.setAttribute('x1', tp); l.setAttribute('y1', rimY); l.setAttribute('x2', bt); l.setAttribute('y2', rimY + Ln); });
    drawNet(0);
    // his trait, the change of pace: skid marks where he stops and a pace meter under the floor
    const skid = S('g', {class: 's-red', 'stroke-width': 4, 'stroke-linecap': 'round', opacity: 0}, svg);
    const sk1 = S('line', {}, skid), sk2 = S('line', {}, skid);
    const my = floor + (short ? 70 : portrait ? 52 : 50), mw = short ? 360 : portrait ? 300 : 320, fs = short ? 26 : portrait ? 19 : 17;
    const meter = S('g', {}, svg);
    T(meter, M, my - (short ? 16 : 12), 'PACE', 'k', fs);
    S('rect', {x: M, y: my, width: mw, height: short ? 16 : 12, rx: 6, fill: 'var(--track)'}, meter);
    const mBar = S('rect', {x: M, y: my, width: mw, height: short ? 16 : 12, rx: 6, class: 'f-red'}, meter);
    const mTxt = T(meter, M + mw + 16, my + (short ? 14 : 11), 'Full speed', 'b', fs + 4); mTxt.style.fontWeight = 700;
    // figures
    const figs = S('g', {}, svg);
    const ghosts = [0, 1, 2, 3].map(() => { const gh = figureReal(figs, 'phi', k, __NUM__, BUILD); gh.g.style.opacity = 0; return gh; }).reverse();
    const big = figure(figs, 'opp', kB); big.g.setAttribute('opacity', .85);
    const star = figureReal(figs, 'phi', k, __NUM__, BUILD);
    const trailG = S('g', {}, svg);
    const ball = S('circle', {r: 13 * k, class: 'f-ink', filter: 'url(#glow)'}, svg);
    const rings = [0, 1, 2].map(() => S('ellipse', {cx: hoopX, cy: rimY + 4, rx: 0, ry: 0, fill: 'none', stroke: 'var(--blue-text)', 'stroke-width': 4, opacity: 0}, svg));
    const plus = T(svg, hoopX - rimR - 10, rimY - 64 * k, '+2', 'd', portrait ? 72 : 64, 'end');
    // step cards
    const cards = steps.map((s, i) => {
      const g = S('g', {class: 'step'}, svg);
      if (short) {
        const y = floor + 210;
        T(g, M, y, s[0], 'd', 64).setAttribute('fill', 'var(--red)');
        const t1 = T(g, M + 64, y - 12, s[1], 'b', 48); t1.style.fontWeight = 600;
        T(g, M + 64, y + 40, s[2], 'b m', 34);
        g.classList.add('solo');
      } else if (portrait) {
        const y = floor + 122 + i * 50;
        T(g, M, y, s[0], 'd', 34).setAttribute('fill', 'var(--red)');
        const t1 = T(g, M + 40, y, s[1], 'b', 26); t1.style.fontWeight = 600;
        T(g, M + 40 + 150, y, s[2], 'b m', 20);
      } else {
        const cw = (W - 2 * M) / 3, x = M + i * cw, y = floor + 130;
        T(g, x, y, s[0], 'd', 38).setAttribute('fill', 'var(--red)');
        const t1 = T(g, x + 38, y - 8, s[1], 'b', 23); t1.style.fontWeight = 600;
        T(g, x + 38, y + 20, s[2], 'b m', 18);
      }
      return g;
    });
    T(svg, M, short ? hy + 268 : portrait ? M + 96 : M + 84, 'Original illustration · not traced from footage, not to scale', 'b m', short ? 24 : portrait ? 18 : 15);
    // skid marks from his planted feet in the brake stance
    const bp = star.draw(POSES.brake, xS, floor, k, 1);
    const lf = bp('lf'), rf = bp('rf');
    sk1.setAttribute('x1', lf[0] - brakeLen * .8); sk1.setAttribute('x2', lf[0] + 4); sk1.setAttribute('y1', floor + 4); sk1.setAttribute('y2', floor + 4);
    sk2.setAttribute('x1', rf[0] - brakeLen * .8); sk2.setAttribute('x2', rf[0] + 4); sk2.setAttribute('y1', floor + 10); sk2.setAttribute('y2', floor + 10);
    // release point and the high floater arc
    const rel = (() => { const at = star.draw(POSES.float, xS + 22 * k, floor - 56 * k, k, 1); return [at('rh')[0] + 4 * k, at('rh')[1] - 12 * k]; })();
    const peak = short ? 150 : portrait ? 150 : 130;
    const arcAt = (u) => [lerp(rel[0], hoopX, u), lerp(rel[1], rimY - 6, u) - 4 * peak * u * (1 - u)];
    const trail = S('path', {d: 'M' + Array.from({length: 61}, (_, i) => arcAt(i / 60)).map(([x, y]) => `${x.toFixed(1)} ${y.toFixed(1)}`).join('L'), stroke: 'var(--blue-text)', fill: 'none', 'stroke-width': 4, 'stroke-dasharray': '0 1', pathLength: 1, opacity: .9, filter: 'url(#glow)'}, trailG);
    built = {portrait};
    // pace: 1 at full speed, down to 0 at the stop
    const pace = (lt) => lt < t.brake ? 1 : lt < t.stop ? 1 - (lt - t.brake) / (t.stop - t.brake) : 0;
    // the star: [pose, x, lift]
    const starAt = (lt) => {
      if (lt < 0) lt = 0;
      if (lt < t.brake) { const c = Math.sin(lt * 10) * .5 + .5; return [mixPose(POSES.run1, POSES.run2, c), x0 + v0 * lt, 0]; }
      if (lt < t.stop) { const d = t.stop - t.brake, u = (lt - t.brake) / d; return [mixPose(POSES.run1, POSES.brake, ease(Math.min(1, u * 1.6))), xB + v0 * d * (u - u * u / 2), 0]; }
      if (lt < t.rel + .22) { const u = clamp((lt - t.stop) / (t.rel + .22 - t.stop)), e = u * u * (3 - 2 * u); return [mixPose(POSES.brake, POSES.float, e), xS + 22 * k * e, 56 * e]; }
      const d = clamp((lt - t.rel - .22) / .5); return [mixPose(POSES.float, POSES.land, ease(d)), xS + 22 * k + 14 * k * d, 56 * (1 - d * d)];
    };
    // the big: backpedals in drop while he comes downhill, stops when he stops, then a late reach straight up
    const bigAt = (lt) => {
      const c = Math.sin(lt * 8) * .5 + .5;
      if (lt < t.brake) return [mixPose(POSES.guard, POSES.back1, c * .7), lerp(xD0, xD1, inout(clamp(lt / t.brake))), 0];
      if (lt < t.rel - .3) return [POSES.guard, xD1, 0];
      const up = prog(lt, t.rel - .3, .45), dn = prog(lt, t.make + .1, .6);
      return [mixPose(mixPose(POSES.guard, POSES.contest, up), POSES.guard, dn), xD1 - 10 * k * up * (1 - dn), 22 * up * (1 - dn)];
    };
    L = (lt, slow) => {
      const [pose, x, lift] = starAt(lt), [bpz, bx0, bl] = bigAt(lt), pc = pace(lt);
      // afterimages while he is at full speed: they bunch up as he brakes and are gone when he stops
      ghosts.forEach((gh, i) => {
        if (lt > t.stop + .05 || lt < .15) { gh.g.style.opacity = 0; return; }
        const [gp, gx, gl] = starAt(lt - (i + 1) * .075);
        gh.draw(gp, gx, floor - gl * k, k, 1);
        gh.g.style.opacity = ((.34 - i * .075) * Math.max(pc, .15)).toFixed(2);
      });
      big.draw(bpz, bx0, floor - bl * kB, kB, -1);
      const at = star.draw(pose, x, floor - lift * k, k, 1);
      const fade = 1 - prog(lt, TOTAL - .7, .5);
      skid.setAttribute('opacity', lt > t.brake ? (.8 * prog(lt, t.brake, .2) * fade).toFixed(2) : 0);
      // the pace meter
      mBar.setAttribute('width', Math.max(12, mw * (lt < t.stop ? pc : prog(lt, t.stop, .01) * 0)).toFixed(1));
      mTxt.textContent = lt < t.brake ? 'Full speed' : lt < t.rel + .1 ? 'Brakes' : 'Float';
      meter.style.opacity = (.35 + .65 * fade).toFixed(2);
      // ball: dribbled on the drive, picked up into both hands as he brakes, carried up, then the floater
      let bx, by;
      if (lt < t.brake) { const [hx, hy] = at('rh'); const ph = (lt * 3.4) % 1, f = ph < .5 ? ph * 2 : (1 - ph) * 2; bx = hx + 6 * k; by = lerp(hy, floor - 13 * k, f * f * (3 - 2 * f)); }
      else if (lt < t.rel) {
        const hx = (at('lh')[0] + at('rh')[0]) / 2 + 6 * k, hy = (at('lh')[1] + at('rh')[1]) / 2 - 10 * k;
        const u = prog(lt, t.brake, .25), [rx, ry] = at('rh'); bx = lerp(rx + 6 * k, hx, u); by = lerp(ry + 20 * k, hy, u);
        const r = prog(lt, t.stop + .25, .4); const [qx, qy] = at('rh'); bx = lerp(bx, qx + 4 * k, r); by = lerp(by, qy - 12 * k, r);
      }
      else if (lt < t.make) { const u = inout(clamp((lt - t.rel) / (t.make - t.rel))); [bx, by] = arcAt(u); trail.setAttribute('stroke-dasharray', `${u.toFixed(3)} 1`); }
      else { const d = clamp((lt - t.make) / .6); bx = hoopX - 4; by = lerp(rimY - 6, floor - 13 * k, d * d); }
      if (lt < t.rel) trail.setAttribute('stroke-dasharray', '0 1');
      trail.style.opacity = (.9 * fade).toFixed(2);
      ball.setAttribute('cx', bx); ball.setAttribute('cy', by);
      // the make: net snaps, rings off the rim, +2
      const di = lt - t.make;
      drawNet(di > 0 && di < .45 ? Math.sin(Math.PI * di / .45) : 0);
      rings.forEach((r, i) => { const a = di - i * .12; if (a < 0 || a > 1) { r.setAttribute('opacity', 0); return; } const e = ease(a); r.setAttribute('rx', rimR + 150 * e); r.setAttribute('ry', 10 + 36 * e); r.setAttribute('opacity', (1 - a).toFixed(2)); });
      plus.style.opacity = di > 0 ? prog(lt, t.make, .3) * fade : 0;
      const phase = lt < t.brake ? 0 : lt < t.stop + .2 ? 1 : 2;
      if (!short) { cards.forEach((g, i) => g.classList.toggle('on', i === phase && lt > .3)); buttons.forEach((b, i) => b.classList.toggle('on', i === phase && lt > .3)); }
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
HTML = HEAD + BODY + TAIL
def short_title(title):
    s = title[4:] if title.startswith('The ') else title
    return s[:1].upper() + s[1:]
JUMPS = ''.join(f'<button class="jump" data-t="{t}" type="button">{n} · {_h.escape(short_title(title))}</button>' for t, (n, title, _) in zip(('0.5', '1.35', '1.95'), CFG['steps']))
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
