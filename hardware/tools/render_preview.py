#!/usr/bin/env python3
"""Vistas rapidas del PCB y de los desarrollos de chapa, desde los generadores."""
import io, contextlib, importlib.util, math, os
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle

# Rutas: funciona tanto desde <repo>/hardware/tools/ como desde el directorio de
# trabajo donde se desarrollo. AYMC_OUT fuerza el destino si hace falta.
_HERE = os.path.dirname(os.path.abspath(__file__))
_INTOOLS = os.path.basename(_HERE) == "tools"
_HW   = os.path.dirname(_HERE) if _INTOOLS else "/home/claude/hw_min/hardware"
_REPO = os.path.dirname(os.path.dirname(_HERE)) if _INTOOLS else "/home/claude/aymodbusconverter"
def _sib(name):
    p = os.path.join(_HERE, name)
    return p if os.path.exists(p) else os.path.join("/home/claude", name)

def load(path, name):
    sp = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(sp)
    with contextlib.redirect_stdout(io.StringIO()):
        sp.loader.exec_module(m)
    return m

g = load(_sib("gen_pcb.py"), "g")
OUT = g.OUT
LAYC = {"F.Cu": "#c0392b", "B.Cu": "#2471a3"}

# ------------------------------------------------------------------ PCB
fig, ax = plt.subplots(figsize=(10.5, 9), dpi=140)
ax.add_patch(Rectangle((0, 0), g.BW, g.BH, fc="#0b3d14", ec="#f0f0f0", lw=1.6, zorder=0))
ax.add_patch(Rectangle((g.MOD_CX - g.MOD_W/2, g.MOD_Y_RJ), g.MOD_W,
                       g.MOD_Y_ANT - g.MOD_Y_RJ, fc="none", ec="#aaaaaa",
                       ls="--", lw=1.0, zorder=1))
ax.add_patch(Rectangle((g.MOD_CX - 8, g.Y1 - g.MOD_RJ_FACE), 16, 16,
                       fc="none", ec="#aaaaaa", ls=":", lw=1.0, zorder=1))
ax.text(g.MOD_CX, g.MOD_Y_RJ - 1.2, "RJ45", color="#aaaaaa", ha="center",
        va="bottom", fontsize=8)

for (net, layer, pts) in g.TRACKS:
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    ax.plot(xs, ys, color=LAYC[layer], lw=max(1.6, g.wof(net) * 3.0),
            solid_capstyle="round", zorder=2,
            alpha=1.0 if layer == "F.Cu" else 0.85)

for c in g.COMPS:
    dia = g.FP[c["fp"]][0]
    for (pn, x, y, net) in c["pads"]:
        ax.add_patch(Circle((x, y), dia/2, fc="#e8c547", ec="#8a6d1a", lw=0.4, zorder=3))
    xs = [p[1] for p in c["pads"]]; ys = [p[2] for p in c["pads"]]
    ax.text(sum(xs)/len(xs), min(ys) - dia/2 - 0.9, c["ref"], color="white",
            ha="center", va="top", fontsize=7.5, zorder=4)
for (hx, hy) in g.MOUNT:
    ax.add_patch(Circle((hx, hy), 1.6, fc="#101010", ec="#dddddd", lw=0.8, zorder=3))

ax.set_xlim(-14, g.BW + 3); ax.set_ylim(g.BH + 3, g.MOD_Y_RJ - 12)
ax.set_aspect("equal"); ax.axis("off")
ax.set_title(f"ayModbusConverter MINI - PCB base {g.BW:.0f} x {g.BH:.0f} mm "
             f"({len(g.COMPS)} componentes, {len(g.NETS)} redes)", fontsize=11)
ax.plot([], [], color=LAYC["F.Cu"], lw=3, label="F.Cu (cara superior)")
ax.plot([], [], color=LAYC["B.Cu"], lw=3, label="B.Cu (cara inferior)")
ax.plot([], [], color="#aaaaaa", ls="--", label="cuerpo del modulo")
ax.legend(loc="upper left", fontsize=8, framealpha=0.85)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "pcb_preview.png"))
print("pcb_preview.png")

# --------------------------------------------------------- desarrollos DXF
ENC = os.path.join(OUT, "enclosure")
def read_dxf(path):
    t = open(path).read().split("\n")
    ents, i = [], 0
    while i < len(t) - 1:
        if t[i].strip() == "0" and t[i+1].strip() in ("LINE", "CIRCLE", "TEXT"):
            kind = t[i+1].strip(); i += 2; d = {}
            while i < len(t) - 1 and t[i].strip() != "0":
                d[t[i].strip()] = t[i+1].strip(); i += 2
            ents.append((kind, d))
        else:
            i += 2
    return ents

fig, axs = plt.subplots(1, 2, figsize=(15, 6.5), dpi=130)
for ax, fn, ti in ((axs[0], "pieza1_chasis_desarrollo.dxf", "Pieza 1 - chasis en U"),
                   (axs[1], "pieza2_tapa_desarrollo.dxf",  "Pieza 2 - tapa en U")):
    for kind, d in read_dxf(os.path.join(ENC, fn)):
        lay = d.get("8", "CORTE")
        col = {"CORTE": "#111111", "DOBLEZ": "#d62728", "TEXTO": "#2ca02c"}.get(lay, "#111")
        if kind == "LINE":
            ax.plot([float(d["10"]), float(d["11"])], [float(d["20"]), float(d["21"])],
                    color=col, lw=1.4 if lay == "CORTE" else 1.0,
                    ls="-" if lay == "CORTE" else (0, (6, 3)))
        elif kind == "CIRCLE":
            ax.add_patch(Circle((float(d["10"]), float(d["20"])), float(d["40"]),
                                fc="none", ec=col, lw=1.1))
        elif kind == "TEXT":
            ax.text(float(d["10"]), float(d["20"]), d.get("1", ""), color=col,
                    fontsize=5.5, va="bottom")
    ax.set_aspect("equal"); ax.axis("off"); ax.margins(0.10); ax.set_title(ti, fontsize=11, pad=26)
fig.suptitle("Desarrollos planos - inox 304 t=1,0 mm - rojo discontinuo = linea de doblez",
             fontsize=11)
fig.tight_layout(); fig.savefig(os.path.join(ENC, "desarrollos.png"))
print("desarrollos.png")
