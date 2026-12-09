"""3D animated visualiser: three cores share one memory, three scheduling rules side by side.

Run:   python viz3d.py          (needs matplotlib)
Keys:  SPACE pause/play | R restart | + / - speed | drag the mouse to rotate a panel
"""
import math
import sys
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.colors import to_rgb
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

# ---------- settings ----------
NUM_CORES = 3
LANE_WIDTH_BITS = 32
RATE = 1
ARB_OVERHEAD = 1
SPEED = 0.2          # cycles per frame (smaller = slower)
SAVE_GIF = False     # True = save simulation.gif and exit (takes about a minute)

CORE_COLORS = ["#1f77b4", "#ff7f0e", "#2ca02c"]
BG, FLOOR, TXT, SUB = "#0e1320", "#1b2336", "#e8ecf6", "#9aa6c0"
ACCENTS = ["#f5b942", "#ff6b6b", "#4ecdc4"]   # one accent colour per rule
WORKLOAD = [         # (core, kind, address, size in bytes, arrival cycle)
    (0, "READ", 0x00, 16, 0), (0, "WRITE", 0x10, 16, 4), (0, "READ", 0x20, 8, 8),
    (1, "READ", 0x40, 16, 0), (1, "WRITE", 0x50, 8, 2), (1, "READ", 0x60, 16, 6),
    (2, "READ", 0x80, 32, 0), (2, "WRITE", 0x90, 8, 5), (2, "READ", 0xA0, 16, 10),
]


# ---------- simulator (same logic as sim.py) ----------
def transfer_cycles(size):
    return -(-size // ((LANE_WIDTH_BITS // 8) * RATE))


def fcfs(ready, st):
    return min(ready, key=lambda p: p["arrival"])


def fixed_priority(ready, st):
    return min(ready, key=lambda p: (p["core"], p["arrival"]))


def round_robin(ready, st):
    for step in range(1, NUM_CORES + 1):
        core = (st["last"] + step) % NUM_CORES
        cand = [p for p in ready if p["core"] == core]
        if cand:
            st["last"] = core
            return min(cand, key=lambda p: p["arrival"])


def simulate(arbiter):
    st = {"last": -1}
    pending = sorted(({"core": c, "kind": k, "size": s, "arrival": a}
                      for c, k, _, s, a in WORKLOAD), key=lambda p: p["arrival"])
    t, out = 0, []
    while pending:
        ready = [p for p in pending if p["arrival"] <= t]
        if not ready:
            t = min(p["arrival"] for p in pending)
            continue
        p = arbiter(ready, st)
        pending.remove(p)
        p["start"] = t + ARB_OVERHEAD
        p["end"] = p["start"] + transfer_cycles(p["size"])
        p["wait"] = p["start"] - p["arrival"]
        out.append(p)
        t = p["end"]
    return out


RULES = [("First come, first served", "earliest request goes first", fcfs),
         ("Fixed priority", "Core 0 always wins", fixed_priority),
         ("Round robin", "cores take turns", round_robin)]


# ---------- 3D drawing helpers ----------
SHADE = (0.5, 1.08, 0.88, 0.62, 0.7, 0.78)   # bottom, top, front, back, left, right


def box(x, y, z, dx, dy, dz, color, alpha=1.0):
    x1, y1, z1 = x + dx, y + dy, z + dz
    faces = [[(x, y, z), (x1, y, z), (x1, y1, z), (x, y1, z)],
             [(x, y, z1), (x1, y, z1), (x1, y1, z1), (x, y1, z1)],
             [(x, y, z), (x1, y, z), (x1, y, z1), (x, y, z1)],
             [(x, y1, z), (x1, y1, z), (x1, y1, z1), (x, y1, z1)],
             [(x, y, z), (x, y1, z), (x, y1, z1), (x, y, z1)],
             [(x1, y, z), (x1, y1, z), (x1, y1, z1), (x1, y, z1)]]
    r, g, b = to_rgb(color)
    cols = [(min(r * s, 1), min(g * s, 1), min(b * s, 1), alpha) for s in SHADE]
    return faces, cols


def lerp(a, b, f):
    return a + (b - a) * f


def mix(c1, c2, f):
    return tuple(lerp(x, y, f) for x, y in zip(to_rgb(c1), to_rgb(c2)))


CY = [1.5, 4.5, 7.5]          # row of each core


class Panel:
    def __init__(self, fig, idx, title, sub, arbiter):
        accent = ACCENTS[idx]
        self.sched = simulate(arbiter)
        self.T = self.sched[-1]["end"]
        ax = fig.add_subplot(1, 3, idx + 1, projection="3d", computed_zorder=False)
        ax.set_axis_off()
        ax.set_facecolor(BG)
        ax.patch.set_facecolor(BG)
        ax.view_init(elev=36, azim=-80)
        ax.set_xlim(0, 12.5)
        ax.set_ylim(-1.5, 9.5)
        ax.set_zlim(0, 5)
        ax.set_box_aspect((12.5, 10.5, 5), zoom=1.25)
        f, c = box(-0.5, -1.5, -0.3, 13.5, 11.5, 0.3, FLOOR)
        ax.add_collection3d(Poly3DCollection(f, facecolors=c, edgecolors=(1, 1, 1, .10),
                                             linewidths=.5, zorder=0))
        self.coll = Poly3DCollection([], edgecolors=(0, 0, 0, .45), linewidths=.5, zorder=1)
        ax.add_collection3d(self.coll)
        for c in range(NUM_CORES):
            ax.text(1.2, CY[c] - 1.3, 0, f"Core {c}", ha="center", fontsize=9, weight="bold", color=TXT)
        ax.text(4.3, CY[1] - 1.1, 0, "Arbiter", ha="center", fontsize=9, weight="bold", color=TXT)
        ax.text(7.5, CY[1] - 1.0, 0, "Shared bus", ha="center", fontsize=9, weight="bold", color=TXT)
        ax.text(10.85, CY[1] - 1.4, 0, "Shared memory", ha="center", fontsize=9, weight="bold", color=TXT)
        ax.text2D(0.5, 0.97, title, transform=ax.transAxes, ha="center", fontsize=15, weight="bold", color=accent)
        ax.text2D(0.5, 0.925, sub, transform=ax.transAxes, ha="center", fontsize=10, color=SUB)
        ax.text(1.6, -1.35, 0, "service order", ha="left", fontsize=8, color=SUB)
        self.status = ax.text2D(0.5, 0.075, "", transform=ax.transAxes, ha="center", fontsize=11, color=TXT)
        self.stats = ax.text2D(0.5, 0.02, "", transform=ax.transAxes, ha="center",
                               fontsize=9, color=SUB)

    def draw(self, t):
        S = self.sched
        faces, cols = [], []

        def add(b):
            faces.extend(b[0])
            cols.extend(b[1])

        cur = next((p for p in S if p["start"] - ARB_OVERHEAD <= t < p["end"]), None)
        arbitrating = cur is not None and t < cur["start"]

        for c in range(NUM_CORES):                       # cores and their waiting requests
            add(box(0.3, CY[c] - 0.9, 0, 1.8, 1.8, 1.2, CORE_COLORS[c]))
            n = sum(1 for p in S if p["core"] == c and p["arrival"] <= t < p["start"] - ARB_OVERHEAD)
            for k in range(n):
                add(box(0.95, CY[c] - 0.25, 1.25 + k * 0.55, 0.5, 0.5, 0.45, CORE_COLORS[c]))

        add(box(3.6, CY[1] - 0.7, 0, 1.4, 1.4, 1.6, "#f5b942" if arbitrating else "#8d95a8"))   # arbiter
        busy = cur is not None and not arbitrating
        bus = mix("#2b3245", CORE_COLORS[cur["core"]], 0.6) if busy else "#2b3245"
        add(box(5.6, CY[1] - 0.5, 0, 3.9, 1.0, 0.2, bus))
        for i in range(5):                                                          # lane markings
            add(box(5.9 + i * 0.8, CY[1] - 0.06, 0.2, 0.4, 0.12, 0.02, "#7482a3"))                                       # bus

        done = [p for p in S if p["end"] <= t]                                          # memory
        for k in range(len(S)):
            if k < len(done):
                add(box(10.0, CY[1] - 0.9, k * 0.27, 1.7, 1.8, 0.24, CORE_COLORS[done[k]["core"]]))
            else:
                add(box(10.0, CY[1] - 0.9, k * 0.27, 1.7, 1.8, 0.24, "#3a4660", 0.7))

        for k, q in enumerate(S):                                                       # service order strip
            x = 1.6 + k * 1.05
            if k < len(done):
                add(box(x, -0.95, 0, 0.9, 0.85, 0.22, CORE_COLORS[q["core"]]))
            elif cur is q:
                add(box(x, -0.95, 0, 0.9, 0.85, 0.5, CORE_COLORS[q["core"]]))
            else:
                add(box(x, -0.95, 0, 0.9, 0.85, 0.1, CORE_COLORS[q["core"]], 0.3))

        if cur:                                                                         # moving request
            c = cur["core"]
            if arbitrating:
                f = (t - (cur["start"] - ARB_OVERHEAD)) / ARB_OVERHEAD
                px, py = lerp(1.2, 4.3, f), lerp(CY[c], CY[1], f)
                pz = lerp(1.7, 2.3, f) + 1.2 * math.sin(math.pi * f)
            else:
                f = (t - cur["start"]) / (cur["end"] - cur["start"])
                if f < 0.15:
                    g = f / 0.15
                    px, py, pz = lerp(4.3, 5.9, g), CY[1], lerp(2.3, 0.5, g)
                else:
                    g = (f - 0.15) / 0.85
                    px, py, pz = lerp(5.9, 9.6, g), CY[1], 0.5
            add(box(px - .25, py - .25, pz - .25, .5, .5, .5, CORE_COLORS[c]))

        self.coll.set_verts(faces)
        self.coll.set_facecolor(cols)

        waits = []
        for c in range(NUM_CORES):
            w = [p["wait"] for p in S if p["core"] == c and p["start"] <= t]
            waits.append(sum(w) / len(w) if w else 0.0)
        if cur:
            what = "reads" if cur["kind"] == "READ" else "writes"
            self.status.set_text(f"Arbiter picks Core {cur['core']}" if arbitrating
                                 else f"Core {cur['core']} {what} {cur['size']} bytes")
        elif t >= self.T:
            self.status.set_text(f"Done in {self.T} cycles")
        else:
            self.status.set_text("Waiting for requests")
        text = "average wait:  Core 0 %.1f   Core 1 %.1f   Core 2 %.1f" % tuple(waits)
        if t >= self.T:
            text += "\nfairness gap: %.1f" % (max(waits) - min(waits))
        self.stats.set_text(text)


# ---------- window and animation ----------
fig = plt.figure(figsize=(16, 7), facecolor=BG)
panels = [Panel(fig, i, *r) for i, r in enumerate(RULES)]
fig.suptitle("Three cores, one shared memory: same requests, three scheduling rules",
             fontsize=17, weight="bold", color=TXT)
fig.text(0.5, 0.012, "SPACE pause/play    R restart    + / - speed    drag a panel to rotate it",
         ha="center", fontsize=9, color=SUB)
fig.subplots_adjust(left=0, right=1, bottom=0.04, top=0.88, wspace=0)

state = {"t": 0.0, "pause": False, "speed": 1.0}
T_END = max(p.T for p in panels) + 6


def update(frame):
    if not state["pause"]:
        state["t"] += SPEED * state["speed"]
        if state["t"] > T_END:
            state["t"] = 0.0
    for p in panels:
        p.draw(state["t"])
    return []


def on_key(e):
    if e.key == " ":
        state["pause"] = not state["pause"]
    elif e.key in ("r", "R"):
        state["t"] = 0.0
    elif e.key in ("+", "="):
        state["speed"] = min(state["speed"] * 1.5, 6)
    elif e.key in ("-", "_"):
        state["speed"] = max(state["speed"] / 1.5, 0.2)


fig.canvas.mpl_connect("key_press_event", on_key)

if SAVE_GIF:
    gif = FuncAnimation(fig, update, frames=int(T_END / SPEED), repeat=False)
    gif.save("simulation.gif", writer="pillow", fps=20, dpi=60)
    print("Saved simulation.gif")
    sys.exit()

ani = FuncAnimation(fig, update, interval=40, cache_frame_data=False)
plt.show()
