"""Мажоритарное резервирование, вариант 1. Python 3.9+ и Tk.
Запуск окна: python majority_v1.py
Расчёт в терминале: python majority_v1.py --table
Проверка алгоритма: python majority_v1.py --test
"""
from itertools import product
from math import exp, fsum, prod, isclose
import sys

T = 1000
RATES = (5.0, 4.5, 5.1, 3.7, 2.5)
P = tuple(exp(-rate * 1e-5 * T) for rate in RATES)
MEAN = fsum(P) / len(P)
WEIGHTS = ((1, 1, 1, 1, 1), (5, 4, 3, 2, 1), (1, 2, 3, 4, 5), (2, 1, 2, 1, 2))
MODES = ((0, 0), (1, 0), (1, 1), (0, 1), (1, 2), (0, 2), (1, 3), (0, 3))


def states(probabilities, weights):
    """Биты слева направо соответствуют элементам 1–5. Единица означает исправность."""
    if len(probabilities) != 5 or not all(0 <= p <= 1 for p in probabilities):
        raise ValueError("Введите пять вероятностей от 0 до 1.")
    if len(weights) != 5 or not all(isinstance(w, int) and w > 0 for w in weights):
        raise ValueError("Нужны пять целых положительных весов.")
    total = sum(weights)
    for bits in product((0, 1), repeat=5):
        votes = sum(w * b for w, b in zip(weights, bits))
        mass = prod(p if b else 1 - p for p, b in zip(probabilities, bits))
        yield bits, votes, mass, 2 * votes > total


def calculate(probabilities, weights):
    rows = list(states(probabilities, weights))
    success = fsum(mass for _, _, mass, ok in rows if ok)
    failure = fsum(mass for _, _, mass, ok in rows if not ok)
    return success, failure, sum(ok for _, _, _, ok in rows)


def comparison(common=MEAN, individual=P):
    return [calculate(individual if mode else (common,) * 5, WEIGHTS[k])
            for mode, k in MODES]


def fmt(x, digits=9):
    return f"{x:.{digits}f}".replace(".", ",")


def read_probability(text, default):
    s = text.strip().replace(",", ".")
    try:
        p = float(s)
    except ValueError:
        raise ValueError("Укажите число от 0 до 1.") from None
    if not 0 <= p <= 1:
        raise ValueError("Вероятность должна лежать в интервале от 0 до 1.")
    return default if s == f"{default:.8f}" else p


def check():
    for w in WEIGHTS:
        for x in (0.0, 0.5, 1.0):
            s, q, n = calculate((x,) * 5, w)
            assert isclose(s + q, 1.0, abs_tol=1e-14)
            assert s == (n / 32 if x == 0.5 else x)
        for bits in product((0, 1), repeat=5):
            expected = sum(x * y for x, y in zip(bits, w)) >= sum(w) // 2 + 1
            assert calculate(bits, w)[0] == int(expected)
    for x in (0, 0.1, 0.5, 0.9, MEAN, 1):
        expected = 10*x**3*(1-x)**2 + 5*x**4*(1-x) + x**5
        assert abs(calculate((x,) * 5, WEIGHTS[0])[0] - expected) < 1e-13
    base, equal, weighted, control = comparison()[:4]
    a, b, c, d, e = P
    delta = (a*b*(1-c)*(1-d)*(1-e) + a*(1-b)*c*(1-d)*(1-e)
             - (1-a)*(1-b)*c*d*e - (1-a)*b*(1-c)*d*e)
    assert abs(equal[0] + delta - weighted[0]) < 1e-13
    assert abs(base[0] - control[0] - 2*MEAN**2*(1-MEAN)**2*(2*MEAN-1)) < 1e-13
    assert [row[2] for row in comparison()] == [16, 16, 16, 16, 16, 16, 13, 13]
    print("Все проверки пройдены.")


def table():
    print("T = 1000 ч, вариант 1")
    print("p =", ", ".join(f"{x:.12f}" for x in P), "   среднее =", f"{MEAN:.12f}")
    print("Вероятности      Веса         PΣ              QΣ          Состояния")
    for (mode, k), (s, q, n) in zip(MODES, comparison()):
        label = "Разные" if mode else "Одинаковые"
        print(f"{label:14} {' '.join(map(str, WEIGHTS[k])):13} {fmt(s, 12)}  {fmt(q, 12)}   {n}/32")


INK = "#162e45"
BLUE = "#155886"
GREEN = "#00685f"
GRAY = "#476178"
LINE = "#c6d4dd"
WHITE = "#ffffff"
BG = "#eff3f6"
PALE = "#e4f3ef"


class MajorityApp:
    def __init__(self, root, welcome=True):
        self.root = root
        self.face = "Segoe UI" if sys.platform == "win32" else "DejaVu Sans"
        root.title("Мажоритарное резервирование — вариант 1")
        root.configure(bg=BG)
        root.minsize(984, 650)
        root.geometry("1040x684")
        self.mode = tk.IntVar(value=1)
        self.values = [tk.StringVar(value=fmt(x, 8)) for x in (MEAN, *P)]
        self.entries = []
        top = self.frame(root, INK)
        top.pack(fill="x")
        self.label(top, "Мажоритарное резервирование", 23, True, WHITE).pack(
            side="left", padx=19, pady=12)
        self.button(top, "Справка", self.help, "#31506a").pack(side="right", padx=16)
        self.label(top, "Вариант 1    /    1000 ч", 16, False, "#dbe8ef").pack(side="right")
        main = self.frame(root, BG)
        main.pack(fill="both", expand=True, padx=14, pady=14)
        left = self.frame(main)
        left.pack(side="left", fill="y", padx=(0, 12))
        self.label(left, "Схема голосования", 19, True).pack(anchor="w", padx=14, pady=(11, 3))
        self.canvas = tk.Canvas(left, width=306, height=405, background=WHITE,
                                highlightthickness=0)
        self.canvas.pack(expand=True, fill="both")
        self.canvas.bind("<Configure>", self.draw)
        self.legend = self.label(left, "", 17, True, GREEN)
        self.legend.pack(pady=(0, 6))
        self.button(left, "Показать 32 состояния", self.details, BLUE).pack(
            fill="x", padx=14, pady=(0, 14))
        right = self.frame(main, BG)
        right.pack(side="left", expand=True, fill="both")
        controls = self.frame(right)
        controls.pack(fill="x")
        opts = self.frame(controls)
        opts.pack(fill="x", padx=13, pady=(10, 4))
        self.label(opts, "Вероятности", 18, True).pack(side="left", padx=(0, 12))
        for i, name in enumerate(("Одинаковые", "Разные")):
            tk.Radiobutton(opts, text=name, value=i, variable=self.mode, command=self.select,
                           font=(self.face, -16), bg=WHITE, fg=INK, activebackground=WHITE,
                           highlightthickness=0, selectcolor=WHITE).pack(side="left", padx=(0, 8))
        self.button(opts, "Вернуть данные", self.reset, "#415f77").pack(side="right")
        nums = self.frame(controls)
        nums.pack(fill="x", padx=11)
        for i, var in enumerate(self.values):
            nums.columnconfigure(i, weight=1, uniform="fields")
            self.label(nums, ["Общая p", "p₁", "p₂", "p₃", "p₄", "p₅"][i], 15, True,
                       GRAY).grid(row=0, column=i, pady=(0, 2))
            box = tk.Entry(nums, width=10, justify="center", textvariable=var,
                           font=(self.face, -16), bg="#f9fbfd", fg=INK, relief="flat",
                           highlightthickness=1, highlightbackground=LINE, highlightcolor=GREEN,
                           disabledforeground="#657788", disabledbackground="#e8eef2")
            box.grid(row=1, column=i, padx=3, sticky="ew", ipady=3)
            box.bind("<KeyRelease>", self.edited)
            self.entries.append(box)
        bottom = self.frame(controls)
        bottom.pack(fill="x", padx=14, pady=(13, 12))
        self.label(bottom, "Веса", 17, True).pack(side="left", padx=(0, 12))
        self.choice = ttk.Combobox(bottom, state="readonly", font=(self.face, -16), width=30,
                                   values=("1, 1, 1, 1, 1   —   равные",
                                           "5, 4, 3, 2, 1   —   по убыванию",
                                           "1, 2, 3, 4, 5   —   по возрастанию",
                                           "2, 1, 2, 1, 2   —   нечётные × 2"))
        self.choice.current(1)
        self.choice.bind("<<ComboboxSelected>>", self.select)
        self.choice.pack(side="left", fill="x", expand=True, ipady=4, padx=(0, 18))
        self.button(bottom, "Рассчитать", self.select).pack(side="right")
        result = self.frame(right, PALE)
        result.pack(fill="x", pady=10)
        self.output = []
        for i, name in enumerate(("Безотказная работа PΣ", "Отказ QΣ", "Успешных состояний")):
            result.columnconfigure(i, weight=1, uniform="answer")
            self.label(result, name, 15, True, GREEN).grid(row=0, column=i, pady=(8, 0))
            entry = self.label(result, "", 24, True, INK)
            entry.grid(row=1, column=i, pady=(0, 9))
            self.output.append(entry)
        compare = self.frame(right)
        compare.pack(fill="both", expand=True)
        heading = self.frame(compare)
        heading.pack(fill="x", padx=14, pady=(7, 5))
        self.label(heading, "Сравнение режимов", 18, True).pack(side="left")
        self.label(heading, "Выберите строку для расчёта", 14, False, GRAY).pack(side="right")
        grid = self.frame(compare)
        grid.pack(fill="both", expand=True, padx=12, pady=(0, 8))
        titles = ("Вероятности", "Веса", "PΣ", "QΣ", "Из 32")
        self.cells = []
        for j, (title, width) in enumerate(zip(titles, (20, 21, 23, 23, 13))):
            grid.columnconfigure(j, weight=width, minsize=0)
            self.label(grid, title, 15, True, WHITE, INK).grid(row=0, column=j, sticky="nsew", ipady=2)
        for i in range(len(MODES)):
            row = []
            grid.rowconfigure(i+1, weight=1)
            for j in range(5):
                label = self.label(grid, "", 16)
                label.grid(row=i+1, column=j, sticky="nsew")
                label.configure(cursor="hand2")
                label.bind("<Button-1>", lambda e, idx=i: self.choose(idx))
                row.append(label)
            self.cells.append(row)
        self.status = self.label(root, "", 14, False, GRAY)
        self.status.pack(fill="x", pady=(0, 8))
        root.bind("<Return>", self.select)
        root.bind("<F1>", lambda e: self.help())
        self.select()
        if welcome:
            root.after(100, self.help)

    @staticmethod
    def frame(parent, bg=WHITE):
        return tk.Frame(parent, bg=bg, bd=0, highlightthickness=0)

    def label(self, parent, text, size=16, bold=False, color=INK, bg=None):
        return tk.Label(parent, text=text, bg=bg or parent.cget("bg"), fg=color,
                        font=(self.face, -size, "bold" if bold else "normal"), bd=0, padx=1, pady=0)

    def button(self, parent, text, command, bg=GREEN):
        return tk.Button(parent, text=text, command=command, bg=bg, fg=WHITE,
                         font=(self.face, -16, "bold"), activebackground="#18476a",
                         activeforeground=WHITE, relief="flat", padx=13, pady=4,
                         cursor="hand2", bd=0, highlightthickness=0)

    def edited(self, event):
        if event.keysym not in ("Return", "Tab", "Shift_L", "Shift_R"):
            self.status.configure(text="Параметры изменены. Нажмите «Рассчитать» или Enter.", fg=BLUE)

    def choose(self, idx):
        mode, k = MODES[idx]
        self.mode.set(mode)
        self.choice.current(k)
        self.select()

    def reset(self):
        for var, x in zip(self.values, (MEAN, *P)):
            var.set(fmt(x, 8))
        self.choose(2)

    def select(self, event=None):
        mode, k = self.mode.get(), self.choice.current()
        for i, e in enumerate(self.entries):
            e.configure(state="normal" if bool(i) == bool(mode) else "disabled")
        values = []
        for i, (v, default) in enumerate(zip(self.values, (MEAN, *P))):
            try:
                values.append(read_probability(v.get(), default))
            except ValueError as error:
                self.mode.set(int(i > 0))
                for j, box in enumerate(self.entries):
                    box.configure(state="normal" if bool(i) == bool(j) else "disabled")
                self.entries[i].focus_set()
                self.entries[i].selection_range(0, "end")
                self.status.configure(text=f"Поле {['p', 'p₁', 'p₂', 'p₃', 'p₄', 'p₅'][i]}. {error}", fg="#9a301a")
                for out in self.output:
                    out.configure(text="—")
                return False
        common, individual = values[0], values[1:]
        self.current = individual if mode else [common]*5
        self.weights = WEIGHTS[k]
        scores = comparison(common, individual)
        for i, ((m, r), (s, q, count)) in enumerate(zip(MODES, scores)):
            selected = (mode, k) == (m, r)
            content = ("Разные" if m else "Одинаковые", "  ".join(map(str, WEIGHTS[r])),
                       fmt(s), fmt(q), str(count))
            for label, value in zip(self.cells[i], content):
                label.configure(text=value, background=PALE if selected else ("#f1f5f8" if i%2 else WHITE),
                                fg=GREEN if selected else INK, font=(self.face, -16, "bold" if selected else "normal"))
            if selected:
                for out, val in zip(self.output, (fmt(s), fmt(q), f"{count} из 32")):
                    out.configure(text=val)
        total = sum(self.weights)
        self.legend.configure(text=f"Кворум — от {total//2+1} из {total} голосов")
        self.status.configure(text="Порог — строго больше половины.   Ввод через точку или запятую.   Enter — расчёт, F1 — справка.", fg=GRAY)
        self.draw()
        return True

    def draw(self, event=None):
        if not hasattr(self, "weights"):
            return
        canvas = self.canvas
        canvas.delete("all")
        w, h = max(302, canvas.winfo_width()), max(390, canvas.winfo_height())
        y0, x0, radius = h/2, w-66, 39
        for i, (p, weight) in enumerate(zip(self.current, self.weights)):
            y = (i + 0.5) * h / 5
            dx, dy = x0-157, y0-y
            scale = (radius+1) / (dx*dx + dy*dy)**0.5
            canvas.create_line(157, y, x0-dx*scale, y0-dy*scale, fill=BLUE, width=2,
                               arrow="last", arrowshape=(10, 11, 5))
            canvas.create_rectangle(12, y-32, 157, y+32, fill="#f0f6fa", outline="#86a5b5", width=1)
            canvas.create_text(84, y-12, text=f"Элемент {i+1}", font=(self.face, -16, "bold"), fill=INK)
            canvas.create_text(84, y+12, text=f"p = {fmt(p, 4)}   w = {weight}", font=(self.face, -15), fill=BLUE)
        canvas.create_oval(x0-radius, y0-radius, x0+radius, y0+radius, fill=PALE, outline=GREEN, width=2)
        canvas.create_text(x0, y0-11, text="Q", font=(self.face, -24, "bold"), fill=GREEN)
        canvas.create_text(x0, y0+13, text=f"≥ {sum(self.weights)//2+1}", font=(self.face, -18, "bold"), fill=GREEN)
        canvas.create_line(x0+radius, y0, w-3, y0, fill=GREEN, width=2, arrow="last")

    def popup(self, name):
        win = tk.Toplevel(self.root, bg=WHITE)
        win.title(name)
        win.transient(self.root)
        win.bind("<Escape>", lambda e: win.destroy())
        win.bind("<Return>", lambda e: win.destroy())
        win.grab_set()
        return win

    def center(self, win):
        win.update_idletasks()
        x = self.root.winfo_rootx() + (self.root.winfo_width() - win.winfo_width())//2
        y = self.root.winfo_rooty() + (self.root.winfo_height() - win.winfo_height())//2
        win.geometry(f"+{max(0, x)}+{max(0, y)}")
        win.focus_set()

    def help(self):
        win = self.popup("Справка")
        win.resizable(False, False)
        self.label(win, "Как работает голосование", 23, True, WHITE, INK).pack(fill="x", ipady=13)
        body = self.frame(win)
        body.pack(padx=22, pady=(8, 2))
        notes = [
            ("1. Задайте вероятности", "Вариант 1 использует первые пять элементов при наработке 1000 ч. Общая вероятность равна среднему пяти значений. Оба набора можно изменить."),
            ("2. Выберите веса", "При равных весах нужны любые три голоса. При весах 5, 4, 3, 2, 1 кворум равен восьми. На схеме под номером элемента указаны вероятность и вес голоса."),
            ("3. Сравните результаты", "Нажмите «Рассчитать» или выберите строку таблицы. Кнопка «Показать 32 состояния» открывает все сочетания исправных и отказавших элементов.")
        ]
        for heading, note in notes:
            self.label(body, heading, 18, True, GREEN).pack(anchor="w", pady=(9, 3))
            line = self.label(body, note, 16)
            line.configure(wraplength=485, justify="left", anchor="w")
            line.pack(fill="x")
        self.button(win, "К расчёту", win.destroy).pack(fill="x", padx=22, pady=17)
        self.center(win)
        return win

    def details(self):
        if not self.select():
            return
        win = self.popup("Состояния системы")
        self.label(win, "Перебор 32 состояний", 21, True, WHITE, INK).pack(fill="x", ipady=9)
        self.label(win, "Порядок разрядов от 1 до 5. Единица означает исправность.", 15).pack(padx=15, pady=9)
        grid = self.frame(win)
        grid.pack(fill="both", expand=True, padx=12)
        style = ttk.Style(win)
        style.configure("States.Treeview", rowheight=24, font=(self.face, -15))
        columns = ("Состояние", "Голоса", "Вероятность", "Результат")
        view = ttk.Treeview(grid, columns=columns, show="headings", height=15, style="States.Treeview")
        scroll = ttk.Scrollbar(grid, command=view.yview)
        view.configure(yscrollcommand=scroll.set)
        for name, width in zip(columns, (120, 92, 190, 122)):
            view.column(name, anchor="center", width=width)
            view.heading(name, text=name)
        view.tag_configure("yes", background=PALE, foreground=GREEN)
        for b, v, p, ok in states(self.current, self.weights):
            view.insert("", "end", values=(" ".join(map(str, b)), v, fmt(p, 12),
                                          "Работа" if ok else "Отказ"), tags=("yes" if ok else "no",))
        view.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        s, q, n = calculate(self.current, self.weights)
        self.label(win, f"Кворум ≥ {sum(self.weights)//2+1}      PΣ = {fmt(s)}      QΣ = {fmt(q)}",
                   16, True, GREEN).pack(pady=10)
        self.center(win)
        return win


def launch():
    global tk, ttk
    import tkinter as tk
    from tkinter import ttk
    root = tk.Tk()
    MajorityApp(root)
    root.mainloop()


if __name__ == "__main__":
    if "--test" in sys.argv:
        check()
    elif "--table" in sys.argv:
        table()
    else:
        launch()
