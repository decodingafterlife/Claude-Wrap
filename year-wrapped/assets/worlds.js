/* ------------------------------------------------------------ interactive worlds
   A theme whose backdrop is {kind: "world", world: <name>} gets a live canvas behind the story.
   Every world is built from the person's own numbers (ctx.data), so no two look alike, and reacts to
   the viewer: mouse, phone tilt, taps, and a full play mode with its own controls.
   API: init(ctx) → state · resize(st, W, H) · slide(st, i, id, n) · tap(st, x, y) · frame(st, g, W, H, t, dt, inp)
        game: {start(st, G) → {hint, pads}, stop(st), pointer(st, type, x, y)}: a short game that ends in G.end() · snapshot(g, W, H, key, ctx) */
const WORLDS = {};
const wcl = (v, a, b) => Math.max(a, Math.min(b, v));
const wlerp = (a, b, k) => a + (b - a) * k;
const whash = (x, y) => { let h = (x * 374761393 + y * 668265263) ^ 0x5bd1e995; h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
function wrgb(h){ const n = parseInt(String(h).slice(1, 7), 16); return [n >> 16, n >> 8 & 255, n & 255]; }
function wrgba(h, a){ const [r, g, b] = wrgb(h); return `rgba(${r},${g},${b},${a})`; }
function wmix(a, b, k){ const A = wrgb(a), B = wrgb(b); return '#' + A.map((v, i) => Math.round(v + (B[i] - v) * k).toString(16).padStart(2, '0')).join(''); }
function wcanvas(w, h){ const c = document.createElement('canvas'); c.width = Math.max(1, w | 0); c.height = Math.max(1, h | 0); return c; }
function pmap(rows, pal){ const h = rows.length, w = Math.max(...rows.map(r => r.length)), c = wcanvas(w, h), g = c.getContext('2d');
  rows.forEach((r, y) => [...r].forEach((ch, x) => { if (pal[ch]) { g.fillStyle = pal[ch]; g.fillRect(x, y, 1, 1); } })); return c; }
function wbubble(g, x, y, text, font, ink, paper, edge, s){
  g.font = font; const tw = g.measureText(text).width, pw = tw + 14 * s, ph = 22 * s, bx = wcl(x - pw / 2, 6 * s, g.canvas.width - pw - 6 * s), by = y - ph - 9 * s;
  g.fillStyle = edge; g.beginPath(); g.roundRect(bx + 3 * s, by + 3 * s, pw, ph, 6 * s); g.fill();
  g.fillStyle = paper; g.strokeStyle = edge; g.lineWidth = 2 * s; g.beginPath(); g.roundRect(bx, by, pw, ph, 6 * s); g.fill(); g.stroke();
  g.beginPath(); g.moveTo(x - 5 * s, by + ph - 1); g.lineTo(x, by + ph + 7 * s); g.lineTo(x + 5 * s, by + ph - 1); g.fill(); g.stroke();
  g.fillStyle = paper; g.fillRect(x - 4 * s, by + ph - 3 * s, 8 * s, 3 * s);
  g.fillStyle = ink; g.textBaseline = 'middle'; g.textAlign = 'center'; g.fillText(text, bx + pw / 2, by + ph / 2 + s); g.textAlign = 'left';
}

/* ============================================================ SIDE QUEST: an original platformer duo
   A hoodie-and-backpack hero and a little hover-bot run your year as a side-scroller. Every screen is a
   room; the pair run to it, stomp bugs, grab coins and bump chat blocks that pop out your real numbers. */
WORLDS.platformer = (() => {
  const LH = 150, GY = 134;
  function sprites(night){
    const k = '#1b1340', pal = {k, h: '#3a2152', s: '#e8a47e', S: '#c27a58', o: '#ff4f8b', O: '#c8306a', b: '#ffd23f', B: '#d49a10', j: '#3d5bd9', J: '#2a3f9e', w: '#ffffff', e: '#1b1340'};
    const top = ['....kkkkk...', '...khhhhhk..', '..khhhhhhhk.', '..khhsssssk.', '..khssskssk.', '..kkssssssk.', '...kksSSk...'];
    const torso = ['..kbkooooko.', '.kbbkooooook', '.kbbkoOoossk', '.kBbkoOooook', '..kkkoooook.'];
    const legs = {
      idle: ['...kjjkjjk..', '...kjjkjjk..', '...kwwkwwk..', '...kkk.kkk..'],
      run1: ['..kjjk.kjjk.', '.kjjk...kjjk', '.kwwk...kwwk', '.kkk.....kkk'],
      run2: ['...kjjjjk...', '...kjJjjk...', '...kwwkwk...', '...kkkkkk...'],
      jump: ['..kjjjjjjk..', '..kjjkkwwk..', '..kwwk.kkk..', '..kkk.......']};
    const hero = {}; for (const f in legs) hero[f] = pmap(top.concat(torso, legs[f]), pal);
    const pal2 = Object.assign({}, pal, {h: '#7a3b12', o: '#2ec4b6', O: '#17867c', b: '#ff8a3d', B: '#c45f1c', j: '#5b2a86', J: '#3d1a5c'});
    const top2 = ['....kkkkk...', '...khhhhhk..', '..khhhhhhhkk', '..khhsssskhk', '..khssskskhk', '..kkssssssk.', '...kksSSk...'];
    const hero2 = {}; for (const f in legs) hero2[f] = pmap(top2.concat(torso, legs[f]), pal2);
    const bot = pmap(['....c....', '....k....', '..kkkkk..', '.kwwwwwk.', 'kwvvvvvwk', 'kwvcvcvwk', 'kwwwwwwwk', '.kwwwwwk.', '..kkkkk..'], {k, w: '#eef4ff', v: '#1b1340', c: '#5cf2ff'});
    const bugA = pmap(['...kkkk...', '..kggggk..', '.kgwggggk.', '.kgggggggk', '.kGGGGGGk.', '..k.k.k.k.'], {k, g: '#3ddc84', G: '#1f9e57', w: '#ffffff'});
    const bugB = pmap(['...kkkk...', '..kggggk..', '.kgwggggk.', '.kgggggggk', '.kGGGGGGk.', '.k.k.k.k..'], {k, g: '#3ddc84', G: '#1f9e57', w: '#ffffff'});
    const flat = pmap(['..........', '..........', '..........', '..kkkkkk..', '.kggggggk.', 'kGGGGGGGGk'], {k, g: '#3ddc84', G: '#1f9e57'});
    const block = pmap(['kkkkkkkk', 'kyyyyyYk', 'kyYYYYyk', 'kywywywk', 'kyYYYYyk', 'kyyyyyyk', 'kYYYYYYk', 'kkkkkkkk'], {k, y: '#ffb703', Y: '#e08a00', w: '#ffffff'});
    const used = pmap(['kkkkkkkk', 'kdddddDk', 'kdDDDDdk', 'kdDdDdDk', 'kdDDDDdk', 'kdddddDk', 'kDDDDDDk', 'kkkkkkkk'], {k, d: '#b07a3a', D: '#8a5a2a'});
    const plank = pmap(['kkkkkkkk', 'kppppPpk', 'kPPPPPPk', 'kkkkkkkk'], {k, p: '#e09a5a', P: '#a8653a'});
    const gem = pmap(['...kk...', '..kccK..', '.kcwccK.', 'kccccccK', '.KccccK.', '..KccK..', '...KK...'], {k, K: '#2a1a5a', c: '#7df9ff', w: '#ffffff'});
    const flower = [pmap(['.r.', 'ryr', '.r.', '.g.', '.g.'], {r: '#ff6fb1', y: '#ffe066', g: '#2fa85a'}), pmap(['.b.', 'byb', '.b.', '.g.', '.g.'], {b: '#7aa7ff', y: '#ffe066', g: '#2fa85a'})];
    const coffee = pmap(['.w.w..', '..w...', 'kkkkk.', 'kccckk', 'kcccck', 'kccckk', '.kkk..'], {k, c: '#ffffff', w: '#d9d9ff'});
    return {hero, hero2, bot, bugA, bugB, flat, block, used, plank, gem, flower, coffee};
  }
  function storyRoom(st, i){
    const r = rng(st.seed + i * 7919 + 13), LW = st.LW, x0 = i * LW, R = {i, x0, plats: [], blocks: [], coins: [], bugs: [], decor: [], items: [], gaps: []}, spot = x0 + LW * .3;
    if (i > 0) { const w = 3 + (r() * 2 | 0), x = Math.round(x0 + LW * .55 + r() * (LW * .4 - w * 8)), y = GY - 26 - (r() * 2 | 0) * 12;
      R.plats.push({x, y, w: w * 8}); for (let c = 0; c < w - 1; c++) R.coins.push({x: x + 6 + c * 8, y: y - 9, got: 0}); }
    R.blocks.push({x: Math.round(spot) - 4, y: GY - 34, used: 0, pop: 0});
    for (let c = 0; c < 4; c++) R.coins.push({x: Math.round(x0 + LW * .62 + c * 7), y: GY - 7, got: 0});
    if (i > 0 && r() < .7) R.bugs.push({x: x0 + LW * (.65 + r() * .25), y: GY, vx: r() < .5 ? -12 : 12, min: x0 + LW * .5, max: x0 + LW - 6, dead: 0});
    for (let k = 0; k < 4; k++) R.decor.push({x: Math.round(x0 + r() * LW), kind: r() < .5 ? 0 : 1});
    if (i === st.n - 1) R.items.push({x: Math.round(x0 + LW * .7), y: GY - 30, kind: 'gem', got: 0});
    return R;
  }
  // The game level: one long run with gaps, bugs, coins worth a share of their chats, and a portal at the end
  function gameRoom(st, i){
    const r = rng(st.seed + i * 9133 + 7), LW = st.LW, x0 = i * LW, last = st.gn - 1, R = {i, x0, plats: [], blocks: [], coins: [], bugs: [], decor: [], items: [], gaps: []};
    const mid = i >= 2 && i < last;
    if (mid && r() < .5) { const w = 14 + (r() * 9 | 0), gx = Math.round(x0 + LW * (.3 + r() * .35)); R.gaps.push({x: gx, w}); for (let c = 0; c < 3; c++) R.coins.push({x: Math.round(gx + w / 2 - 7 + c * 5), y: GY - 30 - (c === 1 ? 5 : 0), got: 0}); }
    else if (i >= 1 && i < last) for (let c = 0; c < 4; c++) R.coins.push({x: Math.round(x0 + LW * .15 + c * 7), y: GY - 7, got: 0});
    if (mid && !R.gaps.length && r() < .65) R.bugs.push({x: x0 + LW * (.6 + r() * .3), y: GY, vx: -16, min: x0 + LW * .35, max: x0 + LW - 6, dead: 0});
    if (mid && !R.gaps.length && r() < .45) { const px = Math.round(x0 + LW * .5); R.plats.push({x: px, y: GY - 24, w: 24}); for (let c = 0; c < 2; c++) R.coins.push({x: px + 6 + c * 8, y: GY - 33, got: 0}); }
    if (i % 4 === 3 && i < last && !R.gaps.length) R.blocks.push({x: Math.round(x0 + LW * .2), y: GY - 30, used: 0, pop: 0});
    for (let k = 0; k < 3; k++) R.decor.push({x: Math.round(x0 + r() * LW), kind: r() < .5 ? 0 : 1});
    if (i === last) R.portal = {x: Math.round(x0 + LW * .5)};
    return R;
  }
  function room(st, i){ if (!st.rooms.has(i)) st.rooms.set(i, st.G ? gameRoom(st, i) : storyRoom(st, i)); return st.rooms.get(i); }
  const near = (st, x) => { const i = Math.floor(x / st.LW); return [i - 1, i, i + 1].filter(k => k >= 0).map(k => room(st, k)); };
  const gapAt = (st, x) => { const R = room(st, Math.max(0, Math.floor(x / st.LW))); return R.gaps.find(g => x > g.x + 1 && x < g.x + g.w - 1); };
  function bump(st, b){ if (b.used) return; b.used = 1; b.pop = 1; st.coins++; st.score += 1; if (st.G) { st.gChats += st.perCoin * 2; st.G.sfx('coin'); }
    const f = st.d.facts[st.fi++ % st.d.facts.length]; if (st.G) st.bubbles.push({x: b.x + 4, y: b.y - 4, text: f, t: 0}); st.sparks.push({x: b.x + 4, y: b.y - 6, t: 0, coin: 1}); }
  function finish(st, done){ if (st.over) return; st.over = 1; if (done) st.fireworks = 3;
    st.G.end({done, line: done ? `Level clear: ${fmt(Math.round(st.gChats))} of your ${fmt(st.d.chats)} chats collected` : `Game over at ${Math.round(100 * st.hero.x / st.endX)}% of the level. Your wrap made it anyway`}); }
  function hurt(st, fell){ const h = st.hero; if (!fell && h.inv > 0) return; st.lives--; st.G.sfx('crash'); h.inv = 1.4;
    if (fell) { const R = room(st, Math.floor(h.x / st.LW)), g = R.gaps.find(q => h.x > q.x - 8 && h.x < q.x + q.w + 8); h.x = g ? g.x + g.w + 6 : h.x + 16; h.y = GY - 24; h.vy = 0; } else h.vy = -150;
    if (st.lives <= 0) finish(st, false); }
  function step(st, dt, keys){
    const h = st.hero, LW = st.LW, G = 560, JV = -214;
    let ax = 0, jump = false, spd = 92;
    if (st.G) { if (!st.over) { ax = 1; spd = st.runSpd; jump = keys.jump || st.tapJump; } else h.vx *= .9; st.tapJump = 0; }
    else {
      const tx = st.target * LW + LW * .3, dx = tx - h.x;
      if (Math.abs(dx) > 6) { ax = Math.sign(dx); spd = Math.abs(dx) > LW * 1.2 ? 230 : 92; }
      if (h.on && ax) for (const R of near(st, h.x)) for (const b of R.bugs) if (!b.dead && (b.x - h.x) * ax > 0 && Math.abs(b.x - h.x) < 22) jump = true;
      const b = room(st, st.target).blocks[0];
      if (!ax && h.on && Math.abs(dx) < 1 && b && !b.used && st.arrived > .35) jump = true;
      if (!ax && h.on && h.y >= GY - .5 && st.arrived > 3 && Math.random() < dt * .35) jump = true;
      if (st.tapJump) { jump = true; st.tapJump = 0; }
      if (!ax) h.vx = h.on ? dx * 10 : h.vx * .9;          // settle onto the spot: no overshoot, no flip-flopping
    }
    if (ax) { h.face = ax; h.vx = wlerp(h.vx, ax * spd, Math.min(1, dt * 14)); }
    if (jump && h.on) { h.vy = JV; h.on = false; if (st.G) st.G.sfx('jump'); }
    if (st.G && !keys.jump && !st.hold && h.vy < -95) h.vy = -95;
    h.vy = Math.min(280, h.vy + G * dt);
    const rooms = near(st, h.x), oy = h.y;
    h.x += h.vx * dt;
    for (const R of rooms) for (const b of R.blocks) if (h.y > b.y && h.y - 15 < b.y + 8 && h.x + 4 > b.x && h.x - 4 < b.x + 8) h.x = h.vx > 0 ? b.x - 4 : b.x + 12;
    h.y += h.vy * dt; h.on = false;
    if (h.vy >= 0) {
      if (h.y >= GY && oy <= GY + 1 && !gapAt(st, h.x)) { h.y = GY; h.vy = 0; h.on = true; }
      for (const R of rooms) { for (const p of R.plats) if (oy <= p.y + .5 && h.y >= p.y && h.x + 3 > p.x && h.x - 3 < p.x + p.w) { h.y = p.y; h.vy = 0; h.on = true; }
        for (const b of R.blocks) if (oy <= b.y + .5 && h.y >= b.y && h.x + 3 > b.x && h.x - 3 < b.x + 8) { h.y = b.y; h.vy = 0; h.on = true; } }
    } else for (const R of rooms) for (const b of R.blocks) if (oy - 15 >= b.y + 8 - .5 && h.y - 15 < b.y + 8 && h.x + 3 > b.x && h.x - 3 < b.x + 8) { h.y = b.y + 8 + 15; h.vy = 50; bump(st, b); }
    for (const R of rooms) {
      for (const c of R.coins) if (!c.got && Math.abs(c.x + 2 - h.x) < 6 && h.y > c.y && h.y - 15 < c.y + 6) { c.got = 1; st.coins++; st.score++; st.sparks.push({x: c.x + 2, y: c.y, t: 0}); if (st.G) { st.gChats += st.perCoin; st.G.sfx('coin'); } }
      for (const it of R.items) if (!it.got && Math.abs(it.x + 3 - h.x) < 7 && h.y > it.y - 2 && h.y - 15 < it.y + 7) { it.got = 1; st.bubbles.push({x: it.x, y: it.y - 6, text: st.d.name ? `GG, ${st.d.name}` : 'Year complete', t: 0}); st.fireworks = 3; st.sparks.push({x: it.x + 3, y: it.y, t: 0}); }
      for (const b of R.bugs) { if (b.dead) { b.dead += dt; continue; }
        b.x += b.vx * dt; if (b.x < b.min || b.x > b.max) b.vx *= -1;
        if (Math.abs(b.x + 5 - h.x) < 8 && h.y > b.y - 6 && h.y - 15 < b.y) {
          if (h.vy > 0 && oy <= b.y - 3) { b.dead = .01; h.vy = -170; st.squash++; st.score += 5; st.sparks.push({x: b.x + 5, y: b.y - 4, t: 0}); if (st.G) st.G.sfx('stomp'); }
          else if (st.G && !st.over) hurt(st, false); else b.dead = .01;
        } }
    }
    h.inv -= dt; h.run += Math.abs(h.vx) * dt;
    if (st.G && !st.over) {
      if (h.y > LH + 14) hurt(st, true);
      for (const m of st.miles) if (!m.done && h.x >= m.x) { m.done = 1; st.G.milestone(); st.G.sfx('check'); }
      if (h.x >= st.endX) finish(st, true);
      st.G.progress(Math.min(1, h.x / st.endX), `Chats ${fmt(Math.round(st.gChats))} / ${fmt(st.d.chats)}   ${'♥'.repeat(Math.max(0, st.lives))}`);
    }
    if (!st.G) { const tx = st.target * LW + LW * .3; st.arrived = Math.abs(tx - h.x) < 1.5 && h.on ? st.arrived + dt : 0; }
    const camT = h.x - LW * (st.G ? .25 : .3); st.cam = wlerp(st.cam, camT, Math.min(1, dt * (st.G ? 10 : 6)));
    const bt = {x: h.x - 11 * h.face, y: h.y - 26}; st.bot.x = wlerp(st.bot.x, bt.x, Math.min(1, dt * 4)); st.bot.y = wlerp(st.bot.y, bt.y, Math.min(1, dt * 4));
  }
  function draw(st, o, t){
    const g = o.getContext('2d'), LW = st.LW, cam = Math.round(st.cam), S = st.spr, night = st.night;
    const sky = g.createLinearGradient(0, 0, 0, LH);
    if (night) { sky.addColorStop(0, '#120c3a'); sky.addColorStop(.6, '#3a2486'); sky.addColorStop(1, '#7a4ab8'); } else { sky.addColorStop(0, '#3fb8ff'); sky.addColorStop(.65, '#9be3ff'); sky.addColorStop(1, '#e8fbff'); }
    g.fillStyle = sky; g.fillRect(0, 0, LW, LH);
    if (night) { for (let k = 0; k < 40; k++) { const x = whash(k, 1) * LW | 0, y = whash(k, 2) * LH * .6 | 0; if ((t * 2 + k) % 7 > .6) { g.fillStyle = k % 5 ? '#c9c2ff' : '#ffffff'; g.fillRect(x, y, 1, 1); } }
      g.fillStyle = '#fff6d8'; g.beginPath(); g.arc(LW * .8, 22, 7, 0, 7); g.fill(); g.fillStyle = '#3a2a7a'; g.beginPath(); g.arc(LW * .8 + 3, 20, 6, 0, 7); g.fill(); }
    else { g.fillStyle = '#fff3a8'; g.beginPath(); g.arc(LW * .82, 22, 8, 0, 7); g.fill(); g.fillStyle = 'rgba(255,243,168,.35)'; g.beginPath(); g.arc(LW * .82, 22, 12, 0, 7); g.fill(); }
    const cl = night ? '#5a4aa8' : '#ffffff', cs = night ? '#4a3a92' : '#d6f2ff';
    for (let k = 0; k < 5; k++) { const span = LW + 60, x = ((k * 61 + 17 - cam * .12 + t * 3) % span + span) % span - 30, y = 14 + whash(k, 9) * 40 | 0;
      g.fillStyle = cs; g.fillRect(x | 0, y + 4, 22, 4); g.fillStyle = cl; g.fillRect((x | 0) + 2, y + 2, 18, 4); g.fillRect((x | 0) + 6, y, 9, 3); }
    const far = night ? ['#2a2a78', '#36348c'] : ['#7fd9b2', '#9be8c4'];
    for (let x = 0; x < LW; x++) { const wx = x + cam * .3, hgt = 26 + 9 * Math.sin(wx / 21) + 6 * Math.sin(wx / 8.3 + 1) | 0; g.fillStyle = far[0]; g.fillRect(x, GY - hgt, 1, hgt); g.fillStyle = far[1]; g.fillRect(x, GY - hgt, 1, 1); }
    const nearC = night ? ['#2d4a8a', '#3d63ad'] : ['#3fc46f', '#6be38f'];
    for (let x = 0; x < LW; x++) { const wx = x + cam * .6, hgt = Math.max(0, 10 * Math.sin(wx / 13) + 4 * Math.sin(wx / 5) + 2) | 0; if (hgt) { g.fillStyle = nearC[0]; g.fillRect(x, GY - hgt, 1, hgt); g.fillStyle = nearC[1]; g.fillRect(x, GY - hgt, 1, 1); } }
    for (let x = 0; x < LW; x++) { const wx = x + cam; if (st.G && gapAt(st, wx)) { g.fillStyle = night ? '#0d0826' : '#2a1640'; g.fillRect(x, GY, 1, LH - GY); continue; } g.fillStyle = night ? '#43d19a' : '#5ee36a'; g.fillRect(x, GY, 1, 2); g.fillStyle = night ? '#7ff0c2' : '#a6f59a'; if (wx % 3 === 0) g.fillRect(x, GY, 1, 1);
      for (let y = GY + 2; y < LH; y++) { const hsh = whash(wx, y); g.fillStyle = hsh < .12 ? (night ? '#4a2f63' : '#8a4f2a') : (night ? '#5f3d7d' : '#b06a3c'); g.fillRect(x, y, 1, 1); } }
    g.save(); g.translate(-cam, 0);
    const rooms = [Math.floor(cam / LW) - 1, Math.floor(cam / LW), Math.floor(cam / LW) + 1, Math.floor(cam / LW) + 2].filter(k => k >= 0).map(k => room(st, k));
    for (const R of rooms) {
      for (const d of R.decor) g.drawImage(S.flower[d.kind], d.x, GY - 5);
      if (R.portal) { const px = R.portal.x, pr = 13 + Math.sin(t * 4); for (let k = 0; k < 3; k++) { g.strokeStyle = ['#ff4f8b', '#ffd23f', '#5cf2ff'][k]; g.lineWidth = 2; g.beginPath(); g.ellipse(px, GY - pr - 1, pr * .62 - k * 2, pr - k * 2.5, 0, 0, 7); g.stroke(); }
        g.fillStyle = 'rgba(255,255,255,.35)'; g.beginPath(); g.ellipse(px, GY - pr - 1, pr * .45, pr * .8, 0, 0, 7); g.fill(); }
      if (st.G) { for (const m of st.miles) if (m.x >= R.x0 && m.x < R.x0 + LW) { g.fillStyle = '#e8e8f0'; g.fillRect(m.x, GY - 26, 1, 26); g.fillStyle = m.done ? '#2fbf71' : '#ff4f8b'; g.fillRect(m.x + 1, GY - 26 + (Math.floor(t * 4) % 2), 8, 5); g.fillStyle = '#ffffff'; g.fillRect(m.x + 3, GY - 24 + (Math.floor(t * 4) % 2), 3, 1); } }
      else { g.fillStyle = night ? '#ffe9a8' : '#8a5a2b'; g.fillRect(R.x0 + 4, GY - 10, 1, 10); g.fillStyle = night ? '#d9c27a' : '#e0a066'; g.fillRect(R.x0 + 1, GY - 12, 9, 5); g.fillStyle = '#1b1340'; g.fillRect(R.x0 + 3, GY - 10, 4, 1); g.fillRect(R.x0 + 6, GY - 11, 1, 3); }
      for (const p of R.plats) for (let x = 0; x < p.w; x += 8) g.drawImage(S.plank, p.x + x, p.y);
      for (const b of R.blocks) { const dy = b.pop > 0 ? -Math.round(Math.sin(Math.min(1, b.pop) * Math.PI) * 3) : 0; g.drawImage(b.used ? S.used : S.block, b.x, b.y + dy); if (b.pop > 0) b.pop -= .06; }
      for (const c of R.coins) if (!c.got) { const f = Math.floor(t * 8 + c.x) % 4, w = [5, 3, 1, 3][f]; g.fillStyle = '#7a4a00'; g.fillRect(c.x + 2 - (w >> 1) - 1, c.y, w + 2, 6); g.fillStyle = '#ffd23f'; g.fillRect(c.x + 2 - (w >> 1), c.y + 1, w, 4); if (w > 2) { g.fillStyle = '#fff3a8'; g.fillRect(c.x + 2 - (w >> 1), c.y + 1, 1, 2); } }
      for (const it of R.items) if (!it.got) { const bob = Math.round(Math.sin(t * 3 + it.x) * 1.5); g.drawImage(it.kind === 'gem' ? S.gem : S.coffee, it.x, it.y + bob); }
      for (const b of R.bugs) { if (b.dead > .6) continue; const sp = b.dead ? S.flat : (Math.floor(t * 6 + b.x) % 2 ? S.bugA : S.bugB); g.save(); g.translate(Math.round(b.x) + (b.vx < 0 ? 0 : 10), b.y - 6); if (b.vx > 0) g.scale(-1, 1); g.drawImage(sp, 0, 0); g.restore(); }
    }
    const h = st.hero, fr = !h.on ? 'jump' : Math.abs(h.vx) > 8 ? (Math.floor(h.run / 7) % 2 ? 'run1' : 'run2') : 'idle';
    if (st.d.duo) { // player 2 follows a few frames behind, on the same path
      const hist = st.hist || (st.hist = []); hist.push([h.x, h.y, fr, h.face]); while (hist.length > 14) hist.shift();
      const [px, py, pf, pface] = hist[0], ox = Math.round(px - 13 * pface);
      g.save(); g.translate(ox, Math.round(py) - 16 + (pf === 'idle' && Math.floor(t * 2 + 1) % 2 ? 1 : 0)); if (pface < 0) g.scale(-1, 1); g.drawImage(S.hero2[pf], -6, 0); g.restore(); }
    if (!(h.inv > 0 && Math.floor(t * 12) % 2)) { g.save(); g.translate(Math.round(h.x), Math.round(h.y) - 16 + (fr === 'idle' && Math.floor(t * 2) % 2 ? 1 : 0)); if (h.face < 0) g.scale(-1, 1); g.drawImage(S.hero[fr], -6, 0); g.restore(); }
    if (h.fast > 0) { g.fillStyle = 'rgba(255,255,255,.7)'; for (let k = 0; k < 3; k++) g.fillRect(Math.round(h.x) - h.face * (8 + k * 4), Math.round(h.y) - 6 - k * 3, 3, 1); }
    const bx = Math.round(st.bot.x), by = Math.round(st.bot.y + Math.sin(t * 3) * 2); g.drawImage(S.bot, bx - 4, by);
    g.fillStyle = Math.floor(t * 10) % 2 ? '#ffb347' : '#ff6f3c'; g.fillRect(bx - 1, by + 9, 2, 2 + (Math.floor(t * 10) % 2));
    if (Math.floor(t * 1.5) % 2) { g.fillStyle = '#5cf2ff'; g.fillRect(bx, by, 1, 1); }
    for (const s of st.sparks) { s.t += 1 / 60; if (s.coin) { const yy = s.y - s.t * 40 + s.t * s.t * 60, xx = s.x + (s.vx || 0) * s.t; g.fillStyle = '#ffd23f'; g.fillRect(Math.round(xx) - 2, Math.round(yy), 4, 5); g.fillStyle = '#7a4a00'; g.fillRect(Math.round(xx) - 2, Math.round(yy) + 5, 4, 1); }
      else { const r = 2 + s.t * 14; g.fillStyle = '#ffffff'; for (let k = 0; k < 4; k++) { const a = k * 1.57 + .78; g.fillRect(Math.round(s.x + Math.cos(a) * r), Math.round(s.y + Math.sin(a) * r), 1, 1); } } }
    st.sparks = st.sparks.filter(s => s.t < .6);
    if (st.fireworks > 0) { for (let k = 0; k < 3; k++) { const fx = cam + LW * (.2 + .3 * k), fy = 30 + 10 * k, rr = (t * 30 + k * 7) % 22, cols = ['#ff4f8b', '#ffd23f', '#5cf2ff']; g.fillStyle = cols[k]; for (let a = 0; a < 8; a++) g.fillRect(Math.round(fx + Math.cos(a * .785) * rr), Math.round(fy + Math.sin(a * .785) * rr), 1, 1); } st.fireworks -= 1 / 60 / 3; }
    g.restore();
  }
  return {
    dpr: 1,
    init(ctx){ return {d: ctx.data, seed: ctx.seed, fonts: ctx.fonts, night: ctx.data.night, spr: sprites(ctx.data.night), rooms: new Map(), hero: {x: 20, y: GY, vx: 0, vy: 0, on: true, face: 1, inv: 0, run: 0, fast: 0}, bot: {x: 8, y: GY - 26},
      cam: 0, target: 0, n: ctx.n || 20, coins: 0, score: 0, squash: 0, fi: 0, bubbles: [], sparks: [], arrived: 0, LW: 84, play: false, fireworks: 0}; },
    resize(st, W, H){ const LW = Math.max(60, Math.round(LH * W / H)); if (LW !== st.LW && !st.G) { st.LW = LW; st.rooms.clear(); st.hero.x = st.target * LW + LW * .3; st.cam = st.target * LW; st.bot.x = st.hero.x - 11; } st.off = st.off && st.off.width === LW ? st.off : wcanvas(LW, LH); },
    slide(st, i, id, n, instant){ st.n = n; st.target = i; if (instant) { st.hero.x = i * st.LW + st.LW * .3; st.cam = i * st.LW; } },
    tap(st){ if (st.hero.on) st.tapJump = 1; },
    frame(st, g, W, H, t, dt, inp){
      this.resize(st, W, H); const n = Math.max(1, Math.round(dt * 120)); for (let k = 0; k < n; k++) step(st, dt / n, inp.keys);
      draw(st, st.off, t); g.imageSmoothingEnabled = false; const oy = st.G ? -Math.round(H * .17) : 0; g.drawImage(st.off, 0, oy, W, H);
      if (oy) { g.fillStyle = st.night ? '#5f3d7d' : '#b06a3c'; g.fillRect(0, H + oy, W, -oy); g.fillStyle = st.night ? '#4a2f63' : '#8a4f2a'; const u = H / LH; for (let k = 0; k < 90; k++) g.fillRect(Math.floor(whash(k, 5) * W / u) * u, H + oy + Math.floor(whash(k, 6) * -oy / u) * u, u, u); }
      const s = H / LH, font = `700 ${Math.round(4.6 * s)}px "${st.fonts.display}", system-ui`;
      for (const b of st.bubbles) { b.t += dt; const a = b.t < 2.6 ? 1 : Math.max(0, 1 - (b.t - 2.6) * 3); g.globalAlpha = a; wbubble(g, (b.x - st.cam) * s, (b.y - b.t * 3) * s + oy, b.text, font, '#1b1340', '#ffffff', '#1b1340', s / 4.2); g.globalAlpha = 1; }
      st.bubbles = st.bubbles.filter(b => b.t < 3);
    },
    game: {
      start(st, G){ st.G = G; st.over = 0; st.lives = 3; st.gChats = 0; st.runSpd = 74; st.rooms.clear(); st.fireworks = 0;
        st.gn = Math.ceil(15 * st.runSpd / st.LW) + 1; let coins = 0; for (let i = 0; i < st.gn; i++) coins += room(st, i).coins.length + room(st, i).blocks.length * 2;
        st.perCoin = st.d.chats / Math.max(1, coins); st.endX = room(st, st.gn - 1).portal.x; st.miles = [.25, .5, .75].map(f => ({x: Math.round(st.endX * f), done: 0}));
        st.hero = {x: st.LW * .25, y: GY, vx: 0, vy: 0, on: true, face: 1, inv: 0, run: 0, fast: 0}; st.cam = 0; st.bot = {x: st.hero.x - 11, y: GY - 26}; st.bubbles = []; st.sparks = []; st.tapJump = 0; st.hold = false;
        G.progress(0, `Chats 0 / ${fmt(st.d.chats)}   ♥♥♥`);
        return {hint: `Tap or press space to jump, hold to jump higher. Every coin is a slice of your ${fmt(st.d.chats)} chats. Reach the portal.`, pads: [[], ['jump']]}; },
      stop(st){ st.G = null; st.over = 0; st.rooms.clear(); st.fireworks = 0; st.hero = {x: st.target * st.LW + st.LW * .3, y: GY, vx: 0, vy: 0, on: true, face: 1, inv: 0, run: 0, fast: 0}; st.cam = st.target * st.LW; st.bot = {x: st.hero.x - 11, y: GY - 26}; st.bubbles = []; },
      pointer(st, type){ if (type === 'down') { st.tapJump = 1; st.hold = true; } else if (type === 'up') st.hold = false; }
    },
    snapshot(g, W, H, key, ctx){ const st = this.init(ctx); this.resize(st, W, H); const i = 1 + (seedOf(key) % 4); this.slide(st, i, key, 9, true); st.hero.x += 10; st.hero.y = GY - 20; st.hero.on = false; st.bot.x = st.hero.x - 12; st.bot.y = st.hero.y - 26;
      draw(st, st.off, 1.3); g.imageSmoothingEnabled = false; g.drawImage(st.off, 0, 0, W, H); g.imageSmoothingEnabled = true; }
  };
})();

/* ============================================================ NIGHT DRIVE: an endless synthwave highway
   Your pace sets the speed, your peak hour sets the sky (sunrise drive for early birds). Steer with the
   mouse or by tilting the phone; tap for a boost. Play mode: collect your year's sparks, dodge the glitches. */
WORLDS.synthwave = (() => {
  function pal(st){ return st.d.early ? {sky: ['#1a1452', '#5b3aa8', '#ff7e5f', '#ffc36b'], sun: ['#fff7b0', '#ffb347', '#ff5e7e'], grid: '#ff8a5c', grid2: '#ffd36b', floor: ['#2a0f45', '#0d0420'], mount: '#2a1350', edge: '#ffb347'}
    : {sky: ['#05010f', '#1b0640', '#7a0f7a', '#ff2f9e'], sun: ['#fff35c', '#ff9a3d', '#ff2fd2'], grid: '#ff2fd2', grid2: '#00f0ff', floor: ['#16032e', '#05010f'], mount: '#14042e', edge: '#00f0ff'}; }
  const hz = H => H * .6;
  function cx(st, W, z){ return W / 2 + st.steerCam * W * .18 / z + st.curve * W * .42 * (1 - 1 / z); }
  function drawSun(st, g, W, H, t, P){
    const R = W * .27, X = W / 2 + st.curve * W * .42 - st.steerCam * W * .05, Y = hz(H) - R * .38;
    const halo = g.createRadialGradient(X, Y, R * .5, X, Y, R * 2.1); halo.addColorStop(0, wrgba(P.sun[2], .45)); halo.addColorStop(1, wrgba(P.sun[2], 0)); g.fillStyle = halo; g.fillRect(0, 0, W, hz(H));
    if (!st.sunC || st.sunC.width !== Math.ceil(R * 2)) st.sunC = wcanvas(Math.ceil(R * 2), Math.ceil(R * 2));
    const c = st.sunC, s = c.getContext('2d'); s.globalCompositeOperation = 'source-over'; s.clearRect(0, 0, c.width, c.height);
    const gr = s.createLinearGradient(0, 0, 0, R * 2); gr.addColorStop(0, P.sun[0]); gr.addColorStop(.5, P.sun[1]); gr.addColorStop(1, P.sun[2]); s.fillStyle = gr; s.beginPath(); s.arc(R, R, R, 0, 7); s.fill();
    s.globalCompositeOperation = 'destination-out'; const ph = (t * .25) % 1;
    for (let k = 0; k < 9; k++) { const yy = R * (1 + (k + ph) / 9), hh = R * .02 * (1 + (k + ph) * .9); s.fillRect(0, yy, R * 2, hh); }
    g.save(); g.beginPath(); g.rect(0, 0, W, hz(H)); g.clip(); g.drawImage(c, X - R, Y - R); g.restore();
  }
  function palm(g, x, y, s, col, rim){
    g.save(); g.translate(x, y); g.scale(s, s); g.strokeStyle = col; g.lineCap = 'round';
    g.lineWidth = 7; g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(8, -50, -6, -100); g.stroke();
    g.lineWidth = 2; g.strokeStyle = rim; g.globalAlpha = .7; g.beginPath(); g.moveTo(3, 0); g.quadraticCurveTo(11, -50, -3, -100); g.stroke(); g.globalAlpha = 1;
    g.fillStyle = col; for (let k = 0; k < 7; k++) { const a = -Math.PI + k * Math.PI / 6 + .1; g.beginPath(); g.moveTo(-6, -100); g.quadraticCurveTo(-6 + Math.cos(a) * 30, -100 + Math.sin(a) * 30 - 12, -6 + Math.cos(a) * 52, -100 + Math.sin(a) * 18 + 14); g.quadraticCurveTo(-6 + Math.cos(a) * 26, -100 + Math.sin(a) * 22, -6, -96); g.fill(); }
    g.restore();
  }
  function car(g, W, H, x, lean, boost, t, P, lift, alt, sc){
    const w = Math.min(W * .34, H * .2) * (sc || 1), h = w * .42, y = H - h * .62 - (lift || 0); g.save(); g.translate(x, y); g.rotate(lean * .06);
    g.fillStyle = 'rgba(0,0,0,.5)'; g.beginPath(); g.ellipse(0, h * .52, w * .58, h * .12, 0, 0, 7); g.fill();
    if (boost > .05) { for (const sx of [-.3, .3]) { const fl = g.createRadialGradient(w * sx, h * .42, 0, w * sx, h * .42, w * .18 * boost * (1 + Math.random() * .3)); fl.addColorStop(0, 'rgba(255,240,200,.95)'); fl.addColorStop(.4, wrgba(P.grid2, .8)); fl.addColorStop(1, wrgba(P.grid2, 0)); g.fillStyle = fl; g.fillRect(-w, 0, w * 2, h * 1.2); } }
    const body = g.createLinearGradient(0, -h * .6, 0, h * .5); body.addColorStop(0, alt ? '#0f6b70' : '#3a1f6e'); body.addColorStop(.55, alt ? '#06363a' : '#1b0b3a'); body.addColorStop(1, '#0a0418');
    g.fillStyle = body; g.beginPath(); g.moveTo(-w * .5, h * .45); g.lineTo(-w * .52, -h * .05); g.lineTo(-w * .36, -h * .22); g.lineTo(-w * .26, -h * .62); g.lineTo(w * .26, -h * .62); g.lineTo(w * .36, -h * .22); g.lineTo(w * .52, -h * .05); g.lineTo(w * .5, h * .45); g.closePath(); g.fill();
    const win = g.createLinearGradient(0, -h * .6, 0, -h * .22); win.addColorStop(0, P.sky[3]); win.addColorStop(1, '#1a0b3a'); g.fillStyle = win; g.beginPath(); g.moveTo(-w * .22, -h * .56); g.lineTo(w * .22, -h * .56); g.lineTo(w * .3, -h * .25); g.lineTo(-w * .3, -h * .25); g.closePath(); g.fill();
    g.strokeStyle = wrgba(P.edge, .8); g.lineWidth = Math.max(1, W * .003); g.beginPath(); g.moveTo(-w * .52, -h * .05); g.lineTo(-w * .36, -h * .22); g.lineTo(-w * .26, -h * .62); g.lineTo(w * .26, -h * .62); g.lineTo(w * .36, -h * .22); g.lineTo(w * .52, -h * .05); g.stroke();
    const tl = g.createLinearGradient(-w * .48, 0, w * .48, 0); tl.addColorStop(0, '#ff1f4b'); tl.addColorStop(.5, '#ff6b8a'); tl.addColorStop(1, '#ff1f4b');
    g.shadowColor = '#ff2a5f'; g.shadowBlur = W * .03; g.fillStyle = tl; g.fillRect(-w * .47, h * .02, w * .94, h * .1); g.shadowBlur = 0;
    g.fillStyle = '#0a0418'; g.fillRect(-w * .1, h * .17, w * .2, h * .12); g.fillStyle = wrgba(P.edge, .9); g.font = `700 ${h * .09}px monospace`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('2026', 0, h * .235); g.textAlign = 'left';
    g.fillStyle = '#05010f'; g.fillRect(-w * .5, h * .34, w * .16, h * .2); g.fillRect(w * .34, h * .34, w * .16, h * .2);
    g.restore();
  }
  function scene(st, g, W, H, t, P){
    const HZ = hz(H);
    const sk = g.createLinearGradient(0, 0, 0, HZ); sk.addColorStop(0, P.sky[0]); sk.addColorStop(.45, P.sky[1]); sk.addColorStop(.8, P.sky[2]); sk.addColorStop(1, P.sky[3]); g.fillStyle = sk; g.fillRect(0, 0, W, HZ + 1);
    for (const s of st.stars) { const tw = .5 + .5 * Math.sin(t * s.sp + s.ph); g.fillStyle = `rgba(255,255,255,${(.25 + .75 * tw) * s.b})`; g.fillRect(s.x * W, s.y * HZ * .75, s.r * W * .004 + 1, s.r * W * .004 + 1); }
    drawSun(st, g, W, H, t, P);
    for (const [k, amp, col, par] of [[0, .22, wmix(P.mount, P.sky[2], .35), .03], [1, .14, P.mount, .07]]) {
      g.fillStyle = col; g.beginPath(); g.moveTo(0, HZ); const off = st.steerCam * W * par + st.curve * W * .2 * par * 10;
      for (let x = 0; x <= W; x += W / 60) { const wx = (x + off) / W; const y = HZ - H * amp * Math.max(0, .35 + .35 * Math.sin(wx * 9 + k * 2) + .3 * Math.sin(wx * 23 + k) * Math.sin(wx * 4)); g.lineTo(x, y); }
      g.lineTo(W, HZ); g.closePath(); g.fill(); if (k === 1) { g.strokeStyle = wrgba(P.edge, .55); g.lineWidth = Math.max(1, W * .0025); g.stroke(); } }
    const fl = g.createLinearGradient(0, HZ, 0, H); fl.addColorStop(0, P.floor[0]); fl.addColorStop(1, P.floor[1]); g.fillStyle = fl; g.fillRect(0, HZ, W, H - HZ);
    const glow = g.createLinearGradient(0, HZ - H * .02, 0, HZ + H * .05); glow.addColorStop(0, wrgba(P.grid, 0)); glow.addColorStop(.4, wrgba(P.grid, .55)); glow.addColorStop(1, wrgba(P.grid, 0)); g.fillStyle = glow; g.fillRect(0, HZ - H * .02, W, H * .07);
    const yAt = z => HZ + (H - HZ) * .9 / z, Z = [];
    for (let z = 1; z < 40; z *= 1.06) Z.push(z);
    g.lineWidth = Math.max(1, W * .0022);
    for (let k = -14; k <= 14; k++) { g.strokeStyle = wrgba(k === 0 ? P.grid2 : P.grid, k === 0 ? 0 : .5); if (k === 0) continue; g.beginPath(); Z.forEach((z, i) => { const x = cx(st, W, z) + k * W * .13 / z, y = yAt(z); i ? g.lineTo(x, y) : g.moveTo(x, y); }); g.stroke(); }
    const ph = st.z % .7;
    for (let i = 0; i < 46; i++) { const z = .95 + i * .7 - ph; if (z < .95) continue; const y = yAt(z); if (y < HZ) continue;
      const a = Math.min(1, 1.6 / z); g.strokeStyle = wrgba(P.grid, a * .85); g.lineWidth = Math.max(1, W * .004 / Math.sqrt(z)); g.beginPath(); g.moveTo(cx(st, W, z) - W * 2 / z, y); g.lineTo(cx(st, W, z) + W * 2 / z, y); g.stroke(); }
    for (const sd of [-1, 1]) { g.strokeStyle = wrgba(P.grid2, .95); g.lineWidth = Math.max(1.5, W * .005); g.beginPath(); Z.forEach((z, i) => { const x = cx(st, W, z) + sd * W * .2 / z, y = yAt(z); i ? g.lineTo(x, y) : g.moveTo(x, y); }); g.stroke(); }
    for (let i = 0; i < 14; i++) { const z0 = 1 + ((i * 2.2 - st.z) % 30 + 30) % 30; if (z0 < 1.05) continue; const z1 = z0 * 1.08; g.strokeStyle = wrgba('#ffffff', Math.min(.9, 2 / z0)); g.lineWidth = Math.max(1, W * .006 / z0); g.beginPath(); g.moveTo(cx(st, W, z0), yAt(z0)); g.lineTo(cx(st, W, z1), yAt(z1)); g.stroke(); }
    const palms = []; for (let i = 0; i < 10; i++) { const z = 1.1 + ((i * 3.1 - st.z) % 31 + 31) % 31; palms.push([z, i % 2 ? 1 : -1]); }
    palms.sort((a, b) => b[0] - a[0]).forEach(([z, sd]) => { const x = cx(st, W, z) + sd * W * .48 / z, y = yAt(z); palm(g, x, y, W * .0042 / z * 2.2, '#0a0418', P.grid); });
    for (const o of st.objs.slice().sort((a, b) => b.z - a.z)) { if (o.z < .95 || o.z > 31) continue; const y = yAt(o.z), k = 1 / o.z;
      if (o.kind === 'gate' || o.kind === 'finish') { const L = cx(st, W, o.z) - W * .24 * k, Rr = cx(st, W, o.z) + W * .24 * k, top = y - H * .3 * k, bw = Math.max(1.5, W * .012 * k);
        g.strokeStyle = o.kind === 'finish' ? '#ffffff' : P.grid2; g.lineWidth = bw; g.shadowColor = g.strokeStyle; g.shadowBlur = W * .02 * k; g.beginPath(); g.moveTo(L, y); g.lineTo(L, top); g.lineTo(Rr, top); g.lineTo(Rr, y); g.stroke(); g.shadowBlur = 0;
        const bh = H * .055 * k; if (o.kind === 'finish') { const n = 12, cw = (Rr - L) / n; for (let c = 0; c < n; c++) for (let r2 = 0; r2 < 2; r2++) { g.fillStyle = (c + r2) % 2 ? '#ffffff' : '#111111'; g.fillRect(L + c * cw, top + r2 * bh / 2, cw + .5, bh / 2 + .5); } }
        else { g.fillStyle = wrgba(P.floor[1], .85); g.fillRect(L, top, Rr - L, bh); }
        if (bh > 10 && o.text) { g.font = `800 ${bh * (o.kind === 'finish' ? .5 : .56)}px "${st.fonts.display}", system-ui`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = o.kind === 'finish' ? '#ff2a5f' : '#ffffff'; g.fillText(o.text, (L + Rr) / 2, top + bh / 2); g.textAlign = 'left'; }
        continue; }
      const x = cx(st, W, o.z) + o.lane * W * .13 * k, r = W * .045 * k;
      if (o.kind === 'gift') { const gg = g.createRadialGradient(x, y - r, 0, x, y - r, r * 2.4); gg.addColorStop(0, 'rgba(255,255,255,.95)'); gg.addColorStop(.3, wrgba(P.grid2, .85)); gg.addColorStop(1, wrgba(P.grid2, 0)); g.fillStyle = gg; g.fillRect(x - r * 2.4, y - r * 3.4, r * 4.8, r * 4.8);
        if (r > 6) { g.font = `800 ${r * .7}px "${st.fonts.display}", system-ui`; g.textAlign = 'center'; g.fillStyle = '#ffffff'; g.fillText('THANKS', x, y - r * 2.7); g.textAlign = 'left'; } continue; }
      const bw = W * .22 * k, bh = bw * .42, bx = x - bw / 2, by = y - bh - bw * .14;
      g.fillStyle = 'rgba(0,0,0,.45)'; g.fillRect(bx + bw * .04, y - bh * .08, bw * .92, bh * .12);
      g.fillStyle = '#d8d8e8'; g.fillRect(bx + bw * .12, by + bh, bw * .05, bw * .14); g.fillRect(bx + bw * .83, by + bh, bw * .05, bw * .14);
      g.fillStyle = o.col; g.fillRect(bx, by, bw, bh); g.save(); g.beginPath(); g.rect(bx, by, bw, bh); g.clip(); g.fillStyle = 'rgba(255,255,255,.18)'; for (let q = -2; q < 9; q++) { g.beginPath(); g.moveTo(bx + q * bw * .14, by + bh); g.lineTo(bx + q * bw * .14 + bh, by); g.lineTo(bx + q * bw * .14 + bh + bw * .05, by); g.lineTo(bx + q * bw * .14 + bw * .05, by + bh); g.fill(); } g.restore();
      g.strokeStyle = '#ffffff'; g.lineWidth = Math.max(1, bw * .02); g.strokeRect(bx, by, bw, bh);
      if (bh > 11) { let fs = bh * .44; g.font = `800 ${fs}px "${st.fonts.display}", system-ui`; while (fs > 6 && g.measureText(o.text).width > bw * .9) { fs -= 1; g.font = `800 ${fs}px "${st.fonts.display}", system-ui`; } g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#ffffff'; g.fillText(o.text, x, by + bh / 2 + 1); g.textAlign = 'left'; } }
    if (st.boost > .1) { g.strokeStyle = `rgba(255,255,255,${st.boost * .35})`; g.lineWidth = 1.5; const vx = cx(st, W, 40), vy = HZ; for (let k = 0; k < 24; k++) { const a = whash(k, Math.floor(t * 10)) * Math.PI * 2, r0 = W * (.25 + whash(k, 3) * .3); g.beginPath(); g.moveTo(vx + Math.cos(a) * r0, vy + Math.sin(a) * r0 * .6); g.lineTo(vx + Math.cos(a) * r0 * 1.6, vy + Math.sin(a) * r0 * .96); g.stroke(); } }
    if (!(st.inv > 0 && Math.floor(t * 14) % 2)) {
      const cx0 = W / 2 + st.carX * W * .28, bo = Math.max(st.boost, st.gboost || 0), lift = st.G ? H * .1 : 0;
      if (st.d.duo && !st.G) { const cw = Math.min(W * .34, H * .2) * .78; car(g, W, H, cx0 + cw * .56, st.lean, bo, t, P, lift + H * .012, true, .78); car(g, W, H, cx0 - cw * .56, st.lean, bo, t, P, lift, false, .78); }
      else car(g, W, H, cx0, st.lean, bo, t, P, lift); }
    if (st.floats) { g.textAlign = 'center'; for (const f of st.floats) { const a = Math.max(0, 1 - f.t / 1.4), fy = H * (.66 - f.t * .08); g.globalAlpha = a; g.font = `800 ${Math.round(Math.min(W, H) * .048)}px "${st.fonts.display}", system-ui`; g.lineWidth = 4; g.strokeStyle = '#0b0221'; g.strokeText(f.text, W / 2 + st.carX * W * .28, fy); g.fillStyle = f.col; g.fillText(f.text, W / 2 + st.carX * W * .28, fy); } g.globalAlpha = 1; g.textAlign = 'left'; }
  }
  return {
    dpr: 1.25,
    init(ctx){ const r = rng(ctx.seed); return {d: ctx.data, seed: ctx.seed, fonts: ctx.fonts, z: 0, speed: ctx.data.pace, boost: 0, gboost: 0, curve: 0, curveT: 0, steerCam: 0, carX: 0, objs: [], floats: [], flash: 0, shake: 0, inv: 0, lane: 0,
      stars: Array.from({length: 110}, () => ({x: r(), y: r(), r: r() < .1 ? 2 : 1, b: .4 + r() * .6, sp: 1 + r() * 3, ph: r() * 6}))}; },
    slide(st, i, id){ if (st.G) return; st.curveT = (whash(i, 77) - .5) * 1.6; st.boost = Math.max(st.boost, .8); },
    tap(st){ st.boost = 1; },
    frame(st, g, W, H, t, dt, inp){
      const P = pal(st), want = !st.G && (inp.keys.boost || inp.hold) ? 1 : 0; st.boost = wlerp(st.boost, Math.max(want, st.boost * .985), Math.min(1, dt * 3));
      st.curve = wlerp(st.curve, st.curveT + Math.sin(t * .13) * .25, Math.min(1, dt * .6));
      let steer;
      if (st.G) { const L = inp.keys.left, Rk = inp.keys.right; if (L && !st.kl) st.lane = Math.max(-1, st.lane - 1); if (Rk && !st.kr) st.lane = Math.min(1, st.lane + 1); st.kl = L; st.kr = Rk;
        if (!inp.mouse && Math.abs(inp.tx) > .45 && t - (st.tiltT || 0) > .35) { st.lane = wcl(st.lane + Math.sign(inp.tx), -1, 1); st.tiltT = t; } steer = st.lane * .58; }
      else { steer = (inp.mouse ? (inp.px - .5) * 2 : inp.tx) * .6 + Math.sin(t * .4) * .25; }
      const ox = st.carX; st.carX = wlerp(st.carX, wcl(steer, -1, 1) * .8, Math.min(1, dt * (st.G ? 12 : 4))); st.lean = wlerp(st.lean || 0, wcl((st.carX - ox) / Math.max(dt, .001), -3, 3), .15); st.steerCam = wlerp(st.steerCam, -st.carX * .6, Math.min(1, dt * 2));
      let v = st.speed * (1 + st.boost * 1.6) * dt * 3;
      if (st.G) { const G = st.G, D = st.D; v = 28.75 / 1.8 * dt * (1 + st.gboost * .6);
        if (!st.over) { st.dist = Math.min(D, st.dist + st.rate * dt * (1 + st.gboost * .6)); st.gboost = Math.max(0, st.gboost - dt * .5);
          st.spawnT -= dt; if (st.spawnT <= 0 && st.dist < D * .93) { this.spawn(st); st.spawnT = wlerp(1, .62, st.dist / D) * (.85 + Math.random() * .3); }
          for (const m of st.marks) if (!m.spawned && st.dist >= m.at - st.rate * 1.8) { m.spawned = 1; st.objs.push({z: 30, kind: m.fin ? 'finish' : 'gate', text: m.fin ? 'FINISH' : `${short(m.at)} KM`, m}); }
          G.progress(st.dist / D, `${short(st.dist)} / ${short(D)} km   ${'♥'.repeat(Math.max(0, st.lives))}`); }
        for (const o of st.objs) { o.z -= v; if (o.done || o.z > 1.25) continue; o.done = 1;
          if (o.kind === 'gate') { G.milestone(); G.sfx('check'); continue; }
          if (o.kind === 'finish') { if (!st.over) { st.over = 1; st.dist = D; G.progress(1, `${short(D)} / ${short(D)} km`); G.sfx('check'); G.end({done: true, line: st.d.words ? `You drove ${fmt(D)} km, one for every word Claude wrote you` : 'You drove the whole year'}); } continue; }
          if (st.over || Math.abs(st.carX / .464 - o.lane) > .55) continue;
          if (o.kind === 'gift') { st.gboost = 1; G.sfx('coin'); st.floats.push({text: st.d.thanks ? `Thanks ×${fmt(st.d.thanks)}` : 'Thanks!', t: 0, col: P.grid2}); }
          else if (st.inv <= 0) { st.lives--; st.inv = 1.2; st.flash = 1; st.shake = 1; G.sfx('crash'); st.floats.push({text: o.n ? `${o.label} ×${fmt(o.n)}` : o.label, t: 0, col: '#ff6b8a'});
            if (st.lives <= 0) { st.over = 1; G.end({done: false, line: `Crashed at ${short(st.dist)} of ${short(D)} km. Close enough`}); } } }
        st.objs = st.objs.filter(o => o.z > .9); }
      else st.objs = [];
      st.z += st.G ? v : v; st.inv -= dt; for (const f of st.floats) f.t += dt; st.floats = st.floats.filter(f => f.t < 1.4);
      g.save(); if (st.shake > 0) { g.translate((Math.random() - .5) * st.shake * W * .03, (Math.random() - .5) * st.shake * W * .03); st.shake -= dt * 2.5; }
      scene(st, g, W, H, t, P); g.restore();
      if (st.flash > 0) { g.fillStyle = `rgba(255,42,95,${st.flash * .35})`; g.fillRect(0, 0, W, H); st.flash -= dt * 2; }
    },
    spawn(st){ const road = st.d.road.length ? st.d.road : [['MAKE IT SHORTER', 0], ['TRY AGAIN', 0], ['EM DASH', 0]], cols = ['#ff2a5f', '#ff8a3d', '#a35bff', '#e0306e'];
      const block = Math.random() < .3 ? 2 : 1, lanes = [-1, 0, 1].sort(() => Math.random() - .5);
      for (let k = 0; k < block; k++) { const [label, n] = road[(Math.random() * road.length) | 0]; st.objs.push({z: 30, kind: 'bar', lane: lanes[k], text: label, label: label.charAt(0) + label.slice(1).toLowerCase(), n, col: cols[(Math.random() * cols.length) | 0]}); }
      if (Math.random() < .4) st.objs.push({z: 30 + 4, kind: 'gift', lane: lanes[2]}); },
    game: {
      start(st, G){ const D = st.d.words || 100000; Object.assign(st, {G, D, dist: 0, rate: D / 15, lives: 3, over: 0, inv: 0, lane: 0, gboost: 0, spawnT: 1.2, objs: [], floats: [], curveT: 0,
          marks: [.2, .4, .6, .8].map(f => ({at: Math.round(D * f / 1000) * 1000})).concat([{at: D, fin: 1}])});
        G.progress(0, `0 / ${short(D)} km   ♥♥♥`);
        return {hint: st.d.words ? `Drive all ${short(D)} km: one for every word Claude wrote you. Swerve between lanes with the arrows, a swipe or a tap on either side. Thank-yous give you a boost.` : 'Swerve between lanes with the arrows or a tap on either side. Thank-yous give you a boost.', pads: [['left'], ['right']]}; },
      stop(st){ st.G = null; st.objs = []; st.floats = []; st.inv = 0; st.over = 0; },
      pointer(st, type, x){ if (type === 'down') { st.lane = wcl(st.lane + (x < .5 ? -1 : 1), -1, 1); } }
    },
    snapshot(g, W, H, key, ctx){ const st = this.init(ctx); st.curve = (whash(seedOf(key), 5) - .5) * .8; st.z = whash(seedOf(key), 9) * 10; scene(st, g, W, H, 2, pal(st)); }
  };
})();

/* ============================================================ TOY BOX: squishy toys with faces, real physics
   One toy per handful of chats, coloured by genre. They pile up, roll, blink and look around. Tilt the
   phone to slosh them, hover to nudge them, tap to make them hop. Play mode: grab and fling. */
WORLDS.physics = (() => {
  const SHAPES = ['ball', 'box', 'star', 'pill', 'blob', 'flower'];
  function spawn(st, x, y, r){ const rr = rng((st.seed + st.made++ * 131) >>> 0), gi = pickGenre(st, rr()), size = st.unit * (0.85 + rr() * .5 + (gi === 0 ? .25 : 0));
    st.bodies.push({x, y, vx: (rr() - .5) * 200, vy: 0, r: size, a: rr() * 6, va: 0, shape: SHAPES[(rr() * SHAPES.length) | 0], col: st.cols[gi % st.cols.length], gi, blink: rr() * 4, look: 0, born: 0, pop: 0}); }
  function pickGenre(st, u){ let acc = 0; for (let i = 0; i < st.share.length; i++) { acc += st.share[i]; if (u <= acc) return i; } return 0; }
  function sim(st, dt, W, H, gx, gy){
    const B = st.bodies, sub = 3, h = dt / sub, ink = st.ink;
    for (let s = 0; s < sub; s++) {
      for (const b of B) { b.vx += gx * h; b.vy += gy * h; b.vx *= .999; b.vy *= .999; b.x += b.vx * h; b.y += b.vy * h; b.a += b.va * h; b.va *= .99;
        if (b.y + b.r > H) { b.y = H - b.r; if (b.vy > 0) b.vy *= -.32; b.vx *= .985; b.va = b.vx / b.r; }
        if (b.y - b.r < -H) { b.y = -H + b.r; b.vy = Math.abs(b.vy) * .3; }
        if (b.x - b.r < 0) { b.x = b.r; if (b.vx < 0) b.vx *= -.4; }
        if (b.x + b.r > W) { b.x = W - b.r; if (b.vx > 0) b.vx *= -.4; } }
      for (let i = 0; i < B.length; i++) for (let j = i + 1; j < B.length; j++) { const a = B[i], b = B[j], dx = b.x - a.x, dy = b.y - a.y, rr = a.r + b.r, d2 = dx * dx + dy * dy;
        if (d2 < rr * rr && d2 > .01) { const d = Math.sqrt(d2), nx = dx / d, ny = dy / d, ov = (rr - d) * .5; a.x -= nx * ov; a.y -= ny * ov; b.x += nx * ov; b.y += ny * ov;
          const rv = (b.vx - a.vx) * nx + (b.vy - a.vy) * ny; if (rv < 0) { const j2 = -(1.3) * rv / 2; a.vx -= j2 * nx; a.vy -= j2 * ny; b.vx += j2 * nx; b.vy += j2 * ny;
            const tx = -ny, ty = nx, tv = (b.vx - a.vx) * tx + (b.vy - a.vy) * ty; a.va += tv / a.r * .15; b.va -= tv / b.r * .15; a.vx += tx * tv * .05; a.vy += ty * tv * .05; b.vx -= tx * tv * .05; b.vy -= ty * tv * .05; } } }
    }
  }
  function shapePath(g, s, r){
    g.beginPath();
    if (s === 'ball') g.arc(0, 0, r, 0, 7);
    else if (s === 'box') g.roundRect(-r * .92, -r * .92, r * 1.84, r * 1.84, r * .38);
    else if (s === 'pill') g.roundRect(-r * 1.05, -r * .7, r * 2.1, r * 1.4, r * .7);
    else if (s === 'star') { for (let k = 0; k < 10; k++) { const rr = k % 2 ? r * .62 : r * 1.08, a = k * Math.PI / 5 - Math.PI / 2; k ? g.lineTo(Math.cos(a) * rr, Math.sin(a) * rr) : g.moveTo(Math.cos(a) * rr, Math.sin(a) * rr); } g.closePath(); }
    else if (s === 'flower') { for (let k = 0; k < 6; k++) { const a = k * Math.PI / 3; g.moveTo(Math.cos(a) * r * .5 + r * .5, Math.sin(a) * r * .5); g.arc(Math.cos(a) * r * .55, Math.sin(a) * r * .55, r * .48, 0, 7); } }
    else { for (let k = 0; k <= 24; k++) { const a = k / 24 * Math.PI * 2, rr = r * (1 + .08 * Math.sin(a * 3)); k ? g.lineTo(Math.cos(a) * rr, Math.sin(a) * rr) : g.moveTo(Math.cos(a) * rr, Math.sin(a) * rr); } g.closePath(); }
  }
  function drawBody(st, g, b, t){
    const ink = st.ink, lw = Math.max(2, st.unit * .12), sc = b.pop ? Math.max(0, 1 - b.pop * 3) : Math.min(1, .3 + b.born * 4);
    if (sc <= 0) return; g.save(); g.translate(b.x, b.y); g.scale(sc, sc);
    g.save(); g.translate(lw * 1.4, lw * 1.6); g.rotate(b.a); g.fillStyle = ink; shapePath(g, b.shape, b.r); g.fill(); g.restore();
    g.save(); g.rotate(b.a); g.fillStyle = b.col; shapePath(g, b.shape, b.r); g.fill(); g.lineWidth = lw; g.strokeStyle = ink; g.stroke();
    g.fillStyle = 'rgba(255,255,255,.55)'; g.beginPath(); g.ellipse(-b.r * .35, -b.r * .42, b.r * .28, b.r * .14, -.6, 0, 7); g.fill(); g.restore();
    const sp = Math.hypot(b.vx, b.vy), lx = wcl(b.vx / 300, -1, 1) * b.r * .12, ly = wcl(b.vy / 300, -1, 1) * b.r * .12, blink = (t + b.blink) % 4 < .12;
    g.fillStyle = ink; for (const sx of [-1, 1]) { if (blink) g.fillRect(sx * b.r * .3 - b.r * .1 + lx, -b.r * .08 + ly, b.r * .2, Math.max(1.5, b.r * .05)); else { g.beginPath(); g.ellipse(sx * b.r * .3 + lx, -b.r * .06 + ly, b.r * .09, b.r * .13, 0, 0, 7); g.fill(); } }
    g.lineWidth = Math.max(1.5, lw * .8); g.strokeStyle = ink; g.lineCap = 'round'; g.beginPath(); if (sp > 500) g.arc(lx, b.r * .25 + ly, b.r * .13, 0, 7); else g.arc(lx, b.r * .14 + ly, b.r * .16, .2, Math.PI - .2); g.stroke();
    if (sp > 500) { g.fillStyle = ink; g.beginPath(); g.arc(lx, b.r * .25 + ly, b.r * .1, 0, 7); g.fill(); }
    g.fillStyle = 'rgba(255,120,150,.45)'; for (const sx of [-1, 1]) { g.beginPath(); g.ellipse(sx * b.r * .5 + lx, b.r * .14 + ly, b.r * .1, b.r * .06, 0, 0, 7); g.fill(); }
    g.restore();
  }
  function bg(st, g, W, H){
    if (!st.bgC || st.bgC.width !== W || st.bgC.height !== H) { st.bgC = wcanvas(W, H); const c = st.bgC.getContext('2d'); c.fillStyle = st.paper; c.fillRect(0, 0, W, H);
      const u = Math.max(W, H) / 60; c.fillStyle = wrgba(st.ink, .09); for (let y = u; y < H; y += u * 1.4) for (let x = u + ((y / (u * 1.4)) % 2) * u * .7; x < W; x += u * 1.4) { c.beginPath(); c.arc(x, y, u * .09, 0, 7); c.fill(); }
      const r = rng(st.seed + 5); c.lineWidth = u * .28; c.lineCap = 'round';
      for (let k = 0; k < 9; k++) { const x = r() * W, y = r() * H * .7, col = st.cols[k % st.cols.length]; c.strokeStyle = wrgba(col, .55); c.beginPath(); if (k % 3 === 0) { for (let i = 0; i < 4; i++) { const xx = x + i * u * 1.2; c.moveTo(xx, y); c.quadraticCurveTo(xx + u * .6, y - u, xx + u * 1.2, y); } }
        else if (k % 3 === 1) { c.arc(x, y, u * 1.1, 0, 7); } else { c.moveTo(x - u, y); c.lineTo(x + u, y); c.moveTo(x, y - u); c.lineTo(x, y + u); } c.stroke(); } }
    g.drawImage(st.bgC, 0, 0);
  }
  function fillBox(st){ const r = rng(st.seed), W = st.W, H = st.H; for (let i = 0; i < st.target; i++) spawn(st, st.unit + r() * (W - 2 * st.unit), H - st.unit - r() * H * .3, 0); for (let k = 0; k < 160; k++) sim(st, 1 / 60, W, H, 0, H * 2.4); st.bodies.forEach(b => b.born = 1); }
  function popBody(st, b){ b.pop = .001; const n = 10; for (let k = 0; k < n; k++) { const a = k / n * Math.PI * 2, sp = st.unit * (6 + Math.random() * 5); st.parts.push({x: b.x, y: b.y, vx: Math.cos(a) * sp, vy: Math.sin(a) * sp, t: 0, col: b.col, r: b.r * .22}); } }
  return {
    dpr: 1.25,
    init(ctx){ const d = ctx.data, sh = d.genres.length ? d.genres.map(x => x.share) : [1], tot = sh.reduce((a, b) => a + b, 0) || 1;
      return {d, seed: ctx.seed, bodies: [], made: 0, cols: d.palette.concat(['#ff4f8b', '#ffc93c', '#3a86ff', '#06d6a0', '#b388ff']), share: sh.map(x => x / tot), ink: ctx.colors.ink || '#1a1a2e', paper: ctx.colors.bg || '#fff4e0',
        unit: 20, W: 0, H: 0, drag: null, parts: [], floats: [], fonts: ctx.fonts, target: Math.round(wcl(d.chats / 22, 9, 20))}; },
    resize(st, W, H){ if (st.W === W && st.H === H) return; const k = st.W ? W / st.W : 1; st.W = W; st.H = H; st.unit = Math.min(W, H) * .043; st.bgC = null;
      if (k !== 1) for (const b of st.bodies) { b.x *= k; b.y *= H / (st.H0 || H); b.r = st.unit * (b.r / (st.unit0 || st.unit)); } st.H0 = H; st.unit0 = st.unit;
      if (!st.bodies.length && !st.G) fillBox(st); },
    slide(st, i){ if (!st.W || st.G) return; const r = rng(st.seed + i * 17), n = 2 + (r() * 3 | 0); for (let k = 0; k < n; k++) spawn(st, st.unit * 2 + r() * (st.W - st.unit * 4), -st.unit * (2 + k * 2.5), 0);
      const alive = st.bodies.filter(b => !b.pop); if (alive.length > st.target + 4) alive.slice(0, alive.length - st.target - 4).forEach(b => b.pop = .001); },
    tap(st, x, y){ if (st.G) return; const X = x * st.W, Y = y * st.H; for (const b of st.bodies) { const dx = b.x - X, dy = b.y - Y, d = Math.hypot(dx, dy); if (d < st.unit * 6) { const f = (1 - d / (st.unit * 6)) * st.H * 1.3; b.vx += dx / (d || 1) * f * .6; b.vy -= f; b.va += (Math.random() - .5) * 8; } } },
    frame(st, g, W, H, t, dt, inp){
      this.resize(st, W, H); const gx = st.G ? 0 : (inp.tx || 0) * H * 2.2, gy = st.G ? H * .3 : H * 2.4 * (1 + (inp.ty > 0 ? inp.ty * .3 : 0));
      if (st.G) this.gameStep(st, dt, W, H);
      if (inp.mouse && !st.G) { const X = inp.px * W, Y = inp.py * H; for (const b of st.bodies) { const dx = b.x - X, dy = b.y - Y, d = Math.hypot(dx, dy); if (d < b.r + st.unit * 1.2) { b.vx += dx / (d || 1) * 900 * dt * 6; b.vy += dy / (d || 1) * 900 * dt * 6 - 200 * dt; } } }
      if (st.drag) { const b = st.drag.b; b.vx = (st.drag.x - b.x) * 18; b.vy = (st.drag.y - b.y) * 18; }
      sim(st, Math.min(dt, 1 / 30), W, H, gx, gy);
      for (const b of st.bodies) { b.born += dt; if (b.pop) b.pop += dt; }
      st.bodies = st.bodies.filter(b => !b.pop || b.pop < .34);
      bg(st, g, W, H);
      if (st.G) { const ly = H * st.line; g.strokeStyle = wrgba('#ff4f5e', .8 + .2 * Math.sin(t * 6)); g.lineWidth = Math.max(2, st.unit * .12); g.setLineDash([st.unit * .5, st.unit * .35]); g.beginPath(); g.moveTo(0, ly); g.lineTo(W, ly); g.stroke(); g.setLineDash([]); }
      for (const b of st.bodies) drawBody(st, g, b, t);
      for (const q of st.parts) { q.t += dt; q.x += q.vx * dt; q.y += q.vy * dt; q.vy += H * .8 * dt; g.globalAlpha = Math.max(0, 1 - q.t * 2.2); g.fillStyle = q.col; g.beginPath(); g.arc(q.x, q.y, q.r, 0, 7); g.fill(); g.strokeStyle = st.ink; g.lineWidth = 2; g.stroke(); } g.globalAlpha = 1; st.parts = st.parts.filter(q => q.t < .5);
      g.textAlign = 'center'; for (const f of st.floats) { f.t += dt; g.globalAlpha = Math.max(0, 1 - f.t / 1.1); g.font = `800 ${Math.round(st.unit * .9)}px "${st.fonts.display}", system-ui`; g.lineWidth = st.unit * .22; g.strokeStyle = st.paper; g.strokeText(f.text, f.x, f.y - f.t * st.unit * 2); g.fillStyle = st.ink; g.fillText(f.text, f.x, f.y - f.t * st.unit * 2); } g.globalAlpha = 1; g.textAlign = 'left'; st.floats = st.floats.filter(f => f.t < 1.1);
    },
    // the game: your chats rain down as toys; tap to pop them before the box overflows
    gameStep(st, dt, W, H){ const G = st.G; if (st.over) return; st.gT += dt;
      while (st.next < st.times.length && st.gT >= st.times[st.next]) { spawn(st, st.unit * 1.5 + Math.random() * (W - st.unit * 3), -st.unit * 1.5, 0); const b = st.bodies[st.bodies.length - 1]; b.vy = H * .06; b.r *= 1.15; b.game = 1; st.next++; }
      for (const b of st.bodies) if (b.game && b.vy > H * .38) b.vy = H * .38;
      for (const m of st.marks) if (!m.done && st.gT >= m.at) { m.done = 1; G.milestone(); G.sfx('check'); }
      const ly = H * st.line; let over = false; for (const b of st.bodies) if (b.game && !b.pop && b.born > .8 && Math.hypot(b.vx, b.vy) < H * .08 && b.y - b.r < ly) { b.high = (b.high || 0) + dt; if (b.high > .7) over = true; } else b.high = 0;
      const left = Math.max(0, Math.ceil(st.dur - st.gT));
      G.progress(Math.min(1, st.gT / st.dur), `Chats popped ${fmt(Math.round(st.popped))} / ${fmt(st.d.chats)}   ${left}s`);
      const top = Object.entries(st.byG).sort((a, b) => b[1] - a[1])[0], topName = top ? ((st.d.genres[+top[0]] || {}).name || '') : '';
      if (over) { st.over = 1; G.sfx('crash'); G.end({done: false, line: `The box overflowed at ${fmt(Math.round(st.popped))} chats popped. Your wrap's out anyway`}); }
      else if (st.gT >= st.dur) { st.over = 1; G.end({done: true, line: `You popped ${fmt(Math.round(st.popped))} of your ${fmt(st.d.chats)} chats` + (topName ? `. Most popped: ${topName}` : '')}); } },
    game: {
      start(st, G){ for (const b of st.bodies) popBody(st, b); const times = []; let tt = .4; while (tt < 13.6) { times.push(tt); tt += wlerp(.75, .45, tt / 13.6) * (.8 + Math.random() * .4); }
        Object.assign(st, {G, gT: 0, dur: 15, next: 0, times, per: st.d.chats / times.length, popped: 0, byG: {}, over: 0, line: .22, drag: null, marks: [.25, .5, .75].map(f => ({at: 15 * f, done: 0}))});
        G.progress(0, `Chats popped 0 / ${fmt(st.d.chats)}   15s`);
        return {hint: `Your ${fmt(st.d.chats)} chats are raining down as toys. Tap them to pop them before the pile reaches the red line. 15 seconds.`, pads: [[]]}; },
      stop(st){ st.G = null; st.over = 0; st.bodies = []; st.parts = []; st.floats = []; if (st.W) fillBox(st); },
      pointer(st, type, x, y){ if (type !== 'down' || !st.G || st.over) return; const X = x * st.W, Y = y * st.H; let best = null, bd = 1e9;
        for (const b of st.bodies) { if (b.pop) continue; const d = Math.hypot(b.x - X, b.y - Y); if (d < b.r * 2 + st.unit * .7 && d < bd) { bd = d; best = b; } }
        if (best) { popBody(st, best); st.popped += st.per; st.byG[best.gi] = (st.byG[best.gi] || 0) + 1; st.G.sfx('pop'); const gname = (st.d.genres[best.gi] || {}).name; st.floats.push({x: best.x, y: best.y - best.r, t: 0, text: `+${Math.max(1, Math.round(st.per))}${gname ? ' ' + gname : ''}`}); } }
    },
    snapshot(g, W, H, key, ctx){ const st = this.init(Object.assign({}, ctx, {seed: ctx.seed + seedOf(key)})); st.target = 26; this.resize(st, W, H); st.bodies.forEach(b => b.born = 1); bg(st, g, W, H); for (const b of st.bodies) drawBody(st, g, b, 1); }
  };
})();

/* ============================================================ DEEP SEA: your genres as a living reef
   Each genre is a species of fish, schooling together; the more you chatted about it, the more of them
   and the bigger. The story sinks deeper as you go: light fades, glowing plankton appears. They get
   curious about your pointer and scatter when you tap. Play mode: feed them. */
WORLDS.ocean = (() => {
  function makeFish(st){
    const d = st.d, g = d.genres.length ? d.genres : [{name: 'Chats', share: 1}], r = rng(st.seed), N = Math.round(wcl(d.chats / 14, 16, 36)), tot = g.reduce((a, b) => a + (b.share || .1), 0);
    st.fish = []; g.forEach((sp, k) => { const n = Math.max(2, Math.round(N * (sp.share || .1) / tot)), col = st.cols[k % st.cols.length], size = .9 + (k === 0 ? .5 : 0) + (sp.share || .1) * .8;
      for (let i = 0; i < n; i++) st.fish.push({x: r(), y: .15 + r() * .65, vx: (r() - .5) * .1, vy: (r() - .5) * .05, sp: k, col, size: size * (.85 + r() * .3), ph: r() * 6, stripe: k % 3 === 1, name: sp.name, share: sp.share}); }); }
  function step(st, dt, inp, W, H){
    const F = st.fish, asp = W / H, maxV = .16;
    for (const f of F) {
      let ax = 0, ay = 0, cx = 0, cy = 0, avx = 0, avy = 0, n = 0;
      for (const o of F) { if (o === f) continue; const dx = (o.x - f.x) * asp, dy = o.y - f.y, d2 = dx * dx + dy * dy;
        if (d2 < .0025) { ax -= dx / (d2 + 1e-4) * .00025; ay -= dy / (d2 + 1e-4) * .00025; }
        if (o.sp === f.sp && d2 < .03) { cx += o.x; cy += o.y; avx += o.vx; avy += o.vy; n++; } }
      if (n) { ax += (cx / n - f.x) * .35 + (avx / n - f.vx) * .9; ay += (cy / n - f.y) * .35 + (avy / n - f.vy) * .9; }
      ax += Math.sin(st.t * .3 + f.ph) * .03; ay += Math.cos(st.t * .23 + f.ph * 1.3) * .02;
      if (f.x < .06) ax += .25; if (f.x > .94) ax -= .25; if (f.y < .12) ay += .25; if (f.y > .82) ay -= .3;
      if (inp.mouse || inp.ptr.down) { const px = inp.ptr.down ? inp.ptr.x : inp.px, py = inp.ptr.down ? inp.ptr.y : inp.py, dx = (px - f.x) * asp, dy = py - f.y, d = Math.hypot(dx, dy); if (d < .3 && d > .04) { ax += dx / d * .06; ay += dy / d * .06; } }
      if (st.food.length) { let best = null, bd = 1e9; for (const p of st.food) { const d = Math.hypot((p.x - f.x) * asp, p.y - f.y); if (d < bd) { bd = d; best = p; } } if (best && bd < .5) { ax += (best.x - f.x) * 1.4; ay += (best.y - f.y) * 1.4; if (bd < .02 * f.size) { best.eaten = 1; st.fed++; f.size = Math.min(2.4, f.size + .03); } } }
      if (st.scare > 0) { const dx = (f.x - st.sx) * asp, dy = f.y - st.sy, d = Math.hypot(dx, dy); if (d < .35) { ax += dx / (d + .01) * st.scare * 3; ay += dy / (d + .01) * st.scare * 3; } }
      f.vx += ax * dt; f.vy += ay * dt; const v = Math.hypot(f.vx * asp, f.vy), mv = maxV * (st.scare > 0 ? 2.5 : 1); if (v > mv) { f.vx *= mv / v; f.vy *= mv / v; } if (v < .02) { f.vx *= 1.05; f.vy *= 1.05; }
      f.x += f.vx * dt; f.y += f.vy * dt; f.ph += dt * (4 + v * 40);
    }
    st.food.forEach(p => { p.y += dt * .05; p.x += Math.sin(st.t * 2 + p.y * 20) * dt * .01; }); st.food = st.food.filter(p => !p.eaten && p.y < .9);
    st.scare = Math.max(0, st.scare - dt * 1.5);
  }
  function drawFish(g, f, W, H, glow){
    const x = f.x * W, y = f.y * H, s = Math.min(W, H) * .022 * f.size, a = Math.atan2(f.vy * H, f.vx * W), wag = Math.sin(f.ph) * .35;
    g.save(); g.translate(x, y); g.rotate(a);
    if (glow > .2) { const gg = g.createRadialGradient(0, 0, 0, 0, 0, s * 3); gg.addColorStop(0, wrgba(f.col, .35 * glow)); gg.addColorStop(1, wrgba(f.col, 0)); g.fillStyle = gg; g.fillRect(-s * 3, -s * 3, s * 6, s * 6); }
    g.fillStyle = wmix(f.col, '#000000', .25); g.beginPath(); g.moveTo(-s * .9, 0); g.lineTo(-s * 1.9, -s * .7 + wag * s); g.lineTo(-s * 1.7, wag * s * .5); g.lineTo(-s * 1.9, s * .7 + wag * s); g.closePath(); g.fill();
    const bd = g.createLinearGradient(0, -s * .6, 0, s * .6); bd.addColorStop(0, wmix(f.col, '#ffffff', .35)); bd.addColorStop(1, wmix(f.col, '#000000', .2)); g.fillStyle = bd;
    g.beginPath(); g.ellipse(0, 0, s * 1.15, s * .62, 0, 0, 7); g.fill();
    if (f.stripe) { g.fillStyle = 'rgba(255,255,255,.75)'; g.fillRect(-s * .15, -s * .58, s * .22, s * 1.16); }
    g.fillStyle = wmix(f.col, '#000000', .2); g.beginPath(); g.moveTo(-s * .1, -s * .55); g.quadraticCurveTo(s * .2, -s * 1.05 - wag * s * .2, s * .45, -s * .5); g.fill();
    g.fillStyle = '#ffffff'; g.beginPath(); g.arc(s * .62, -s * .12, s * .2, 0, 7); g.fill(); g.fillStyle = '#05121f'; g.beginPath(); g.arc(s * .68, -s * .12, s * .11, 0, 7); g.fill();
    g.restore();
  }
  function scene(st, g, W, H, t){
    const dp = st.depthV, top = wmix('#0fa3c9', '#071a3a', dp), mid = wmix('#06608e', '#030b22', dp), bot = wmix('#03304f', '#010311', dp);
    const gr = g.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, top); gr.addColorStop(.55, mid); gr.addColorStop(1, bot); g.fillStyle = gr; g.fillRect(0, 0, W, H);
    const rays = 1 - dp * .9; if (rays > .05) { g.save(); g.globalCompositeOperation = 'lighter'; for (let k = 0; k < 6; k++) { const x = W * (k / 5) + Math.sin(t * .2 + k) * W * .05, w = W * (.05 + .04 * Math.sin(t * .3 + k * 2)); const rg = g.createLinearGradient(0, 0, 0, H * .85); rg.addColorStop(0, `rgba(190,245,255,${.16 * rays})`); rg.addColorStop(1, 'rgba(190,245,255,0)'); g.fillStyle = rg; g.beginPath(); g.moveTo(x - w, 0); g.lineTo(x + w, 0); g.lineTo(x + w * 3 - W * .15, H * .85); g.lineTo(x - w * 2 - W * .15, H * .85); g.closePath(); g.fill(); } g.restore(); }
    g.fillStyle = `rgba(220,240,255,${.35 - dp * .2})`; for (const p of st.snow) { p.y += .0006 + p.s * .0004; if (p.y > 1) p.y = 0; g.fillRect((p.x + Math.sin(t * .5 + p.y * 9) * .01) * W, p.y * H, 1.5 * p.s + .5, 1.5 * p.s + .5); }
    if (dp > .45) { g.save(); g.globalCompositeOperation = 'lighter'; for (const p of st.plank) { const tw = .5 + .5 * Math.sin(t * p.sp + p.ph), near = st.mouseNear(p); const a = (dp - .45) * 2 * (tw * .6 + near); g.fillStyle = `rgba(120,255,240,${Math.min(1, a)})`; g.beginPath(); g.arc(p.x * W, p.y * H, 1 + near * 2.5, 0, 7); g.fill(); } g.restore(); }
    for (const j of st.jelly) { const pulse = Math.sin(t * 1.6 + j.ph), x = j.x * W + Math.sin(t * .2 + j.ph) * W * .03, y = (j.y - ((t * .01 + j.ph) % 1.2) * 0 ) * H - pulse * H * .004, r = Math.min(W, H) * .045 * j.s;
      g.save(); g.globalCompositeOperation = 'lighter'; const jg = g.createRadialGradient(x, y, 0, x, y, r * 2.2); jg.addColorStop(0, wrgba(j.col, .35 + dp * .25)); jg.addColorStop(1, wrgba(j.col, 0)); g.fillStyle = jg; g.fillRect(x - r * 2.2, y - r * 2.2, r * 4.4, r * 4.4); g.restore();
      g.fillStyle = wrgba(j.col, .55); g.beginPath(); g.ellipse(x, y, r * (1 + pulse * .08), r * (.75 - pulse * .06), 0, Math.PI, 0); g.closePath(); g.fill();
      g.strokeStyle = wrgba(j.col, .45); g.lineWidth = Math.max(1, r * .06); for (let k = 0; k < 5; k++) { const x0 = x - r * .7 + k * r * .35; g.beginPath(); g.moveTo(x0, y); for (let s = 1; s <= 8; s++) g.lineTo(x0 + Math.sin(t * 2 + k + s * .6) * r * .15, y + s * r * .32); g.stroke(); } }
    for (const f of st.fish) drawFish(g, f, W, H, dp);
    g.fillStyle = '#e8d49a'; for (const p of st.food) { g.beginPath(); g.arc(p.x * W, p.y * H, Math.max(2, W * .005), 0, 7); g.fill(); }
    g.fillStyle = 'rgba(210,245,255,.55)'; g.strokeStyle = 'rgba(230,250,255,.8)'; g.lineWidth = 1;
    for (const b of st.bubbles) { b.y -= b.v; b.x += Math.sin(t * 3 + b.ph) * .0008; const r = b.r * W; g.beginPath(); g.arc(b.x * W, b.y * H, r, 0, 7); g.stroke(); g.beginPath(); g.arc(b.x * W - r * .3, b.y * H - r * .3, r * .25, 0, 7); g.fill(); }
    st.bubbles = st.bubbles.filter(b => b.y > -.05); if (Math.random() < .06) st.bubbles.push({x: st.vent + (Math.random() - .5) * .03, y: .95, v: .0016 + Math.random() * .002, r: .004 + Math.random() * .008, ph: Math.random() * 6});
    g.save(); g.translate(0, (st.seaOff || 0) * H);
    const sand = wmix('#d8b98a', '#1c1a33', dp), sand2 = wmix('#b8945e', '#121026', dp); g.fillStyle = sand2; g.beginPath(); g.moveTo(0, H); for (let x = 0; x <= W; x += W / 40) g.lineTo(x, H * (.9 + .02 * Math.sin(x / W * 7 + 1))); g.lineTo(W, H); g.fill();
    g.fillStyle = sand; g.beginPath(); g.moveTo(0, H); for (let x = 0; x <= W; x += W / 40) g.lineTo(x, H * (.935 + .015 * Math.sin(x / W * 11))); g.lineTo(W, H); g.fill();
    for (const w of st.weed) { g.strokeStyle = wmix(w.col, '#06162a', dp * .7); g.lineWidth = W * .012 * w.s; g.lineCap = 'round'; g.beginPath(); let x = w.x * W, y = H * .94; g.moveTo(x, y); for (let k = 1; k <= 7; k++) { x += Math.sin(t * .9 + w.ph + k * .7) * W * .008 * k * .4; y -= H * .025 * w.s; g.lineTo(x, y); } g.stroke(); }
    for (const c of st.coral) { const col = wmix(c.col, '#120a2a', dp * .6); g.fillStyle = col; for (let k = 0; k < 5; k++) { g.beginPath(); g.arc(c.x * W + (k - 2) * W * .012 * c.s, H * (.93 - .025 * c.s * (1 + Math.sin(k * 1.7))), W * .016 * c.s, 0, 7); g.fill(); } if (dp > .5) { g.save(); g.globalCompositeOperation = 'lighter'; g.fillStyle = wrgba(c.col, .25 * dp); g.beginPath(); g.arc(c.x * W, H * .9, W * .06 * c.s, 0, 7); g.fill(); g.restore(); } }
    if (st.G && st.prog > .8) { const cx0 = W / 2, cy0 = H * .9, w = W * .16, h = w * .55, open = st.over && st.won ? Math.min(1, st.openT) : 0; g.fillStyle = '#6b3e1f'; g.fillRect(cx0 - w / 2, cy0 - h, w, h); g.fillStyle = '#ffd166'; g.fillRect(cx0 - w / 2, cy0 - h * .55, w, h * .1); g.fillRect(cx0 - w * .05, cy0 - h * .7, w * .1, h * .3);
      if (open) { g.save(); g.globalCompositeOperation = 'lighter'; const gl = g.createRadialGradient(cx0, cy0 - h, 0, cx0, cy0 - h, w * 1.6 * open); gl.addColorStop(0, 'rgba(255,220,120,.9)'); gl.addColorStop(1, 'rgba(255,220,120,0)'); g.fillStyle = gl; g.fillRect(cx0 - w * 2, cy0 - h - w * 1.6, w * 4, w * 2); g.restore(); }
      g.save(); g.translate(cx0 - w / 2, cy0 - h); g.rotate(-open * 1.1); g.fillStyle = '#8a5228'; g.fillRect(0, -h * .45, w, h * .45); g.fillStyle = '#ffd166'; g.fillRect(0, -h * .12, w, h * .08); g.restore(); }
    g.restore();
  }
  return {
    dpr: 1.25,
    init(ctx){ const r = rng(ctx.seed + 3), st = {d: ctx.data, seed: ctx.seed, fonts: ctx.fonts, cols: ctx.data.palette.concat(['#ffd166', '#ff7b6b', '#7df9ff', '#b388ff', '#06d6a0']), food: [], bubbles: [], fed: 0, scare: 0, sx: 0, sy: 0, depth: 0, depthV: 0, t: 0, play: false, labels: [], mx: -1, my: -1,
      vent: .2 + r() * .6, snow: Array.from({length: 70}, () => ({x: r(), y: r(), s: r()})), plank: Array.from({length: 90}, () => ({x: r(), y: r() * .9, sp: .5 + r() * 2, ph: r() * 6})),
      jelly: Array.from({length: 3}, (_, k) => ({x: .15 + k * .33 + r() * .1, y: .2 + r() * .4, s: .8 + r() * .6, ph: r() * 6, col: ['#ff8ad8', '#b388ff', '#7df9ff'][k]})),
      weed: Array.from({length: 9}, () => ({x: r(), s: .7 + r() * .8, ph: r() * 6, col: r() < .5 ? '#2fbf71' : '#1f9e8a'})), coral: Array.from({length: 4}, () => ({x: r(), s: .8 + r() * .7, col: ['#ff7b6b', '#ff8ad8', '#ffd166'][(r() * 3) | 0]}))};
      st.mouseNear = p => st.mx < 0 ? 0 : Math.max(0, 1 - Math.hypot(p.x - st.mx, p.y - st.my) * 6); makeFish(st); return st; },
    slide(st, i, id, n){ if (!st.G) st.depth = n > 1 ? i / (n - 1) : 0; },
    tap(st, x, y){ st.scare = 1; st.sx = x; st.sy = y; for (let k = 0; k < 8; k++) st.bubbles.push({x: x + (Math.random() - .5) * .04, y, v: .003 + Math.random() * .003, r: .004 + Math.random() * .01, ph: Math.random() * 6}); },
    frame(st, g, W, H, t, dt, inp){ st.t = t; if (!st.G) st.depthV = wlerp(st.depthV, st.depth, Math.min(1, dt * .8)); st.mx = inp.mouse ? inp.px : inp.ptr.down ? inp.ptr.x : -1; st.my = inp.mouse ? inp.py : inp.ptr.y;
      if (st.G) this.gameStep(st, Math.min(dt, .05), inp, W, H);
      step(st, Math.min(dt, .05), inp, W, H); scene(st, g, W, H, t);
      const s = H / 160, font = `700 ${Math.round(4.4 * s)}px "${st.fonts.display}", system-ui`;
      for (const l of st.labels) { l.t += dt; g.globalAlpha = Math.max(0, 1 - Math.max(0, l.t - 1.8) * 2); wbubble(g, l.f.x * W, l.f.y * H - 6 * s, l.text, font, '#04263a', '#e9fbff', '#04263a', s / 4.4); g.globalAlpha = 1; }
      st.labels = st.labels.filter(l => l.t < 2.3);
      if (st.G) this.gameDraw(st, g, W, H, t);
      else { g.font = `700 ${Math.round(5 * s)}px "${st.fonts.body}", system-ui`; g.fillStyle = wrgba('#e9fbff', .7); g.textBaseline = 'bottom'; g.fillText(`${Math.round(st.depthV * 180 + 6)} m deep`, 4 * s, H - 4 * s); }
    },
    // the game: dive one metre per message you sent; dodge jellyfish, grab pearls, find the chest
    gameStep(st, dt, inp, W, H){ const G = st.G, asp = W / H, sub = st.sub;
      let tx = sub.x; const kv = (inp.keys.right ? 1 : 0) - (inp.keys.left ? 1 : 0);
      if (inp.ptr.down) tx = inp.ptr.x; else if (kv) tx = sub.x + kv * .5; else if (inp.mouse) tx = inp.px; else if (Math.abs(inp.tx) > .1) tx = sub.x + inp.tx * .4;
      sub.vx = (wcl(tx, .07, .93) - sub.x) * 7; sub.x += sub.vx * dt * (kv ? .6 : 1); sub.inv -= dt;
      if (!st.over) { st.prog = Math.min(1, st.prog + dt / st.dur); st.spawnT -= dt;
        if (st.spawnT <= 0 && st.prog < .86) { const n = st.prog > .5 && Math.random() < .35 ? 2 : 1, xs = [.15 + Math.random() * .7]; if (n > 1) xs.push(xs[0] > .5 ? xs[0] - .35 : xs[0] + .35);
          xs.forEach(x => st.objs.push({kind: 'jelly', x, y: 1.12, r: .05 + Math.random() * .02, ph: Math.random() * 6}));
          if (Math.random() < .55) st.objs.push({kind: 'pearl', x: .1 + Math.random() * .8, y: 1.25, r: .025});
          st.spawnT = wlerp(1, .62, st.prog) * (.85 + Math.random() * .3); }
        for (const m of st.marks) if (!m.done && st.prog >= m.at) { m.done = 1; G.milestone(); G.sfx('check'); }
        const depth = Math.round(st.prog * st.Dm); G.progress(st.prog, `Depth ${fmt(depth)} / ${fmt(st.Dm)} m   ${'♥'.repeat(Math.max(0, st.lives))}   Pearls ${st.pearls}`);
        if (st.prog >= 1) { st.over = 1; st.won = 1; st.openT = 0; G.sfx('check'); G.end({done: true, line: st.d.msgs ? `You reached ${fmt(st.Dm)} m: one metre for every message you sent` : 'You reached the bottom of your year'}); } }
      st.openT += dt; st.depth = st.depthV = st.prog; st.seaOff = (1 - wcl((st.prog - .84) / .16, 0, 1)) * .55;
      for (const o of st.objs) { o.y -= .45 * dt; o.ph += dt * 3; if (o.hit) continue; const d = Math.hypot((o.x - sub.x) * asp, o.y - .3);
        if (o.kind === 'pearl' && d < o.r + .035) { o.hit = 1; st.pearls++; G.sfx('coin'); }
        else if (o.kind === 'jelly' && d < o.r * .75 + .024 && sub.inv <= 0 && !st.over) { o.hit = 1; st.lives--; sub.inv = 1.3; st.flash = 1; G.sfx('crash');
          if (st.lives <= 0) { st.over = 1; G.end({done: false, line: `Stung at ${fmt(Math.round(st.prog * st.Dm))} m. The treasure surfaced anyway`}); } } }
      st.objs = st.objs.filter(o => o.y > -.15 && !(o.kind === 'pearl' && o.hit));
      if (Math.random() < .3) st.bubbles.push({x: sub.x - .04 + Math.random() * .01, y: .32, v: .003, r: .003 + Math.random() * .004, ph: Math.random() * 6}); },
    gameDraw(st, g, W, H, t){ const m = Math.min(W, H), sub = st.sub;
      for (const o of st.objs) { const x = o.x * W, y = o.y * H;
        if (o.kind === 'pearl') { const r = o.r * m; g.save(); g.globalCompositeOperation = 'lighter'; const gl = g.createRadialGradient(x, y, 0, x, y, r * 3); gl.addColorStop(0, 'rgba(255,255,255,.6)'); gl.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gl; g.fillRect(x - r * 3, y - r * 3, r * 6, r * 6); g.restore();
          const pg = g.createRadialGradient(x - r * .35, y - r * .35, r * .1, x, y, r); pg.addColorStop(0, '#ffffff'); pg.addColorStop(1, '#c9d6ff'); g.fillStyle = pg; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); continue; }
        const r = o.r * m * 1.2, pul = Math.sin(o.ph); g.globalAlpha = o.hit ? .35 : 1;
        g.save(); g.globalCompositeOperation = 'lighter'; const jg = g.createRadialGradient(x, y, 0, x, y, r * 2); jg.addColorStop(0, 'rgba(255,110,190,.45)'); jg.addColorStop(1, 'rgba(255,110,190,0)'); g.fillStyle = jg; g.fillRect(x - r * 2, y - r * 2, r * 4, r * 4); g.restore();
        g.fillStyle = 'rgba(255,120,200,.85)'; g.beginPath(); g.ellipse(x, y, r * (1 + pul * .08), r * (.78 - pul * .06), 0, Math.PI, 0); g.closePath(); g.fill();
        g.fillStyle = 'rgba(255,255,255,.55)'; g.beginPath(); g.ellipse(x - r * .3, y - r * .4, r * .22, r * .12, -.5, 0, 7); g.fill();
        g.strokeStyle = 'rgba(255,150,215,.75)'; g.lineWidth = Math.max(1.5, r * .08); for (let k = 0; k < 5; k++) { const x0 = x - r * .7 + k * r * .35; g.beginPath(); g.moveTo(x0, y); for (let q = 1; q <= 7; q++) g.lineTo(x0 + Math.sin(t * 3 + k + q * .7) * r * .15, y + q * r * .3); g.stroke(); } g.globalAlpha = 1; }
      const x = sub.x * W, y = .3 * H, w = m * .17, h = w * .5; if (sub.inv > 0 && Math.floor(t * 14) % 2) return;
      if (st.prog > .35) { g.save(); g.globalCompositeOperation = 'lighter'; const lg = g.createLinearGradient(x, y, x, y + H * .4); lg.addColorStop(0, `rgba(255,240,180,${.28 * st.prog})`); lg.addColorStop(1, 'rgba(255,240,180,0)'); g.fillStyle = lg; g.beginPath(); g.moveTo(x - w * .15, y + h * .3); g.lineTo(x + w * .15, y + h * .3); g.lineTo(x + w * .9, y + H * .4); g.lineTo(x - w * .9, y + H * .4); g.closePath(); g.fill(); g.restore(); }
      g.save(); g.translate(x, y); g.rotate(wcl(sub.vx * .15, -.3, .3));
      g.fillStyle = '#e0a800'; g.fillRect(-w * .12, -h * .85, w * .26, h * .4); g.fillStyle = '#ffd23f'; g.beginPath(); g.ellipse(0, 0, w / 2, h / 2, 0, 0, 7); g.fill();
      g.fillStyle = 'rgba(255,255,255,.5)'; g.beginPath(); g.ellipse(-w * .12, -h * .22, w * .22, h * .1, 0, 0, 7); g.fill();
      for (const px of [-.18, .05, .28]) { g.fillStyle = '#04263a'; g.beginPath(); g.arc(px * w, h * .02, h * .17, 0, 7); g.fill(); g.fillStyle = '#7df9ff'; g.beginPath(); g.arc(px * w, h * .02, h * .11, 0, 7); g.fill(); }
      g.fillStyle = '#c98a00'; const pw = h * .45 * Math.abs(Math.sin(t * 20)); g.fillRect(-w * .5 - h * .12, -pw / 2, h * .12, pw);
      g.restore(); },
    game: {
      start(st, G){ const Dm = st.d.msgs || 1000; Object.assign(st, {G, Dm, dur: 15, prog: 0, lives: 3, pearls: 0, over: 0, won: 0, openT: 0, spawnT: 1.4, objs: [], sub: {x: .5, vx: 0, inv: 0}, food: [], labels: [], marks: [.2, .4, .6, .8].map(at => ({at, done: 0}))});
        G.progress(0, `Depth 0 / ${fmt(Dm)} m   ♥♥♥   Pearls 0`);
        return {hint: st.d.msgs ? `Dive ${fmt(Dm)} m: one metre for every message you sent. Drag or use the arrows to steer. Dodge the jellyfish, grab the pearls.` : 'Dive to the bottom of your year. Drag or use the arrows to steer. Dodge the jellyfish.', pads: [['left'], ['right']], mileTop: 44}; },
      stop(st){ st.G = null; st.objs = []; st.seaOff = 0; st.over = 0; st.depthV = st.depth = 0; },
      pointer(){}
    },
    snapshot(g, W, H, key, ctx){ const st = this.init(ctx); st.depthV = whash(seedOf(key), 3) * .6; const inp = {mouse: false, ptr: {down: false}, px: 0, py: 0}; for (let k = 0; k < 90; k++) step(st, 1 / 30, inp, W, H); st.t = 3; scene(st, g, W, H, 3); }
  };
})();

/* ============================================================ STARMAP: every chat is a star
   One star per chat, sorted into spiral arms by genre and spiralling outwards from January to December.
   Drag (play mode) to spin it, tap a star to see which month and genre it came from. */
WORLDS.galaxy = (() => {
  const MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'], MON_FULL = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  function build(st){
    const d = st.d, r = rng(st.seed + 21), g = d.genres.length ? d.genres : [{name: 'Chats', share: 1}], tot = g.reduce((a, b) => a + (b.share || .1), 0), N = Math.min(1400, Math.max(120, d.chats | 0));
    const months = d.months && d.months.some(x => x) ? d.months : Array(12).fill(1), mt = months.reduce((a, b) => a + b, 0);
    const pick = (arr, u, total) => { let acc = 0; for (let i = 0; i < arr.length; i++) { acc += arr[i] / total; if (u <= acc) return i; } return arr.length - 1; };
    const arms = g.length, S = [];
    for (let i = 0; i < N; i++) { const m = pick(months, r(), mt), k = pick(g.map(x => x.share || .1), r(), tot), rad = .12 + (m + r()) / 12 * .86, th = (k / arms) * Math.PI * 2 + rad * 3.4 + (r() - .5) * .45 / (rad + .3), z = (r() - .5) * .06 * (1.2 - rad);
      S.push({x: Math.cos(th) * rad, y: Math.sin(th) * rad, z, m, k, b: .45 + r() * .55, s: r() < .06 ? 2.2 : 1 + r() * .6, col: st.cols[k % st.cols.length], tw: r() * 6}); }
    for (let i = 0; i < 260; i++) { const rad = Math.pow(r(), 2.2) * .22, th = r() * 7; S.push({x: Math.cos(th) * rad, y: Math.sin(th) * rad, z: (r() - .5) * .05, m: -1, k: -1, b: .35 + r() * .5, s: 1, col: '#ffe9c4', tw: r() * 6}); }
    st.stars = S; st.dust = Array.from({length: 500}, () => ({x: r(), y: r(), b: r() * .5 + .1}));
    st.neb = Array.from({length: 7}, (_, i) => { const k = i % arms, rad = .3 + r() * .5, th = (k / arms) * Math.PI * 2 + rad * 3.4; return {x: Math.cos(th) * rad, y: Math.sin(th) * rad, r: .18 + r() * .15, col: st.cols[k % st.cols.length]}; });
  }
  function sprite(st, col){ if (st.spr[col]) return st.spr[col]; const c = wcanvas(32, 32), g = c.getContext('2d'), gr = g.createRadialGradient(16, 16, 0, 16, 16, 16); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(.18, wrgba(col, .9)); gr.addColorStop(.5, wrgba(col, .25)); gr.addColorStop(1, wrgba(col, 0)); g.fillStyle = gr; g.fillRect(0, 0, 32, 32); return st.spr[col] = c; }
  function proj(st, p, W, H){ const cy = Math.cos(st.yaw), sy = Math.sin(st.yaw), cp = Math.cos(st.pitch), sp = Math.sin(st.pitch);
    const x = p.x * cy - p.y * sy, y = p.x * sy + p.y * cy, z = p.z; const y2 = y * cp - z * sp, z2 = y * sp + z * cp, D = 2.4, f = Math.min(W, H) * .95 * st.zoom / (D - z2 * 1.2 + y2 * 0);
    return [W / 2 + x * f, H * .5 + y2 * f, f, z2]; }
  function scene(st, g, W, H, t){
    const bg = g.createRadialGradient(W / 2, H * .5, 0, W / 2, H * .5, Math.max(W, H) * .8); bg.addColorStop(0, '#120a2e'); bg.addColorStop(1, '#03020a'); g.fillStyle = bg; g.fillRect(0, 0, W, H);
    for (const d of st.dust) { g.fillStyle = `rgba(200,210,255,${d.b * (.6 + .4 * Math.sin(t + d.x * 40))})`; g.fillRect(((d.x + st.yaw * .02) % 1 + 1) % 1 * W, d.y * H, 1, 1); }
    g.save(); g.globalCompositeOperation = 'lighter';
    for (const n of st.neb) { const [x, y, f] = proj(st, {x: n.x, y: n.y, z: 0}, W, H), r = n.r * f; const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, wrgba(n.col, .14)); gr.addColorStop(1, wrgba(n.col, 0)); g.fillStyle = gr; g.fillRect(x - r, y - r, r * 2, r * 2); }
    const [cx, cy, cf] = proj(st, {x: 0, y: 0, z: 0}, W, H), core = g.createRadialGradient(cx, cy, 0, cx, cy, cf * .22); core.addColorStop(0, 'rgba(255,240,210,.9)'); core.addColorStop(.3, 'rgba(255,190,140,.35)'); core.addColorStop(1, 'rgba(255,190,140,0)'); g.fillStyle = core; g.fillRect(cx - cf * .3, cy - cf * .3, cf * .6, cf * .6);
    st.screen = [];
    const hi = st.highlight;
    for (const s of st.stars) { const [x, y, f] = proj(st, s, W, H); if (x < -20 || y < -20 || x > W + 20 || y > H + 20) continue;
      let b = s.b * (.75 + .25 * Math.sin(t * 2 + s.tw)); if (hi >= 0) b *= s.k === hi ? 1.6 : .45; if (st.ping && st.ping.t < 1.2) { const dd = Math.hypot(x - st.ping.x, y - st.ping.y), ring = st.ping.t * Math.max(W, H) * .6; if (Math.abs(dd - ring) < 30) b *= 2.2; }
      const sz = f * .012 * s.s * (s.k >= 0 ? 1 : .7); if (sz > 2.2) { g.globalAlpha = Math.min(1, b); g.drawImage(sprite(st, s.col), x - sz * 2, y - sz * 2, sz * 4, sz * 4); g.globalAlpha = 1; }
      else { g.fillStyle = wrgba(s.col, Math.min(1, b)); g.fillRect(x - .7, y - .7, 1.6, 1.6); }
      if (s.k >= 0) st.screen.push([x, y, s]); }
    for (const sh of st.shoot) { sh.t += 1 / 60; const x = sh.x * W + sh.t * W * .8, y = sh.y * H + sh.t * H * .3, gr = g.createLinearGradient(x, y, x - W * .12, y - H * .045); gr.addColorStop(0, 'rgba(255,255,255,.9)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.strokeStyle = gr; g.lineWidth = 2; g.beginPath(); g.moveTo(x, y); g.lineTo(x - W * .12, y - H * .045); g.stroke(); }
    st.shoot = st.shoot.filter(s => s.t < .7); if (Math.random() < .004) st.shoot.push({x: Math.random() * .6, y: Math.random() * .4, t: 0});
    if (st.ping) { st.ping.t += 1 / 60; const r = st.ping.t * Math.max(W, H) * .6; g.strokeStyle = `rgba(200,220,255,${Math.max(0, .5 - st.ping.t * .4)})`; g.lineWidth = 2; g.beginPath(); g.arc(st.ping.x, st.ping.y, r, 0, 7); g.stroke(); if (st.ping.t > 1.3) st.ping = null; }
    g.restore();
    if (st.months) { g.font = `600 ${Math.max(9, Math.min(W, H) * .024)}px "${st.fonts.body}", system-ui`; g.textAlign = 'center'; g.textBaseline = 'middle';
      for (let m = 0; m < 12; m++) { const rad = .12 + (m + .5) / 12 * .86, a = st.labA + (m % 2 ? Math.PI : 0) + rad * 3.4 * .0, [x, y] = proj(st, {x: Math.cos(a) * rad, y: Math.sin(a) * rad, z: 0}, W, H); g.fillStyle = `rgba(220,230,255,${st.months * .8})`; g.fillText(MON[m], x, y); } g.textAlign = 'left'; }
  }
  return {
    dpr: 1.25,
    init(ctx){ const st = {d: ctx.data, seed: ctx.seed, fonts: ctx.fonts, cols: ctx.data.palette.concat(['#b388ff', '#64ffda', '#ffd54f', '#ff8a80', '#82b1ff']), spr: {}, yaw: 0, yawV: .05, pitch: 1.02, pitchT: 1.02, zoom: 1, zoomT: 1, highlight: -1, shoot: [], ping: null, months: 0, monthsT: 0, labA: -.6, play: false, drag: null, picked: null, labels: []}; build(st); return st; },
    slide(st, i, id){ if (st.G) return; st.zoomT = [1, 1.12, .92, 1.22, 1.04][i % 5]; st.pitchT = [1.02, .86, 1.12, .8, .95][i % 5]; st.yawV = .05 + .25; st.highlight = id === 'genres' ? 0 : -1; st.monthsT = (id === 'eras' || id === 'clock' || id === 'months') ? 1 : 0; },
    tap(st, x, y){ st.ping = {x: x * st.W, y: y * st.H, t: 0}; st.yawV += .3; },
    frame(st, g, W, H, t, dt, inp){ st.W = W; st.H = H;
      st.yawV = wlerp(st.yawV, st.G ? .03 : .05, Math.min(1, dt * .8)); if (!st.drag) st.yaw += st.yawV * dt;
      const tilt = inp.mouse ? (inp.py - .5) * .5 : (inp.ty || 0) * .4, turn = inp.mouse ? (inp.px - .5) * .4 : (inp.tx || 0) * .4;
      st.pitch = wlerp(st.pitch, wcl(st.pitchT + tilt, .35, 1.45), Math.min(1, dt * 2)); st.zoom = wlerp(st.zoom, st.zoomT, Math.min(1, dt * 1.5)); st.months = wlerp(st.months, st.G ? 0 : st.monthsT, Math.min(1, dt * 2));
      const y0 = st.yaw; st.yaw += turn * dt * .5; scene(st, g, W, H, t); if (st.G) this.gameFrame(st, g, W, H, t, dt, inp); st.yaw = y0 + turn * dt * .5;
      const s = H / 160, font = `700 ${Math.round(4.4 * s)}px "${st.fonts.display}", system-ui`;
      for (const l of st.labels) { l.t += dt; g.globalAlpha = Math.max(0, 1 - Math.max(0, l.t - 2) * 2); wbubble(g, l.x, l.y - 4 * s, l.text, font, '#0b0620', '#efeaff', '#0b0620', s / 4.4); g.globalAlpha = 1; }
      st.labels = st.labels.filter(l => l.t < 2.5);
    },
    // the game: fly a comet through twelve black holes, one per month; the ones you hit join into your constellation
    gameFrame(st, g, W, H, t, dt, inp){ const G = st.G, m = Math.min(W, H), sh = st.ship, SY = .8; st.gT += dt;
      g.fillStyle = 'rgba(3,2,12,.45)'; g.fillRect(0, 0, W, H);
      g.strokeStyle = 'rgba(200,215,255,.55)'; g.lineWidth = Math.max(1, m * .0025);
      for (const q of st.streaks) { q.y += dt * (.5 + q.z * 1.1); if (q.y > 1.05) { q.y = -.05; q.x = Math.random(); } g.globalAlpha = .25 + q.z * .5; g.beginPath(); g.moveTo(q.x * W, q.y * H); g.lineTo(q.x * W, q.y * H - m * .03 * (1 + q.z * 2)); g.stroke(); } g.globalAlpha = 1;
      if (!st.over) { let tx = sh.x; const kv = (inp.keys.right ? 1 : 0) - (inp.keys.left ? 1 : 0);
        if (inp.ptr.down) tx = inp.ptr.x; else if (kv) tx = sh.x + kv * .5; else if (inp.mouse) tx = inp.px; else if (Math.abs(inp.tx) > .1) tx = sh.x + inp.tx * .5;
        let pull = 0; for (const h of st.holes) { const dy = SY - h.y; if (!h.done && dy > 0 && dy < .3) pull += (h.x - sh.x) * 2.6 * (1 - dy / .3); }
        sh.vx = (wcl(tx, .08, .92) - sh.x) * (kv ? 4 : 7) + pull; sh.x = wcl(sh.x + sh.vx * dt, .05, .95); }
      for (const h of st.holes) { if (st.gT < h.at) continue; h.y = -.1 + (st.gT - h.at) * st.vy; const x = h.x * W, y = h.y * H, r = m * .042 * (h.hit ? Math.max(0, 1 - (st.gT - h.hitT) * 3) : 1);
        if (!h.done && h.y >= SY) { h.done = 1; if (Math.abs(h.x - sh.x) < .12) { h.hit = 1; h.hitT = st.gT; sh.warp = 1; st.caught.push(h); G.sfx('check'); G.milestone({kicker: MON_FULL[h.m], big: `${fmt(h.n)} chat${h.n === 1 ? '' : 's'}`, small: h.genre ? `Top genre: ${h.genre}` : 'in your year with Claude'}); } else G.sfx('miss'); }
        if (y > H * 1.15 || r <= 0) continue; this.hole(g, x, y, r, t, st.cols[h.m % st.cols.length], h.done && !h.hit ? .45 : 1);
        if (!h.done) { g.font = `700 ${Math.round(m * .045)}px "${st.fonts.display}", system-ui`; g.textAlign = 'center'; g.fillStyle = '#fff6d8'; g.lineWidth = 4; g.strokeStyle = 'rgba(3,2,12,.8)'; g.strokeText(MON_FULL[h.m], x, y - r * 2.3); g.fillText(MON_FULL[h.m], x, y - r * 2.3); g.textAlign = 'left'; } }
      if (!st.over || st.gT < st.endT + .2) { const s2 = m * .022 * (1 + (sh.warp || 0) * .8); this.comet(g, sh.x * W, SY * H, s2, t); sh.warp = Math.max(0, (sh.warp || 0) - dt * 2.5); }
      const c = st.caught.length; if (!st.over) G.progress(Math.min(1, st.gT / st.endT), `Months ${c} / 12`);
      if (!st.over && st.gT > st.endT) { st.over = 1; st.finT = st.gT; G.sfx('check'); }
      if (st.over) { const fp = wcl((st.gT - st.finT) / 1.1, 0, 1), pts = st.caught.slice().sort((a, b) => a.m - b.m).map(h => [h.x * W, H * (.2 + h.m / 11 * .5)]);
        g.save(); g.globalCompositeOperation = 'lighter'; g.strokeStyle = 'rgba(255,236,170,.85)'; g.lineWidth = Math.max(2, m * .005); g.beginPath();
        const seg = fp * Math.max(1, pts.length - 1); pts.forEach(([x, y], k) => { if (k === 0) g.moveTo(x, y); else if (k <= seg) g.lineTo(x, y); else if (k - 1 < seg) { const [px, py] = pts[k - 1], f = seg - (k - 1); g.lineTo(px + (x - px) * f, py + (y - py) * f); } }); g.stroke();
        pts.forEach(([x, y], k) => { const a = wcl(fp * 1.4 - k * .05, 0, 1); g.globalAlpha = a; g.drawImage(sprite(st, '#ffe9a8'), x - m * .035, y - m * .035, m * .07, m * .07); }); g.globalAlpha = 1; g.restore();
        g.font = `600 ${Math.round(m * .03)}px "${st.fonts.body}", system-ui`; g.textAlign = 'center'; g.fillStyle = 'rgba(255,246,216,.85)'; st.caught.forEach(h => g.fillText(MON[h.m], h.x * W, H * (.2 + h.m / 11 * .5) + m * .05)); g.textAlign = 'left';
        if (fp >= 1 && !st.ended) { st.ended = 1; G.end({done: true, line: c ? `You flew through ${c} of 12 months` + (c === 12 ? '. A perfect year' : '') : 'Your year, joined up'}); } } },
    hole(g, x, y, r, t, col, a){ g.save(); g.translate(x, y); g.globalAlpha = a;
      const gl = g.createRadialGradient(0, 0, r * .6, 0, 0, r * 3.2); gl.addColorStop(0, wrgba(col, .55)); gl.addColorStop(1, wrgba(col, 0)); g.fillStyle = gl; g.fillRect(-r * 3.2, -r * 3.2, r * 6.4, r * 6.4);
      g.rotate(-.3 + Math.sin(t * .8) * .05);
      for (let k = 2; k >= 0; k--) { g.strokeStyle = k === 0 ? 'rgba(255,214,150,.95)' : wrgba(col, .75 - k * .2); g.lineWidth = r * (.3 - k * .07); g.beginPath(); g.ellipse(0, 0, r * (1.6 + k * .38), r * (.5 + k * .13), 0, Math.PI, Math.PI * 2); g.stroke(); }
      g.fillStyle = '#000000'; g.beginPath(); g.arc(0, 0, r, 0, 7); g.fill();
      g.strokeStyle = 'rgba(255,240,215,.9)'; g.lineWidth = r * .12; g.beginPath(); g.arc(0, 0, r * 1.05, 0, 7); g.stroke();
      for (let k = 2; k >= 0; k--) { g.strokeStyle = k === 0 ? 'rgba(255,214,150,.95)' : wrgba(col, .75 - k * .2); g.lineWidth = r * (.3 - k * .07); g.beginPath(); g.ellipse(0, 0, r * (1.6 + k * .38), r * (.5 + k * .13), 0, 0, Math.PI); g.stroke(); }
      g.fillStyle = 'rgba(255,240,210,.9)'; for (let k = 0; k < 6; k++) { const a2 = t * 2.2 + k * 1.05; g.beginPath(); g.arc(Math.cos(a2) * r * 1.9, Math.sin(a2) * r * .6, r * .07, 0, 7); g.fill(); }
      g.restore(); },
    comet(g, x, y, s, t){ const tl = g.createLinearGradient(x, y, x, y + s * 7); tl.addColorStop(0, 'rgba(150,240,255,.85)'); tl.addColorStop(1, 'rgba(150,240,255,0)'); g.fillStyle = tl;
      g.beginPath(); g.moveTo(x - s * .8, y); g.lineTo(x + s * .8, y); g.lineTo(x + s * .2 + Math.sin(t * 9) * s * .15, y + s * 7); g.lineTo(x - s * .2 + Math.sin(t * 9) * s * .15, y + s * 7); g.closePath(); g.fill();
      g.save(); g.globalCompositeOperation = 'lighter'; const hd = g.createRadialGradient(x, y, 0, x, y, s * 2.2); hd.addColorStop(0, '#ffffff'); hd.addColorStop(.3, 'rgba(150,240,255,.95)'); hd.addColorStop(1, 'rgba(150,240,255,0)'); g.fillStyle = hd; g.fillRect(x - s * 2.2, y - s * 2.2, s * 4.4, s * 4.4); g.restore(); },
    game: {
      start(st, G){ const months = st.d.months || Array(12).fill(0), r = rng(st.seed + 99), gap = 1.0, vy = .62; let x = .5;
        const holes = MON.map((_, m) => { x = wcl(x + (r() - .5) * .7, .15, .85); return {m, x, y: -.2, at: .7 + m * gap, n: months[m] || 0, genre: (st.d.monthGenre || [])[m] || ''}; });
        Object.assign(st, {G, gT: 0, holes, vy, caught: [], over: 0, ended: 0, endT: .7 + 11 * gap + .9 / vy + .2, ship: {x: .5, vx: 0, warp: 0}, yawV: .02, zoomT: 1, pitchT: .95, labels: [],
          streaks: Array.from({length: 70}, () => ({x: Math.random(), y: Math.random(), z: Math.random()}))});
        G.progress(0, 'Months 0 / 12');
        return {hint: 'Steer your comet through each month’s black hole: drag, use the arrows or tilt. Their gravity pulls you in. 15 seconds.', pads: [['left'], ['right']], mileTop: 18}; },
      stop(st){ st.G = null; st.over = 0; st.holes = []; st.caught = []; },
      pointer(){}
    },
    snapshot(g, W, H, key, ctx){ const st = this.init(ctx); st.W = W; st.H = H; st.yaw = whash(seedOf(key), 2) * 6; st.pitch = .95; st.zoom = 1.05; scene(st, g, W, H, 1); }
  };
})();
