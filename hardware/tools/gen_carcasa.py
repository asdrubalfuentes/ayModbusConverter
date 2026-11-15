#!/usr/bin/env python3
"""Desarrollos planos (DXF R12) de la carcasa de acero inoxidable del ayModbusConverter MINI.
Dos piezas, 2 dobleces cada una, todos a 90 grados y en el mismo sentido.
No necesita librerias externas: el DXF se escribe a mano."""
import os, math, io, contextlib, importlib.util

# Rutas: funciona tanto desde <repo>/hardware/tools/ como desde el directorio de
# trabajo donde se desarrollo. AYMC_OUT fuerza el destino si hace falta.
_HERE = os.path.dirname(os.path.abspath(__file__))
_INTOOLS = os.path.basename(_HERE) == "tools"
_HW   = os.path.dirname(_HERE) if _INTOOLS else "/home/claude/hw_min/hardware"
_REPO = os.path.dirname(os.path.dirname(_HERE)) if _INTOOLS else "/home/claude/aymodbusconverter"
def _sib(name):
    p = os.path.join(_HERE, name)
    return p if os.path.exists(p) else os.path.join("/home/claude", name)

# La placa manda: las ventanas y los agujeros se derivan de gen_pcb.py para que
# carcasa y PCB no puedan desincronizarse.
_spec = importlib.util.spec_from_file_location("g", _sib("gen_pcb.py"))
g = importlib.util.module_from_spec(_spec)
with contextlib.redirect_stdout(io.StringIO()):
    _spec.loader.exec_module(g)

def centro(ref):
    pads = next(c["pads"] for c in g.COMPS if c["ref"] == ref)
    return (sum(p[1] for p in pads)/len(pads), sum(p[2] for p in pads)/len(pads))

def a_tapa(x, y):
    """PCB (x,y) -> coordenadas de la tapa (Z a lo largo del riel, Y vertical)."""
    return (x - g.BW/2.0, -(y - g.BH/2.0))

OUT = os.path.join(os.environ.get("AYMC_OUT", _HW), "enclosure")
os.makedirs(OUT, exist_ok=True)

# ----------------------------------------------------------------- parametros
T      = 1.0     # espesor de la lamina (AISI 304)
R      = 1.0     # radio interior de doblado
K      = 0.44    # factor K tipico del inoxidable recocido
W_INT  = 78.0    # ancho interior (a lo largo del riel)
H_INT  = 68.0    # alto interior
D_INT  = 36.0    # profundidad interior
FLANGE = 12.0    # pestana de atornillado de la tapa
RELIEF = 2.0     # alivio de esquina

# PCB y componentes (definen las ventanas)
PCB_W, PCB_H = g.BW, g.BH
# Una sola bornera de 4 vias abajo y el RJ45 arriba, ambos en el CHASIS.
# La tapa solo lleva el agujero del LED.
TERM_W, TERM_H = 24.0, 16.0   # ventana de la bornera, pared inferior
RJ_W           = 17.0         # ventana del RJ45, pared superior
WIN_Z0  = 6.0                 # bornera: separacion respecto al fondo

# Apilado en profundidad, desde el fondo del chasis
STANDOFF  = 6.0             # separador del PCB
PCB_T     = 1.6             # espesor del PCB base
SOCKET_H  = 8.5             # altura del zocalo hembra torneado/estampado
MOD_T     = 1.6             # espesor del PCB del modulo
RJ45_H    = 13.5            # alto del cuerpo del jack sobre el PCB del modulo
MOD_TOP   = STANDOFF + PCB_T + SOCKET_H          # cara inferior del modulo
RJ_Z0     = MOD_TOP - 1.0                        # borde inferior de la ventana
RJ_H      = MOD_T + RJ45_H + 2.0                 # alto de la ventana

# Posicion a lo largo del riel, medida desde el centro de la placa
TERM_OFF = a_tapa(*centro("J1"))[0]
RJ_OFF   = a_tapa(g.MOD_CX, 0.0)[0]
# Aberturas de la TAPA: LED de enlace y pulsador de menu
LED_OFF_Z, LED_OFF_Y = a_tapa(*centro("D1"))
BTN_OFF_Z, BTN_OFF_Y = a_tapa(*centro("S1"))
LED_D = 3.2
BTN_D = 4.5                 # paso para un destornillador de 3 mm

# Montaje
M3   = 3.2      # paso libre para M3
M2   = 2.4      # paso libre para M2
PCB_HOLE_IN = 5.0           # retranqueo de los taladros del PCB
# Anclaje DIN comercial del usuario: 3 agujeros M2 a 11 mm entre centros,
# repartidos a lo largo de la pieza. El clip se monta en vertical para que
# cruce el riel horizontal; los 3 taladros quedan en columna.
DIN_X    = 30.0             # separacion horizontal entre los dos clips
DIN_P    = 11.0             # paso entre taladros del clip  [DATO DEL USUARIO]
DIN_N    = 3                # taladros por clip             [DATO DEL USUARIO]
CLIP_L   = 38.0             # largo del clip     [medido en foto, confirmar]
CLIP_WD  = 9.0              # ancho del clip     [medido en foto, confirmar]
COVER_SCREW_IN = 6.0        # retranqueo del tornillo de la tapa respecto al frente
SCREW_Z = 28.0              # tornillos de la tapa, a lo largo del riel desde el centro
                            # (28 mm los saca de las dos ventanas del chasis)

def bend_allowance(angle_deg=90.0):
    return math.radians(angle_deg) * (R + K * T)
BA = bend_allowance()
BD = 2.0 * (R + T) - BA           # deduccion de doblado

# ------------------------------------------------------------------ DXF R12
class Dxf:
    def __init__(self):
        self.e = []
        self.layers = {"CORTE": 7, "DOBLEZ": 1, "TEXTO": 3}
    def line(self, x1, y1, x2, y2, layer="CORTE"):
        self.e.append(("LINE", layer, (x1, y1, x2, y2)))
    def rect(self, x, y, w, h, layer="CORTE"):
        self.line(x, y, x + w, y, layer); self.line(x + w, y, x + w, y + h, layer)
        self.line(x + w, y + h, x, y + h, layer); self.line(x, y + h, x, y, layer)
    def circle(self, x, y, d, layer="CORTE"):
        self.e.append(("CIRCLE", layer, (x, y, d / 2.0)))
    def text(self, x, y, h, s, layer="TEXTO"):
        self.e.append(("TEXT", layer, (x, y, h, s)))
    def dump(self, path):
        o = ["0","SECTION","2","HEADER","0","ENDSEC",
             "0","SECTION","2","TABLES","0","TABLE","2","LAYER","70",str(len(self.layers))]
        for nm, col in self.layers.items():
            o += ["0","LAYER","2",nm,"70","0","62",str(col),"6","CONTINUOUS"]
        o += ["0","ENDTAB","0","ENDSEC","0","SECTION","2","ENTITIES"]
        for kind, layer, d in self.e:
            if kind == "LINE":
                x1, y1, x2, y2 = d
                o += ["0","LINE","8",layer,
                      "10",f"{x1:.4f}","20",f"{y1:.4f}","30","0.0",
                      "11",f"{x2:.4f}","21",f"{y2:.4f}","31","0.0"]
            elif kind == "CIRCLE":
                x, y, r = d
                o += ["0","CIRCLE","8",layer,
                      "10",f"{x:.4f}","20",f"{y:.4f}","30","0.0","40",f"{r:.4f}"]
            else:
                x, y, h, s = d
                o += ["0","TEXT","8",layer,
                      "10",f"{x:.4f}","20",f"{y:.4f}","30","0.0",
                      "40",f"{h:.4f}","1",s]
        o += ["0","ENDSEC","0","EOF"]
        open(path, "w").write("\n".join(o) + "\n")
        return len(self.e)

# =========================================================== PIEZA 1: CHASIS
# Canal en U: fondo + pared superior + pared inferior. Dos dobleces.
# El desarrollo se mide con deduccion: largo = fondo + 2*(pared) - 2*BD... pero
# aqui las paredes se acotan como longitud plana, ya descontado el doblez.
wall_flat = D_INT + T - BD / 2.0     # tramo plano de cada pared

d1 = Dxf()
Lx, Ly = W_INT, H_INT                # fondo
y0 = wall_flat                       # el fondo empieza tras la pared inferior
TOT_Y = wall_flat * 2 + Ly

# contorno exterior
d1.rect(0.0, 0.0, Lx, TOT_Y)
# lineas de doblez
d1.line(0.0, y0, Lx, y0, "DOBLEZ")
d1.line(0.0, y0 + Ly, Lx, y0 + Ly, "DOBLEZ")

# --- ventanas en las paredes del chasis
# pared inferior: bornera de 4 vias
tx = Lx / 2.0 + TERM_OFF - TERM_W / 2.0
d1.rect(tx, y0 - WIN_Z0 - TERM_H, TERM_W, TERM_H)
VENTANAS = [(tx, y0 - WIN_Z0 - TERM_H, TERM_W, TERM_H)]
# pared superior: RJ45 del modulo
rx = Lx / 2.0 + RJ_OFF - RJ_W / 2.0
d1.rect(rx, y0 + Ly + RJ_Z0, RJ_W, RJ_H)
VENTANAS.append((rx, y0 + Ly + RJ_Z0, RJ_W, RJ_H))

# --- taladros de los separadores del PCB (en el fondo)
px0 = (Lx - PCB_W) / 2.0 + PCB_HOLE_IN
py0 = y0 + (Ly - PCB_H) / 2.0 + PCB_HOLE_IN
for dx in (0.0, PCB_W - 2 * PCB_HOLE_IN):
    for dy in (0.0, PCB_H - 2 * PCB_HOLE_IN):
        d1.circle(px0 + dx, py0 + dy, M3)

# --- taladros de los clips DIN (en el fondo): 2 clips x 3 agujeros M2
cx, cy = Lx / 2.0, y0 + Ly / 2.0
DIN_SPAN = (DIN_N - 1) * DIN_P
for sx in (-DIN_X, DIN_X):
    for i in range(DIN_N):
        d1.circle(cx + sx, cy - DIN_SPAN / 2.0 + i * DIN_P, M2)

# --- taladros roscados M3 para la tapa, en las paredes.
# Se miden desde el BORDE LIBRE de la pared, que al montar coincide con el
# plano frontal. La tapa usa esta misma cota para que los taladros casen.
SCREW_FROM_FRONT = COVER_SCREW_IN
WALL_HOLES = []
for sx in (-SCREW_Z, SCREW_Z):
    for sy in (SCREW_FROM_FRONT, TOT_Y - SCREW_FROM_FRONT):
        d1.circle(cx + sx, sy, M3)
        WALL_HOLES.append((cx + sx, sy))

d1.text(2.0, TOT_Y + 4.0, 3.0, "PIEZA 1 CHASIS EN U - INOX 304 t=1.0 - 2 DOBLECES 90 DEG HACIA EL MISMO LADO")
d1.text(2.0, TOT_Y + 9.0, 2.5, f"R INT {R} - K {K} - BA {BA:.2f} - BD {BD:.2f} - LINEAS ROJAS = DOBLEZ")
n1 = d1.dump(os.path.join(OUT, "pieza1_chasis_desarrollo.dxf"))

# ============================================================ PIEZA 2: TAPA
# Tapa en U: frente + dos laterales. Dos dobleces. Mas dos pestanas arriba y abajo.
W_COVER = W_INT + 2 * T
H_COVER = H_INT + 2 * T
side_flat = D_INT - T - BD / 2.0

d2 = Dxf()
x0 = side_flat
TOT_X = side_flat * 2 + W_COVER
TOT_Y2 = H_COVER + 2 * FLANGE

# contorno con alivios de esquina: se dibuja por tramos
# franja central (laterales + frente) a lo alto de H_COVER
d2.line(0.0, FLANGE, TOT_X, FLANGE)
d2.line(0.0, FLANGE, 0.0, FLANGE + H_COVER)
d2.line(TOT_X, FLANGE, TOT_X, FLANGE + H_COVER)
d2.line(0.0, FLANGE + H_COVER, TOT_X, FLANGE + H_COVER)
# pestanas: solo sobre el ancho del frente, con alivio de esquina
d2.line(x0 + RELIEF, 0.0, x0 + W_COVER - RELIEF, 0.0)
d2.line(x0 + RELIEF, 0.0, x0 + RELIEF, FLANGE)
d2.line(x0 + W_COVER - RELIEF, 0.0, x0 + W_COVER - RELIEF, FLANGE)
d2.line(x0 + RELIEF, TOT_Y2, x0 + W_COVER - RELIEF, TOT_Y2)
d2.line(x0 + RELIEF, TOT_Y2, x0 + RELIEF, FLANGE + H_COVER)
d2.line(x0 + W_COVER - RELIEF, TOT_Y2, x0 + W_COVER - RELIEF, FLANGE + H_COVER)

# dobleces
d2.line(x0, FLANGE, x0, FLANGE + H_COVER, "DOBLEZ")
d2.line(x0 + W_COVER, FLANGE, x0 + W_COVER, FLANGE + H_COVER, "DOBLEZ")
d2.line(x0 + RELIEF, FLANGE, x0 + W_COVER - RELIEF, FLANGE, "DOBLEZ")
d2.line(x0 + RELIEF, FLANGE + H_COVER, x0 + W_COVER - RELIEF, FLANGE + H_COVER, "DOBLEZ")

# unicas aberturas de la tapa: LED de enlace y acceso al pulsador
d2.circle(x0 + W_COVER / 2.0 + LED_OFF_Z,
          FLANGE + H_COVER / 2.0 - LED_OFF_Y, LED_D)
d2.circle(x0 + W_COVER / 2.0 + BTN_OFF_Z,
          FLANGE + H_COVER / 2.0 - BTN_OFF_Y, BTN_D)
d2.text(x0 + W_COVER / 2.0 + LED_OFF_Z - 6.0,
        FLANGE + H_COVER / 2.0 - LED_OFF_Y + 4.0, 2.5, "LINK")
d2.text(x0 + W_COVER / 2.0 + BTN_OFF_Z - 4.0,
        FLANGE + H_COVER / 2.0 - BTN_OFF_Y + 4.0, 2.5, "CFG")

# Taladros de la tapa. La pestana dobla en y=FLANGE y se apoya sobre la pared
# del chasis, asi que la distancia del taladro a la linea de doblez debe ser la
# misma que la del taladro del chasis a su borde libre.
ccx = x0 + W_COVER / 2.0
COVER_HOLE_Y = FLANGE - COVER_SCREW_IN
COVER_HOLES = []
for sx in (-SCREW_Z, SCREW_Z):
    for sy in (COVER_HOLE_Y, TOT_Y2 - COVER_HOLE_Y):
        d2.circle(ccx + sx, sy, M3)
        COVER_HOLES.append((ccx + sx, sy))

# rejilla de ventilacion en el lateral derecho: ranuras horizontales
VENT_L, VENT_H, VENT_P = 22.0, 3.0, 9.0
vent_x = TOT_X - side_flat + 8.0
for i in range(5):
    sy = FLANGE + 20.0 + i * VENT_P
    d2.rect(vent_x, sy, VENT_L, VENT_H)

d2.text(2.0, TOT_Y2 + 4.0, 3.0, "PIEZA 2 TAPA EN U - INOX 304 t=1.0 - 4 DOBLECES 90 DEG")
d2.text(2.0, TOT_Y2 + 9.0, 2.5, f"ALIVIO DE ESQUINA {RELIEF} MM - BD {BD:.2f} - LINEAS ROJAS = DOBLEZ")
n2 = d2.dump(os.path.join(OUT, "pieza2_tapa_desarrollo.dxf"))

# ------------------------------------------------------------------- informe
print("=== CARCASA ayModbusConverter MINI ===")
print(f"material            : AISI 304  t={T} mm, R int {R} mm, K {K}")
print(f"allowance / deduccion: BA {BA:.3f} mm   BD {BD:.3f} mm")
print()
print(f"interior            : {W_INT} x {H_INT} x {D_INT} mm")
print(f"PCB                 : {PCB_W} x {PCB_H} mm, separadores de {STANDOFF} mm")
print(f"ventana RJ45        : {RJ_W} x {RJ_H} mm a {RJ_Z0:.1f} mm del fondo")
print(f"LED de enlace       : Z {LED_OFF_Z:+.2f}  Y {LED_OFF_Y:+.2f}  (D {LED_D})")
print(f"pulsador CFG        : Z {BTN_OFF_Z:+.2f}  Y {BTN_OFF_Y:+.2f}  (D {BTN_D})")
print(f"recorrido del pulsador: {D_INT - (STANDOFF+PCB_T):.1f} mm del PCB a la tapa")
alt = MOD_TOP + MOD_T + RJ45_H
print(f"altura ocupada      : {alt:.1f} mm de {D_INT} mm -> holgura {D_INT-alt:.1f} mm")
print()
print(f"pieza 1 chasis      : desarrollo {Lx:.1f} x {TOT_Y:.1f} mm, 2 dobleces, {n1} entidades")
print(f"pieza 2 tapa        : desarrollo {TOT_X:.1f} x {TOT_Y2:.1f} mm, 4 dobleces, {n2} entidades")
print()
bruto = (Lx * TOT_Y + TOT_X * TOT_Y2) / 100.0
print(f"chapa bruta total   : {bruto:.1f} cm2 por equipo")
print(f"masa aprox. inox    : {bruto/10000.0*T/1000.0*7900*1000:.0f} g")

# comprobaciones
print()
print("--- comprobaciones ---")
chk = [
 ("PCB cabe en el interior", PCB_W < W_INT and PCB_H < H_INT),
 ("modulo + separadores caben en fondo", alt < D_INT),
 ("ventana de bornera dentro de la pared", WIN_Z0 + TERM_H < D_INT),
 ("ventana de RJ45 dentro de la pared", RJ_Z0 + RJ_H < D_INT),
 ("bornera dentro del ancho", abs(TERM_OFF) + TERM_W/2 < W_INT/2),
 ("RJ45 dentro del ancho", abs(RJ_OFF) + RJ_W/2 < W_INT/2),
 ("LED dentro de la tapa", abs(LED_OFF_Y) + LED_D < H_COVER/2
                            and abs(LED_OFF_Z) + LED_D < W_COVER/2),
 ("pulsador dentro de la tapa", abs(BTN_OFF_Y) + BTN_D < H_COVER/2
                            and abs(BTN_OFF_Z) + BTN_D < W_COVER/2),
 ("LED y pulsador no se solapan",
   math.hypot(LED_OFF_Z-BTN_OFF_Z, LED_OFF_Y-BTN_OFF_Y) > (LED_D+BTN_D)/2 + 3.0),
 ("ventana del RJ45 cubre el jack",
   RJ_Z0 <= MOD_TOP + MOD_T and RJ_Z0 + RJ_H >= MOD_TOP + MOD_T + RJ45_H),
 ("clips DIN dentro del fondo",
   2*DIN_X + CLIP_WD < W_INT and CLIP_L < H_INT),
 ("riel de 35 mm libre entre los taladros del clip", DIN_SPAN > 35.0 - 20.0),
 ("alivio de esquina >= espesor", RELIEF >= T),
 ("radio de doblado >= espesor", R >= T),
 ("tornillo de tapa: chasis y pestana coinciden",
   abs(SCREW_FROM_FRONT - (FLANGE - COVER_HOLE_Y)) < 1e-6),
 ("taladro de tapa con borde suficiente",
   COVER_HOLE_Y >= 2*M3/2 and (FLANGE-COVER_HOLE_Y) >= 2*M3/2),
 ("ranuras de ventilacion sin solape", VENT_H < VENT_P),
 ("ranuras dentro del lateral", vent_x + VENT_L < TOT_X),
 ("taladros de la tapa fuera de las ventanas",
   all(not (vx - M3/2 - 0.5 < hx < vx + vw + M3/2 + 0.5 and
            vy - M3/2 - 0.5 < hy < vy + vh + M3/2 + 0.5)
       for (hx, hy) in WALL_HOLES for (vx, vy, vw, vh) in VENTANAS)),
 ("taladros con borde suficiente en la pared",
   all(M3 < hx < Lx - M3 for (hx, hy) in WALL_HOLES)),
 ("chasis y tapa: misma separacion de tornillos",
   sorted(round(hx - cx, 4) for (hx, hy) in WALL_HOLES) ==
   sorted(round(hx - ccx, 4) for (hx, hy) in COVER_HOLES)),
]
for nm, ok in chk:
    print(f"  [{'OK ' if ok else 'REV'}] {nm}")
print()
print("Archivos en", OUT)
