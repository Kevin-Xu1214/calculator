"""A small desktop calculator with local history storage."""

from __future__ import annotations

import ast
import json
import math
import operator
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import messagebox, ttk


HISTORY_FILE = Path(__file__).with_name("history.json")
MAX_HISTORY_ITEMS = 100


class SafeEvaluator(ast.NodeVisitor):
    """Evaluate calculator expressions using an explicit AST allow-list."""

    FUNCTIONS = {
        "abs": abs,
        "ceil": math.ceil,
        "cos": math.cos,
        "exp": math.exp,
        "factorial": math.factorial,
        "floor": math.floor,
        "log": math.log10,
        "ln": math.log,
        "sin": math.sin,
        "sqrt": math.sqrt,
        "tan": math.tan,
    }
    CONSTANTS = {"e": math.e, "pi": math.pi, "tau": math.tau}
    BINARY_OPERATORS = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
        ast.Mod: operator.mod,
        ast.FloorDiv: operator.floordiv,
    }
    UNARY_OPERATORS = {ast.UAdd: operator.pos, ast.USub: operator.neg}

    def evaluate(self, expression: str) -> float | int:
        tree = ast.parse(expression, mode="eval")
        return self.visit(tree.body)

    def visit_Constant(self, node: ast.Constant) -> float | int:
        if isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            return node.value
        raise ValueError("只允许输入数字")

    def visit_BinOp(self, node: ast.BinOp) -> float | int:
        operation = self.BINARY_OPERATORS.get(type(node.op))
        if operation is None:
            raise ValueError("不支持的运算符")
        return operation(self.visit(node.left), self.visit(node.right))

    def visit_UnaryOp(self, node: ast.UnaryOp) -> float | int:
        operation = self.UNARY_OPERATORS.get(type(node.op))
        if operation is None:
            raise ValueError("不支持的运算符")
        return operation(self.visit(node.operand))

    def visit_Call(self, node: ast.Call) -> float | int:
        if not isinstance(node.func, ast.Name) or node.func.id not in self.FUNCTIONS:
            raise ValueError("不支持的函数")
        if node.keywords:
            raise ValueError("不支持关键字参数")
        function = self.FUNCTIONS[node.func.id]
        return function(*(self.visit(argument) for argument in node.args))

    def visit_Name(self, node: ast.Name) -> float | int:
        if node.id in self.CONSTANTS:
            return self.CONSTANTS[node.id]
        raise ValueError("未知的常量或函数")

    def generic_visit(self, node: ast.AST) -> float | int:
        raise ValueError("表达式格式不正确")


def format_result(value: float | int) -> str:
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError("结果不是有限数值")
        if value.is_integer():
            return str(int(value))
        return f"{value:.12g}"
    return str(value)


class CalculatorApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Basic Calculator")
        self.geometry("760x520")
        self.minsize(650, 460)
        self.evaluator = SafeEvaluator()
        self.expression = tk.StringVar()
        self.history: list[dict[str, str]] = []
        self._build_ui()
        self._load_history()

    def _build_ui(self) -> None:
        self.columnconfigure(0, weight=3)
        self.columnconfigure(1, weight=2)
        self.rowconfigure(0, weight=1)
        self._build_calculator_panel()
        self._build_history_panel()

    def _build_calculator_panel(self) -> None:
        panel = ttk.Frame(self, padding=18)
        panel.grid(row=0, column=0, sticky="nsew")
        panel.columnconfigure(0, weight=1)
        panel.rowconfigure(2, weight=1)

        ttk.Label(panel, text="Basic Calculator", font=("Segoe UI", 18, "bold")).grid(
            row=0, column=0, sticky="w", pady=(0, 12)
        )
        entry = ttk.Entry(panel, textvariable=self.expression, font=("Consolas", 20), justify="right")
        entry.grid(row=1, column=0, sticky="ew", ipady=8, pady=(0, 12))
        entry.focus_set()
        entry.bind("<Return>", lambda _event: self.calculate())
        entry.bind("<Escape>", lambda _event: self.clear())

        button_frame = ttk.Frame(panel)
        button_frame.grid(row=2, column=0, sticky="nsew")
        for column in range(5):
            button_frame.columnconfigure(column, weight=1)
        for row in range(6):
            button_frame.rowconfigure(row, weight=1)

        buttons = [
            ("sin", "sin(", 0, 0), ("cos", "cos(", 0, 1), ("tan", "tan(", 0, 2), ("sqrt", "sqrt(", 0, 3), ("C", "clear", 0, 4),
            ("ln", "ln(", 1, 0), ("log", "log(", 1, 1), ("abs", "abs(", 1, 2), ("factorial", "factorial(", 1, 3), ("⌫", "backspace", 1, 4),
            ("7", "7", 2, 0), ("8", "8", 2, 1), ("9", "9", 2, 2), ("÷", "/", 2, 3), ("(", "(", 2, 4),
            ("4", "4", 3, 0), ("5", "5", 3, 1), ("6", "6", 3, 2), ("×", "*", 3, 3), (")", ")", 3, 4),
            ("1", "1", 4, 0), ("2", "2", 4, 1), ("3", "3", 4, 2), ("−", "-", 4, 3), ("%", "%", 4, 4),
            ("0", "0", 5, 0), (".", ".", 5, 1), ("π", "pi", 5, 2), ("+", "+", 5, 3), ("=", "calculate", 5, 4),
        ]
        for label, value, row, column in buttons:
            command = self.calculate if value == "calculate" else self.clear if value == "clear" else self.backspace if value == "backspace" else lambda text=value: self.insert(text)
            ttk.Button(button_frame, text=label, command=command).grid(
                row=row, column=column, sticky="nsew", padx=3, pady=3, ipadx=3, ipady=7
            )

        ttk.Label(panel, text="支持：+  −  ×  ÷  %  **，以及括号、pi、e、tau", foreground="#666666").grid(
            row=3, column=0, sticky="w", pady=(12, 0)
        )

    def _build_history_panel(self) -> None:
        panel = ttk.LabelFrame(self, text="计算记录", padding=12)
        panel.grid(row=0, column=1, sticky="nsew", padx=(0, 18), pady=18)
        panel.columnconfigure(0, weight=1)
        panel.rowconfigure(0, weight=1)
        self.history_list = tk.Listbox(panel, activestyle="none", font=("Consolas", 11), borderwidth=0, highlightthickness=0)
        self.history_list.grid(row=0, column=0, sticky="nsew")
        scrollbar = ttk.Scrollbar(panel, orient="vertical", command=self.history_list.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.history_list.configure(yscrollcommand=scrollbar.set)
        self.history_list.bind("<Double-Button-1>", self._reuse_history)
        ttk.Button(panel, text="清空记录", command=self.clear_history).grid(row=1, column=0, columnspan=2, sticky="ew", pady=(12, 0))

    def insert(self, text: str) -> None:
        self.expression.set(self.expression.get() + text)

    def clear(self) -> None:
        self.expression.set("")

    def backspace(self) -> None:
        self.expression.set(self.expression.get()[:-1])

    def calculate(self) -> None:
        raw_expression = self.expression.get().strip()
        if not raw_expression:
            return
        try:
            result = format_result(self.evaluator.evaluate(raw_expression))
        except (SyntaxError, ValueError, TypeError, ZeroDivisionError, OverflowError):
            messagebox.showerror("计算错误", "请输入有效的数学表达式。")
            return
        self.expression.set(result)
        self.history.insert(0, {"expression": raw_expression, "result": result, "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")})
        self.history = self.history[:MAX_HISTORY_ITEMS]
        self._refresh_history()
        self._save_history()

    def _refresh_history(self) -> None:
        self.history_list.delete(0, tk.END)
        for item in self.history:
            self.history_list.insert(tk.END, f"{item['expression']} = {item['result']}")

    def _reuse_history(self, _event: tk.Event) -> None:
        selection = self.history_list.curselection()
        if selection:
            self.expression.set(self.history[selection[0]]["expression"])

    def clear_history(self) -> None:
        self.history.clear()
        self._refresh_history()
        self._save_history()

    def _load_history(self) -> None:
        if not HISTORY_FILE.exists():
            return
        try:
            data = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
            if isinstance(data, list):
                self.history = [item for item in data if isinstance(item, dict) and "expression" in item and "result" in item][:MAX_HISTORY_ITEMS]
                self._refresh_history()
        except (OSError, json.JSONDecodeError):
            self.history = []

    def _save_history(self) -> None:
        try:
            HISTORY_FILE.write_text(json.dumps(self.history, ensure_ascii=False, indent=2), encoding="utf-8")
        except OSError as error:
            messagebox.showwarning("保存失败", f"无法保存计算记录：{error}")


if __name__ == "__main__":
    CalculatorApp().mainloop()
