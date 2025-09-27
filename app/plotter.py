import tkinter as tk
from .config import Config, Lang, Styles
from .ui.canvas_view import PlotCanvasView
from .ui.hotkeys_panel import HotkeysPanel
from .ui.presenter import PlotPresenter
from .core.transformer import Transformer
from .core.axes import AxesLayout
from .core.renderer import PlotRenderer
from .core.viewport import Viewport
from .core.types import Range
from .core.sampler import PlotSampler

class PlotterApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(Lang.WINDOW_TITLE)
        self.geometry("860x640")

        # Controls
        ctrl = tk.Frame(self, padx=8, pady=6)
        ctrl.pack(fill="x")
        tk.Label(ctrl, text=Lang.LABEL_FUNC).grid(row=0, column=0, sticky="w")
        self.expr_var = tk.StringVar(value=Config.DEFAULT_EXPR)
        tk.Entry(ctrl, textvariable=self.expr_var, width=44).grid(row=0, column=1, columnspan=4, sticky="we", padx=4)
        tk.Label(ctrl, text=Lang.LABEL_XMIN).grid(row=1, column=0, sticky="e")
        self.xmin_var = tk.StringVar(value=str(Config.DEFAULT_XMIN))
        tk.Entry(ctrl, textvariable=self.xmin_var, width=10).grid(row=1, column=1, sticky="w", padx=4)
        tk.Label(ctrl, text=Lang.LABEL_XMAX).grid(row=1, column=2, sticky="e")
        self.xmax_var = tk.StringVar(value=str(Config.DEFAULT_XMAX))
        tk.Entry(ctrl, textvariable=self.xmax_var, width=10).grid(row=1, column=3, sticky="w", padx=4)
        tk.Label(ctrl, text=Lang.LABEL_STEP).grid(row=1, column=4, sticky="e")
        self.step_var = tk.StringVar(value=str(Config.DEFAULT_STEP))
        tk.Entry(ctrl, textvariable=self.step_var, width=10).grid(row=1, column=5, sticky="w", padx=4)
        tk.Button(ctrl, text=Lang.BUTTON_PLOT, command=lambda: self.presenter.plot_now()).grid(row=0, column=6, sticky="w", padx=4)
        tk.Button(ctrl, text=Lang.BUTTON_CLEAR, command=lambda: (self.presenter.clear(), self.presenter.schedule_plot())).grid(row=0, column=7, sticky="w", padx=4)
        tk.Button(ctrl, text=Lang.BUTTON_RESET, command=lambda: self.presenter.reset_all_view()).grid(row=0, column=8, sticky="w", padx=4)

        # Canvas (View)
        self.canvas = PlotCanvasView(self, bg="white", width=840, height=500)
        self.canvas.pack(fill="both", expand=True, padx=8, pady=8)

        # Styles
        Styles.ensure(self)

        # Hotkeys (collapsible)
        # TODO: implement width adjustment later, or never LOL
        # self.hotkeys = HotkeysPanel(self, collapsed=True)
        # self.hotkeys.pack(fill='x')

        # Core services
        transformer = Transformer(margins=(Config.MARGIN_LEFT, Config.MARGIN_RIGHT, Config.MARGIN_TOP, Config.MARGIN_BOTTOM),
                                  get_size=self.canvas.size)
        renderer = PlotRenderer(transformer, AxesLayout(Config.GRID_DIVISIONS))
        sampler = PlotSampler()
        viewport = Viewport(Range(Config.DEFAULT_XMIN, Config.DEFAULT_XMAX), None)

        # Presenter
        self.presenter = PlotPresenter(self, self.canvas, transformer, renderer, sampler, viewport,
                                       self.expr_var, self.xmin_var, self.xmax_var, self.step_var)

        # initial draw
        self.after_idle(self.presenter.schedule_plot)


def run_app():
    app = PlotterApp()
    app.update_idletasks()
    app.mainloop()
    return 0
