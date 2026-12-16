"""Basic calculator: tkinter GUI, with a terminal fallback if Tk is unavailable."""
import ast
import operator

OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}

BUTTONS = [
    ["C", "(", ")", "/"],
    ["7", "8", "9", "*"],
    ["4", "5", "6", "-"],
    ["1", "2", "3", "+"],
    ["0", ".", "<", "="],
]


def evaluate(expr):
    """Safely evaluate a basic arithmetic expression (no eval())."""
    def ev(node):
        if isinstance(node, ast.Expression):
            return ev(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in OPS:
            return OPS[type(node.op)](ev(node.left), ev(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in OPS:
            return OPS[type(node.op)](ev(node.operand))
        raise ValueError("invalid expression")

    result = ev(ast.parse(expr, mode="eval"))
    if isinstance(result, float) and result.is_integer():
        result = int(result)
    return result


def run_terminal():
    """Fallback for systems without Tk: a simple prompt loop."""
    print("Calculator (terminal mode). Type an expression, or 'q' to quit.")
    while True:
        try:
            expr = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if expr.lower() in ("q", "quit", "exit"):
            break
        if not expr:
            continue
        try:
            print(evaluate(expr))
        except (SyntaxError, ValueError, ZeroDivisionError):
            print("Error")


def main():
    try:
        import tkinter as tk
        root = tk.Tk()
    except Exception as e:  # ImportError (Tk not installed) or TclError (no display)
        print(f"GUI unavailable ({e}); falling back to terminal mode.")
        run_terminal()
        return

    root.title("Calculator")
    root.resizable(False, False)

    display = tk.StringVar()
    entry = tk.Entry(root, textvariable=display, font=("Arial", 20),
                     justify="right", bd=8, relief="flat")
    entry.grid(row=0, column=0, columnspan=4, sticky="nsew", padx=4, pady=4)

    def press(key):
        text = display.get()
        if text == "Error":
            text = ""
        if key == "C":
            display.set("")
        elif key == "<":
            display.set(text[:-1])
        elif key == "=":
            if not text:
                return
            try:
                display.set(str(evaluate(text)))
            except (SyntaxError, ValueError, ZeroDivisionError):
                display.set("Error")
        else:
            display.set(text + key)

    for r, row in enumerate(BUTTONS, start=1):
        for c, key in enumerate(row):
            tk.Button(root, text=key, font=("Arial", 16), width=4, height=2,
                      command=lambda k=key: press(k)).grid(
                row=r, column=c, sticky="nsew", padx=2, pady=2)

    def on_key(event):
        if event.char and event.char in "0123456789.+-*/()":
            press(event.char)
        elif event.keysym in ("Return", "KP_Enter"):
            press("=")
        elif event.keysym == "BackSpace":
            press("<")
        elif event.keysym == "Escape":
            press("C")
        return "break"

    entry.bind("<Key>", on_key)
    entry.focus_set()
    root.mainloop()


if __name__ == "__main__":
    main()
