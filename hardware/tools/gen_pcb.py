#!/usr/bin/env python3
"""PCB base del ayModbusConverter MINI: esquema + placa ruteada en KiCad 8.

Placa de 70 x 58 mm atornillada al chasis.  El modulo WT32-ETH01 va enchufado
en dos zocalos de 13 pines con el eje largo VERTICAL.  El extremo del RJ45 es
el de los pines 13 y 14, que aqui quedan ARRIBA (y pequena), de modo que el
jack sale por la pared superior del chasis; el extremo de la antena WiFi queda
abajo, junto a la bornera, sin solaparse con ella.

Todo se genera desde una unica tabla de componentes y redes, asi que esquema,
netlist, BOM y placa no se pueden desincronizar.
"""
import os, csv, uuid, math

# Rutas: funciona tanto desde <repo>/hardware/tools/ como desde el directorio de
# trabajo donde se desarrollo. AYMC_OUT fuerza el destino si hace falta.
_HERE = os.path.dirname(os.path.abspath(__file__))
_INTOOLS = os.path.basename(_HERE) == "tools"
_HW   = os.path.dirname(_HERE) if _INTOOLS else "/home/claude/hw_min/hardware"
_REPO = os.path.dirname(os.path.dirname(_HERE)) if _INTOOLS else "/home/claude/aymodbusconverter"
def _sib(name):
    p = os.path.join(_HERE, name)
    return p if os.path.exists(p) else os.path.join("/home/claude", name)

OUT = os.environ.get("AYMC_OUT", _HW)
os.makedirs(OUT, exist_ok=True)
PROJ = "aymc_carrier_min"

def nu(): return str(uuid.uuid4())

# ===================================================================== cotas
BW, BH   = 70.0, 58.0        # placa reducida al minimo practico
HOLE_IN  = 5.0               # retranqueo de los taladros de fijacion
PITCH    = 2.54
ROW_GAP  = 22.86             # separacion REAL entre filas del WT32-ETH01
XA       = 8.0               # columna izquierda -> fila B (pines 14..26)
XB       = XA + ROW_GAP      # columna derecha   -> fila A (pines 1..13)
Y1       = 10.0              # pines 13 y 14, extremo del RJ45

# Cuerpo del modulo, medido sobre la foto del fabricante (confirmar con calibre)
MOD_W        = 28.5          # ancho del modulo
MOD_RJ_FACE  = 20.0          # de los pines 13/14 a la cara exterior del RJ45
MOD_RJ_EDGE  = 11.0          # de los pines 13/14 al borde de la placa del modulo
MOD_ANT_EDGE = 5.0           # de los pines 1/26 al borde del lado de la antena
MOD_CX       = (XA + XB) / 2.0

def modpad(pin):
    """Posicion del pin del modulo. Fila A (1..13) en la columna derecha con el
    pin 13 arriba; fila B (14..26) en la izquierda con el pin 14 arriba."""
    if pin <= 13:
        return (XB, Y1 + (13 - pin) * PITCH)
    return (XA, Y1 + (pin - 14) * PITCH)

MOD_Y_RJ  = Y1 - MOD_RJ_EDGE                     # borde del modulo, lado RJ45
MOD_Y_ANT = Y1 + 12 * PITCH + MOD_ANT_EDGE       # borde del modulo, lado antena

# ============================================================= componentes
COMPS = []
def add(ref, val, fp, pads, descr=""):
    COMPS.append(dict(ref=ref, val=val, fp=fp, pads=pads, descr=descr))

# --- bornera de 4 terminales, sale por la pared inferior del chasis
TY = 51.5
add("J1", "Bornera 4 vias 5.08", "TERM4",
    [(1, 40.0, TY, "RS485_A"), (2, 45.08, TY, "RS485_B"),
     (3, 50.16, TY, "+VIN"),   (4, 55.24, TY, "GND")],
    "A / B / +V(9-24Vdc) / GND")

# --- zocalos del modulo
MODNET = {1:None, 2:"GND", 3:None, 4:None, 5:"BTN", 6:"P1_DE", 7:"P1_RO",
          8:"P1_DI", 9:"GND", 10:None, 11:"GND", 12:"+5V", 13:None,
          14:"GND", 15:"LED_D", 16:None, 17:None, 18:None, 19:None, 20:None,
          21:None, 22:None, 23:"GND", 24:None, 25:None, 26:None}
padsA = [(p,) + modpad(p) + (MODNET[p],) for p in range(1, 14)]
padsB = [(p - 13,) + modpad(p) + (MODNET[p],) for p in range(14, 27)]
add("J2", "Zocalo hembra 1x13", "HDR13", padsA, "Fila A del WT32-ETH01, pines 1-13")
add("J3", "Zocalo hembra 1x13", "HDR13", padsB, "Fila B del WT32-ETH01, pines 14-26")

# --- alimentacion
add("U1", "7805 TO-220", "TO220",
    [(1,40.0,12.0,"+VIN"), (2,42.54,12.0,"GND"), (3,45.08,12.0,"+5V")],
    "Regulador +V -> 5V (admite K7805-2000R3)")
add("C2", "0.33uF", "CER254", [(1,40.0,18.0,"+VIN"), (2,42.54,18.0,"GND")], "Entrada")
add("C1", "100uF/25V", "ELEC5", [(1,52.0,12.0,"+5V"), (2,57.0,12.0,"GND")], "Salida")
add("C3", "100nF", "CER254", [(1,56.0,30.0,"+5V"), (2,56.0,32.54,"GND")], "Desacoplo MAX485")

# --- MAX485
add("U2", "MAX485 DIP-8", "DIP8",
    [(1,40.0,30.0,"RO_RAW"),   (2,40.0,32.54,"P1_DE"),
     (3,40.0,35.08,"P1_DE"),   (4,40.0,37.62,"P1_DI"),
     (5,47.62,37.62,"GND"),    (6,47.62,35.08,"RS485_A"),
     (7,47.62,32.54,"RS485_B"),(8,47.62,30.0,"+5V")],
    "Transceptor RS-485 half duplex")

add("R2", "1k",  "AXIAL254", [(1,40.0,27.78,"RO_RAW"), (2,40.0,25.24,"P1_RO")], "Divisor RO sup.")
add("R3", "2k",  "AXIAL254", [(1,44.0,25.24,"P1_RO"),  (2,44.0,22.70,"GND")],   "Divisor RO inf.")
add("R1", "120R","AXIAL254", [(1,52.0,32.54,"RS485_B"),(2,52.0,35.08,"RS485_A")],"Terminacion de linea")
add("R4", "1k",  "AXIAL254", [(1,10.0,43.0,"LED_D"),   (2,10.0,45.54,"LED_A")], "Limitador LED")
add("D1", "LED 3mm", "LED254",[(1,10.0,49.0,"LED_A"),  (2,10.0,51.54,"GND")],   "Enlace Modbus (IO2)")

# --- boton de menu / configuracion, sobre IO32 (pin 5 del modulo)
SX, SY = 21.25, 50.25        # centro del pulsador 6x6
add("S1", "Pulsador 6x6", "SW66",
    [(1, SX-3.25, SY-2.25, "BTN"), (2, SX-3.25, SY+2.25, "BTN"),
     (3, SX+3.25, SY-2.25, "GND"), (4, SX+3.25, SY+2.25, "GND")],
    "CFG: menu, AP WiFi (3 s) y valores de fabrica (10 s)")

MOUNT = [(HOLE_IN,HOLE_IN), (BW-HOLE_IN,HOLE_IN),
         (HOLE_IN,BH-HOLE_IN), (BW-HOLE_IN,BH-HOLE_IN)]

# =================================================================== rutas
# (net, capa, [(x,y), ...])  -- el cobre de GND lo resuelve el plano
F, B = "F.Cu", "B.Cu"
TRACKS = [
    # --- entrada +V, por la cara inferior y pegada al borde derecho
    ("+VIN", B, [(50.16, TY), (50.16, 55.5), (61.0, 55.5), (61.0, 15.0), (40.0, 15.0)]),
    ("+VIN", B, [(40.0, 15.0), (40.0, 18.0)]),
    ("+VIN", B, [(40.0, 15.0), (40.0, 12.0)]),
    # --- 5 V: regulador -> C1 -> MAX485, desacoplo y modulo
    ("+5V",  F, [(45.08, 12.0), (52.0, 12.0)]),
    ("+5V",  F, [(52.0, 12.0), (52.0, 26.0), (47.62, 26.0), (47.62, 30.0)]),
    ("+5V",  F, [(52.0, 26.0), (56.0, 26.0), (56.0, 30.0)]),
    ("+5V",  F, [(45.08, 12.0), (45.08, 6.0), (34.0, 6.0), (34.0, 12.54), (XB, 12.54)]),
    # --- RS-485 hacia la bornera: A cruza a B, asi que A va por la cara inferior
    ("RS485_A", F, [(52.0, 35.08), (47.62, 35.08)]),
    ("RS485_B", F, [(52.0, 32.54), (47.62, 32.54)]),
    ("RS485_A", B, [(47.62, 35.08), (50.0, 35.08), (50.0, 44.0), (40.0, 44.0), (40.0, TY)]),
    ("RS485_B", F, [(47.62, 32.54), (45.08, 32.54), (45.08, TY)]),
    # --- senales del transceptor al modulo
    ("P1_DE",  F, [(40.0, 32.54), (40.0, 35.08)]),
    ("P1_DE",  F, [(40.0, 32.54), (37.0, 32.54), (37.0, 27.78), (XB, 27.78)]),
    ("RO_RAW", F, [(40.0, 30.0), (40.0, 27.78)]),
    ("P1_RO",  F, [(40.0, 25.24), (44.0, 25.24)]),
    ("P1_RO",  F, [(40.0, 25.24), (XB, 25.24)]),
    ("P1_DI",  B, [(40.0, 37.62), (36.0, 37.62), (36.0, 22.70), (XB, 22.70)]),
    # --- boton CFG en IO32
    ("BTN", F, [(XB, 30.32), (35.0, 30.32), (35.0, 46.0), (SX-3.25, 46.0), (SX-3.25, SY-2.25)]),
    ("BTN", F, [(SX-3.25, SY-2.25), (SX-3.25, SY+2.25)]),
    # --- LED de enlace desde IO2, por el borde izquierdo
    ("LED_D", F, [(XA, 12.54), (4.5, 12.54), (4.5, 43.0), (10.0, 43.0)]),
    ("LED_A", F, [(10.0, 45.54), (10.0, 49.0)]),
]

# ================================================================ geometria
ALLPADS = []
for c in COMPS:
    for (n, x, y, net) in c["pads"]:
        ALLPADS.append((c["ref"], n, x, y, net))

NETS = sorted({p[4] for p in ALLPADS if p[4]} | {t[0] for t in TRACKS})
NETIDX = {n: i + 1 for i, n in enumerate(NETS)}

# huellas: (diametro de pad, broca)
FP = {
    "TERM4":   (2.8, 1.3), "HDR13": (1.6, 1.0), "TO220": (2.2, 1.2),
    "DIP8":    (1.6, 0.9), "ELEC5": (1.8, 1.0), "CER254": (1.6, 0.8),
    "AXIAL254":(1.6, 0.8), "LED254": (1.6, 0.8), "SW66": (1.6, 1.0),
}
FPOF = {c["ref"]: c["fp"] for c in COMPS}

# ============================================================ verificacion
def seg_pts(tr):
    return [(tr[2][i], tr[2][i + 1]) for i in range(len(tr[2]) - 1)]

def dist_pt_seg(p, a, b):
    ax, ay = a; bx, by = b; px, py = p
    dx, dy = bx - ax, by - ay
    if dx == 0 and dy == 0:
        return math.hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))

def segs_cross(a, b, c, d):
    def o(p, q, r):
        v = (q[1]-p[1])*(r[0]-q[0]) - (q[0]-p[0])*(r[1]-q[1])
        return 0 if abs(v) < 1e-9 else (1 if v > 0 else 2)
    return o(a,b,c) != o(a,b,d) and o(c,d,a) != o(c,d,b)

POWER = ("+5V", "+VIN", "GND")
def wof(net): return 0.8 if net in POWER else 0.25
CLEAR = 0.20
problemas = []

# 1. pads solapados
for i in range(len(ALLPADS)):
    for j in range(i + 1, len(ALLPADS)):
        r1, n1, x1, y1_, _ = ALLPADS[i]
        r2, n2, x2, y2_, _ = ALLPADS[j]
        d = math.hypot(x1 - x2, y1_ - y2_)
        rr = (FP[FPOF[r1]][0] + FP[FPOF[r2]][0]) / 2.0
        if d < rr + 0.2:
            problemas.append(f"pads muy juntos: {r1}.{n1} y {r2}.{n2} a {d:.2f} mm")

# 2. pistas que pasan sobre pads ajenos
for tr in TRACKS:
    net, layer, _ = tr
    for (ref, n, px, py, pnet) in ALLPADS:
        if pnet == net:
            continue
        rad = FP[FPOF[ref]][0] / 2.0
        for a, b in seg_pts(tr):
            if dist_pt_seg((px, py), a, b) < rad + wof(net) / 2 + CLEAR:
                problemas.append(f"pista {net} ({layer}) roza el pad {ref}.{n} de {pnet}")
                break

# 3. cruces entre pistas de distinta red en la misma capa
for i in range(len(TRACKS)):
    for j in range(i + 1, len(TRACKS)):
        if TRACKS[i][0] == TRACKS[j][0] or TRACKS[i][1] != TRACKS[j][1]:
            continue
        for a, b in seg_pts(TRACKS[i]):
            for c2, d2 in seg_pts(TRACKS[j]):
                if segs_cross(a, b, c2, d2):
                    problemas.append(
                        f"cruce en {TRACKS[i][1]}: {TRACKS[i][0]} con {TRACKS[j][0]} cerca de {a}")

# 4. conectividad: cada pad con red toca una pista, o es GND (plano)
for (ref, n, px, py, pnet) in ALLPADS:
    if not pnet or pnet == "GND":
        continue
    if not any(dist_pt_seg((px, py), a, b) < 0.4
               for tr in TRACKS if tr[0] == pnet for a, b in seg_pts(tr)):
        problemas.append(f"pad sin pista: {ref}.{n} ({pnet})")

# 5. componentes dentro de la placa
for (ref, n, px, py, pnet) in ALLPADS:
    if not (2 <= px <= BW - 2 and 2 <= py <= BH - 2):
        problemas.append(f"pad fuera de la placa: {ref}.{n} en ({px},{py})")

# 6. mecanica del modulo enchufado
if MOD_Y_RJ > 0:
    problemas.append(f"el RJ45 no sobresale del borde superior ({MOD_Y_RJ:.1f} mm dentro)")
if MOD_Y_ANT > TY - 4.0:
    problemas.append(f"el extremo de la antena pisa la bornera ({MOD_Y_ANT:.1f} > {TY-4:.1f})")
for (ref, n, px, py, pnet) in ALLPADS:
    if ref in ("J2", "J3"):
        continue
    if MOD_Y_RJ <= py <= MOD_Y_ANT and MOD_CX - MOD_W/2 <= px <= MOD_CX + MOD_W/2:
        if ref not in ("R4",):          # solo se admiten pasivos tumbados
            problemas.append(f"{ref}.{n} queda debajo del modulo")
# taladros de fijacion contra pads
for (hx, hy) in MOUNT:
    for (ref, n, px, py, pnet) in ALLPADS:
        if math.hypot(hx - px, hy - py) < 1.6 + FP[FPOF[ref]][0] / 2 + 0.3:
            problemas.append(f"taladro ({hx},{hy}) muy cerca de {ref}.{n}")

# 7. contraste contra el firmware: src/board.h manda
BOARD_H = os.path.join(_REPO, "src", "board.h")
MODGPIO = {5:32, 6:33, 7:5, 8:17, 15:2}      # pin del modulo -> GPIO del ESP32
ESPERA  = {"PIN_RS485_RX":"P1_RO", "PIN_RS485_TX":"P1_DI", "PIN_RS485_DE":"P1_DE",
           "PIN_BUTTON":"BTN", "PIN_LED_ACT":"LED_D"}
if os.path.exists(BOARD_H):
    fw = {}
    for ln in open(BOARD_H):
        t = ln.split()
        if len(t) >= 3 and t[0] == "#define" and t[1] in ESPERA:
            try: fw[t[1]] = int(t[2])
            except ValueError: pass
    for macro, net in ESPERA.items():
        if macro not in fw:
            problemas.append(f"board.h no define {macro}"); continue
        pin = next((p for p, gp in MODGPIO.items() if gp == fw[macro]), None)
        if pin is None or MODNET.get(pin) != net:
            problemas.append(f"board.h: {macro}=IO{fw[macro]} no cuadra con {net} "
                             f"(la placa lo lleva al pin {pin})")
else:
    problemas.append(f"no encuentro {BOARD_H}: no se pudo contrastar el firmware")

print("=== VERIFICACION DEL RUTEADO ===")
if problemas:
    for p in sorted(set(problemas)):
        print("  [X]", p)
else:
    print("  sin incidencias")
print(f"\ncomponentes {len(COMPS)}  pads {len(ALLPADS)}  redes {len(NETS)}"
      f"  pistas {len(TRACKS)}")
print("redes:", ", ".join(NETS))
print(f"modulo: cuerpo y {MOD_Y_RJ:+.1f} .. {MOD_Y_ANT:+.1f} mm"
      f"  | cara del RJ45 en y {Y1-MOD_RJ_FACE:+.1f} mm"
      f"  ({MOD_RJ_FACE-Y1:.1f} mm fuera del borde superior)")

# =============================================================== .kicad_pcb
def centroid(pads):
    return (sum(p[1] for p in pads) / len(pads), sum(p[2] for p in pads) / len(pads))

LAYERS = """	(layers
		(0 "F.Cu" signal)
		(31 "B.Cu" signal)
		(32 "B.Adhes" user "B.Adhesive")
		(33 "F.Adhes" user "F.Adhesive")
		(34 "B.Paste" user)
		(35 "F.Paste" user)
		(36 "B.SilkS" user "B.Silkscreen")
		(37 "F.SilkS" user "F.Silkscreen")
		(38 "B.Mask" user)
		(39 "F.Mask" user)
		(40 "Dwgs.User" user "User.Drawings")
		(41 "Cmts.User" user "User.Comments")
		(42 "Eco1.User" user "User.Eco1")
		(43 "Eco2.User" user "User.Eco2")
		(44 "Edge.Cuts" user)
		(45 "Margin" user)
		(46 "B.CrtYd" user "B.Courtyard")
		(47 "F.CrtYd" user "F.Courtyard")
		(48 "B.Fab" user)
		(49 "F.Fab" user)
	)"""

def fx(v): return f"{v:.4f}"

out = ['(kicad_pcb', '\t(version 20240108)', '\t(generator "pcbnew")',
       '\t(generator_version "8.0")',
       '\t(general (thickness 1.6) (legacy_teardrops no))', '\t(paper "A4")',
       LAYERS,
       '\t(setup (pad_to_mask_clearance 0) (allow_soldermask_bridges_in_footprints no))',
       '\t(net 0 "")']
for n in NETS:
    out.append(f'\t(net {NETIDX[n]} "{n}")')

TXT = '(effects (font (size 1 1) (thickness 0.15)))'
for c in COMPS:
    pads = c["pads"]
    cx, cy = centroid(pads)
    dia, drill = FP[c["fp"]]
    xs = [p[1] for p in pads]; ys = [p[2] for p in pads]
    w = max(xs) - min(xs) + dia + 1.0
    h = max(ys) - min(ys) + dia + 1.0
    out.append(f'\t(footprint "aymc:{c["fp"]}"')
    out.append(f'\t\t(layer "F.Cu")')
    out.append(f'\t\t(uuid "{nu()}")')
    out.append(f'\t\t(at {fx(cx)} {fx(cy)})')
    out.append(f'\t\t(descr "{c["descr"]}")')
    out.append(f'\t\t(attr through_hole)')
    out.append(f'\t\t(property "Reference" "{c["ref"]}" (at 0 {fx(-h/2-1.2)} 0) '
               f'(layer "F.SilkS") (uuid "{nu()}") {TXT})')
    out.append(f'\t\t(property "Value" "{c["val"]}" (at 0 {fx(h/2+1.2)} 0) '
               f'(layer "F.Fab") (uuid "{nu()}") {TXT})')
    x0, y0, x1, y1 = -w/2, -h/2, w/2, h/2
    for (ax, ay, bx, by) in ((x0,y0,x1,y0), (x1,y0,x1,y1), (x1,y1,x0,y1), (x0,y1,x0,y0)):
        out.append(f'\t\t(fp_line (start {fx(ax)} {fx(ay)}) (end {fx(bx)} {fx(by)}) '
                   f'(stroke (width 0.12) (type solid)) (layer "F.SilkS") (uuid "{nu()}"))')
    for (pn, px, py, net) in pads:
        shape = "rect" if pn == 1 else "circle"
        netref = (f'(net {NETIDX[net]} "{net}")' if net else "")
        out.append(f'\t\t(pad "{pn}" thru_hole {shape} (at {fx(px-cx)} {fx(py-cy)}) '
                   f'(size {fx(dia)} {fx(dia)}) (drill {fx(drill)}) '
                   f'(layers "*.Cu" "*.Mask") {netref} (uuid "{nu()}"))')
    out.append('\t)')

for (hx, hy) in MOUNT:
    out.append(f'\t(footprint "aymc:MountingHole_M3"')
    out.append(f'\t\t(layer "F.Cu") (uuid "{nu()}") (at {fx(hx)} {fx(hy)})')
    out.append(f'\t\t(attr through_hole exclude_from_pos_files exclude_from_bom)')
    out.append(f'\t\t(property "Reference" "" (at 0 -3 0) (layer "F.SilkS") '
               f'(uuid "{nu()}") {TXT})')
    out.append(f'\t\t(pad "" np_thru_hole circle (at 0 0) (size 3.2 3.2) (drill 3.2) '
               f'(layers "F&B.Cu" "*.Mask") (uuid "{nu()}"))')
    out.append('\t)')

for (ax, ay, bx, by) in ((0,0,BW,0), (BW,0,BW,BH), (BW,BH,0,BH), (0,BH,0,0)):
    out.append(f'\t(gr_line (start {fx(ax)} {fx(ay)}) (end {fx(bx)} {fx(by)}) '
               f'(stroke (width 0.1) (type solid)) (layer "Edge.Cuts") (uuid "{nu()}"))')

# contorno del modulo y del RJ45 en la capa de comentarios
def box(x0, y0, x1, y1, layer="Cmts.User", wdt=0.15):
    for (ax, ay, bx, by) in ((x0,y0,x1,y0),(x1,y0,x1,y1),(x1,y1,x0,y1),(x0,y1,x0,y0)):
        out.append(f'\t(gr_line (start {fx(ax)} {fx(ay)}) (end {fx(bx)} {fx(by)}) '
                   f'(stroke (width {wdt}) (type solid)) (layer "{layer}") (uuid "{nu()}"))')
box(MOD_CX - MOD_W/2, MOD_Y_RJ, MOD_CX + MOD_W/2, MOD_Y_ANT)
box(MOD_CX - 8.0, Y1 - MOD_RJ_FACE, MOD_CX + 8.0, Y1 - MOD_RJ_FACE + 16.0)
out.append(f'\t(gr_text "WT32-ETH01 (RJ45 hacia arriba)" (at {fx(MOD_CX)} {fx(MOD_Y_ANT-2.0)} 0) '
           f'(layer "Cmts.User") (uuid "{nu()}") (effects (font (size 1.2 1.2) (thickness 0.2))))')

for (net, layer, pts) in TRACKS:
    wdt = wof(net)
    for i in range(len(pts) - 1):
        (ax, ay), (bx, by) = pts[i], pts[i + 1]
        if (ax, ay) == (bx, by):
            continue
        out.append(f'\t(segment (start {fx(ax)} {fx(ay)}) (end {fx(bx)} {fx(by)}) '
                   f'(width {wdt}) (layer "{layer}") (net {NETIDX[net]}) (uuid "{nu()}"))')

for lay in ("F.Cu", "B.Cu"):
    out.append(f'\t(zone (net {NETIDX["GND"]}) (net_name "GND") (layer "{lay}") '
               f'(uuid "{nu()}") (name "GND") (hatch edge 0.5)')
    out.append('\t\t(connect_pads (clearance 0.5))')
    out.append('\t\t(min_thickness 0.25) (filled_areas_thickness no)')
    out.append('\t\t(fill yes (thermal_gap 0.5) (thermal_bridge_width 0.5))')
    out.append('\t\t(polygon (pts (xy 0.3 0.3) (xy {} 0.3) (xy {} {}) (xy 0.3 {})))'
               .format(fx(BW-0.3), fx(BW-0.3), fx(BH-0.3), fx(BH-0.3)))
    out.append('\t)')
out.append(')')

pcb = "\n".join(out) + "\n"
open(os.path.join(OUT, f"{PROJ}.kicad_pcb"), "w").write(pcb)

d = 0; mn = 0; ins = False; prev = ""
for ch in pcb:
    if ch == '"' and prev != "\\": ins = not ins
    if not ins:
        if ch == "(": d += 1
        elif ch == ")":
            d -= 1; mn = min(mn, d)
    prev = ch
print(f"\n.kicad_pcb: {len(pcb)} bytes, parentesis {d} (min {mn})")

with open(os.path.join(OUT, "netlist.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["Red", "Nodos"])
    for n in NETS:
        nodos = [f"{r}.{p}" for (r, p, x, y, net) in ALLPADS if net == n]
        w.writerow([n, " / ".join(nodos)])

with open(os.path.join(OUT, "bom.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Ref", "Valor", "Huella", "Descripcion"])
    for c in COMPS:
        w.writerow([c["ref"], c["val"], c["fp"], c["descr"]])
print("netlist.csv y bom.csv regenerados")
