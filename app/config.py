import tkinter.ttk as ttk

class Config:
    # defaults
    DEFAULT_EXPR = "x**2"
    DEFAULT_XMIN = -10.0
    DEFAULT_XMAX = 10.0
    DEFAULT_STEP = 0.02

    # limits & filtering
    MAX_POINTS = 120_000
    ZERO_HOLE_RATIO = 1e-3
    HARD_Y_CAP = 1e6

    # grid & labels
    GRID_DIVISIONS = 5
    LABEL_OFFSET_X = 12
    LABEL_PADDING = 6

    # autoscale Y
    PERCENTILE_LOW = 5
    PERCENTILE_HIGH = 95
    PADDING_RATIO_Y = 0.08

    # line drawing
    JUMP_THRESHOLD_RATIO = 0.25

    # zoom/pan
    ZOOM_BASE = 0.9
    ZOOM_BASE_CTRL = 0.8
    ZOOM_BASE_Y = 0.9
    ZOOM_BASE_CTRL_Y = 0.75
    MAX_X_SPAN = 1e6
    MAX_Y_SPAN = 1e6
    MIN_SPAN   = 1e-12
    REPAINT_DEBOUNCE_MS = 30

    # hotkeys panel (auto sizing bounds)
    HOTKEYS_MIN_HEIGHT = 100
    HOTKEYS_MAX_HEIGHT = 260

    # key masks (Tk)
    SHIFT_MASK = 0x0001
    CTRL_MASK  = 0x0004

    # plot area margins
    MARGIN_LEFT = 56
    MARGIN_RIGHT = 20
    MARGIN_TOP = 20
    MARGIN_BOTTOM = 28

class Lang:
    WINDOW_TITLE = "2D Plot: f(x) in Tkinter"
    LABEL_FUNC = "f(x) ="
    LABEL_XMIN = "x_min"
    LABEL_XMAX = "x_max"
    LABEL_STEP = "step"
    BUTTON_PLOT = "Plot"
    BUTTON_CLEAR = "Clear"
    BUTTON_RESET = "Reset"
    ERROR_INPUT_TITLE = "Input Error"
    WARNING_NO_DATA_TITLE = "No Data"
    WARNING_NO_DATA_MSG = "Could not compute any points. Please check the expression."

    HOTKEYS_HEADER_OPEN   = "Hotkeys ▾"
    HOTKEYS_HEADER_CLOSED = "Hotkeys ▸"
    HK_WHEEL        = "Wheel: zoom X (Ctrl faster)"
    HK_SHIFT_WHEEL  = "Shift+Wheel: zoom Y (Ctrl faster)"
    HK_BOX          = "Box zoom (LMB)"
    HK_ESC          = "Esc: cancel box / reset"
    HK_RMB          = "RMB: pan (invert)"
    HK_MMB          = "MMB: pan (invert)"
    HK_ENTER        = "Enter: plot"
    HK_R            = "R: full reset"

# ttk styles (optional helper)
class Styles:
    @staticmethod
    def ensure(root):
        style = ttk.Style(root)
        try:
            style.configure('Key.TLabel', padding=(6,2), borderwidth=1, relief='solid', background='#f5f5f5')
            style.configure('HK.TFrame', background='#fafafa')
        except Exception:
            pass
        return style
