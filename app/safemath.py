import math

def make_safe_env(x=0.0):
    allowed = {k: v for (k, v) in math.__dict__.items() if not k.startswith("__")}
    allowed["x"] = x
    return allowed

def safe_eval(expr, x):
    return eval(expr, {"__builtins__": {}}, make_safe_env(x))