"""Build models/*.html (viewer copies) from the original kitchen model files.

Usage: python3 tools/build.py <folder with the original models>
Each original keeps its geometry. This adds a small hook so index.html can switch features on and off,
hides the model's own controls, and stops with an error if an original changed enough that a hook no longer fits.
"""
import re, sys, pathlib
src, out = pathlib.Path(sys.argv[1]), pathlib.Path(__file__).resolve().parent.parent / 'models'
out.mkdir(exist_ok=True)

# feature -> list of (text on first line, text on last line). Every root object added in that range gets the feature.
CART = [("const pIsl = new THREE.Group()", "root.add(pIsl);")]
LIFT = [("const garG = new THREE.Group()", "root.add(liftG);")]
SHELF = ("box(len(130), 0.10, len(20), mats.cabOak, wx(267), 5.05", "jar.position.set(wx(jx), 5.29")
SINK = [("const sinkG = new THREE.Group()", "root.add(sinkG);")]
FRIDGE = [("const fridgeG = new THREE.Group()", "root.add(fridgeG);")]
OVEN = [("const ovG = new THREE.Group()", "root.add(ovG);")]
PEN = [("const islG = new THREE.Group()", "root.add(islG);")]
HOT = [("box(len(104), 0.08, len(56), mats.blackGlass, wx(602)", "box(len(36), 4.4, len(32), mats.stainless, wx(602)")]
M = {
 'existing': dict(file='kitchen_3d_model.html', root='kitchenGroup', feats={
  'column': [("const col = new THREE.Mesh", "addBox(1.05, 0.38, 1.05, mats.trim, wx(888)")],
  'fridge': [("const fridgeGroup = new THREE.Group()", "kitchenGroup.add(fridgeGroup);")],
  'cooktop': [("const rangeGroup = new THREE.Group()", "kitchenGroup.add(rangeGroup);"), ("const mwGroup = new THREE.Group()", "kitchenGroup.add(mwGroup);")],
  'pen': [("const penGroup = new THREE.Group()", "kitchenGroup.add(penGroup);")],
  'island': [("const islandGroup = new THREE.Group()", "kitchenGroup.add(islandGroup);")],
  'desk': [("const deskGroup = new THREE.Group()", "kitchenGroup.add(deskGroup);")],
  'demo': [("addWallSpan(165, 610, 198, 610", "addWallSpan(486, 528, 486, 610"), ("addPanelDoor(len(80), 6.75, wx(237)", None)],
  'base': [("addBaseDrawerAndDoor(len(66)", "addBox(len(224), 0.36, 0.08, mats.granite"), ("addBox(len(68), 2.92, len(26), mats.cherry", "addBox(len(72), 0.14, len(32), mats.granite")],
  'uppers': [("addUpperCabinet(len(100), 1.85", None), ("addUpperCabinet(len(76), 2.95, len(38), wx(696)", "addUpperCabinet(1.85, 3.3"), ("addUpperCabinet(len(84), 1.75", "addUpperCabinet(len(32), 2.95, len(38), wx(861), 5.95, wz(374)")]}),
 'option1': dict(file='kitchen_redesign_option1_3d.html', feats={
  'fridge': FRIDGE, 'ovens': OVEN, 'pen': PEN, 'sink': SINK,
  'cart': [("const pShape = new THREE.Shape()", "box(0.08, 0.72, len(44)")],
  'tall': [("const panG = new THREE.Group()", "root.add(panG);"), ("const mieleG = new THREE.Group()", "root.add(mieleG);")],
  'lift': [("box(len(68), 2.92, len(68), mats.cabSage, wx(446)", "box(len(68), 0.14, len(14), mats.marble, wx(446)"), ("const liftG = new THREE.Group()", "root.add(liftG);")],
  'dw': [("box(len(66), 2.5, 0.08, mats.stainless, wx(691)", "box(0.12, 0.06, len(46), mats.brass, wx(810)")],
  'base': [("box(len(222), 2.92, len(73), mats.cabDark", "box(len(78), 0.16, len(186)"), ("box(0.08, 0.95, len(52), mats.blackGlass, wx(811)", None)],
  'uppers': [("box(len(185), 0.12, len(16), mats.cabWalnut", None)]},
  # The original label ran to wall centre lines; show the tightest real gap instead (geometry unchanged).
  sub=[("addDim(431, 478, 580, 478, 0.25, inFmt(149), 0x1d4ed8, '#1d4ed8');", "addDim(493.1, 606.4, 578.3, 531, 0.25, '40\"', 0x1d4ed8, '#1d4ed8');"),
       ("addDim(607, 238, 607, 425, 0.25, inFmt(187)", "addDim(607, 236, 607, 425, 0.25, inFmt(189)")]),
 'option2': dict(file='kitchen_redesign_option2_peninsula_3d.html', feats={
  'fridge': FRIDGE, 'ovens': OVEN, 'pen': PEN, 'sink': SINK, 'cart': CART, 'lift': LIFT, 'cooktop': HOT,
  'tall': [("box(len(42), 8.2, len(68), mats.cabNavy, wx(282)", "box(len(104), 2.1, len(68), mats.cabNavy, wx(356)")],
  'dw': [("box(len(64), 2.5, 0.08, mats.stainless, wx(691)", "box(len(46), 0.06, 0.12, mats.brass, wx(761)")],
  'base': [("box(len(112), 2.92, len(73)", "box(len(114), 0.16"), ("box(len(222), 2.92, len(73)", "box(0.08, 2.4, len(78), mats.cabOak")],
  'uppers': [SHELF, ("box(len(175), 0.12, len(18)", None), ("box(len(36), 3.0, len(86)", "wx(848), 5.35, wz(308)")]}),
 'option3': dict(file='kitchen_redesign_option3_3d.html', feats={
  'fridge': FRIDGE, 'pen': PEN, 'sink': SINK, 'cart': CART, 'lift': LIFT, 'cooktop': HOT,
  'ovens': [("addSingleWallOven(220);", "addSingleWallOven(312);")],
  'tall': [("box(len(104), 2.1, len(68), mats.cabCharcoal, wx(418)", None)],
  'dw': [("box(len(66), 2.5, 0.08, mats.stainless, wx(691)", "box(0.12, 0.06, len(46), mats.brass, wx(810)")],
  'base': [("box(len(334), 2.92", "box(0.08, 2.4, len(78), mats.cabOak")],
  'uppers': [SHELF]},
  sub=[("addDim(486, 478, 564, 478, 0.25, inFmt(108),", "addDim(493.1, 606.4, 564, 531, 0.25, '36.5\"',")]),
 'option4': dict(file='kitchen_redesign_option4_nkba_3d.html', feats={
  'ovens': OVEN, 'sink': SINK, 'cart': CART, 'lift': LIFT,
  'fridge': [("box(len(102), 6.0, len(72), mats.stainless", "box(0.08, 2.2, 0.14, mats.brass, wx(603)")],
  'tall': [("box(len(104), 2.92, len(66), mats.cabNavy, wx(313)", "for (const px of [401, 413])"), ("box(len(1.5), 8.2, len(73), mats.cabNavy, wx(545.75)", "box(len(102), 2.1, len(72), mats.cabNavy")],
  'cooktop': [("box(len(85), 0.08, len(56), mats.blackGlass", "box(len(36), 4.4, len(32), mats.stainless, wx(735)")],
  'base': [("box(len(230.5), 2.92", "box(len(230.5), 0.16"), ("for (const [x, w, rows] of", "box(len(w * 0.5), 0.06"), ("box(len(64), 2.92, len(145)", "box(0.12, 0.06, len(30)")],
  'uppers': [SHELF, ("box(len(36), 3.0, len(86)", "wx(843), 5.1, wz(308)")],
  'pen': [("box(len(299), 2.92, len(65)", "box(len(4), 2.91, len(42)")],
  'dw': [("for (const dx of [620, 688])", "box(len(46), 0.06, 0.12, mats.brass, wx(dx)")],
  'sinkdoors': [("for (const dx of [743, 782])", "wx(dx === 743")]}),
}
# Option 5 starts from the existing kitchen: island induction, wall ovens, mixer lift, counter across the entry, gap in the peninsula
E = M['existing']['feats']
M['option5'] = dict(M['existing'], file='kitchen_redesign_option5_3d.html', feats=dict(
  {k: E[k] for k in ('fridge', 'island')},
  demo=[("addWallSpan(165, 610, 198, 610", "wx(401.5), 8.2 + (H - 8.2) / 2"), ("addWallSpan(486, 606, 486, 678", None), ("addPanelDoor(len(80), 6.75, wx(237)", None)],
  base=[("addBaseDrawerAndDoor(len(66)", "addBox(len(224), 0.36, 0.08, mats.granite"), ("addBox(len(68), 2.92, len(22), mats.cherry", "addPrism([[810, 252]")],
  pen=[("const penGroup = new THREE.Group()", "kitchenGroup.add(penGroup);"), ("addPrism([[811.3, 382.7]", "addPrism([[619.7, 571.5]")],
  newcounter=[("addBox(len(3), 2.92, len(68)", "const liftPlug = addBox"), ("addBox(len(119), 2.92, 0.05", None)],
  ovens=[("const ovenGroup = new THREE.Group()", "kitchenGroup.add(ovenGroup);")],
  coffee=[("const coffeeGroup = new THREE.Group()", "kitchenGroup.add(coffeeGroup);")],
  lift=[("const liftGroup = new THREE.Group()", "kitchenGroup.add(liftGroup);")],
  uppers=E['uppers'], microwave=[("const mwGroup = new THREE.Group()", "kitchenGroup.add(mwGroup);")]))
# Features drawn inside another object's group: (group, child material/position test) handled in the hook below.
CSS = """<style>.hud-title,.hud-right,.score,.hint,#toast{display:none!important}.preset-bar{bottom:10px}
@media(max-width:640px){.measure-label{font-size:10px!important;padding:2px 6px!important}}
.zoom{position:fixed;right:12px;top:12px;z-index:30;display:grid;gap:6px}.zoom button{width:42px;height:42px;border:0;border-radius:8px;background:rgba(20,22,28,.82);color:#fff;font:600 22px/1 Arial,sans-serif;cursor:pointer}
.preset-btn:focus-visible,.zoom button:focus-visible{outline:3px solid #fbbf24;outline-offset:1px}</style>
<meta name="robots" content="noindex,nofollow">"""

HOOK = """
      // ---- Viewer hook: messages from ../index.html switch features and carry the camera between options ----
      (function () {
        const EX = __EX__, set = (k, on) => (FEAT[k] || []).forEach(o => o.visible = on);
        const cam = EX ? desiredSpherical : ds, cur = EX ? spherical : sph;
        const K = EX ? ['radius', 'theta', 'phi'] : ['r', 't', 'p'];
        const press = (id, on, now) => { if (on !== now) document.getElementById(id).click(); };
        const check = (id, on) => { const c = document.getElementById(id); if (c.checked !== on) { c.checked = on; c.dispatchEvent(new Event('change')); } };
__EXTRA__
        const apply = s => {
          Object.keys(FEAT).forEach(k => { if (k in s) set(k, s[k]); });
          special(s);
          check('chk-ceiling', !!s.ceiling);
          document.getElementById(s.evening ? 'light-evening' : 'light-morning').click();
        };
        const zoom = f => { cam[K[0]] = Math.max(5.5, Math.min(50, cam[K[0]] * f)); };
        const z = document.createElement('div'); z.className = 'zoom';
        for (const [t, l, f] of [['+', 'Zoom in', 0.8], ['\\u2212', 'Zoom out', 1.25]]) {
          const b = document.createElement('button'); b.type = 'button'; b.textContent = t; b.setAttribute('aria-label', l); b.onclick = () => zoom(f); z.append(b);
        }
        document.body.append(z);
        const fit = () => { const a = innerWidth / innerHeight; camera.fov = a >= 1.25 ? 44 : Math.min(100, 2 * Math.atan(Math.tan(22 * Math.PI / 180) * 1.25 / a) * 180 / Math.PI); camera.updateProjectionMatrix(); };
        fit(); addEventListener('resize', fit);
        addEventListener('message', e => {
          if (e.source !== parent || !e.data) return;
          if (e.data.state) apply(e.data.state);
          if (e.data.cam) {
            const c = e.data.cam; desiredTarget.set(c[0], c[1], c[2]); target.copy(desiredTarget);
            K.forEach((k, i) => { cam[k] = cur[k] = c[3 + i]; });
            document.querySelectorAll('.preset-btn').forEach(b => b.classList.remove('active'));
          }
          if (e.data.ask === 'cam') parent.postMessage({ cam: [desiredTarget.x, desiredTarget.y, desiredTarget.z, cam[K[0]], cam[K[1]], cam[K[2]]], id: e.data.id }, '*');
        });
        if (!EX) { mats.stainless.metalness = mats.brass.metalness = 0.35; // steel reads as steel, not black
          dimG.children.forEach(o => { o.material.toneMapped = false; o.material.needsUpdate = true; }); }
        window.__feat = FEAT; window.__cam = cam;
        parent.postMessage({ ready: true }, '*');
      })();
"""
COLUMN = """
      // Existing column, at its position in the existing-kitchen model (off unless switched on)
      { const g = new THREE.Group(), m = new THREE.MeshStandardMaterial({ color: 0xd9480f, roughness: 0.6 });
        const c = new THREE.Mesh(new THREE.CylinderGeometry(0.38, 0.42, 8.8, 24), m); c.position.set(wx(888), 4.4, wz(488)); g.add(c);
        for (const [h, y] of [[0.32, 0.16], [0.38, 8.75]]) { const b = new THREE.Mesh(new THREE.BoxGeometry(1.05, h, 1.05), m); b.position.set(wx(888), y, wz(488)); g.add(b); }
        g.visible = false; root.add(g); FEAT.column = [g]; }
"""
EXTRA = {
 'existing': """        FEAT.dw = [dwGroup];
        // Sink bowls, rim and faucet are the 5th to 8th objects of the peninsula group
        FEAT.sink = penGroup.children.filter(o => o === faucet || (o.isMesh && Math.abs(o.position.z - len(28)) < 1e-6));
        const special = s => { check('chk-measures', !!s.dims); propsGroup.children.forEach(o => o.visible = o.position.x < wx(320) && o.position.z < wz(270) ? true : s.stools); };""",
 'option1': """        const special = s => { press('toggle-dims-btn', !!s.dims, dimG.visible); press('toggle-mixer-btn', !!s.mixerUp, mixerUp); press('toggle-cooktop-btn', !!s.cooktop, indOn);
          propsG.children.slice(1).forEach(o => o.visible = s.stools); };""",
 'option2': """        const special = s => { press('toggle-dims-btn', !!s.dims, dimG.visible); press('toggle-garage-btn', !!s.mixerUp, mixerUp); propsG.children.slice(1).forEach(o => o.visible = s.stools); };""",
}
EXTRA['option5'] = EXTRA['existing'].replace("const special = s => {", "const special = s => { check('chk-mixer', !!s.mixerUp); check('chk-induction', !!s.cooktop); dw2Group.visible = !!s.dw && !!s.base; liftPlug.visible = !!s.newcounter && !s.lift;")
SHELF_OUT = "        sinkG.children.filter(o => o.position.y > 5).forEach(o => { root.attach(o); FEAT.uppers.push(o); }); // shelf stays when the sink is off\n"
EXTRA['option3'] = SHELF_OUT + EXTRA['option2']
EXTRA['option4'] = EXTRA['option2'].replace("press('toggle-garage", "setTri(!!s.triangle); set('sinkdoors', s.pen); press('toggle-garage").replace("press('toggle-dims-btn', !!s.dims, dimG.visible);", "press('toggle-dims-btn', !!s.dims && !s.triangle, dimG.visible);")

EXTRA['option1'] = SHELF_OUT + EXTRA['option1']

for name, m in M.items():
    t = (src / m['file']).read_text()
    for a, b in m.get('sub', []):
        assert t.count(a) == 1, (name, a); t = t.replace(a, b)
    lines, root = t.split('\n'), m.get('root', 'root')
    before, after = {}, {}
    for feat, ranges in m['feats'].items():
        for a, b in ranges:
            i = [n for n, l in enumerate(lines) if a in l]
            assert len(i) == 1, (name, feat, a, i); i = i[0]
            j = i if b is None else next((n for n in range(i, min(i + 60, len(lines))) if b in lines[n]), None)
            assert j is not None, (name, feat, b)
            # include the closing brace of a loop whose body ends the range
            depth = sum(l.count('{') - l.count('}') for l in (re.sub(r'//.*', '', x) for x in lines[i:j + 1]))
            while depth > 0: j += 1; depth += lines[j].count('{') - lines[j].count('}')
            before.setdefault(i, []).append(f"      __n = {root}.children.length;")
            after.setdefault(j, []).append(f"      __tag('{feat}');")
    o = []
    for n, l in enumerate(lines):
        o += before.get(n, []); o.append(l); o += after.get(n, [])
    t = '\n'.join(o)
    def one(a, b):
        global t
        assert t.count(a) == 1, (name, a, t.count(a)); t = t.replace(a, b)
    decl = re.search(rf"^.*const {root} = new THREE\.Group\(\);.*$", t, re.M).group(0)
    one(decl, decl + f"\n      const FEAT = {{}}; let __n = 0; const __tag = f => (FEAT[f] = FEAT[f] || []).push(...{root}.children.slice(__n));")
    hook = HOOK.replace('__EX__', 'true' if name in ('existing', 'option5') else 'false').replace('__EXTRA__', EXTRA[name])
    one("\n      animate();\n    })();", "\n      animate();\n" + ('' if name == 'existing' else COLUMN.replace('root.add', root + '.add')) + hook + "    })();")
    one('</head>', CSS + '\n</head>')
    (out / f'{name}.html').write_text(t)
    print(name, 'ok')
