from manim import *
import numpy as np

config.pixel_width, config.pixel_height = 1080, 1920
config.frame_width, config.frame_height = 9, 16
config.frame_rate = 30
config.background_color = "#0a0e17"

COP = "#e08a45"; COP_D = "#9c5527"; COP_L = "#ffb27a"
RED_ = "#ff4d5e"; BLU_ = "#3d8bff"; YEL = "#ffd23f"; CYAN = "#3fe0ff"; WHT = "#f3f5f9"; GRN = "#3dff9a"; GRY = "#5d6878"
PH = [RED_, YEL, BLU_]
C0 = np.array([0, 1.0, 0])  # main centre
import json as _json
WARP = _json.load(open('warp.json'))

def pol(a, r, c=C0):
    return c + r * np.array([np.cos(a), np.sin(a), 0])

def glow(mob, col, layers=4, w=10):
    g = VGroup()
    for i in range(layers):
        m = mob.copy().set_fill(opacity=0).set_stroke(col, width=w * (1 + i * 1.3), opacity=0.16 / (i + 1))
        g.add(m)
    return g


class Short(Scene):
    def play(self, *a, **k):
        super().play(*a, **k)
        if hasattr(self, '_eli'): self.bring_to_front(self._eli)

    def at(self, t):
        t = float(np.interp(t, [a for a,_ in WARP], [b for _,b in WARP]))
        dt = t - self.renderer.time
        if dt > 1e-3:
            self.wait(dt)

    def head(self, s, col=WHT, size=0.85, y=6.3):
        return Text(s, font="Fira Sans", weight=HEAVY, color=col).scale(size).move_to([0, y, 0])

    def pop(self, mob, rt=0.35):
        return FadeIn(mob, scale=0.6, rate_func=rate_functions.ease_out_back, run_time=rt)

    def construct(self):
        # soft background glow
        bgl = VGroup(*[Circle(radius=r, fill_color="#16304f", fill_opacity=0.10, stroke_width=0).move_to(C0) for r in (7, 5.5, 4)])
        self.add(bgl)
        clock = ValueTracker(0.0)
        clock.add_updater(lambda m, dt: m.increment_value(dt))
        self.add(clock)

        # ================= ELI (host mascot) =================
        import json
        LIPS = json.load(open("lips.json"))
        from PIL import Image as _PI
        SPR = {}
        for nme in ["mouth_closed", "mouth_slight", "mouth_mid", "mouth_open", "blink", "thinking", "shocked", "happy",
                    "dizzy", "excited", "smug", "proud", "scared", "confused"]:
            SPR[nme] = np.array(_PI.open(f"spr_small/{nme}.png").convert("RGBA"))
        eli_img = ImageMobject(SPR["mouth_closed"]); eli_img.set_resampling_algorithm(RESAMPLING_ALGORITHMS["linear"])
        # (t_start, state, place)  state = "talk" or a sprite name; place = "big" | "host" | "off"
        TL = [(0.0, "talk", "big"), (2.65, "smug", "big"), (3.8, "talk", "big"), (5.7, "shocked", "big"), (6.6, "talk", "big"),
              (6.95, "talk", "host"), (11.25, "confused", "host"), (12.1, "proud", "host"), (13.1, "talk", "host"),
              (17.55, "excited", "host"), (19.15, "smug", "host"), (21.75, "talk", "host"), (28.7, "excited", "host"),
              (29.65, "proud", "host"), (31.95, "shocked", "host"), (33.45, "talk", "host"), (36.85, "excited", "host"),
              (37.9, "talk", "host"), (39.25, "scared", "host"), (41.2, "talk", "host"), (48.6, "dizzy", "host"),
              (50.4, "talk", "host"), (55.15, "smug", "host"), (55.8, "talk", "big"), (58.5, "excited", "big"),
              (59.45, "smug", "big"), (61.9, "confused", "big"), (65.0, "confused", "big")]
        PLACES = {"big": (np.array([2.6, -2.3, 0]), 3.7), "host": (np.array([-3.3, -3.75, 0]), 2.5)}
        def eli_state(t):
            cur = TL[0]
            for e in TL:
                if t >= e[0]: cur = e
            return cur
        def place_at(t):
            # smooth move between places over 0.45s
            prev = None; cur = TL[0]
            for e in TL:
                if t >= e[0]: prev, cur = cur, e
            p1, h1 = PLACES[cur[2]]
            if prev is not None and prev[2] != cur[2]:
                u = min(1, (t - cur[0]) / 0.45); u = u * u * (3 - 2 * u)
                p0, h0 = PLACES[prev[2]]
                return p0 + (p1 - p0) * u, h0 + (h1 - h0) * u
            return p1, h1
        eli_t = ValueTracker(0.0)
        eli_t.add_updater(lambda m, dt: m.increment_value(dt))
        def eli_upd(g, dt=0):
            t = self.renderer.time
            st = eli_state(t)
            name = st[1]
            if name == "talk":
                f = int(t * 30)
                lv = LIPS[f] if f < len(LIPS) else 0
                name = ["mouth_closed", "mouth_slight", "mouth_mid", "mouth_open"][lv]
                if lv == 0 and (int(t * 10) % 37) in (0, 1):  # occasional blink while quiet
                    name = "blink"
                elif (t % 3.3) < 0.1 and lv <= 1:
                    name = "blink"
            pos, h = place_at(t)
            # pop on state change
            since = t - st[0]
            pop = 1 + 0.12 * np.exp(-since * 9) * np.sin(min(since, 0.5) * 25) if st[1] != "talk" else 1
            bob = 0.06 * np.sin(t * 3.1)
            g.pixel_array = SPR[name]
            g.set_height(h * pop)
            g.move_to(pos + np.array([0, bob, 0]))
        eli_g = eli_img
        eli_upd(eli_g)
        eli_g.add_updater(eli_upd)
        self.add(eli_t, eli_g)
        self._eli = eli_g

        # ================= 1. FAN HOOK =================
        fan_c = np.array([-0.6, 1.9, 0])
        cage = Circle(radius=2.35, stroke_color=GRY, stroke_width=6).move_to(fan_c)
        cage_sp = VGroup(*[Line(pol(a, 0.4, fan_c), pol(a, 2.35, fan_c), stroke_color=GRY, stroke_width=2, stroke_opacity=0.6) for a in np.linspace(0, 2 * PI, 16, endpoint=False)])
        blades = VGroup()
        for k in range(3):
            b = Ellipse(width=1.9, height=0.85, fill_color="#9fd6ff", fill_opacity=0.9, stroke_color=WHT, stroke_width=2)
            b.move_to(fan_c + np.array([1.05, 0, 0])).rotate(0.25, about_point=fan_c + np.array([1.05, 0, 0]))
            b.rotate(2 * PI * k / 3, about_point=fan_c)
            blades.add(b)
        hub = Circle(radius=0.38, fill_color="#d8e2ee", fill_opacity=1, stroke_width=0).move_to(fan_c)
        pole = Rectangle(width=0.32, height=3.0, fill_color="#8a96a6", fill_opacity=1, stroke_width=0).move_to(fan_c + DOWN * 3.6)
        base = Ellipse(width=2.6, height=0.6, fill_color="#8a96a6", fill_opacity=1, stroke_width=0).move_to(fan_c + DOWN * 5.1)
        blades.add_updater(lambda m, dt: m.rotate(-dt * 9, about_point=fan_c))
        fan = VGroup(pole, base, cage_sp, blades, hub, cage)
        h1 = self.head("Your fan is CHASING")
        h1b = self.head("something", YEL, 0.85, 5.45)
        self.play(FadeIn(fan, shift=UP * 0.3), self.pop(h1), run_time=0.6)
        self.add(blades)
        self.play(self.pop(h1b))
        # ghost field running ahead
        ghost = Arc(radius=2.65, angle=PI / 3, stroke_color=CYAN, stroke_width=14).move_arc_center_to(fan_c)
        ghost_g = VGroup(ghost, glow(ghost, CYAN))
        ghost_g.add_updater(lambda m, dt: m.rotate(-dt * 9.6, about_point=fan_c))
        self.at(2.3)
        never = Text("...it can never catch", font="Fira Sans", weight=BOLD, color=CYAN).scale(0.6).move_to([-1.55, -2.35, 0])
        self.play(FadeIn(ghost_g), self.pop(never), run_time=0.5)
        self.at(4.45)
        self.play(FadeOut(VGroup(fan, ghost_g, never, h1, h1b), shift=LEFT * 1.5), run_time=0.35)
        blades.clear_updaters(); ghost_g.clear_updaters()

        # ================= 2. COPPER PIPE =================
        px = 1.2
        pipe_back = Rectangle(width=1.7, height=8.6, fill_color=COP_D, fill_opacity=0.55, stroke_width=0).move_to([px, 0.6, 0])
        pipe_l = Rectangle(width=0.22, height=8.6, fill_color=COP, fill_opacity=1, stroke_width=0).move_to([px - 0.85, 0.6, 0])
        pipe_r = Rectangle(width=0.22, height=8.6, fill_color=COP, fill_opacity=1, stroke_width=0).move_to([px + 0.85, 0.6, 0])
        shine = Rectangle(width=0.06, height=8.6, fill_color=COP_L, fill_opacity=0.9, stroke_width=0).move_to([px - 0.8, 0.6, 0])
        rings = VGroup(*[Ellipse(width=1.92, height=0.32, stroke_color=COP_L, stroke_width=2, stroke_opacity=0.35).move_to([px, y, 0]) for y in np.arange(-3.4, 4.8, 0.8)])
        pipe_lab = Text("copper pipe", font="Fira Sans", weight=BOLD, color=COP_L).scale(0.45).move_to([px, -4.05, 0])
        def magnet(w=0.95, h=0.85):
            n = Rectangle(width=w, height=h / 2, fill_color=RED_, fill_opacity=1, stroke_width=0)
            s = Rectangle(width=w, height=h / 2, fill_color=BLU_, fill_opacity=1, stroke_width=0)
            g = VGroup(n, s).arrange(DOWN, buff=0)
            g.add(Text("N", font="Fira Sans", weight=BOLD, color=WHT).scale(0.35).move_to(n), Text("S", font="Fira Sans", weight=BOLD, color=WHT).scale(0.35).move_to(s))
            return g
        mag = magnet().move_to([px, 5.6, 0])
        h2 = self.head("Drop a magnet")
        self.play(FadeIn(VGroup(pipe_back, rings, pipe_l, pipe_r, shine), shift=UP * 0.4), self.pop(h2), FadeIn(pipe_lab), run_time=0.5)
        self.play(FadeIn(mag, shift=DOWN * 0.5), run_time=0.3)
        # slow fall
        my = ValueTracker(5.0)
        mag.add_updater(lambda m: m.move_to([px, my.get_value(), 0]))
        my.add_updater(lambda m, dt: m.increment_value(-0.33 * dt))
        self.add(my)
        # air comparison: ghost magnet dropping fast
        self.at(6.85)
        air = magnet(0.8, 0.7).set_opacity(0.55).move_to([-1.35, 5.2, 0])
        air_lab = Text("no pipe", font="Fira Sans", weight=BOLD, color=GRY).scale(0.45).move_to([-1.35, -2.0, 0])
        floor = Line([-2.3, -1.6, 0], [-0.4, -1.6, 0], stroke_color=GRY, stroke_width=3)
        self.add(air, air_lab, floor)
        self.play(air.animate.move_to([-1.35, -1.25, 0]), rate_func=rate_functions.ease_in_quad, run_time=0.5)
        slow = Text("slow motion?!", font="Fira Sans", weight=HEAVY, color=YEL).scale(0.6).move_to([-1.9, 2.4, 0]).rotate(0.12)
        self.play(self.pop(slow), run_time=0.35)
        self.at(8.5)
        why = Text("WHY?", font="Fira Sans", weight=HEAVY, color=YEL).scale(1.6).move_to([-2.0, 0.6, 0])
        self.play(FadeOut(slow), FadeOut(VGroup(air, air_lab, floor)), self.pop(why, 0.3))
        self.at(9.3)
        # eddy currents
        h3 = self.head("Moving magnet = CURRENT")
        def eddy(dy, sign):
            e = Ellipse(width=2.25, height=0.55, stroke_color=YEL, stroke_width=5)
            e.add_updater(lambda m: m.move_to([px, my.get_value() + dy, 0]))
            dots = VGroup(*[Triangle(fill_color=YEL, fill_opacity=1, stroke_width=0).scale(0.11) for _ in range(3)])
            def du(g):
                c = np.array([px, my.get_value() + dy, 0])
                for i, d in enumerate(g):
                    a = sign * clock.get_value() * 4 + 2 * PI * i / 3
                    d.move_to(c + np.array([1.125 * np.cos(a), 0.275 * np.sin(a), 0]))
                    d.set_opacity(1 if np.sin(a) < 0.2 else 0.25)
            dots.add_updater(du)
            return VGroup(e, glow(e, YEL, 3, 6).add_updater(lambda m: m.move_to([px, my.get_value() + dy, 0])), dots)
        e1, e2 = eddy(0.85, 1), eddy(-0.85, -1)
        swirl = Text("current swirls", font="Fira Sans", weight=BOLD, color=YEL).scale(0.5).next_to([px + 1.1, 0, 0], RIGHT, buff=0).set_y(0)
        swirl.add_updater(lambda m: m.set_y(my.get_value() + 1.5))
        self.play(FadeOut(why), ReplacementTransform(h2, h3), Create(e1[0]), Create(e2[0]), run_time=0.5)
        self.add(e1, e2)
        self.play(FadeIn(swirl), run_time=0.3)

        tiny = ImageMobject("spr_small/dizzy.png").set_height(0.75)
        def tiny_upd(m):
            a_ = clock.get_value() * 4.2
            m.move_to([px + 1.12 * np.cos(a_), my.get_value() + 0.85 + 0.27 * np.sin(a_), 0])
        tiny.add_updater(tiny_upd)
        self.at(11.1)
        self.play(FadeIn(tiny, scale=0.3), run_time=0.3)
        self.at(12.95)
        push = VGroup(*[Arrow(start=[px + dx, 0, 0], end=[px + dx, 1.1, 0], color=GRN, stroke_width=10, buff=0, max_tip_length_to_length_ratio=0.35) for dx in (-0.5, 0.5)])
        push.add_updater(lambda m: m.move_to([px, my.get_value() - 1.35, 0]))
        pb = Text("pushes back!", font="Fira Sans", weight=HEAVY, color=GRN).scale(0.6).move_to([-2.0, 0, 0])
        self.play(GrowArrow(push[0]), GrowArrow(push[1]), self.pop(pb), run_time=0.45)
        self.at(14.55)
        self.play(FadeOut(VGroup(pipe_back, rings, pipe_l, pipe_r, shine, pipe_lab, mag, e1, e2, push, pb, swirl, h3), shift=LEFT * 1.5), FadeOut(tiny), run_time=0.35)
        my.clear_updaters()
        for m in (mag, e1, e2, push, swirl): m.clear_updaters()

        # ================= 3. FLIP: magnet around copper cylinder =================
        R_D = 1.85
        th_m = ValueTracker(PI / 2)   # magnet / field angle
        th_d = ValueTracker(0.0)      # copper angle
        w_m = ValueTracker(0.0)       # field angular speed
        ratio = ValueTracker(0.0)     # copper/field
        def tick(m, dt):
            th_m.increment_value(-w_m.get_value() * dt)
            th_d.increment_value(-w_m.get_value() * ratio.get_value() * dt)
        drv = Mobject(); drv.add_updater(tick); self.add(drv)
        disk = Circle(radius=R_D, fill_color=COP, fill_opacity=1, stroke_color=COP_L, stroke_width=5).move_to(C0)
        rim_in = Circle(radius=R_D - 0.25, stroke_color=COP_D, stroke_width=3).move_to(C0)
        spokes = always_redraw(lambda: VGroup(*[Line(pol(th_d.get_value() + 2 * PI * k / 6, 0.45), pol(th_d.get_value() + 2 * PI * k / 6, R_D - 0.3), stroke_color=COP_D, stroke_width=6) for k in range(6)]))
        marker = always_redraw(lambda: Dot(pol(th_d.get_value(), R_D - 0.55), radius=0.16, color=WHT))
        axle = Circle(radius=0.35, fill_color="#c8d0da", fill_opacity=1, stroke_width=0).move_to(C0)
        cyl_lab = Text("copper", font="Fira Sans", weight=BOLD, color=COP_L).scale(0.45).move_to(C0 + DOWN * (R_D + 0.45))
        omag = always_redraw(lambda: magnet(0.8, 0.75).rotate(th_m.get_value() - PI / 2).move_to(pol(th_m.get_value(), R_D + 0.75)))
        h4 = self.head("Now FLIP it")
        self.play(FadeIn(VGroup(disk, rim_in), shift=UP * 0.3), self.pop(h4), run_time=0.45)
        self.add(spokes, marker, axle)
        self.play(FadeIn(omag), FadeIn(cyl_lab), run_time=0.4)
        self.play(w_m.animate.set_value(2.6), run_time=1.0)
        self.at(18.05)
        sw = always_redraw(lambda: VGroup(*[
            Arc(radius=0.42, start_angle=th_m.get_value() + o, angle=1.6 * PI, stroke_color=YEL, stroke_width=6).add_tip(tip_length=0.18, tip_width=0.18)
            .move_arc_center_to(pol(th_m.get_value() + o * 0.55, R_D - 0.7)) for o in (-0.55, 0.55)]))
        h5 = self.head("Copper gets DRAGGED")
        self.play(ReplacementTransform(h4, h5), FadeIn(sw), FadeOut(cyl_lab), run_time=0.4)
        self.at(20.9)
        spin_t = Text("it spins too!", font="Fira Sans", weight=HEAVY, color=GRN).scale(0.62).move_to([0, -2.55, 0])
        self.play(ratio.animate.set_value(0.8), self.pop(spin_t), run_time=1.4)

        # ================= 4. INDUCTION MOTOR: coils =================
        self.at(22.6)
        tag = Text("= INDUCTION MOTOR", font="Fira Sans", weight=HEAVY, color=CYAN).scale(0.8).move_to([0, 6.3, 0])
        self.play(ReplacementTransform(h5, tag), FadeOut(spin_t), run_time=0.4)
        self.at(24.4)
        cross = VGroup(Line(UL, DR), Line(UR, DL)).set_stroke(RED_, 12).scale(0.55)
        cross.add_updater(lambda m: m.move_to(pol(th_m.get_value(), R_D + 0.75)))
        nomag = Text("no spinning magnet", font="Fira Sans", weight=BOLD, color=RED_).scale(0.5).move_to([0, -2.55, 0])
        self.play(Create(cross), self.pop(nomag), run_time=0.4)
        self.play(FadeOut(omag), FadeOut(cross), run_time=0.4)
        cross.clear_updaters()
        # coils
        NCO = 6; R_C = R_D + 0.95
        coils = VGroup()
        for k in range(NCO):
            a = PI / 2 - 2 * PI * k / NCO
            core = Rectangle(width=0.62, height=0.9, fill_color="#46505e", fill_opacity=1, stroke_width=0)
            wind = VGroup(*[Line(LEFT * 0.38, RIGHT * 0.38, stroke_color=COP, stroke_width=5).shift(UP * y) for y in np.linspace(-0.33, 0.33, 6)])
            c = VGroup(core, wind).rotate(a - PI / 2).move_to(pol(a, R_C)); c.a = a; c.ph = k % 3
            coils.add(c)
        lights = VGroup(*[Circle(radius=0.55, fill_color=PH[c.ph], fill_opacity=0, stroke_width=0).move_to(c) for c in coils])
        def lu(g):
            for k, l in enumerate(g):
                v = np.cos(coils[k].a - th_m.get_value())
                l.set_fill(PH[coils[k].ph], opacity=0.85 * max(0, v) ** 3)
        lights.add_updater(lu)
        self.at(26.1)
        ct = Text("coils take turns", font="Fira Sans", weight=BOLD, color=WHT).scale(0.5).move_to([0, -2.55, 0])
        self.play(FadeOut(nomag), LaggedStart(*[FadeIn(c, scale=0.5) for c in coils], lag_ratio=0.08), FadeIn(ct), run_time=0.8)
        self.add(lights, coils)
        self.at(28.4)
        farc = always_redraw(lambda: VGroup(
            Arc(radius=R_D + 0.32, start_angle=th_m.get_value() - PI / 6, angle=PI / 3, stroke_color=CYAN, stroke_width=16),
            *[Arc(radius=R_D + 0.32, start_angle=th_m.get_value() - PI / 6, angle=PI / 3, stroke_color=CYAN, stroke_width=16 * (1 + i * 1.4), stroke_opacity=0.15 / (i + 1)) for i in range(3)]))
        ft = Text("the FIELD goes around", font="Fira Sans", weight=HEAVY, color=CYAN).scale(0.58).move_to([0, -2.55, 0])
        self.play(FadeIn(farc), ReplacementTransform(ct, ft), run_time=0.5)

        # ================= 5. TWIST =================
        self.at(31.2)
        h6 = self.head("But here's the twist", YEL)
        self.play(ReplacementTransform(tag, h6), FadeOut(ft), run_time=0.4)
        # speed meters
        def meter(label, col, y, get):
            t = Text(label, font="Fira Sans", weight=BOLD, color=col).scale(0.42).move_to([-1.95, y, 0])
            bg = RoundedRectangle(corner_radius=0.15, width=4.7, height=0.4, fill_color="#1a2230", fill_opacity=1, stroke_width=0).move_to([1.1, y, 0])
            fg = always_redraw(lambda: RoundedRectangle(corner_radius=0.15, width=max(0.31, 4.7 * get()), height=0.4, fill_color=col, fill_opacity=1, stroke_width=0).align_to(bg, LEFT).set_y(y))
            return VGroup(t, bg, fg)
        M1 = meter("FIELD", CYAN, -2.75, lambda: 1.0)
        M2 = meter("COPPER", COP_L, -3.35, lambda: ratio.get_value())
        self.play(FadeIn(M1), FadeIn(M2), ratio.animate.set_value(0.92), run_time=0.8)
        self.at(34.3)
        sl = Text("pushed only while the field SLIDES past", font="Fira Sans", weight=BOLD, color=WHT).scale(0.36).move_to([0.9, -4.0, 0])
        self.play(FadeIn(sl), run_time=0.3)
        self.at(35.85)
        self.play(ratio.animate.set_value(1.0), FadeOut(sl), run_time=1.3)
        self.remove(sw)
        sw_f = sw.copy(); self.add(sw_f); self.play(FadeOut(sw_f), run_time=0.2)
        n1 = Text("NO SLIDING", font="Fira Sans", weight=HEAVY, color=WHT).scale(0.62)
        n2 = Text("NO CURRENT", font="Fira Sans", weight=HEAVY, color=WHT).scale(0.62)
        n3 = Text("NO PUSH", font="Fira Sans", weight=HEAVY, color=RED_).scale(0.75)
        n1.scale(0.72); n2.scale(0.72); n3.scale(0.6)
        VGroup(n1, n2, n3).arrange(RIGHT, buff=0.25).scale(0.85).move_to([0.95, -4.1, 0])
        self.at(37.4); self.play(self.pop(n1, 0.25))
        self.at(38.25); self.play(self.pop(n2, 0.25))
        self.at(39.15); self.play(self.pop(n3, 0.3))

        # ================= 6. SLIP =================
        self.at(40.05)
        h7 = self.head("So it stays BEHIND")
        self.play(ReplacementTransform(h6, h7), FadeOut(VGroup(n1, n2, n3)), ratio.animate.set_value(0.967), run_time=0.6)
        self.add(sw)
        gap = always_redraw(lambda: Rectangle(width=4.7 * (1 - ratio.get_value()) + 0.001, height=0.4, fill_color=RED_, fill_opacity=1, stroke_width=0)
                            .move_to([1.1 + 2.35 - 4.7 * (1 - ratio.get_value()) / 2, -3.35, 0]))
        self.add(gap)
        self.at(42.1)
        pct = Text("~3% slower", font="Fira Sans", weight=HEAVY, color=RED_).scale(0.62).move_to([1.1, -4.1, 0])
        self.play(self.pop(pct), Indicate(gap, color=RED_, scale_factor=1.6), run_time=0.5)
        self.at(43.75)
        slip = Text("SLIP", font="Fira Sans", weight=HEAVY, color=RED_).scale(1.5).move_to([0, 4.85, 0])
        frm = MathTex(r"s=\frac{n_{\text{field}}-n_{\text{rotor}}}{n_{\text{field}}}\approx 3\%", color=WHT).scale(0.78).move_to([1.0, -4.25, 0])
        self.play(self.pop(slip, 0.35), FadeOut(pct), run_time=0.35)
        self.play(Write(frm), run_time=0.9)

        # ================= 7. OUTRO =================
        self.at(45.7)
        motor_all = VGroup(disk, rim_in, spokes, marker, axle, coils, lights, farc, sw, M1, M2, gap)
        self.play(FadeOut(motor_all), FadeOut(frm), FadeOut(slip), FadeOut(h7), run_time=0.4)
        drv.clear_updaters()
        spd = ValueTracker(9.0)
        blades.add_updater(lambda m, dt: m.rotate(-dt * spd.get_value(), about_point=fan_c))
        ghost_g.add_updater(lambda m, dt: m.rotate(-dt * spd.get_value() * 1.07, about_point=fan_c))
        h8 = self.head("Chasing a field")
        h8b = self.head("it can NEVER catch", CYAN, 0.85, 5.45)
        self.play(FadeIn(fan), FadeIn(ghost_g), self.pop(h8), run_time=0.5)
        self.add(blades, ghost_g)
        self.at(48.4)
        self.play(self.pop(h8b))
        # ---- catchy outro stinger ----
        self.at(50.1)
        self.play(spd.animate.set_value(26), FadeOut(h8), FadeOut(h8b), run_time=0.45, rate_func=rate_functions.ease_in_quad)
        self.at(50.55)
        al = Text("ALWAYS", font="Fira Sans", weight=HEAVY, color=WHT).scale(1.25).move_to([0, 6.0, 0])
        self.play(self.pop(al, 0.3))
        self.at(51.42)
        l2 = Text("ONE STEP", font="Fira Sans", weight=HEAVY, color=CYAN).scale(1.55)
        l3 = Text("BEHIND.", font="Fira Sans", weight=HEAVY, color=RED_).scale(1.9)
        stamp = VGroup(l2, l3).arrange(DOWN, buff=0.15).scale(0.9).move_to([-0.9, -5.05, 0])
        flash = Rectangle(width=9.2, height=16.2, fill_color=WHT, fill_opacity=0.55, stroke_width=0)
        self.add(flash)
        everything = VGroup(fan, ghost_g, al)
        self.play(FadeIn(stamp, scale=2.2, rate_func=rate_functions.ease_out_cubic), FadeOut(flash),
                  everything.animate.shift(UP * 0.12), run_time=0.22)
        self.play(everything.animate.shift(DOWN * 0.12), run_time=0.12)
        self.play(spd.animate.set_value(10), run_time=1.2)
        self.at(54.5)
