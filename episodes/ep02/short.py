from manim import *
import numpy as np
import json

config.pixel_width, config.pixel_height = 1080, 1920
config.frame_width, config.frame_height = 9, 16
config.frame_rate = 30
config.background_color = "#0a0e17"

COP = "#e08a45"; COP_D = "#9c5527"; COP_L = "#ffb27a"
RED_ = "#ff4d5e"; BLU_ = "#3d8bff"; YEL = "#ffd23f"; CYAN = "#3fe0ff"; WHT = "#f3f5f9"; GRN = "#3dff9a"; GRY = "#5d6878"
WOOD = "#7a5435"; WOOD_L = "#9b6e48"
WARP = json.load(open('warp.json'))


def glow(mob, col, layers=4, w=10):
    g = VGroup()
    for i in range(layers):
        g.add(mob.copy().set_fill(opacity=0).set_stroke(col, width=w * (1 + i * 1.3), opacity=0.16 / (i + 1)))
    return g


def bird(s=1.0, feet=ORIGIN, flip=False, wing=True):
    """Cartoon bird standing with its feet at `feet`. Unit bird is ~1.85 tall."""
    body = Ellipse(width=1.5, height=1.0, fill_color="#8fa7c4", fill_opacity=1, stroke_color="#cfdcec", stroke_width=2).move_to([0, 0.85, 0])
    belly = Ellipse(width=0.9, height=0.55, fill_color="#d9e4f0", fill_opacity=1, stroke_width=0).move_to([0.2, 0.68, 0])
    tail = Polygon([-0.6, 1.0, 0], [-1.15, 1.25, 0], [-1.05, 0.75, 0], fill_color="#6f87a6", fill_opacity=1, stroke_width=0)
    head = Circle(radius=0.38, fill_color="#8fa7c4", fill_opacity=1, stroke_color="#cfdcec", stroke_width=2).move_to([0.6, 1.45, 0])
    eye = Dot([0.72, 1.52, 0], radius=0.075, color="#0a0e17")
    shine = Dot([0.745, 1.55, 0], radius=0.025, color=WHT)
    beak = Polygon([0.92, 1.5, 0], [0.92, 1.36, 0], [1.2, 1.43, 0], fill_color=YEL, fill_opacity=1, stroke_width=0)
    legs = VGroup(*[Line([x, 0.42, 0], [x, 0.0, 0], stroke_color=COP_L, stroke_width=4 * s) for x in (-0.2, 0.2)])
    toes = VGroup(*[Line([x - 0.12, 0.0, 0], [x + 0.14, 0.0, 0], stroke_color=COP_L, stroke_width=4 * s) for x in (-0.2, 0.2)])
    parts = [tail, legs, toes, body, belly, head, eye, shine, beak]
    if wing:
        w = Ellipse(width=0.95, height=0.5, fill_color="#6f87a6", fill_opacity=1, stroke_width=0).rotate(-0.25).move_to([-0.15, 0.92, 0])
        parts.insert(5, w)
    g = VGroup(*parts)
    if flip:
        g.flip(UP, about_point=ORIGIN)
    g.scale(s, about_point=ORIGIN).shift(feet)
    return g


class Short(Scene):
    def play(self, *a, **k):
        super().play(*a, **k)
        if hasattr(self, '_eli'): self.bring_to_front(self._eli)

    def at(self, t):
        t = float(np.interp(t, [a for a, _ in WARP], [b for _, b in WARP]))
        dt = t - self.renderer.time
        if dt > 1e-3:
            self.wait(dt)

    def head(self, s, col=WHT, size=0.85, y=6.3):
        return Text(s, font="Fira Sans", weight=HEAVY, color=col).scale(size).move_to([0, y, 0])

    def lab(self, s, col=WHT, size=0.5, pos=ORIGIN, w=BOLD):
        return Text(s, font="Fira Sans", weight=w, color=col).scale(size).move_to(pos)

    def pop(self, mob, rt=0.35):
        return FadeIn(mob, scale=0.6, rate_func=rate_functions.ease_out_back, run_time=rt)

    def construct(self):
        bgl = VGroup(*[Circle(radius=r, fill_color="#16304f", fill_opacity=0.10, stroke_width=0).move_to([0, 1, 0]) for r in (7, 5.5, 4)])
        self.add(bgl)
        clock = ValueTracker(0.0)
        clock.add_updater(lambda m, dt: m.increment_value(dt))
        self.add(clock)

        # ================= ELI =================
        LIPS = json.load(open("lips.json"))
        from PIL import Image as _PI
        SPR = {}
        for nme in ["mouth_closed", "mouth_slight", "mouth_mid", "mouth_open", "blink", "thinking", "shocked", "happy",
                    "dizzy", "excited", "smug", "proud", "scared", "confused"]:
            SPR[nme] = np.array(_PI.open(f"spr_small/{nme}.png").convert("RGBA"))
        eli_img = ImageMobject(SPR["mouth_closed"]); eli_img.set_resampling_algorithm(RESAMPLING_ALGORITHMS["linear"])
        TL = [(0.0, "talk", "big"), (4.03, "proud", "big"), (5.05, "smug", "big"), (6.1, "talk", "big"),
              (6.62, "confused", "big"), (7.75, "talk", "big"),
              (7.9, "talk", "host"), (8.0, "thinking", "host"), (8.95, "talk", "host"),
              (13.88, "shocked", "host"), (14.9, "talk", "host"),
              (16.32, "proud", "host"), (17.4, "talk", "host"),
              (21.05, "thinking", "host"), (22.0, "talk", "host"),
              (23.25, "excited", "host"), (24.5, "talk", "host"), (25.97, "shocked", "host"), (26.67, "dizzy", "host"),
              (28.15, "talk", "host"), (29.7, "scared", "host"), (30.9, "talk", "host"),
              (34.85, "shocked", "host"), (36.2, "talk", "host"),
              (40.47, "proud", "host"), (41.4, "talk", "host"),
              (44.1, "talk", "big"), (45.06, "smug", "big"), (45.85, "talk", "big"),
              (49.0, "confused", "big"), (49.45, "talk", "big"), (51.15, "confused", "big"), (60.0, "confused", "big")]
        PLACES = {"big": (np.array([2.6, -2.3, 0]), 3.7), "host": (np.array([-3.3, -3.75, 0]), 2.5)}

        def eli_state(t):
            cur = TL[0]
            for e in TL:
                if t >= e[0]: cur = e
            return cur

        def place_at(t):
            prev = None; cur = TL[0]
            for e in TL:
                if t >= e[0]: prev, cur = cur, e
            p1, h1 = PLACES[cur[2]]
            if prev is not None and prev[2] != cur[2]:
                u = min(1, (t - cur[0]) / 0.45); u = u * u * (3 - 2 * u)
                p0, h0 = PLACES[prev[2]]
                return p0 + (p1 - p0) * u, h0 + (h1 - h0) * u
            return p1, h1

        def eli_upd(g, dt=0):
            t = self.renderer.time
            st = eli_state(t)
            name = st[1]
            if name == "talk":
                f = int(t * 30)
                lv = LIPS[f] if f < len(LIPS) else 0
                name = ["mouth_closed", "mouth_slight", "mouth_mid", "mouth_open"][lv]
                if lv == 0 and (int(t * 10) % 37) in (0, 1):
                    name = "blink"
                elif (t % 3.3) < 0.1 and lv <= 1:
                    name = "blink"
            pos, h = place_at(t)
            since = t - st[0]
            pop = 1 + 0.12 * np.exp(-since * 9) * np.sin(min(since, 0.5) * 25) if st[1] != "talk" else 1
            bob = 0.06 * np.sin(t * 3.1)
            g.pixel_array = SPR[name]
            g.set_height(h * pop)
            g.move_to(pos + np.array([0, bob, 0]))
        eli_upd(eli_img)
        eli_img.add_updater(eli_upd)
        self.add(eli_img)
        self._eli = eli_img

        # ================= 1. HOOK: bird on a power line =================
        PX = 3.95

        def sag(u):  # u in [0,1] between the poles
            return np.array([-PX + 2 * PX * u, 3.45 - 0.75 * (1 - (2 * u - 1) ** 2), 0])

        def mk_pole(x):
            p = Rectangle(width=0.3, height=4.7, fill_color=WOOD, fill_opacity=1, stroke_width=0).move_to([x, 1.85, 0])
            arm = Rectangle(width=1.5, height=0.2, fill_color=WOOD_L, fill_opacity=1, stroke_width=0).move_to([x, 3.85, 0])
            ins = VGroup(*[Ellipse(width=0.32, height=0.1, fill_color="#9fb8c9", fill_opacity=1, stroke_width=0).move_to([x, 3.6 - 0.1 * k, 0]) for k in range(3)])
            return VGroup(p, arm, ins)
        poles = VGroup(mk_pole(-PX), mk_pole(PX))
        wire = VGroup(
            ParametricFunction(sag, t_range=[0, 1], stroke_color=COP, stroke_width=7),
            Line([-4.8, 3.3, 0], [-PX, 3.45, 0], stroke_color=COP, stroke_width=7),
            Line([PX, 3.45, 0], [4.8, 3.3, 0], stroke_color=COP, stroke_width=7))
        espd = ValueTracker(0.12)
        e_ph = ValueTracker(0.0)
        e_ph.add_updater(lambda m, dt: m.increment_value(dt * espd.get_value()))
        NE = 14
        edots = VGroup(*[Dot(radius=0.075, color=YEL) for _ in range(NE)])

        def edu(g):
            for i, d in enumerate(g):
                u = (e_ph.get_value() + i / NE) % 1
                d.move_to(sag(u))
        edots.add_updater(edu)
        bu = 0.58
        hb = bird(0.72, sag(bu) + UP * 0.03)
        line_scene = VGroup(poles, wire, edots, hb)
        h1 = self.head("See that bird?")
        self.add(e_ph)
        self.play(FadeIn(VGroup(poles, wire, hb), shift=UP * 0.3), FadeIn(edots), self.pop(h1), run_time=0.6)
        self.at(2.75)
        h1a = self.head("THOUSANDS of volts", YEL)
        vtag = self.lab("under its feet", WHT, 0.6, [0, 5.45, 0])
        self.play(ReplacementTransform(h1, h1a), run_time=0.3)
        self.play(self.pop(vtag), espd.animate.set_value(0.2), run_time=0.35)
        self.at(4.03)
        ofme = self.lab("...of ME", CYAN, 0.75, [-2.0, 0.8, 0], HEAVY).rotate(0.08)
        self.play(self.pop(ofme), run_time=0.35)
        self.at(6.3)
        h1b = self.head("So why isn't it", WHT)
        h1c = self.head("FRIED?", RED_, 1.25, 5.25)
        self.play(FadeOut(ofme), ReplacementTransform(h1a, h1b), FadeOut(vtag), run_time=0.3)
        self.at(7.05)
        self.play(self.pop(h1c, 0.3))
        self.at(7.85)
        self.play(FadeOut(VGroup(line_scene, h1b, h1c), shift=LEFT * 1.5), run_time=0.35)
        edots.clear_updaters()

        # ================= 2. WATER =================
        h2 = self.head("Think WATER", BLU_)
        LX, RXc, TW, TH = -2.0, 2.2, 1.7, 2.2
        LB = 1.0
        rb = ValueTracker(-2.2)    # right tank bottom
        wcol = {"c": BLU_, "fill": "#2a6fd6"}

        def tank(x, b):
            water = Rectangle(width=TW - 0.12, height=TH * 0.62, fill_color=wcol["fill"], fill_opacity=0.85, stroke_width=0).move_to([x, b + TH * 0.31 + 0.06, 0])
            wall = VGroup(Line([x - TW / 2, b + TH, 0], [x - TW / 2, b, 0]), Line([x - TW / 2, b, 0], [x + TW / 2, b, 0]), Line([x + TW / 2, b, 0], [x + TW / 2, b + TH, 0])).set_stroke("#c8d4e2", 6)
            return VGroup(water, wall)

        def pipe_pts():
            return np.array([LX + TW / 2, LB + 0.25, 0]), np.array([RXc - TW / 2, rb.get_value() + 0.25, 0])
        tanks = always_redraw(lambda: VGroup(tank(LX, LB), tank(RXc, rb.get_value()),
                                             Line(*pipe_pts(), stroke_color="#c8d4e2", stroke_width=22),
                                             Line(*pipe_pts(), stroke_color=wcol["fill"], stroke_width=13)))
        wspd = ValueTracker(0.0)
        w_ph = ValueTracker(0.0)
        w_ph.add_updater(lambda m, dt: m.increment_value(dt * wspd.get_value()))
        NW = 6
        wdots = VGroup(*[Dot(radius=0.085, color=WHT) for _ in range(NW)])

        def wdu(g):
            a, b = pipe_pts()
            for i, d in enumerate(g):
                u = (w_ph.get_value() + i / NW) % 1
                d.move_to(a + (b - a) * u)
                d.set_color(wcol["c"] if wcol["c"] != BLU_ else WHT)
                d.set_opacity(min(1, wspd.get_value() * 4))
        wdots.add_updater(wdu)
        self.add(w_ph)
        self.play(FadeIn(tanks, shift=UP * 0.3), self.pop(h2), run_time=0.5)
        self.add(wdots)
        self.at(9.0)
        self.play(wspd.animate.set_value(0.9), run_time=0.4)
        dh = self.lab("flows downhill", GRN, 0.55, [0.3, -1.25, 0]).rotate(-0.5)
        self.at(9.84)
        self.play(self.pop(dh), run_time=0.35)
        self.at(10.73)
        self.play(FadeOut(dh), rb.animate.set_value(LB), wspd.animate.set_value(0.0), run_time=0.9, rate_func=rate_functions.ease_in_out_sine)
        lvl = DashedLine([LX - TW / 2 - 0.2, LB + TH * 0.68, 0], [RXc + TW / 2 + 0.2, LB + TH * 0.68, 0], stroke_color=YEL, stroke_width=4, dash_length=0.15)
        sh = self.lab("same height", YEL, 0.55, [0.1, LB + TH * 0.68 + 0.45, 0])
        self.at(11.5)
        self.play(Create(lvl), self.pop(sh), run_time=0.45)
        self.at(13.85)
        nm = self.lab("NOTHING MOVES", WHT, 0.8, [0.6, -1.2, 0], HEAVY)
        self.play(self.pop(nm, 0.3))

        # ================= 3. ELECTRICITY: same rule =================
        self.at(14.95)
        h3 = self.head("Electricity: SAME rule", YEL, 0.8)
        wcol["c"] = YEL; wcol["fill"] = "#6b5a12"
        self.play(ReplacementTransform(h2, h3), FadeOut(VGroup(lvl, sh, nm)), run_time=0.35)
        self.at(16.3)
        self.play(rb.animate.set_value(-2.2), wspd.animate.set_value(0.9), run_time=0.7, rate_func=rate_functions.ease_out_cubic)
        hi = self.lab("HIGH", RED_, 0.7, [LX, LB + TH + 0.45, 0], HEAVY)
        lo = self.lab("LOW", BLU_, 0.7, [RXc, -2.2 + TH + 0.45, 0], HEAVY)
        self.at(17.25)
        self.play(self.pop(hi, 0.25))
        self.at(17.72)
        self.play(self.pop(lo, 0.25))
        self.at(18.15)
        self.play(FadeOut(VGroup(tanks, wdots, hi, lo, h3), shift=LEFT * 1.5), run_time=0.35)
        wdots.clear_updaters(); self.remove(tanks)

        # ================= 4. THE BIRD, close up =================
        WY = 0.0; WH = 0.6
        cable = VGroup(
            Rectangle(width=9.6, height=WH, fill_color=COP, fill_opacity=1, stroke_width=0).move_to([0, WY, 0]),
            *[Line([-4.8, WY + y, 0], [4.8, WY + y, 0], stroke_color=COP_L if y > 0 else COP_D, stroke_width=3, stroke_opacity=0.7) for y in (0.18, 0.06, -0.08, -0.2)])
        cab_g = glow(cable[0], COP, 3, 6)
        BS = 2.0
        cb = bird(BS, [0.3, WY + WH / 2, 0])
        footL, footR = 0.3 - 0.2 * BS, 0.3 + 0.2 * BS
        c_ph = ValueTracker(0.0)
        cspd = ValueTracker(0.11)
        c_ph.add_updater(lambda m, dt: m.increment_value(dt * cspd.get_value()))
        NC = 16
        cdots = VGroup(*[Dot(radius=0.07, color=YEL) for _ in range(NC)])

        def cdu(g):
            for i, d in enumerate(g):
                u = (c_ph.get_value() + i / NC) % 1
                d.move_to([-4.8 + 9.6 * u, WY + 0.13 * np.sin(i * 2.1), 0])
        cdots.add_updater(cdu)
        h4 = self.head("Now the BIRD")
        self.add(c_ph)
        self.play(FadeIn(VGroup(cab_g, cable), shift=UP * 0.3), FadeIn(cb, shift=DOWN * 0.4), self.pop(h4), run_time=0.5)
        self.add(cdots)
        self.bring_to_front(cb)
        self.at(19.6)
        h4b = self.lab("both feet, SAME wire", WHT, 0.62, [0, 5.45, 0])
        rings = VGroup(*[Circle(radius=0.28, stroke_color=CYAN, stroke_width=6).move_to([x, WY + WH / 2, 0]) for x in (footL, footR)])
        self.play(self.pop(h4b), Create(rings), run_time=0.4)
        self.at(21.05)
        tagL = self.lab("10,000 V", RED_, 0.55, [-1.45, -1.05, 0], HEAVY)
        tagR = self.lab("10,000 V", RED_, 0.55, [1.95, -1.05, 0], HEAVY)
        lkL = Line([footL, WY - WH / 2 - 0.05, 0], tagL.get_top() + UP * 0.05, stroke_color=RED_, stroke_width=3)
        lkR = Line([footR, WY - WH / 2 - 0.05, 0], tagR.get_top() + UP * 0.05, stroke_color=RED_, stroke_width=3)
        self.play(self.pop(tagL, 0.3), self.pop(tagR, 0.3), Create(lkL), Create(lkR), FadeOut(rings), run_time=0.4)
        self.at(22.05)
        diff = self.lab("difference: 0 V", YEL, 0.62, [0.6, -2.1, 0], HEAVY)
        self.play(self.pop(diff), run_time=0.35)

        # tiny Eli tries to charge up the leg
        TIN = {k: SPR[k] for k in ("excited", "dizzy", "confused")}
        tiny = ImageMobject(TIN["excited"]).set_height(0.8)
        tiny.set_resampling_algorithm(RESAMPLING_ALGORITHMS["linear"])
        T0 = 23.3

        def tiny_upd(m):
            t = self.renderer.time
            yb = WY + 0.05
            if t < 24.4:
                u = np.clip((t - T0) / 1.1, 0, 1); x = -4.4 + (footL - 0.15 + 4.4) * u; y = yb; spr = "excited"
            elif t < 25.3:
                u = (t - 24.4) / 0.9; x = footL - 0.15; y = yb + 0.75 * np.sin(u * PI / 2); spr = "excited"
            elif t < 25.97:
                x = footL - 0.15 + 0.04 * np.sin(t * 60); y = yb + 0.75; spr = "confused"
            elif t < 26.6:
                u = (t - 25.97) / 0.63; x = footL - 0.15 - 0.5 * u; y = yb + 0.75 * (1 - u) + 0.6 * np.sin(u * PI) * 0.6; spr = "dizzy"
            else:
                u = t - 26.6; x = footL - 0.65 + 1.5 * u; y = yb; spr = "dizzy"
            m.pixel_array = TIN[spr]
            m.set_height(0.8)
            m.move_to([x, y + 0.3, 0])
        self.at(T0)
        tiny_upd(tiny)
        tiny.add_updater(tiny_upd)
        self.play(FadeIn(tiny, scale=0.3), run_time=0.25)
        self.at(25.97)
        nop = self.lab("NO PUSH", RED_, 0.75, [-2.55, 3.35, 0], HEAVY).rotate(0.1)
        self.play(self.pop(nop, 0.3))
        self.at(28.6)
        cp = self.lab("I stay in the copper", COP_L, 0.6, [0.6, -2.1, 0], HEAVY)
        self.play(ReplacementTransform(diff, cp), FadeOut(nop), FadeOut(tiny), run_time=0.4)
        tiny.clear_updaters()
        self.at(29.65)
        self.play(FadeOut(VGroup(cable, cab_g, cdots, cb, tagL, tagR, lkL, lkR, cp, h4, h4b), shift=LEFT * 1.5), run_time=0.35)
        cdots.clear_updaters()

        # ================= 5. DANGER: wing touches the pole =================
        PXd = 3.0; DW = 0.45
        pole = VGroup(Rectangle(width=0.42, height=8.6, fill_color=WOOD, fill_opacity=1, stroke_width=0).move_to([PXd, -0.1, 0]),
                      Rectangle(width=0.08, height=8.6, fill_color=WOOD_L, fill_opacity=1, stroke_width=0).move_to([PXd - 0.12, -0.1, 0]))
        gwire = Line([PXd + 0.12, 4.2, 0], [PXd + 0.12, -4.3, 0], stroke_color="#4fbf6a", stroke_width=4)
        ground = Line([1.6, -4.4, 0], [4.6, -4.4, 0], stroke_color=GRY, stroke_width=5)
        ins = VGroup(*[Ellipse(width=0.14, height=0.42, fill_color="#9fb8c9", fill_opacity=1, stroke_width=0).move_to([PXd - 0.32 - 0.13 * k, DW, 0]) for k in range(3)])
        dwire = VGroup(Rectangle(width=PXd - 0.6 + 4.8, height=0.3, fill_color=COP, fill_opacity=1, stroke_width=0).move_to([(-4.8 + PXd - 0.6) / 2, DW, 0]))
        d_ph = ValueTracker(0.0)
        dspd = ValueTracker(0.12)
        d_ph.add_updater(lambda m, dt: m.increment_value(dt * dspd.get_value()))
        ND = 12
        ddots = VGroup(*[Dot(radius=0.06, color=YEL) for _ in range(ND)])

        def ddu(g):
            for i, d in enumerate(g):
                u = (d_ph.get_value() + i / ND) % 1
                d.move_to([-4.8 + (PXd - 0.6 + 4.8) * u, DW, 0])
        ddots.add_updater(ddu)
        BS2 = 1.55
        fx = 0.15
        db = bird(BS2, [fx, DW + 0.15, 0], flip=True, wing=False)
        shoulder = np.array([fx + 0.05 * BS2, DW + 0.15 + 1.0 * BS2, 0])
        tip_tgt = np.array([PXd - 0.2, 3.25, 0])
        wtip = ValueTracker(0.0)

        def mk_wing():
            u = wtip.get_value()
            tip = shoulder + (np.array([fx + 0.9, shoulder[1] + 0.25, 0]) - shoulder) * (1 - u) + (tip_tgt - shoulder) * u
            d = tip - shoulder; n = np.array([-d[1], d[0], 0]) / (np.linalg.norm(d) + 1e-9)
            return Polygon(shoulder + n * 0.3, shoulder - n * 0.25, tip - n * 0.05, tip + n * 0.12,
                           fill_color="#6f87a6", fill_opacity=1, stroke_color="#cfdcec", stroke_width=2)
        dwing = always_redraw(mk_wing)
        vlab = self.lab("10,000 V", RED_, 0.55, [-2.5, DW - 0.55, 0], HEAVY)
        glab = self.lab("grounded pole: 0 V", "#4fbf6a", 0.45, [1.25, -1.3, 0], HEAVY)
        h5 = self.head("But if a WING", WHT)
        h5b = self.head("touches the POLE...", YEL, 0.8, 5.45)
        self.add(d_ph)
        self.play(FadeIn(VGroup(pole, gwire, ground, ins, dwire), shift=UP * 0.3), FadeIn(db), FadeIn(dwing), FadeIn(vlab), self.pop(h5), run_time=0.45)
        self.add(ddots); self.bring_to_front(db, dwing)
        self.at(30.45)
        self.play(wtip.animate.set_value(1.0), run_time=0.55, rate_func=rate_functions.ease_in_out_sine)
        self.at(30.98)
        spark = Star(n=8, outer_radius=0.35, inner_radius=0.14, fill_color=YEL, fill_opacity=1, stroke_width=0).move_to(tip_tgt + RIGHT * 0.1)
        self.play(self.pop(h5b, 0.3), FadeIn(spark, scale=0.3), FadeIn(glab), run_time=0.3)
        self.at(31.74)
        sec = self.lab("(or a 2nd wire)", GRY, 0.5, [-2.3, 4.55, 0])
        self.play(FadeIn(sec), run_time=0.3)
        self.at(33.44)
        gd = self.lab("GIANT DROP!", RED_, 0.95, [-1.9, 4.55, 0], HEAVY)
        arr = Arrow([-2.5, DW - 0.85, 0], glab.get_left() + LEFT * 0.12, color=RED_, stroke_width=8, buff=0.05, max_tip_length_to_length_ratio=0.15)
        self.play(FadeOut(sec), self.pop(gd), GrowArrow(arr), run_time=0.4)
        # current rushes through the bird
        self.at(34.8)
        path_pts = [np.array([fx, DW + 0.2, 0]), np.array([fx + 0.05, DW + 1.3, 0]), shoulder, tip_tgt, np.array([PXd + 0.12, 2.6, 0]), np.array([PXd + 0.12, -4.3, 0])]
        bolt = VMobject(stroke_color=YEL, stroke_width=9).set_points_as_corners(path_pts)
        bolt_g = VGroup(glow(bolt, YEL, 4, 10), bolt)
        flash = Rectangle(width=9.2, height=16.2, fill_color=RED_, fill_opacity=0.35, stroke_width=0)
        tiny2 = ImageMobject(SPR["scared"]).set_height(0.7)
        seg = np.cumsum([0] + [np.linalg.norm(path_pts[i + 1] - path_pts[i]) for i in range(len(path_pts) - 1)])

        def along(s):
            s = np.clip(s, 0, seg[-1])
            k = min(np.searchsorted(seg, s, side="right") - 1, len(path_pts) - 2)
            return path_pts[k] + (path_pts[k + 1] - path_pts[k]) * (s - seg[k]) / (seg[k + 1] - seg[k])
        r0 = 34.85
        tiny2.add_updater(lambda m: m.move_to(along((self.renderer.time - r0) * 9.0) + RIGHT * 0.05))
        self.add(flash)
        self.play(Create(bolt_g), FadeOut(flash), FadeIn(tiny2), run_time=0.35)
        self.play(VGroup(db, dwing, pole, dwire).animate.shift(RIGHT * 0.08), run_time=0.06)
        self.play(VGroup(db, dwing, pole, dwire).animate.shift(LEFT * 0.08), run_time=0.06)
        self.bring_to_front(ddots, bolt_g, spark, tiny2)
        bolt_g.add_updater(lambda m: m[1].set_stroke(opacity=0.65 + 0.35 * np.sin(self.renderer.time * 40)))
        self.at(36.0)
        self.play(FadeOut(tiny2), run_time=0.2)
        tiny2.clear_updaters()
        self.at(36.6)
        bolt_g.clear_updaters()
        self.play(FadeOut(bolt_g[0]), bolt_g[1].animate.set_stroke(opacity=0.4), run_time=0.3)
        bb = self.lab("big wings = big danger", WHT, 0.5, [0.45, -2.25, 0], HEAVY)
        self.play(self.pop(bb), FadeOut(arr), run_time=0.35)
        self.at(38.4)
        self.play(FadeOut(VGroup(pole, gwire, ground, ins, dwire, ddots, db, bolt_g, vlab, glab, gd, h5, h5b, spark, bb)), FadeOut(dwing), run_time=0.35)
        ddots.clear_updaters(); self.remove(dwing)

        # ================= 6. NAME IT: voltage =================
        h6 = self.head("Engineers call that...", WHT, 0.8)
        self.play(self.pop(h6), run_time=0.35)
        self.at(39.73)
        hd = self.lab("height difference", GRY, 0.7, [0, 4.6, 0], HEAVY)
        self.play(self.pop(hd), run_time=0.3)
        self.at(40.47)
        vg = self.lab("VOLTAGE", YEL, 1.6, [0, 3.2, 0], HEAVY)
        vg_g = VGroup(glow(vg, YEL, 3, 6), vg)
        self.play(self.pop(vg_g, 0.35))
        # mini bird on a wire with the difference bracket
        mw = Line([-2.6, 0.2, 0], [3.4, 0.2, 0], stroke_color=COP, stroke_width=10)
        mb = bird(0.95, [0.4, 0.27, 0])
        self.at(41.15)
        br = BraceBetweenPoints([0.4 - 0.19, 0.05, 0], [0.4 + 0.19, 0.05, 0], direction=DOWN, color=YEL)
        brl = self.lab("0 V across", YEL, 0.5, [0.4, -0.7, 0], HEAVY)
        self.play(FadeIn(mw), FadeIn(mb, shift=DOWN * 0.3), run_time=0.3)
        self.play(GrowFromCenter(br), self.pop(brl), run_time=0.35)
        frm = MathTex(r"I", r"=", r"\frac{V}{R}", color=WHT).scale(1.25).move_to([0.6, -2.0, 0])
        self.play(Write(frm), run_time=0.5)
        self.at(42.8)
        frm2 = MathTex(r"I", r"=", r"\frac{0}{R}", r"=", r"0", color=WHT).scale(1.25).move_to([0.6, -2.0, 0])
        frm2[4].set_color(RED_); frm2[2].set_color(YEL)
        self.play(TransformMatchingTex(frm, frm2), run_time=0.45)
        nc = self.lab("no current through you", RED_, 0.55, [0.6, -3.35, 0], HEAVY)
        self.at(43.3)
        self.play(self.pop(nc), run_time=0.3)
        self.at(44.05)
        self.play(FadeOut(VGroup(h6, hd, vg_g, mw, mb, br, brl, frm2, nc)), run_time=0.35)

        # ================= 7. OUTRO =================
        hb2 = bird(0.72, sag(bu) + UP * 0.03)
        edots.add_updater(edu)
        espd.set_value(0.15)
        h7 = self.head("Not brave.", WHT)
        self.play(FadeIn(VGroup(poles, wire, hb2)), FadeIn(edots), run_time=0.4)
        self.at(45.06)
        self.play(self.pop(h7), run_time=0.3)
        self.at(46.7)
        h7b = self.head("Just on ONE level", CYAN, 0.85, 5.45)
        lv = DashedLine(sag(bu) + LEFT * 0.9 + UP * 0.02, sag(bu) + RIGHT * 0.9 + UP * 0.02, stroke_color=CYAN, stroke_width=5, dash_length=0.12)
        self.play(self.pop(h7b), Create(lv), run_time=0.35)
        # ---- stinger ----
        self.at(47.7)
        thv = Text("THOUSANDS OF VOLTS...", font="Fira Sans", weight=HEAVY, color=YEL).scale(0.85).move_to([0, 6.0, 0])
        self.play(FadeOut(h7), FadeOut(h7b), FadeOut(lv), espd.animate.set_value(0.55), self.pop(thv, 0.35), run_time=0.4, rate_func=rate_functions.ease_in_quad)
        self.at(50.23)
        l2 = Text("DOESN'T EVEN", font="Fira Sans", weight=HEAVY, color=WHT).scale(1.25)
        l3 = Text("NOTICE ME.", font="Fira Sans", weight=HEAVY, color=RED_).scale(1.7)
        stamp = VGroup(l2, l3).arrange(DOWN, buff=0.15).scale(0.9).move_to([-0.6, -5.45, 0])
        flash2 = Rectangle(width=9.2, height=16.2, fill_color=WHT, fill_opacity=0.55, stroke_width=0)
        self.add(flash2)
        everything = VGroup(poles, wire, hb2, thv)
        self.play(FadeIn(stamp, scale=2.2, rate_func=rate_functions.ease_out_cubic), FadeOut(flash2),
                  everything.animate.shift(UP * 0.12), run_time=0.22)
        self.play(everything.animate.shift(DOWN * 0.12), run_time=0.12)
        # bird casually looks away (flip) -- ignoring Eli
        self.at(51.0)
        self.play(hb2.animate.flip(UP), espd.animate.set_value(0.15), run_time=0.3)
        self.at(53.4)
