import math
from tkinter import messagebox
from ..config import Config, Lang
from ..core.types import Range

class PlotPresenter:
    def __init__(self, root, canvas_view, transformer, renderer, sampler, viewport,
                 expr_var, xmin_var, xmax_var, step_var):
        self.root = root
        self.cv = canvas_view
        self.t = transformer
        self.r = renderer
        self.sampler = sampler
        self.vp = viewport
        self.expr_var = expr_var
        self.xmin_var = xmin_var
        self.xmax_var = xmax_var
        self.step_var = step_var

        self._plot_job = None
        self._plot_scheduled = False

        # interactions state
        self.zoom_rect_id = None
        self.box_start = None
        self._pan_anchor = None
        self._pan_ranges0 = None
        self._pan_button = None  # 2=MMB, 3=RMB

        # bind events
        self._bind_events()

    # ---------------- events wiring ----------------
    def _bind_events(self):
        # wheel
        self.cv.bind("<MouseWheel>", self.on_wheel)
        self.cv.bind("<Button-4>", self.on_wheel_x11)
        self.cv.bind("<Button-5>", self.on_wheel_x11)
        self.root.bind_all("<MouseWheel>", self.on_wheel)
        self.root.bind_all("<Button-4>", self.on_wheel_x11)
        self.root.bind_all("<Button-5>", self.on_wheel_x11)
        # focus for wheel
        self.cv.bind("<Enter>", lambda e: self.cv.focus_set())

        # box zoom
        self.cv.bind("<ButtonPress-1>", self.on_box_zoom_start)
        self.cv.bind("<B1-Motion>", self.on_box_zoom_move)
        self.cv.bind("<ButtonRelease-1>", self.on_box_zoom_end)
        self.cv.bind("<Double-Button-1>", self.on_reset_view_y)

        # pan (RMB/MMB)
        self.cv.bind("<ButtonPress-3>", self.on_pan_start)
        self.cv.bind("<B3-Motion>", self.on_pan_move)
        self.cv.bind("<ButtonRelease-3>", self.on_pan_end)
        self.cv.bind("<ButtonPress-2>", self.on_pan_start)
        self.cv.bind("<B2-Motion>", self.on_pan_move)
        self.cv.bind("<ButtonRelease-2>", self.on_pan_end)

        # keyboard
        self.root.bind_all("<Return>", lambda e: self.plot_now())
        self.root.bind_all("<Escape>", self.on_escape)
        self.root.bind_all("r", lambda e: self.reset_all_view())

        # resize
        self.cv.bind("<Configure>", self.on_canvas_configure)

    # ---------------- schedule ----------------
    def schedule_plot(self):
        if self._plot_job is not None:
            try: self.root.after_cancel(self._plot_job)
            except Exception: pass
        self._plot_scheduled = True
        self._plot_job = self.root.after(Config.REPAINT_DEBOUNCE_MS, self.plot_now)

    def plot_now(self):
        if self._plot_job is not None:
            try: self.root.after_cancel(self._plot_job)
            except Exception: pass
            self._plot_job = None
        self._plot_scheduled = False
        self.plot()

    # ---------------- plotting ----------------
    def plot(self):
        w, h = self.cv.size()
        ml, mr, mt, mb = self.t.margins
        if w - ml - mr < 20 or h - mt - mb < 20:
            return

        try:
            expr = self.expr_var.get().strip()
            x_min = float(self.xmin_var.get())
            x_max = float(self.xmax_var.get())
            step  = float(self.step_var.get())
            if x_max <= x_min:
                raise ValueError("x_max должен быть больше x_min")
            if step <= 0:
                raise ValueError("шаг должен быть > 0")
        except Exception as e:
            if not self._plot_scheduled:
                messagebox.showerror(Lang.ERROR_INPUT_TITLE, str(e))
            return

        points = self.sampler.sample(expr, x_min, x_max, step)
        ys_valid = [y for _, y in points if y is not None]
        if not ys_valid:
            if not self._plot_scheduled:
                messagebox.showwarning(Lang.WARNING_NO_DATA_TITLE, Lang.WARNING_NO_DATA_MSG)
            self.cv.clear()
            return

        # autoscale Y if needed
        if self.vp.state.y is None:
            ys_sorted = sorted(ys_valid)
            def pct(vals, p):
                if not vals: return 0.0
                k = max(0, min(len(vals)-1, int(round((p/100.0)* (len(vals)-1)))))
                return vals[k]
            y_min = pct(ys_sorted, Config.PERCENTILE_LOW)
            y_max = pct(ys_sorted, Config.PERCENTILE_HIGH)
            if y_max == y_min:
                y_max += 1.0; y_min -= 1.0
            pad_y = Config.PADDING_RATIO_Y * (y_max - y_min)
            y_min -= pad_y; y_max += pad_y
            y_range = Range(y_min, y_max)
        else:
            y_range = self.vp.state.y

        # remember computed ranges
        self.last_x_range = Range(x_min, x_max)
        self.last_y_range = y_range

        # render
        self.cv.clear()
        self.r.render(self.cv, f"f(x) = {expr}", self.last_x_range, self.last_y_range,
                      points, Config.JUMP_THRESHOLD_RATIO)

    # ---------------- actions ----------------
    def clear(self):
        self.cv.clear(); self.vp.reset_y_auto()

    def reset_all_view(self):
        self.xmin_var.set(str(Config.DEFAULT_XMIN))
        self.xmax_var.set(str(Config.DEFAULT_XMAX))
        self.vp.reset_y_auto()
        self.plot_now()

    def on_reset_view_y(self, event=None):
        self.vp.reset_y_auto(); self.schedule_plot()

    # ---------------- wheel ----------------
    def on_wheel(self, event):
        is_shift = bool(event.state & Config.SHIFT_MASK)
        is_ctrl  = bool(event.state & Config.CTRL_MASK)
        delta = getattr(event, 'delta', 0)
        if delta == 0: return
        direction = 1 if delta > 0 else -1

        if is_shift:
            if not getattr(self, 'last_y_range', None): return
            w, h = self.cv.size()
            ml, mr, mt, mb = self.t.margins
            ih = max(1, h - mt - mb)
            py = min(max(getattr(event, 'y', h//2), mt), h - mb)
            frac = (py - mt) / ih
            base_y = Config.ZOOM_BASE_CTRL_Y if is_ctrl else Config.ZOOM_BASE_Y
            factor_y = base_y if direction > 0 else 1.0 / base_y
            self.vp.zoom_y(anchor_y=frac, factor=factor_y, y_range=self.last_y_range)
            self.schedule_plot()
        else:
            x_min = float(self.xmin_var.get()); x_max = float(self.xmax_var.get())
            if x_max <= x_min: return
            w, h = self.cv.size(); ml, mr, mt, mb = self.t.margins
            iw = max(1, w - ml - mr)
            px = min(max(getattr(event, 'x', w//2), ml), w - mr)
            frac = (px - ml) / iw
            base = Config.ZOOM_BASE_CTRL if is_ctrl else Config.ZOOM_BASE
            factor = base if direction > 0 else 1.0 / base
            # delegate to viewport
            self.vp.state.x = Range(x_min, x_max)
            self.vp.zoom_x(anchor_x=frac, factor=factor)
            self.xmin_var.set(str(self.vp.state.x.min))
            self.xmax_var.set(str(self.vp.state.x.max))
            self.schedule_plot()

    def on_wheel_x11(self, event):
        class E: pass
        e = E(); e.x=event.x; e.y=event.y; e.state=event.state; e.delta = 120 if event.num==4 else -120
        self.on_wheel(e)

    # ---------------- box zoom ----------------
    def on_box_zoom_start(self, event):
        self.box_start = (event.x, event.y)
        if self.zoom_rect_id is None:
            self.zoom_rect_id = self.cv.create_rectangle(event.x, event.y, event.x, event.y, outline="#3b82f6", dash=(4,2))
    def on_box_zoom_move(self, event):
        if self.box_start is None or self.zoom_rect_id is None: return
        x0, y0 = self.box_start
        self.cv.coords(self.zoom_rect_id, x0, y0, event.x, event.y)
    def on_box_zoom_end(self, event):
        if self.box_start is None: return
        x0, y0 = self.box_start; x1, y1 = event.x, event.y
        self.box_start = None
        if self.zoom_rect_id is not None:
            self.cv.delete(self.zoom_rect_id); self.zoom_rect_id = None
        if abs(x1-x0) < 4 or abs(y1-y0) < 4: return
        # convert to data
        xr = getattr(self, 'last_x_range', None); yr = getattr(self, 'last_y_range', None)
        if not (xr and yr): return
        xa, ya = self.t.screen_to_data(x0, y0, xr, yr)
        xb, yb = self.t.screen_to_data(x1, y1, xr, yr)
        nx_min, nx_max = sorted((xa, xb)); ny_min, ny_max = sorted((ya, yb))
        self.xmin_var.set(str(nx_min)); self.xmax_var.set(str(nx_max))
        self.vp.state.y = Range(ny_min, ny_max)
        self.schedule_plot()

    # ---------------- pan ----------------
    def on_pan_start(self, event):
        xr = getattr(self, 'last_x_range', None); yr = getattr(self, 'last_y_range', None)
        if not (xr and yr): return
        self._pan_anchor = (event.x, event.y)
        self._pan_ranges0 = (xr, yr)
        self._pan_button = getattr(event, 'num', None)
    def on_pan_move(self, event):
        if not (self._pan_anchor and self._pan_ranges0): return
        (ax, ay) = self._pan_anchor
        (xr0, yr0) = self._pan_ranges0
        w, h = self.cv.size(); ml, mr, mt, mb = self.t.margins
        iw = max(1, w-ml-mr); ih = max(1, h-mt-mb)
        dx_px = event.x - ax; dy_px = event.y - ay
        if self._pan_button in (2,3):  # invert for MMB/RMB
            dx_px *= -1; dy_px *= -1
        dx_frac = dx_px / iw
        dy_frac = -dy_px / ih
        lock_x = bool(event.state & Config.SHIFT_MASK)
        # update viewport from previous xr0
        self.vp.state.x = xr0
        self.vp.pan(dx_frac, dy_frac, y_range=yr0, lock_x=lock_x)
        # reflect X to entries
        self.xmin_var.set(str(self.vp.state.x.min))
        self.xmax_var.set(str(self.vp.state.x.max))
        self.schedule_plot()
    def on_pan_end(self, event):
        self._pan_anchor = None; self._pan_ranges0 = None; self._pan_button = None

    # ---------------- keys ----------------
    def on_escape(self, event=None):
        cancelled = False
        if getattr(self, 'zoom_rect_id', None) is not None:
            self.cv.delete(self.zoom_rect_id); self.zoom_rect_id = None; cancelled = True
        if getattr(self, 'box_start', None) is not None:
            self.box_start = None; cancelled = True
        if cancelled:
            self.schedule_plot()
        else:
            self.reset_all_view()

    # ---------------- sizing ----------------
    def on_canvas_configure(self, event):
        # just redraw with debounce
        self.schedule_plot()