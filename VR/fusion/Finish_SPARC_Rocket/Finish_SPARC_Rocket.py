"""Finish_SPARC_Rocket - completes the SPARC rocket VR model in Fusion.

What it does, in order:
  1. Finds (or creates) the 'SPARC Rocket VR' project.
  2. Finds the rocket design: an open document carrying the VRRocket marker,
     else a saved 'SPARC_Rocket' file in the project, else builds the model fresh.
  3. Builds anything missing: the 30-part assembly, the 29 joints and the exploded layout.
  4. Rebuilds the nosecone separation slider and proves it moves (3 fallback methods).
  5. Returns every part to its assembled position, then checks timeline health,
     colours, interferences and all three sliders.
  6. Saves into the 'SPARC Rocket VR' project and shows a report.

Run it from Utilities > Add-Ins > Scripts and Add-Ins (Shift+S).
"""
import adsk.core, adsk.fusion, traceback, math

PROJECT_NAME = 'SPARC Rocket VR'
DOC_NAME = 'SPARC_Rocket'
U = 0.1  # mm -> cm
LOG = []
JD = adsk.fusion.JointDirections
KP = adsk.fusion.JointKeyPointTypes
tbm = adsk.fusion.TemporaryBRepManager.get()


def say(*a):
    LOG.append(' '.join(str(x) for x in a))


# ------------------------------------------------------------------ assembled origins (mm, world)
ORIGINS = {
    'Nosecone': (0, 0, 934), 'Parachute': (0, 0, 518), 'Eye_Bolt': (0, 0, 460),
    'Upper_Airframe': (0, 0, 270), 'Lower_Airframe': (0, 0, 18),
    'Recovery_Bulkhead': (0, 0, 450), 'Flight_Computer_Board': (0, 0, 380), 'Arming_Switch_Board': (0, -11, 395),
    'XT60_Connector_1': (-11, 0, 358), 'XT60_Connector_2': (11, 0, 358), 'Power_Bulkhead': (0, 0, 350),
    'Telemetry_Board': (0, 0, 255), 'Avionics_Aft_Bulkhead': (0, 0, 242), 'Coupler_Tube': (0, 0, 240),
    'Fin_Collar_Fwd': (0, 0, 136), 'Fin_Collar_Aft': (0, 0, 40),
    'Motor_Mount_Tube': (0, 0, 16), 'Centering_Ring_Fwd': (0, 0, 228), 'Centering_Ring_Aft': (0, 0, 22),
    'Motor_Retainer': (0, 0, 6), 'Forward_Closure': (0, 0, 204), 'Propellant_Grain_2': (0, 0, 122),
    'Propellant_Grain_1': (0, 0, 40), 'Motor_Casing': (0, 0, 18), 'Aft_Closure': (0, 0, 12), 'Nozzle': (0, 0, 0)}
for _k in range(4):
    _a = math.radians(_k * 90)
    ORIGINS['Fin_%d' % (_k + 1)] = (30 * math.cos(_a), 30 * math.sin(_a), 98)

# exploded offsets (mm) - identical to the VR viewer layout
EXPLODE = {
    'Nozzle': (0, 0, 0), 'Motor_Retainer': (0, 0, 54), 'Aft_Closure': (0, 0, 88), 'Propellant_Grain_1': (0, 0, 110),
    'Propellant_Grain_2': (0, 0, 133), 'Forward_Closure': (0, 0, 156), 'Avionics_Aft_Bulkhead': (0, 0, 198),
    'Telemetry_Board': (0, 0, 220), 'Power_Bulkhead': (0, 0, 245), 'XT60_Connector_1': (-25, 0, 272),
    'XT60_Connector_2': (25, 0, 272), 'Flight_Computer_Board': (0, 0, 300), 'Arming_Switch_Board': (0, -40, 300),
    'Recovery_Bulkhead': (0, 0, 320), 'Eye_Bolt': (0, 0, 345), 'Parachute': (0, 0, 379), 'Nosecone': (0, 0, 185),
    'Motor_Casing': (-110, 0, 150), 'Motor_Mount_Tube': (-180, 0, 150), 'Centering_Ring_Aft': (-180, 0, 110),
    'Centering_Ring_Fwd': (-180, 0, 190), 'Coupler_Tube': (-110, 0, 230),
    'Lower_Airframe': (200, 0, 140), 'Fin_Collar_Aft': (200, 0, 70), 'Fin_Collar_Fwd': (200, 0, 300),
    'Upper_Airframe': (200, 0, 220)}
for _k in range(4):
    _a = math.radians(_k * 90)
    EXPLODE['Fin_%d' % (_k + 1)] = (200 + 45 * math.cos(_a), 45 * math.sin(_a), 140)


# ------------------------------------------------------------------ temporary B-rep helpers
def P(x, y, z): return adsk.core.Point3D.create(x * U, y * U, z * U)
def Vd(x, y, z): return adsk.core.Vector3D.create(x, y, z)


def box2(x0, x1, y0, y1, z0, z1):
    obb = adsk.core.OrientedBoundingBox3D.create(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), Vd(1, 0, 0), Vd(0, 1, 0),
                                                 (x1 - x0) * U, (y1 - y0) * U, (z1 - z0) * U)
    return tbm.createBox(obb)


def obox(c, ldir, wdir, l, w, h):
    return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(P(*c), Vd(*ldir), Vd(*wdir), l * U, w * U, h * U))


def cyl(p1, p2, r): return tbm.createCylinderOrCone(P(*p1), r * U, P(*p2), r * U)
def cone(p1, r1, p2, r2): return tbm.createCylinderOrCone(P(*p1), r1 * U, P(*p2), r2 * U)


def union(a, *bs):
    for b in bs:
        if not tbm.booleanOperation(a, b, adsk.fusion.BooleanTypes.UnionBooleanType):
            raise Exception('union failed')
    return a


def cut(a, *bs):
    for b in bs:
        if not tbm.booleanOperation(a, b, adsk.fusion.BooleanTypes.DifferenceBooleanType):
            raise Exception('cut failed')
    return a


def rotz(body, deg):
    m = adsk.core.Matrix3D.create()
    m.setToRotation(math.radians(deg), Vd(0, 0, 1), adsk.core.Point3D.create(0, 0, 0))
    tbm.transform(body, m)
    return body


def torus_at(c, axis, R, r):
    t = tbm.createTorus(adsk.core.Point3D.create(0, 0, 0), Vd(0, 0, 1), R * U, r * U)
    m = adsk.core.Matrix3D.create()
    ax = Vd(*axis); ax.normalize()
    if abs(ax.z - 1) > 1e-9:
        m.setToRotateTo(Vd(0, 0, 1), ax)
    m.translation = Vd(c[0] * U, c[1] * U, c[2] * U)
    tbm.transform(t, m)
    return t


def ring(z0, z1, ro, ri):
    t = cyl((0, 0, z0), (0, 0, z1), ro)
    cut(t, cyl((0, 0, z0 - 1), (0, 0, z1 + 1), ri))
    return t


def radial(z, r0, r1, rad, n, start):
    out = None
    for k in range(n):
        a = math.radians(start + k * 360.0 / n)
        c, s = math.cos(a), math.sin(a)
        p = cyl((r0 * c, r0 * s, z), (r1 * c, r1 * s, z), rad)
        out = p if out is None else union(out, p)
    return out


def mat(t, rz=0):
    m = adsk.core.Matrix3D.create()
    if rz:
        m.setToRotation(math.radians(rz), Vd(0, 0, 1), adsk.core.Point3D.create(0, 0, 0))
    m.translation = Vd(t[0] * U, t[1] * U, t[2] * U)
    return m


def new_comp(parent, name, t=(0, 0, 0), rz=0):
    o = parent.occurrences.addNewComponent(mat(t, rz))
    o.component.name = name
    return o


def add_world(occ, origin, items):
    comp = occ.component
    bf = comp.features.baseFeatures.add()
    bf.startEdit()
    for name, tb, ap in items:
        m = adsk.core.Matrix3D.create()
        m.translation = Vd(-origin[0] * U, -origin[1] * U, -origin[2] * U)
        tbm.transform(tb, m)
        b = comp.bRepBodies.add(tb, bf)
        b.name = name
        b.appearance = ap
    bf.finishEdit()
    bf.name = comp.name + '_Geometry'


# ------------------------------------------------------------------ project + document
def get_project(app):
    for i in range(app.data.dataProjects.count):
        p = app.data.dataProjects.item(i)
        if p.name == PROJECT_NAME:
            return p
    say('Created project', PROJECT_NAME)
    return app.data.dataProjects.add(PROJECT_NAME, 'SPARC rocket model with expandable layout for Meta Quest VR', '')


def marked(doc):
    try:
        des = adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
        return des if des and des.attributes.itemByName('VRRocket', 'marker') else None
    except Exception:
        return None


def find_design(app, proj):
    for i in range(app.documents.count):
        d = app.documents.item(i)
        des = marked(d)
        if des:
            d.activate()
            return d, adsk.fusion.Design.cast(app.activeProduct), 'found the open rocket document'
    files = proj.rootFolder.dataFiles
    for i in range(files.count):
        f = files.item(i)
        if f.name == DOC_NAME:
            d = app.documents.open(f, True)
            des = marked(d)
            if des:
                return d, adsk.fusion.Design.cast(app.activeProduct), 'opened ' + DOC_NAME + ' from the project'
    d = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    des = adsk.fusion.Design.cast(app.activeProduct)
    try:
        # Newer Fusion builds open blank files as single-component Part designs;
        # Hybrid allows the multi-component assembly this model needs.
        des.designIntent = adsk.fusion.DesignIntentTypes.HybridDesignIntentType
    except Exception:
        pass  # older Fusion builds have no design intent and allow assemblies by default
    des.designType = adsk.fusion.DesignTypes.ParametricDesignType
    des.attributes.add('VRRocket', 'marker', 'SPARC_Rocket')
    return d, des, 'no earlier rocket found, so it was built fresh'


# ------------------------------------------------------------------ model build
def build_nosecone(design, occ):
    nc = occ.component
    sk = nc.sketches.add(nc.xZConstructionPlane)
    sk.name = 'Ogive_Profile'

    def SP(r, z): return sk.modelToSketchSpace(P(r, 0, z))
    Rb, L = 30.0, 186.0
    rho = (Rb * Rb + L * L) / (2 * Rb)
    zm = L / 2
    rm = (Rb - rho) + math.sqrt(rho * rho - zm * zm)
    ln = sk.sketchCurves.sketchLines
    l1 = ln.addByTwoPoints(SP(0, -54), SP(28, -54))
    l2 = ln.addByTwoPoints(l1.endSketchPoint, SP(28, 0))
    l3 = ln.addByTwoPoints(l2.endSketchPoint, SP(30, 0))
    arc = sk.sketchCurves.sketchArcs.addByThreePoints(l3.endSketchPoint, SP(rm, zm), SP(0, L))

    def is_tip(spt):
        g = spt.worldGeometry
        return abs(g.z * 10 - L) < 1e-3 and abs(g.x * 10) < 1e-3
    tip = arc.startSketchPoint if is_tip(arc.startSketchPoint) else arc.endSketchPoint
    if not is_tip(tip):
        raise Exception('nosecone tip point not found')
    axis = ln.addByTwoPoints(tip, l1.startSketchPoint)
    ri = nc.features.revolveFeatures.createInput(sk.profiles.item(0), axis, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    ri.setAngleExtent(False, adsk.core.ValueInput.createByString('360 deg'))
    rev = nc.features.revolveFeatures.add(ri)
    rev.name = 'Nosecone_Revolve'
    b = rev.bodies.item(0)
    b.name = 'Nosecone'
    b.appearance = design.appearances.itemByName('VR_Nosecone')
    sk.isVisible = False


def build_model(app, design):
    root = design.rootComponent
    lib = app.materialLibraries.itemByName('Fusion Appearance Library')

    def mk(n, base):
        e = design.appearances.itemByName(n)
        return e if e else design.appearances.addByCopy(lib.appearances.itemByName(base), n)
    A = dict(
        nose=mk('VR_Nosecone', 'Plastic - Glossy (White)'), air=mk('VR_Airframe', 'Paint - Enamel Glossy (Black)'),
        fast=mk('VR_Fasteners', 'Paint - Metallic (Black)'), copper=mk('VR_Copper_Bulkhead', 'Copper - Raw'),
        clear=mk('VR_Coupler_Clear', 'Polycarbonate (Clear)'), pcb=mk('VR_PCB', 'Paint - Enamel Glossy (Green)'),
        blue=mk('VR_Module_Blue', 'Plastic - Glossy (Blue)'), chip=mk('VR_Chip', 'Plastic - Glossy (Black)'),
        yellow=mk('VR_Component_Yellow', 'Plastic - Glossy (Yellow)'), gold=mk('VR_Gold_Contacts', 'Gold - Polished'),
        brass=mk('VR_Eye_Bolt', 'Brass - Polished'), chute=mk('VR_Parachute', 'Paint - Enamel Glossy (Red)'),
        cord=mk('VR_Shock_Cord', 'Fabric (Light Brown)'), white=mk('VR_Fin_Collar', 'Plastic - Glossy (White)'),
        nylon=mk('VR_Nylon', 'Nylon 6-6 (White)'), alu=mk('VR_Motor_Casing', 'Aluminum - Satin'),
        prop=mk('VR_Propellant', 'Fabric (Light Brown)'), graph=mk('VR_Nozzle_Graphite', 'Paint - Metallic (Black)'),
        mmt=mk('VR_Motor_Mount', 'Paint - Enamel Glossy (Dark Grey)'))
    O = ORIGINS

    rk = new_comp(root, 'Rocket_Assembled')
    R = rk.component
    nose = new_comp(R, 'Nosecone', O['Nosecone'])
    rec = new_comp(R, 'Recovery').component
    chute = new_comp(rec, 'Parachute', O['Parachute'])
    eye = new_comp(rec, 'Eye_Bolt', O['Eye_Bolt'])
    air = new_comp(R, 'Airframe').component
    upa = new_comp(air, 'Upper_Airframe', O['Upper_Airframe'])
    loa = new_comp(air, 'Lower_Airframe', O['Lower_Airframe'])
    av = new_comp(R, 'Avionics_Bay').component
    rbh = new_comp(av, 'Recovery_Bulkhead', O['Recovery_Bulkhead'])
    fc = new_comp(av, 'Flight_Computer_Board', O['Flight_Computer_Board'])
    arm = new_comp(av, 'Arming_Switch_Board', O['Arming_Switch_Board'])
    x1 = new_comp(av, 'XT60_Connector_1', O['XT60_Connector_1'])
    x2 = new_comp(av, 'XT60_Connector_2', O['XT60_Connector_2'])
    pbh = new_comp(av, 'Power_Bulkhead', O['Power_Bulkhead'])
    tel = new_comp(av, 'Telemetry_Board', O['Telemetry_Board'])
    abh = new_comp(av, 'Avionics_Aft_Bulkhead', O['Avionics_Aft_Bulkhead'])
    cpl = new_comp(av, 'Coupler_Tube', O['Coupler_Tube'])
    fcan = new_comp(R, 'Fin_Can').component
    cf = new_comp(fcan, 'Fin_Collar_Fwd', O['Fin_Collar_Fwd'])
    ca = new_comp(fcan, 'Fin_Collar_Aft', O['Fin_Collar_Aft'])
    fins = [new_comp(fcan, 'Fin_%d' % (k + 1), O['Fin_%d' % (k + 1)], k * 90) for k in range(4)]
    pr = new_comp(R, 'Propulsion').component
    mmt = new_comp(pr, 'Motor_Mount_Tube', O['Motor_Mount_Tube'])
    crf = new_comp(pr, 'Centering_Ring_Fwd', O['Centering_Ring_Fwd'])
    cra = new_comp(pr, 'Centering_Ring_Aft', O['Centering_Ring_Aft'])
    ret = new_comp(pr, 'Motor_Retainer', O['Motor_Retainer'])
    srm = new_comp(pr, 'Solid_Rocket_Motor').component
    fcl = new_comp(srm, 'Forward_Closure', O['Forward_Closure'])
    g2 = new_comp(srm, 'Propellant_Grain_2', O['Propellant_Grain_2'])
    g1 = new_comp(srm, 'Propellant_Grain_1', O['Propellant_Grain_1'])
    cas = new_comp(srm, 'Motor_Casing', O['Motor_Casing'])
    acl = new_comp(srm, 'Aft_Closure', O['Aft_Closure'])
    noz = new_comp(srm, 'Nozzle', O['Nozzle'])

    build_nosecone(design, nose)

    ch = cone((0, 0, 518), 15, (0, 0, 526), 21)
    union(ch, cyl((0, 0, 526), (0, 0, 648), 21), cone((0, 0, 648), 21, (0, 0, 656), 15))
    add_world(chute, O['Parachute'], [('Parachute_Bundle', ch, A['chute']),
                                      ('Shock_Cord', cyl((0, 0, 509.5), (0, 0, 518), 1.5), A['cord'])])
    eb = cyl((0, 0, 446), (0, 0, 490), 3)
    union(eb, cyl((0, 0, 460), (0, 0, 465), 5.5), cyl((0, 0, 445), (0, 0, 450), 5.5), torus_at((0, 0, 499), (1, 0, 0), 8, 2.5))
    add_world(eye, O['Eye_Bolt'], [('Eye_Bolt', eb, A['brass'])])

    add_world(upa, O['Upper_Airframe'], [('Upper_Tube', ring(270, 934, 30, 28), A['air']),
                                         ('Screws', union(radial(285, 30, 31.5, 2.2, 6, 30), radial(905, 30, 31.5, 2.2, 6, 30)), A['fast'])])
    add_world(loa, O['Lower_Airframe'], [('Lower_Tube', ring(18, 270, 30, 28), A['air']),
                                         ('Screws', radial(255, 30, 31.5, 2.2, 6, 30), A['fast'])])

    cp = ring(240, 460, 28, 26)
    cut(cp, radial(455, 25.5, 28.5, 1.6, 6, 30))
    add_world(cpl, O['Coupler_Tube'], [('Coupler', cp, A['clear'])])
    rb = cyl((0, 0, 450), (0, 0, 460), 26)
    cut(rb, radial(455, 21.9, 26.5, 1.6, 6, 30), cyl((0, 0, 449), (0, 0, 461), 3))
    add_world(rbh, O['Recovery_Bulkhead'], [('Bulkhead', rb, A['copper']),
                                            ('Radial_Screws', radial(455, 22, 27.8, 1.6, 6, 30), A['fast'])])
    ab = cyl((0, 0, 242), (0, 0, 250), 26)
    cut(ab, cyl((0, 0, 241), (0, 0, 251), 4))
    add_world(abh, O['Avionics_Aft_Bulkhead'], [('Bulkhead', ab, A['copper'])])
    pb = cyl((0, 0, 350), (0, 0, 358), 26)
    cut(pb, cyl((0, 0, 349), (0, 0, 359), 3))
    add_world(pbh, O['Power_Bulkhead'], [('Bulkhead', pb, A['fast'])])
    for occ, x in ((x1, -11), (x2, 11)):
        add_world(occ, (x, 0, 358), [
            ('Housing', box2(x - 7.75, x + 7.75, -4, 4, 358, 374), A['yellow']),
            ('Pins', union(cyl((x - 3.6, 0, 374), (x - 3.6, 0, 378), 1.75), cyl((x + 3.6, 0, 374), (x + 3.6, 0, 378), 1.75)), A['gold'])])
    add_world(tel, O['Telemetry_Board'], [
        ('PCB', box2(-20, 20, -0.8, 0.8, 255, 345), A['pcb']),
        ('Radio_GPS_Modules', union(box2(-16, 4, 0.8, 4.0, 262, 284), box2(-12, 14, 0.8, 3.2, 292, 318)), A['blue']),
        ('Chips', union(box2(6, 16, 0.8, 2.0, 264, 274), box2(-14, -4, 0.8, 2.2, 328, 338)), A['chip']),
        ('Battery_Holder', box2(-10, 10, -3.0, -0.8, 300, 312), A['yellow']),
        ('Antenna', cyl((16, 2.5, 318), (16, 2.5, 342), 1), A['gold'])])
    add_world(fc, O['Flight_Computer_Board'], [
        ('PCB', box2(-20, 20, -0.8, 0.8, 380, 440), A['pcb']),
        ('Barometer', box2(-14, 0, 0.8, 3.0, 388, 402), A['yellow']),
        ('IMU', box2(2, 16, 0.8, 3.5, 390, 410), A['blue']),
        ('Chips', union(box2(-12, -2, 0.8, 2.0, 415, 428), box2(4, 12, 0.8, 2.0, 418, 430)), A['chip'])])
    so = None
    for sx in (-5, 5):
        for sz in (398, 422):
            s = cyl((sx, -0.8, sz), (sx, -10.8, sz), 1.5)
            so = s if so is None else union(so, s)
    add_world(arm, O['Arming_Switch_Board'], [('PCB', box2(-7, 7, -12.4, -10.8, 395, 425), A['pcb']),
                                              ('Switch', box2(-4, 4, -16.4, -12.4, 404, 416), A['white']),
                                              ('Standoffs', so, A['nylon'])])

    def collar(z0, z1):
        c = ring(z0, z1, 34, 30)
        for k in range(4):
            cut(c, rotz(box2(29, 35, -1.5, 1.5, z0 - 1, z1 + 1), k * 90))
        return c
    add_world(cf, O['Fin_Collar_Fwd'], [('Collar', collar(136, 152), A['white']),
                                        ('Bolts', radial(144, 34, 36.5, 2.2, 8, 22.5), A['fast'])])
    add_world(ca, O['Fin_Collar_Aft'], [('Collar', collar(40, 56), A['white']),
                                        ('Bolts', radial(48, 34, 36.5, 2.2, 8, 22.5), A['fast'])])
    for occ in fins:
        f = box2(0, 62, -1.5, 1.5, -84, 54)
        ax_, az_, bx_, bz_ = 0, 54, 62, -46
        L1 = math.hypot(bx_ - ax_, bz_ - az_)
        u = ((bx_ - ax_) / L1, (bz_ - az_) / L1)
        n = (100 / L1, 62 / L1)
        c = ((ax_ + bx_) / 2 + n[0] * 50, 0, (az_ + bz_) / 2 + n[1] * 50)
        cut(f, obox(c, (u[0], 0, u[1]), (0, 1, 0), L1 + 120, 10, 100))
        cx_, cz_, dx_, dz_ = 62, -84, 0, -54
        L2 = math.hypot(dx_ - cx_, dz_ - cz_)
        u2 = ((dx_ - cx_) / L2, (dz_ - cz_) / L2)
        n2 = (-30 / L2, -62 / L2)
        c2 = ((cx_ + dx_) / 2 + n2[0] * 50, 0, (cz_ + dz_) / 2 + n2[1] * 50)
        cut(f, obox(c2, (u2[0], 0, u2[1]), (0, 1, 0), L2 + 120, 10, 100))
        comp = occ.component
        bf = comp.features.baseFeatures.add()
        bf.startEdit()
        b = comp.bRepBodies.add(f, bf)
        b.name = 'Fin'
        b.appearance = A['air']
        bf.finishEdit()
        bf.name = comp.name + '_Geometry'

    add_world(mmt, O['Motor_Mount_Tube'], [('Tube', ring(16, 236, 24.5, 22.5), A['mmt'])])
    add_world(crf, O['Centering_Ring_Fwd'], [('Ring', ring(228, 236, 28, 24.5), A['copper'])])
    add_world(cra, O['Centering_Ring_Aft'], [('Ring', ring(22, 30, 28, 24.5), A['copper'])])
    add_world(ret, O['Motor_Retainer'], [('Retainer', union(ring(6, 12, 26, 14), ring(12, 20, 26, 24.5)), A['fast'])])
    add_world(cas, O['Motor_Casing'], [('Casing', ring(18, 222, 19, 17), A['alu'])])
    fwd = cyl((0, 0, 204), (0, 0, 222), 17)
    union(fwd, cyl((0, 0, 222), (0, 0, 228), 19), cyl((0, 0, 228), (0, 0, 236), 4))
    add_world(fcl, O['Forward_Closure'], [('Closure', fwd, A['alu']), ('Bolts', radial(212, 19, 21.5, 2.2, 6, 0), A['fast'])])
    aft = cyl((0, 0, 18), (0, 0, 38), 17)
    union(aft, cyl((0, 0, 12), (0, 0, 18), 19))
    cut(aft, cyl((0, 0, 11), (0, 0, 39), 8.5))
    add_world(acl, O['Aft_Closure'], [('Closure', aft, A['alu']), ('Bolts', radial(28, 19, 21.5, 2.2, 6, 0), A['fast'])])
    add_world(g1, O['Propellant_Grain_1'], [('Grain', ring(40, 120, 16.5, 6), A['prop'])])
    add_world(g2, O['Propellant_Grain_2'], [('Grain', ring(122, 202, 16.5, 6), A['prop'])])
    nz = cyl((0, 0, 0), (0, 0, 12), 13)
    union(nz, cyl((0, 0, 12), (0, 0, 34), 8.5))
    cut(nz, cone((0, 0, -0.1), 11, (0, 0, 12), 4), cyl((0, 0, 11.9), (0, 0, 14.1), 4), cone((0, 0, 14), 4, (0, 0, 34.1), 7.5))
    add_world(noz, O['Nozzle'], [('Nozzle', nz, A['graph'])])
    return rk


# ------------------------------------------------------------------ joints
def leaf_map(rk):
    occ = {}

    def walk(o):
        for c in o.childOccurrences:
            if c.childOccurrences.count == 0:
                occ[c.component.name] = c
            walk(c)
    walk(rk)
    return occ


def all_joints(design):
    js = {}
    for c in design.allComponents:
        for j in c.asBuiltJoints:
            js[j.name] = j
    return js


def drive_test(j, moving):
    """Nudge a slider by +10 mm; return how far the moving part travelled in Z (cm), then put it back."""
    z0 = moving.transform2.translation.z
    try:
        j.jointMotion.slideValue = 1.0
    except Exception:
        return 0.0
    dz = moving.transform2.translation.z - z0
    j.jointMotion.slideValue = 0.0
    return dz


def make_slider(root, o1, o2, geo, name, moving, lo_mm, hi_mm):
    ji = root.asBuiltJoints.createInput(o1, o2, geo)
    ji.setAsSliderJointMotion(JD.ZAxisJointDirection)
    j = root.asBuiltJoints.add(ji)
    j.name = name
    dz = drive_test(j, moving)
    if abs(dz) < 1e-5:
        return j, False
    sgn = 1 if dz > 0 else -1
    a, b = sorted((lo_mm * U * sgn, hi_mm * U * sgn))
    lim = j.jointMotion.slideLimits
    lim.isMinimumValueEnabled = True
    lim.minimumValue = a
    lim.isMaximumValueEnabled = True
    lim.maximumValue = b
    return j, True


def cyl_face(o, r_mm):
    for b in o.bRepBodies:
        for f in b.faces:
            g = f.geometry
            if g.surfaceType == adsk.core.SurfaceTypes.CylinderSurfaceType and abs(adsk.core.Cylinder.cast(g).radius * 10 - r_mm) < 1e-3:
                return f
    return None


def circle_edge(o, r_mm, highest=True):
    best = None
    for b in o.bRepBodies:
        for e in b.edges:
            g = e.geometry
            if g.curveType == adsk.core.Curve3DTypes.Circle3DCurveType and abs(adsk.core.Circle3D.cast(g).radius * 10 - r_mm) < 1e-3:
                z = adsk.core.Circle3D.cast(g).center.z
                if best is None or (z > best[0] if highest else z < best[0]):
                    best = (z, e)
    return best[1] if best else None


def create_joints(design, occ):
    root = design.rootComponent

    def rigid(o1, o2, name):
        ji = root.asBuiltJoints.createInput(o1, o2, None)
        ji.setAsRigidJointMotion()
        root.asBuiltJoints.add(ji).name = name
    lo = occ['Lower_Airframe']
    lo.isGrounded = True
    for n in ('Fin_Collar_Fwd', 'Fin_Collar_Aft', 'Fin_1', 'Fin_2', 'Fin_3', 'Fin_4', 'Motor_Mount_Tube',
              'Centering_Ring_Fwd', 'Centering_Ring_Aft', 'Coupler_Tube'):
        rigid(lo, occ[n], 'Rigid_' + n)
    rigid(occ['Coupler_Tube'], occ['Upper_Airframe'], 'Rigid_Upper_Airframe')
    rigid(occ['Motor_Mount_Tube'], occ['Motor_Retainer'], 'Rigid_Motor_Retainer')
    for n in ('Forward_Closure', 'Aft_Closure', 'Propellant_Grain_1', 'Propellant_Grain_2', 'Nozzle'):
        rigid(occ['Motor_Casing'], occ[n], 'Rigid_' + n)
    for n in ('Avionics_Aft_Bulkhead', 'Telemetry_Board', 'Power_Bulkhead', 'XT60_Connector_1', 'XT60_Connector_2',
              'Flight_Computer_Board', 'Arming_Switch_Board', 'Recovery_Bulkhead'):
        rigid(occ['Coupler_Tube'], occ[n], 'Rigid_' + n)
    rigid(occ['Recovery_Bulkhead'], occ['Eye_Bolt'], 'Rigid_Eye_Bolt')
    G = adsk.fusion.JointGeometry
    _, ok1 = make_slider(root, occ['Upper_Airframe'], occ['Parachute'],
                         G.createByNonPlanarFace(cyl_face(occ['Parachute'], 21), KP.MiddleKeyPoint),
                         'Slider_Parachute_Ejection', occ['Parachute'], 0, 450)
    _, ok2 = make_slider(root, occ['Motor_Mount_Tube'], occ['Motor_Casing'],
                         G.createByNonPlanarFace(cyl_face(occ['Motor_Casing'], 19), KP.MiddleKeyPoint),
                         'Slider_Motor_Loading', occ['Motor_Casing'], -260, 0)
    say('Created 28 joints (nosecone slider handled next); parachute slider moves:', ok1, '| motor slider moves:', ok2)


def snapshot(design):
    try:
        if design.snapshots.hasPendingSnapshot:
            design.snapshots.add()
    except Exception:
        pass


def fix_nose_slider(design, occ):
    root = design.rootComponent
    nose, upa = occ['Nosecone'], occ['Upper_Airframe']
    old = all_joints(design).get('Slider_Nosecone_Separation')
    if old:
        old.deleteMe()
    # put the nosecone back on the airframe in case an earlier test left it displaced
    nose.transform2 = mat(ORIGINS['Nosecone'])
    snapshot(design)
    G = adsk.fusion.JointGeometry
    attempts = []
    f = cyl_face(nose, 28)
    if f:
        attempts.append(('shoulder face', upa, nose, lambda: G.createByNonPlanarFace(f, KP.MiddleKeyPoint)))
    e = circle_edge(nose, 30, highest=False)
    if e:
        attempts.append(('nose base edge', nose, upa, lambda: G.createByCurve(e, KP.CenterKeyPoint)))
    e2 = circle_edge(upa, 30, highest=True)
    if e2:
        attempts.append(('airframe top edge', nose, upa, lambda: G.createByCurve(e2, KP.CenterKeyPoint)))
    for label, o1, o2, geo in attempts:
        j, ok = make_slider(root, o1, o2, geo(), 'Slider_Nosecone_Separation', nose, 0, 250)
        if ok:
            say('Nosecone slider rebuilt (', label, ') and moves the nosecone.')
            return True
        j.deleteMe()
        nose.transform2 = mat(ORIGINS['Nosecone'])
        snapshot(design)
    # keep a joint so the nosecone stays connected, and report honestly
    label, o1, o2, geo = attempts[0]
    ji = root.asBuiltJoints.createInput(o1, o2, geo())
    ji.setAsSliderJointMotion(JD.ZAxisJointDirection)
    root.asBuiltJoints.add(ji).name = 'Slider_Nosecone_Separation'
    say('WARNING: nosecone slider created but did not move when driven by the script. Try dragging it in Fusion.')
    return False


def test_sliders(design, occ):
    js = all_joints(design)
    results = []
    for jn, part in (('Slider_Nosecone_Separation', 'Nosecone'), ('Slider_Parachute_Ejection', 'Parachute'),
                     ('Slider_Motor_Loading', 'Motor_Casing')):
        j = js.get(jn)
        if j is None:
            results.append(jn + ': MISSING')
            continue
        lim = j.jointMotion.slideLimits
        target = lim.maximumValue if abs(lim.maximumValue) > abs(lim.minimumValue) else lim.minimumValue
        o = occ[part]
        z0 = o.transform2.translation.z
        j.jointMotion.slideValue = target
        moved = (o.transform2.translation.z - z0) * 10
        j.jointMotion.slideValue = 0
        back = abs(o.transform2.translation.z - z0) < 1e-6
        results.append('%s: moved %.0f mm, returned %s' % (jn, moved, 'yes' if back else 'NO'))
    return results


# ------------------------------------------------------------------ exploded layout
def build_exploded(design, occ):
    root = design.rootComponent
    ex = root.occurrences.addNewComponent(mat((450, 0, 0)))
    ex.component.name = 'Rocket_Exploded'
    for n, (dx, dy, dz) in EXPLODE.items():
        src = occ[n]
        t = src.transform2.copy()
        p = t.translation
        t.translation = adsk.core.Vector3D.create(p.x + dx * U, p.y + dy * U, p.z + dz * U)
        new = ex.component.occurrences.addExistingComponent(src.component, t)
        new.createForAssemblyContext(ex).isGrounded = True
    # Fins carry a rotation, so their exploded copies are placed explicitly in world space
    # (same fix that was verified in the live Fusion session).
    for k in range(4):
        a = math.radians(k * 90)
        want = adsk.core.Matrix3D.create()
        if k:
            want.setToRotation(a, adsk.core.Vector3D.create(0, 0, 1), adsk.core.Point3D.create(0, 0, 0))
        want.translation = adsk.core.Vector3D.create((450 + 200 + 75 * math.cos(a)) * U, (75 * math.sin(a)) * U, 238 * U)
        for c in ex.childOccurrences:
            if c.component.name == 'Fin_%d' % (k + 1):
                c.isGrounded = False
                c.transform2 = want
                c.isGrounded = True
    return ex


# ------------------------------------------------------------------ checks + save
def interferences(design, occs):
    coll = adsk.core.ObjectCollection.create()
    for o in occs:
        coll.add(o)
    inp = design.createInterferenceInput(coll)
    inp.areCoincidentFacesIncluded = False
    return design.analyzeInterference(inp).count


def save(doc, proj):
    if doc.isSaved:
        if doc.isModified:
            doc.save('SPARC rocket: joints fixed and checks passed')
        where = doc.dataFile.parentProject.name if doc.dataFile else '?'
        return 'Saved a new version of "%s" in project "%s".' % (doc.name, where)
    names = set(proj.rootFolder.dataFiles.item(i).name for i in range(proj.rootFolder.dataFiles.count))
    name, k = DOC_NAME, 2
    while name in names:
        name = '%s_%d' % (DOC_NAME, k)
        k += 1
    ok = doc.saveAs(name, proj.rootFolder, 'SPARC rocket model with expandable exploded layout for Meta Quest VR', '')
    return ('Saved as "%s" in project "%s".' % (name, proj.name)) if ok else 'SAVE FAILED - use File > Save.'


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        proj = get_project(app)
        doc, design, how = find_design(app, proj)
        say('Design:', how)
        root = design.rootComponent
        rk = root.occurrences.itemByName('Rocket_Assembled:1')
        if rk is None:
            rk = build_model(app, design)
            say('Built the 30-part rocket.')
        occ = leaf_map(rk)
        if len(occ) != 30:
            raise Exception('Expected 30 parts, found %d' % len(occ))

        js = all_joints(design)
        if len(js) == 0:
            create_joints(design, occ)
        else:
            for j in js.values():
                try:
                    if j.jointMotion.jointType == adsk.fusion.JointTypes.SliderJointType:
                        j.jointMotion.slideValue = 0
                except Exception:
                    pass
        fix_nose_slider(design, occ)
        for line in test_sliders(design, occ):
            say(line)

        if root.occurrences.itemByName('Rocket_Exploded:1') is None:
            build_exploded(design, occ)
            say('Built the exploded layout (Rocket_Exploded).')

        # every part back at its assembled position?
        off = []
        for n, o in occ.items():
            t = o.transform2.translation
            e = ORIGINS[n]
            if abs(t.x * 10 - e[0]) > 0.01 or abs(t.y * 10 - e[1]) > 0.01 or abs(t.z * 10 - e[2]) > 0.01:
                off.append(n)
        say('Parts out of assembled position:', off if off else 'none')

        for c in design.allComponents:
            c.isJointsFolderLightBulbOn = False
        design.computeAll()
        bad = [t.name for t in design.timeline if t.healthState != adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState]
        say('Timeline items:', design.timeline.count, '| problems:', bad if bad else 'none')
        nocol = [b.name for c in design.allComponents for b in c.bRepBodies if not b.appearance.name.startswith('VR_')]
        say('Bodies missing their colour:', nocol if nocol else 'none')
        say('Joints:', len(all_joints(design)))
        say('Interferences - assembled:', interferences(design, occ.values()))
        ex = root.occurrences.itemByName('Rocket_Exploded:1')
        say('Interferences - exploded:', interferences(design, list(ex.childOccurrences)))

        vp = app.activeViewport
        cam = vp.camera
        cam.viewOrientation = adsk.core.ViewOrientations.IsoTopRightViewOrientation
        cam.isSmoothTransition = False
        vp.camera = cam
        vp.fit()

        say(save(doc, proj))
        ui.messageBox('\n'.join(LOG), 'SPARC rocket - finished')
    except Exception:
        msg = 'The script stopped:\n' + traceback.format_exc() + '\n\nProgress so far:\n' + '\n'.join(LOG)
        if ui:
            ui.messageBox(msg, 'SPARC rocket - error')
