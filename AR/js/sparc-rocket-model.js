/*
 * sparc-rocket-model.js
 * The SPARC rocket as a Three.js model: 30 parts with the same names, dimensions,
 * colours and exploded layout as the Fusion 360 assembly (SPARC_Rocket).
 * Units inside the model are millimetres with Z up (Fusion coordinates);
 * the returned `model` group converts that to metres with Y up.
 *
 *   const rocket = SparcRocket.create(THREE, { labelScale: 1 });
 *   scene.add(rocket.model);
 *   rocket.setExplode(0.5);   // 0 = assembled, 1 = fully expanded
 *   rocket.update();          // call once per frame
 */
(function (global) {
  'use strict';
  function create(T, opts) {
  opts = opts || {};
  const CYAN = 0x3fd7ea;
  const FONT = opts.font || '"Saira Semi Condensed", "Segoe UI", Arial, sans-serif';
  const LS = opts.labelScale || 1;
  const model = new T.Group(); model.scale.setScalar(0.001); model.rotation.x = -Math.PI / 2;
  model.name = 'SPARC_Rocket';
  // ---------------------------------------------------------------- materials
  function std(color, metal, rough, extra) {
    return new T.MeshStandardMaterial(Object.assign({ color: color, metalness: metal, roughness: rough, side: T.DoubleSide }, extra || {}));
  }
  function gingham() {
    const c = document.createElement('canvas'); c.width = c.height = 64;
    const g = c.getContext('2d');
    g.fillStyle = '#f7f3ef'; g.fillRect(0, 0, 64, 64);
    g.fillStyle = 'rgba(196,32,44,0.55)';
    for (let i = 0; i < 4; i++) { g.fillRect(i * 16, 0, 8, 64); g.fillRect(0, i * 16, 64, 8); }
    const t = new T.CanvasTexture(c); t.wrapS = t.wrapT = T.RepeatWrapping; t.repeat.set(10, 4); t.encoding = T.sRGBEncoding;
    return t;
  }
  const M = {
    nose: std(0xf1f2f3, 0, 0.25), air: std(0x0b0c0e, 0.35, 0.22), fast: std(0x2a2d31, 0.7, 0.4),
    copper: std(0xb8693f, 0.75, 0.35), clear: std(0xcfe9ff, 0, 0.08, { transparent: true, opacity: 0.22, depthWrite: false }),
    pcb: std(0x1d7f3a, 0.1, 0.5), blue: std(0x2443b8, 0.1, 0.4), chip: std(0x101010, 0.2, 0.5),
    yellow: std(0xe0b52a, 0.1, 0.4), gold: std(0xd9b04a, 0.9, 0.25), brass: std(0xc9a14a, 0.85, 0.3),
    cord: std(0xc9b994, 0, 0.9), white: std(0xf4f4f2, 0, 0.35), nylon: std(0xecebe4, 0, 0.6),
    alu: std(0xb7bcc2, 0.85, 0.32), prop: std(0xc9ad7f, 0, 0.85), graph: std(0x1c1d1f, 0.3, 0.55),
    mmt: std(0x3b3e43, 0.2, 0.5), chute: std(0xffffff, 0, 0.9, { map: gingham() })
  };

  // ---------------------------------------------------------------- parts table
  // [component name, label, description, exploded offset (mm, Fusion XYZ), label side, show label in exploded view]
  const DEF = [
    ['Nosecone', 'Nosecone', 'Tangent-ogive nose cone, 60 mm diameter, with a 54 mm shoulder that slides into the upper airframe.', [0, 0, 185], -1, true],
    ['Parachute', 'Parachute', 'Main recovery parachute, packed above the avionics bay and pushed out at apogee.', [0, 0, 379], 1, true],
    ['Eye_Bolt', 'Eye bolt', 'Brass eye bolt: the shock-cord anchor on the recovery bulkhead.', [0, 0, 345], -1, true],
    ['Recovery_Bulkhead', 'Recovery bulkhead', 'Forward copper bulkhead that closes the avionics bay, held by six radial screws.', [0, 0, 320], 1, true],
    ['Flight_Computer_Board', 'Flight computer', 'Flight computer PCB with barometer and IMU modules.', [0, 0, 300], 1, true],
    ['Arming_Switch_Board', 'Arming switch', 'Arming switch board on nylon standoffs behind the flight computer.', [0, -40, 300], -1, true],
    ['XT60_Connector_1', 'XT60 connector', 'XT60 power connector mounted on the power bulkhead.', [-25, 0, 272], -1, true],
    ['XT60_Connector_2', 'XT60 connector', 'XT60 power connector mounted on the power bulkhead.', [25, 0, 272], 1, false],
    ['Power_Bulkhead', 'Power bulkhead', 'Middle bulkhead between the two electronics sleds; carries the XT60s.', [0, 0, 245], 1, false],
    ['Telemetry_Board', 'Telemetry board', 'Telemetry PCB with radio and GPS modules and a whip antenna.', [0, 0, 220], 1, true],
    ['Avionics_Aft_Bulkhead', 'Avionics bulkhead', 'Aft copper bulkhead of the avionics bay.', [0, 0, 198], -1, false],
    ['Coupler_Tube', 'Coupler tube', 'Clear coupler that joins the two airframe halves and houses the avionics.', [-110, 0, 230], -1, true],
    ['Upper_Airframe', 'Upper airframe', 'Upper body tube, 60 mm diameter. Holds the parachute and the nose shoulder.', [200, 0, 220], 1, true],
    ['Lower_Airframe', 'Lower airframe', 'Lower body tube carrying the fin can and the motor mount.', [200, 0, 140], 1, true],
    ['Fin_Collar_Fwd', 'Fin collar', 'Bolted forward collar that clamps the four fins.', [200, 0, 300], 1, false],
    ['Fin_Collar_Aft', 'Fin collar', 'Bolted aft collar that clamps the four fins.', [200, 0, 70], 1, false],
    ['Fin_1', 'Fin', 'Swept trapezoidal fin, 3 mm thick, 62 mm span.', null, 1, true],
    ['Fin_2', 'Fin', 'Swept trapezoidal fin, 3 mm thick, 62 mm span.', null, 1, false],
    ['Fin_3', 'Fin', 'Swept trapezoidal fin, 3 mm thick, 62 mm span.', null, 1, false],
    ['Fin_4', 'Fin', 'Swept trapezoidal fin, 3 mm thick, 62 mm span.', null, 1, false],
    ['Motor_Mount_Tube', 'Motor mount tube', 'Inner tube that holds the motor on the rocket axis.', [-180, 0, 150], -1, true],
    ['Centering_Ring_Fwd', 'Centering ring', 'Copper centering ring between the motor tube and the airframe.', [-180, 0, 190], -1, false],
    ['Centering_Ring_Aft', 'Centering ring', 'Copper centering ring between the motor tube and the airframe.', [-180, 0, 110], -1, false],
    ['Motor_Retainer', 'Motor retainer', 'Cap that locks the motor into its mount.', [0, 0, 54], 1, false],
    ['Forward_Closure', 'Forward closure', 'Bolted forward closure of the solid motor.', [0, 0, 156], -1, true],
    ['Propellant_Grain_2', 'Propellant grain', 'BATES propellant grain, 33 mm diameter with a 12 mm core.', [0, 0, 133], 1, true],
    ['Propellant_Grain_1', 'Propellant grain', 'BATES propellant grain, 33 mm diameter with a 12 mm core.', [0, 0, 110], 1, false],
    ['Motor_Casing', 'Motor casing', 'Aluminium motor casing, 38 mm diameter.', [-110, 0, 150], -1, true],
    ['Aft_Closure', 'Aft closure', 'Bolted aft closure that seats the nozzle.', [0, 0, 88], -1, true],
    ['Nozzle', 'Nozzle', 'Graphite converging–diverging nozzle.', [0, 0, 0], 1, true]
  ];
  for (let k = 0; k < 4; k++) {
    const a = k * Math.PI / 2;
    DEF.find(d => d[0] === 'Fin_' + (k + 1))[3] = [200 + 45 * Math.cos(a), 45 * Math.sin(a), 140];
  }

  const parts = {};
  const pickables = [];
  DEF.forEach(function (d, i) {
    const g = new T.Group(); g.name = d[0]; model.add(g);
    parts[d[0]] = { name: d[0], group: g, label: d[1], desc: d[2], offset: new T.Vector3(d[3][0], d[3][1], d[3][2]),
                    side: d[4], key: d[5], order: i, manual: false };
  });

  // ---------------------------------------------------------------- geometry helpers (Fusion mm, Z up)
  function add(g, geo, mat, setup) {
    const m = new T.Mesh(geo, mat); if (setup) setup(m);
    m.userData.part = g.name; g.add(m); pickables.push(m); return m;
  }
  function cylZ(g, z0, z1, r, mat, x, y, seg) {
    return add(g, new T.CylinderGeometry(r, r, z1 - z0, seg || 40), mat, function (m) { m.rotation.x = Math.PI / 2; m.position.set(x || 0, y || 0, (z0 + z1) / 2); });
  }
  function coneZ(g, z0, r0, z1, r1, mat) {
    return add(g, new T.CylinderGeometry(r1, r0, z1 - z0, 40), mat, function (m) { m.rotation.x = Math.PI / 2; m.position.z = (z0 + z1) / 2; });
  }
  function tube(g, z0, z1, ro, ri, mat) {
    const h = z1 - z0, zc = (z0 + z1) / 2;
    add(g, new T.CylinderGeometry(ro, ro, h, 48, 1, true), mat, function (m) { m.rotation.x = Math.PI / 2; m.position.z = zc; });
    add(g, new T.CylinderGeometry(ri, ri, h, 48, 1, true), mat, function (m) { m.rotation.x = Math.PI / 2; m.position.z = zc; });
    add(g, new T.RingGeometry(ri, ro, 48), mat, function (m) { m.position.z = z0; });
    add(g, new T.RingGeometry(ri, ro, 48), mat, function (m) { m.position.z = z1; });
  }
  function box(g, x0, x1, y0, y1, z0, z1, mat) {
    return add(g, new T.BoxGeometry(x1 - x0, y1 - y0, z1 - z0), mat, function (m) { m.position.set((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); });
  }
  const pinGeo = {};
  function pins(g, z, r0, r1, rad, n, start, mat) {
    const keyG = [r1 - r0, rad].join('_');
    if (!pinGeo[keyG]) pinGeo[keyG] = new T.CylinderGeometry(rad, rad, r1 - r0, 12);
    const rm = (r0 + r1) / 2;
    for (let k = 0; k < n; k++) {
      const a = (start + k * 360 / n) * Math.PI / 180;
      add(g, pinGeo[keyG], mat, function (m) { m.rotation.z = a - Math.PI / 2; m.position.set(rm * Math.cos(a), rm * Math.sin(a), z); });
    }
  }
  function lathe(g, pts, mat, z, segs) {
    const v = pts.map(function (p) { return new T.Vector2(p[0], p[1]); });
    return add(g, new T.LatheGeometry(v, segs || 48), mat, function (m) { m.rotation.x = Math.PI / 2; m.position.z = z || 0; });
  }
  const P = function (n) { return parts[n].group; };

  // ---------------------------------------------------------------- build the rocket (same dimensions as the Fusion model)
  (function nosecone() {
    const g = P('Nosecone'), Rb = 30, L = 186, rho = (Rb * Rb + L * L) / (2 * Rb), pts = [];
    for (let i = 0; i <= 40; i++) {
      const z = L - (L * i / 40);
      pts.push([Math.max(0, (Rb - rho) + Math.sqrt(rho * rho - z * z)), z]);
    }
    lathe(g, pts, M.nose, 934, 56);
    add(g, new T.CircleGeometry(30, 56), M.nose, function (m) { m.position.z = 934; });
    cylZ(g, 880, 934, 28, M.nose);
  })();

  cylZ(P('Parachute'), 509.5, 518, 1.5, M.cord, 0, 0, 12);
  lathe(P('Parachute'), [[0, 518], [15, 518], [21, 526], [21, 648], [15, 656], [0, 656]], M.chute, 0, 40);

  (function eyeBolt() {
    const g = P('Eye_Bolt');
    cylZ(g, 446, 490, 3, M.brass, 0, 0, 20); cylZ(g, 460, 465, 5.5, M.brass, 0, 0, 6); cylZ(g, 445, 450, 5.5, M.brass, 0, 0, 6);
    add(g, new T.TorusGeometry(8, 2.5, 14, 36), M.brass, function (m) { m.rotation.y = Math.PI / 2; m.position.z = 499; });
  })();

  cylZ(P('Recovery_Bulkhead'), 450, 460, 26, M.copper);
  pins(P('Recovery_Bulkhead'), 455, 22, 27.8, 1.6, 6, 30, M.fast);

  (function fc() {
    const g = P('Flight_Computer_Board');
    box(g, -20, 20, -0.8, 0.8, 380, 440, M.pcb); box(g, -14, 0, 0.8, 3, 388, 402, M.yellow);
    box(g, 2, 16, 0.8, 3.5, 390, 410, M.blue); box(g, -12, -2, 0.8, 2, 415, 428, M.chip); box(g, 4, 12, 0.8, 2, 418, 430, M.chip);
  })();
  (function arming() {
    const g = P('Arming_Switch_Board');
    box(g, -7, 7, -12.4, -10.8, 395, 425, M.pcb); box(g, -4, 4, -16.4, -12.4, 404, 416, M.white);
    [[-5, 398], [5, 398], [-5, 422], [5, 422]].forEach(function (p) {
      add(g, new T.CylinderGeometry(1.5, 1.5, 10, 12), M.nylon, function (m) { m.position.set(p[0], -5.8, p[1]); });
    });
  })();
  [['XT60_Connector_1', -11], ['XT60_Connector_2', 11]].forEach(function (d) {
    const g = P(d[0]), x = d[1];
    box(g, x - 7.75, x + 7.75, -4, 4, 358, 374, M.yellow);
    cylZ(g, 374, 378, 1.75, M.gold, x - 3.6, 0, 16); cylZ(g, 374, 378, 1.75, M.gold, x + 3.6, 0, 16);
  });
  cylZ(P('Power_Bulkhead'), 350, 358, 26, M.fast);
  (function tel() {
    const g = P('Telemetry_Board');
    box(g, -20, 20, -0.8, 0.8, 255, 345, M.pcb); box(g, -16, 4, 0.8, 4, 262, 284, M.blue); box(g, -12, 14, 0.8, 3.2, 292, 318, M.blue);
    box(g, 6, 16, 0.8, 2, 264, 274, M.chip); box(g, -14, -4, 0.8, 2.2, 328, 338, M.chip); box(g, -10, 10, -3, -0.8, 300, 312, M.yellow);
    cylZ(g, 318, 342, 1, M.gold, 16, 2.5, 10);
  })();
  cylZ(P('Avionics_Aft_Bulkhead'), 242, 250, 26, M.copper);
  tube(P('Coupler_Tube'), 240, 460, 28, 26, M.clear);

  tube(P('Upper_Airframe'), 270, 934, 30, 28, M.air);
  pins(P('Upper_Airframe'), 285, 30, 31.5, 2.2, 6, 30, M.fast); pins(P('Upper_Airframe'), 905, 30, 31.5, 2.2, 6, 30, M.fast);
  tube(P('Lower_Airframe'), 18, 270, 30, 28, M.air);
  pins(P('Lower_Airframe'), 255, 30, 31.5, 2.2, 6, 30, M.fast);

  tube(P('Fin_Collar_Fwd'), 136, 152, 34, 30, M.white); pins(P('Fin_Collar_Fwd'), 144, 34, 36.5, 2.2, 8, 22.5, M.fast);
  tube(P('Fin_Collar_Aft'), 40, 56, 34, 30, M.white); pins(P('Fin_Collar_Aft'), 48, 34, 36.5, 2.2, 8, 22.5, M.fast);
  (function fins() {
    const s = new T.Shape(); s.moveTo(30, 152); s.lineTo(92, 52); s.lineTo(92, 14); s.lineTo(30, 44); s.closePath();
    const geo = new T.ExtrudeGeometry(s, { depth: 3, bevelEnabled: false });
    for (let k = 0; k < 4; k++) {
      const g = P('Fin_' + (k + 1));
      g.rotation.z = k * Math.PI / 2;
      add(g, geo, M.air, function (m) { m.rotation.x = Math.PI / 2; m.position.y = 1.5; });
    }
  })();

  tube(P('Motor_Mount_Tube'), 16, 236, 24.5, 22.5, M.mmt);
  tube(P('Centering_Ring_Fwd'), 228, 236, 28, 24.5, M.copper);
  tube(P('Centering_Ring_Aft'), 22, 30, 28, 24.5, M.copper);
  tube(P('Motor_Retainer'), 6, 12, 26, 14, M.fast); tube(P('Motor_Retainer'), 12, 20, 26, 24.5, M.fast);
  (function motor() {
    const f = P('Forward_Closure');
    cylZ(f, 204, 222, 17, M.alu); cylZ(f, 222, 228, 19, M.alu); cylZ(f, 228, 236, 4, M.alu, 0, 0, 16);
    pins(f, 212, 19, 21.5, 2.2, 6, 0, M.fast);
    tube(P('Propellant_Grain_2'), 122, 202, 16.5, 6, M.prop);
    tube(P('Propellant_Grain_1'), 40, 120, 16.5, 6, M.prop);
    tube(P('Motor_Casing'), 18, 222, 19, 17, M.alu);
    const a = P('Aft_Closure');
    tube(a, 18, 38, 17, 8.5, M.alu); tube(a, 12, 18, 19, 8.5, M.alu); pins(a, 28, 19, 21.5, 2.2, 6, 0, M.fast);
    lathe(P('Nozzle'), [[11, 0], [13, 0], [13, 12], [8.5, 12], [8.5, 34], [7.5, 34], [4, 14], [4, 12], [11, 0]], M.graph, 0, 40);
  })();

  // ---------------------------------------------------------------- per-part centres (model space, assembled)
  model.updateMatrixWorld(true);
  const tmpBox = new T.Box3();
  Object.values(parts).forEach(function (p) {
    const bb = new T.Box3();
    p.group.updateMatrix();
    p.group.children.forEach(function (m) {
      m.updateMatrix();
      if (!m.geometry.boundingBox) m.geometry.computeBoundingBox();
      tmpBox.copy(m.geometry.boundingBox).applyMatrix4(m.matrix).applyMatrix4(p.group.matrix);
      bb.union(tmpBox);
    });
    p.center = bb.getCenter(new T.Vector3());
    p.home = { pos: p.group.position.clone(), quat: p.group.quaternion.clone(), scale: p.group.scale.clone() };
  });

  // ---------------------------------------------------------------- labels (cyan, underlined, like the render)
  const labelMeshes = [];
  function makeLabel(p) {
    const c = document.createElement('canvas'); c.width = 512; c.height = 96;
    const g = c.getContext('2d');
    g.font = '400 54px ' + FONT; const w = Math.min(460, g.measureText(p.label).width);
    const x0 = p.side > 0 ? 22 : 512 - 22 - w;
    g.fillStyle = 'rgba(10,12,15,0.62)'; g.fillRect(x0 - 12, 12, w + 24, 62);
    g.fillStyle = '#3fd7ea'; g.textBaseline = 'alphabetic'; g.fillText(p.label, x0, 62);
    g.strokeStyle = '#3fd7ea'; g.lineWidth = 3; g.beginPath();
    if (p.side > 0) { g.moveTo(2, 80); g.lineTo(x0 + w + 10, 80); } else { g.moveTo(x0 - 10, 80); g.lineTo(510, 80); }
    g.stroke();
    const tex = new T.CanvasTexture(c); tex.encoding = T.sRGBEncoding;
    const sp = new T.Sprite(new T.SpriteMaterial({ map: tex, depthTest: false, transparent: true }));
    sp.scale.set(200 * LS, 37.5 * LS, 1); sp.renderOrder = 20; model.add(sp);
    const lineGeo = new T.BufferGeometry().setFromPoints([new T.Vector3(), new T.Vector3()]);
    const ln = new T.Line(lineGeo, new T.LineBasicMaterial({ color: CYAN, depthTest: false, transparent: true }));
    ln.renderOrder = 19; ln.frustumCulled = false; model.add(ln);
    p.sprite = sp; p.line = ln;
  }
  const fontReady = (document.fonts && document.fonts.load) ? document.fonts.load('300 56px "Saira Semi Condensed"').catch(function () {}) : Promise.resolve();
  fontReady.then(function () { Object.values(parts).forEach(makeLabel); });

  // ---------------------------------------------------------------- explode + labels
  const st = { explode: 0, labelsOn: true, selected: null, hovered: null };
  const N = DEF.length;
  const tmpV = new T.Vector3(), tmpA = new T.Vector3();
  function ease(t) { return t * t * (3 - 2 * t); }
  function update() {
    const explode = st.explode;
    Object.values(parts).forEach(function (p) {
      const pr = ease(Math.max(0, Math.min(1, (explode - 0.3 * p.order / N) / 0.7)));
      p.progress = pr;
      if (!p.manual) p.group.position.copy(p.offset).multiplyScalar(pr);
      if (!p.sprite) return;
      const show = st.labelsOn && !p.manual && ((p.key && explode > 0.55) || p.name === st.selected || p.name === st.hovered);
      p.sprite.visible = p.line.visible = show;
      if (!show) return;
      tmpA.copy(p.center).add(p.group.position);
      tmpV.set(tmpA.x + p.side * 150 * LS, tmpA.y - 60 * LS, tmpA.z + 10 * LS);
      p.sprite.position.copy(tmpV);
      const pos = p.line.geometry.attributes.position;
      pos.setXYZ(0, tmpA.x, tmpA.y, tmpA.z); pos.setXYZ(1, tmpV.x - p.side * 100 * LS, tmpV.y, tmpV.z - 7.5 * LS); pos.needsUpdate = true;
      const op = (p.name === st.selected || p.name === st.hovered) ? 1 : Math.min(1, (explode - 0.55) / 0.3);
      p.sprite.material.opacity = op; p.line.material.opacity = op * 0.8;
    });
  }
  function partAt(raycaster) {
    const vis = pickables.filter(function (m) { let o = m; while (o) { if (!o.visible) return false; o = o.parent; } return true; });
    const hit = raycaster.intersectObjects(vis, false)[0];
    return hit ? parts[hit.object.userData.part] : null;
  }
  function reset() {
    Object.values(parts).forEach(function (p) {
      if (p.group.parent !== model) model.attach(p.group);
      p.group.position.copy(p.home.pos); p.group.quaternion.copy(p.home.quat); p.group.scale.copy(p.home.scale);
      p.manual = false;
    });
    st.explode = 0; st.selected = null; st.hovered = null;
  }
  return {
    model: model, parts: parts, pickables: pickables, fontReady: fontReady, state: st,
    setExplode: function (v) { st.explode = Math.max(0, Math.min(1, v)); },
    setLabels: function (on) { st.labelsOn = !!on; },
    select: function (name) { st.selected = name || null; },
    hover: function (name) { st.hovered = name || null; },
    update: update, partAt: partAt, reset: reset,
    heightMetres: 1.12
  };
  }
  global.SparcRocket = { create: create };
})(typeof window !== 'undefined' ? window : this);
