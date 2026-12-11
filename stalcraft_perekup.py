# -*- coding: utf-8 -*-
"""STALCRAFT — перекуп подарков. Окно с таблицей."""

try:
    import tkinter as tk
    from tkinter import font as tkfont
except ImportError:
    print("Нужен tkinter — он идёт вместе с Python.")
    raise SystemExit(1)


C = {
    "bg": "#10130c",
    "banner": "#151910",
    "panel": "#191d12",
    "row": "#1a1e13",
    "row2": "#151910",
    "header": "#232a18",
    "border": "#3e4a26",
    "accent": "#c8dc4a",
    "accent2": "#8fa336",
    "text": "#e8ebd4",
    "muted": "#8c9274",
    "input": "#0c0e0a",
    "input_fg": "#f3f6cc",
    "profit": "#b6e24a",
    "loss": "#e07464",
    "zero": "#6e725c",
    "gold": "#e0b64a",
    "btn_fg": "#14160c",
    "total": "#202616",
}

DEFAULTS = [
    ("Огромный подарок", "10", "15000", "18500"),
    ("Большой подарок", "25", "5200", "6800"),
    ("Средний подарок", "", "", ""),
    ("Маленький подарок", "", "", ""),
]


def parse_num(s):
    if s is None:
        return 0
    cleaned = []
    for ch in str(s):
        if ch.isdigit() or ch in "+-":
            cleaned.append(ch)
    if not cleaned or cleaned in (["+"], ["-"], ["+", "-"], ["-", "+"]):
        return 0
    try:
        return int("".join(cleaned))
    except ValueError:
        return 0


def money(n):
    n = int(round(n))
    sign = "-" if n < 0 else ""
    body = "{:,}".format(abs(n)).replace(",", " ")
    return sign + body


class App(tk.Tk):
    def __init__(self):
        super(App, self).__init__()
        self.title("STALCRAFT  —  Перекуп подарков")
        self.configure(bg=C["bg"])
        self.minsize(920, 560)
        self._loading = False
        self.rows = []

        self._fonts()
        self._build()
        self._center(1020, 640)

        self._loading = True
        for item in DEFAULTS:
            self.add_row(*item)
        self._loading = False
        self.recalc()

        if self.rows:
            self.rows[0]["qty"].focus_set()

    def _fonts(self):
        fams = set(tkfont.families(self))

        def pick(cands, default="TkDefaultFont"):
            for name in cands:
                if name in fams:
                    return name
            return default

        ui = pick(("Segoe UI", "Tahoma", "Arial", "DejaVu Sans", "Helvetica"))
        mo = pick(
            ("Consolas", "Cascadia Mono", "DejaVu Sans Mono", "Courier New"),
            "Courier",
        )
        self.f_title = tkfont.Font(self, family=ui, size=20, weight="bold")
        self.f_sub = tkfont.Font(self, family=ui, size=10)
        self.f_ui = tkfont.Font(self, family=ui, size=10)
        self.f_ui_b = tkfont.Font(self, family=ui, size=9, weight="bold")
        self.f_btn = tkfont.Font(self, family=ui, size=10, weight="bold")
        self.f_num = tkfont.Font(self, family=mo, size=11)
        self.f_num_b = tkfont.Font(self, family=mo, size=11, weight="bold")
        self.f_big = tkfont.Font(self, family=mo, size=18, weight="bold")
        self.f_card = tkfont.Font(self, family=ui, size=8, weight="bold")

    def _center(self, w, h):
        self.update_idletasks()
        x = (self.winfo_screenwidth() - w) // 2
        y = max(20, (self.winfo_screenheight() - h) // 2)
        self.geometry("{}x{}+{}+{}".format(w, h, x, y))

    def _build(self):
        root = tk.Frame(self, bg=C["bg"])
        root.pack(fill="both", expand=True, padx=18, pady=16)

        self._build_banner(root)
        self._build_toolbar(root)
        self._build_table(root)
        self._build_cards(root)
        self._build_hint(root)

    def _build_banner(self, parent):
        wrap = tk.Frame(
            parent,
            bg=C["banner"],
            highlightbackground=C["border"],
            highlightthickness=1,
        )
        wrap.pack(fill="x", pady=(0, 12))
        tk.Frame(wrap, bg=C["accent"], width=7).pack(side="left", fill="y")
        box = tk.Frame(wrap, bg=C["banner"])
        box.pack(side="left", fill="both", expand=True, padx=16, pady=12)
        tk.Label(
            box,
            text="STALCRAFT",
            font=self.f_title,
            bg=C["banner"],
            fg=C["accent"],
            anchor="w",
        ).pack(fill="x")
        tk.Label(
            box,
            text="ПЕРЕКУП ПОДАРКОВ   ·   впиши количество и цены — профит посчитается сам",
            font=self.f_sub,
            bg=C["banner"],
            fg=C["muted"],
            anchor="w",
        ).pack(fill="x")

    def _build_toolbar(self, parent):
        bar = tk.Frame(parent, bg=C["bg"])
        bar.pack(fill="x", pady=(0, 8))
        self._btn(
            bar, "+  ДОБАВИТЬ ПОДАРОК", self._on_add, C["accent"], C["btn_fg"]
        ).pack(side="left")
        self._btn(
            bar, "СБРОСИТЬ", self._on_reset, C["header"], C["text"]
        ).pack(side="left", padx=(8, 0))
        self.lbl_count = tk.Label(
            bar, text="", font=self.f_sub, bg=C["bg"], fg=C["muted"]
        )
        self.lbl_count.pack(side="right")

    def _btn(self, parent, text, cmd, fill, fg):
        return tk.Button(
            parent,
            text=text,
            command=cmd,
            font=self.f_btn,
            bg=fill,
            fg=fg,
            activebackground=C["accent2"],
            activeforeground=C["text"],
            relief="flat",
            padx=14,
            pady=7,
            cursor="hand2",
            highlightthickness=0,
            bd=0,
        )

    def _build_table(self, parent):
        table = tk.Frame(
            parent,
            bg=C["border"],
            highlightbackground=C["border"],
            highlightthickness=1,
        )
        table.pack(fill="both", expand=True)

        header = tk.Frame(table, bg=C["header"])
        header.pack(fill="x")
        self._fill_header(header)

        self.body = tk.Frame(table, bg=C["panel"])
        self.body.pack(fill="both", expand=True)

        self.total_frame = tk.Frame(table, bg=C["total"])
        self.total_frame.pack(fill="x")
        self._fill_total(self.total_frame)

    def _fill_header(self, fr):
        specs = [
            ("Подарок", 28, "w"),
            ("Кол-во", 10, "e"),
            ("Закуп / шт", 12, "e"),
            ("Продажа / шт", 12, "e"),
            ("Профит / шт", 12, "e"),
            ("Итого", 13, "e"),
            ("Маржа", 8, "e"),
            ("", 3, "c"),
        ]
        for i, (text, width, anc) in enumerate(specs):
            tk.Label(
                fr,
                text=text,
                font=self.f_ui_b,
                bg=C["header"],
                fg=C["muted"],
                width=width,
                anchor=anc,
            ).grid(row=0, column=i, padx=6, pady=8, sticky="ew")

    def _fill_total(self, fr):
        self.t_name = tk.Label(
            fr, text="ИТОГО", font=self.f_ui_b, bg=C["total"],
            fg=C["accent"], width=28, anchor="w",
        )
        self.t_qty = tk.Label(
            fr, text="0", font=self.f_num_b, bg=C["total"],
            fg=C["text"], width=10, anchor="e",
        )
        self.t_buy = tk.Label(
            fr, text="0", font=self.f_num_b, bg=C["total"],
            fg=C["text"], width=12, anchor="e",
        )
        self.t_sell = tk.Label(
            fr, text="0", font=self.f_num_b, bg=C["total"],
            fg=C["text"], width=12, anchor="e",
        )
        self.t_profit = tk.Label(
            fr, text="", font=self.f_num_b, bg=C["total"],
            fg=C["text"], width=12, anchor="e",
        )
        self.t_total = tk.Label(
            fr, text="0", font=self.f_num_b, bg=C["total"],
            fg=C["accent"], width=13, anchor="e",
        )
        self.t_margin = tk.Label(
            fr, text="0.0%", font=self.f_num_b, bg=C["total"],
            fg=C["accent"], width=8, anchor="e",
        )
        pad = tk.Label(fr, text="", bg=C["total"], width=3)
        widgets = [
            self.t_name, self.t_qty, self.t_buy, self.t_sell,
            self.t_profit, self.t_total, self.t_margin, pad,
        ]
        for i, w in enumerate(widgets):
            w.grid(row=0, column=i, padx=6, pady=9, sticky="ew")

    def _entry(self, parent, width):
        var = tk.StringVar()
        e = tk.Entry(
            parent,
            textvariable=var,
            font=self.f_num,
            width=width,
            bg=C["input"],
            fg=C["input_fg"],
            insertbackground=C["accent"],
            relief="flat",
            justify="right",
            highlightthickness=1,
            highlightbackground=C["border"],
            highlightcolor=C["accent"],
            bd=0,
        )
        var.trace("w", self.recalc)
        e.bind("<FocusOut>", self._fmt_focus_out)
        e.bind("<Control-a>", self._select_all)
        e.bind("<Control-A>", self._select_all)
        return e, var

    def _fmt_init(self, s):
        if not str(s).strip():
            return ""
        return money(parse_num(s))

    def _fmt_focus_out(self, event):
        w = event.widget
        raw = w.get().strip()
        if raw == "":
            return
        formatted = money(parse_num(raw))
        if w.get() != formatted:
            w.delete(0, "end")
            w.insert(0, formatted)

    def _select_all(self, event):
        event.widget.select_range(0, "end")
        event.widget.icursor("end")
        return "break"

    def add_row(self, name="", qty="", buy="", sell=""):
        idx = len(self.rows)
        bg = C["row"] if idx % 2 == 0 else C["row2"]
        fr = tk.Frame(self.body, bg=bg)
        fr.pack(fill="x")

        name_e = tk.Entry(
            fr,
            font=self.f_ui,
            width=28,
            bg=bg,
            fg=C["text"],
            insertbackground=C["accent"],
            relief="flat",
            justify="left",
            highlightthickness=0,
            bd=0,
        )
        name_e.insert(0, name)

        qty_e, qty_v = self._entry(fr, 10)
        buy_e, buy_v = self._entry(fr, 12)
        sell_e, sell_v = self._entry(fr, 12)
        qty_v.set(self._fmt_init(qty))
        buy_v.set(self._fmt_init(buy))
        sell_v.set(self._fmt_init(sell))

        profit = tk.Label(
            fr, text="—", font=self.f_num_b, bg=bg, fg=C["zero"], width=12, anchor="e"
        )
        total = tk.Label(
            fr, text="—", font=self.f_num_b, bg=bg, fg=C["zero"], width=13, anchor="e"
        )
        margin = tk.Label(
            fr, text="—", font=self.f_num_b, bg=bg, fg=C["zero"], width=8, anchor="e"
        )

        row = {
            "frame": fr,
            "name": name_e,
            "qty": qty_e,
            "buy": buy_e,
            "sell": sell_e,
            "profit": profit,
            "total": total,
            "margin": margin,
        }

        xbtn = tk.Button(
            fr,
            text="✕",
            command=lambda r=row: self.remove_row(r),
            font=self.f_ui_b,
            bg=bg,
            fg=C["muted"],
            activebackground=C["loss"],
            activeforeground=C["text"],
            relief="flat",
            width=3,
            cursor="hand2",
            highlightthickness=0,
            bd=0,
        )
        row["del"] = xbtn

        widgets = [name_e, qty_e, buy_e, sell_e, profit, total, margin, xbtn]
        for i, w in enumerate(widgets):
            w.grid(row=0, column=i, padx=6, pady=6, sticky="ew")

        self.rows.append(row)
        if not self._loading:
            self.recalc()

    def remove_row(self, row):
        self._loading = True
        if row in self.rows:
            self.rows.remove(row)
        row["frame"].destroy()
        self._loading = False
        self.recalc()

    def _on_add(self):
        self.add_row("Новый подарок", "", "", "")

    def _on_reset(self):
        self._loading = True
        for row in list(self.rows):
            row["frame"].destroy()
        self.rows = []
        for item in DEFAULTS:
            self.add_row(*item)
        self._loading = False
        self.recalc()

    def _build_cards(self, parent):
        wrap = tk.Frame(parent, bg=C["bg"])
        wrap.pack(fill="x", pady=(12, 0))
        for i in range(4):
            wrap.grid_columnconfigure(i, weight=1, uniform="cards")

        self.lbl_in, _ = self._card(wrap, 0, "ВЛОЖЕНО", "0", C["text"])
        self.lbl_out, _ = self._card(wrap, 1, "ПОЛУЧЕНО", "0", C["text"])
        self.lbl_net, self.lbl_net_title = self._card(wrap, 2, "ЧИСТЫМИ", "0", C["profit"])
        self.lbl_mrg, _ = self._card(wrap, 3, "МАРЖА", "0.0%", C["gold"])

    def _card(self, parent, col, title, value, color):
        card = tk.Frame(
            parent,
            bg=C["panel"],
            highlightbackground=C["border"],
            highlightthickness=1,
        )
        pad_left = 0 if col == 0 else 6
        card.grid(row=0, column=col, sticky="ew", padx=(pad_left, 0))
        t = tk.Label(
            card, text=title, font=self.f_card, bg=C["panel"], fg=C["muted"], anchor="w"
        )
        t.pack(fill="x", padx=14, pady=(10, 0))
        v = tk.Label(
            card, text=value, font=self.f_big, bg=C["panel"], fg=color, anchor="w"
        )
        v.pack(fill="x", padx=14, pady=(2, 12))
        return v, t

    def _build_hint(self, parent):
        tk.Label(
            parent,
            text=(
                "Итого = (продажа − закуп) × количество"
                "      ·      Маржа = профит / закуп"
                "      ·      строки с кол-вом 0 в сумму не входят"
            ),
            font=self.f_sub,
            bg=C["bg"],
            fg=C["muted"],
            anchor="w",
        ).pack(fill="x", pady=(10, 0))

    def recalc(self, *args):
        if self._loading:
            return

        sum_qty = 0
        sum_buy = 0
        sum_sell = 0
        sum_profit = 0
        active = 0

        for row in self.rows:
            qty = parse_num(row["qty"].get())
            buy = parse_num(row["buy"].get())
            sell = parse_num(row["sell"].get())
            profit_one = sell - buy
            total_buy = buy * qty
            total_sell = sell * qty
            total_profit = profit_one * qty
            margin = (profit_one / float(buy) * 100.0) if buy else 0.0

            if buy or sell:
                row["profit"]["text"] = money(profit_one)
            else:
                row["profit"]["text"] = "—"

            row["total"]["text"] = money(total_profit) if qty else "—"
            row["margin"]["text"] = "{:.1f}%".format(margin) if buy else "—"

            if profit_one > 0:
                color = C["profit"]
            elif profit_one < 0:
                color = C["loss"]
            else:
                color = C["zero"]

            row["profit"]["fg"] = color
            row["total"]["fg"] = color if qty else C["zero"]
            row["margin"]["fg"] = color if buy else C["zero"]

            if qty:
                active += 1
                sum_qty += qty
                sum_buy += total_buy
                sum_sell += total_sell
                sum_profit += total_profit

        sum_margin = (sum_profit / float(sum_buy) * 100.0) if sum_buy else 0.0
        net_color = C["profit"] if sum_profit >= 0 else C["loss"]

        self.t_qty["text"] = money(sum_qty)
        self.t_buy["text"] = money(sum_buy)
        self.t_sell["text"] = money(sum_sell)
        self.t_total["text"] = money(sum_profit)
        self.t_total["fg"] = net_color
        self.t_margin["text"] = "{:.1f}%".format(sum_margin)
        self.t_margin["fg"] = C["gold"] if sum_profit >= 0 else C["loss"]

        self.lbl_in["text"] = money(sum_buy)
        self.lbl_out["text"] = money(sum_sell)
        self.lbl_net["text"] = money(sum_profit)
        self.lbl_net["fg"] = net_color
        self.lbl_net_title["text"] = "ЧИСТЫМИ" if sum_profit >= 0 else "УБЫТОК"
        self.lbl_mrg["text"] = "{:.1f}%".format(sum_margin)
        self.lbl_mrg["fg"] = C["gold"] if sum_profit >= 0 else C["loss"]

        self.lbl_count["text"] = "позиций: {}   ·   с количеством: {}".format(
            len(self.rows), active
        )


def main():
    try:
        app = App()
    except tk.TclError as err:
        print("Не получилось открыть окно интерфейса.")
        print(err)
        print("Запусти файл у себя на компьютере — там откроется окно.")
        return
    app.mainloop()


if __name__ == "__main__":
    main()
