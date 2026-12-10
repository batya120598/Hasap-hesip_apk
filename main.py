import calendar, os, sqlite3
from datetime import datetime
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.uix.popup import Popup
from kivy.graphics import Color, Rectangle

LANGS = {
    "TM": {
        "app": "Girdeji Çykdajy", "acc": "Hasaplar", "add_new": "Täze goş", "hint_acc": "Täze hasabyň ady",
        "no_acc": "Hasap saýlaň ýa-da täze goşuň", "home": "ÖÝ", "cal": "KALENDAR", "notes": "DEPDERÇE",
        "inc": "Girdeji goş", "exp": "Çykdajy goş", "trf": "Geçirim", "ops": "Amallar",
        "t_inc": "Girdeji", "t_exp": "Çykdajy", "bal": "Balans", "prev": "Öňki balans",
        "rec": "Soňky amallar", "amt": "Mukdary", "cat": "Kategoriýa", "pay": "Töleg görnüşi",
        "cash": "Nagt", "card": "Kart", "com": "Bellik", "save": "Ýatda sakla",
        "cancel": "Ýatyr", "after": "Galyndy", "n_hint": "Bellik ýazyň...", "n_add": "Goş",
        "empty": "Amal ýok", "all": "Ähli amallar", "edit": "Üýtget", "del": "Poz",
        "pdf": "PDF hasabat", "pdf_ok": "PDF taýýarlandy:\n", "search_hint": "Bellik ýa-da kategoriýa boýunça gözle...",
        "close": "Ýap", "ask_del": "Hasaby we ähli ýazgylaryny pozmalymy?",
    },
    "RU": {
        "app": "Доход Расход", "acc": "Счета", "add_new": "Добавить новую", "hint_acc": "Название новой",
        "no_acc": "Выберите счёт или добавьте новый", "home": "ДОМ", "cal": "КАЛЕНДАРЬ", "notes": "БЛОКНОТ",
        "inc": "Добавить Доход", "exp": "Добавить Расход", "trf": "Перевод", "ops": "Операции",
        "t_inc": "Доход", "t_exp": "Расход", "bal": "Баланс", "prev": "Предыдущий баланс",
        "rec": "Недавние Транзакции", "amt": "Сумма", "cat": "Категория", "pay": "Способ оплаты",
        "cash": "Наличные", "card": "Карта", "com": "Комментарий", "save": "Сохранить",
        "cancel": "Отмена", "after": "Баланс", "n_hint": "Заметка...", "n_add": "Добавить",
        "empty": "Операций нет", "all": "Все операции", "edit": "Изменить", "del": "Удалить",
        "pdf": "Сохранить PDF", "pdf_ok": "PDF сохранён:\n", "search_hint": "Поиск по комментарию или категории...",
        "close": "Закрыть", "ask_del": "Удалить счёт и все его записи?",
    },
    "EN": {
        "app": "Income Expense", "acc": "Accounts", "add_new": "Add New", "hint_acc": "New account name",
        "no_acc": "Select or add an account", "home": "HOME", "cal": "CALENDAR", "notes": "NOTES",
        "inc": "Add Income", "exp": "Add Expense", "trf": "Transfer", "ops": "Transactions",
        "t_inc": "Income", "t_exp": "Expense", "bal": "Balance", "prev": "Previous Balance",
        "rec": "Recent Transactions", "amt": "Amount", "cat": "Category", "pay": "Payment Method",
        "cash": "Cash", "card": "Card", "com": "Comment", "save": "Save",
        "cancel": "Cancel", "after": "Balance", "n_hint": "Note...", "n_add": "Add",
        "empty": "No transactions", "all": "All Transactions", "edit": "Edit", "del": "Delete",
        "pdf": "Save PDF", "pdf_ok": "PDF saved:\n", "search_hint": "Search comment or category...",
        "close": "Close", "ask_del": "Delete account and all its records?",
    },
}
CAT_INC = {"TM": ["Söwda", "Aýlyk", "Bergi", "Beýleki"], "RU": ["Продажи", "Зарплата", "Долг", "Прочее"], "EN": ["Sales", "Salary", "Debt", "Other"]}
CAT_EXP = {"TM": ["Azyk", "Ulag", "Biznes", "Beýleki"], "RU": ["Еда", "Транспорт", "Бизнес", "Прочее"], "EN": ["Food", "Transport", "Business", "Other"]}

BLUE, BLUE_D, BG, WHITE = (0.11, 0.56, 0.92, 1), (0.08, 0.44, 0.75, 1), (0.94, 0.95, 0.97, 1), (1, 1, 1, 1)
GREEN, RED, DARK, MUTED = (0.13, 0.62, 0.25, 1), (0.82, 0.16, 0.16, 1), (0.12, 0.14, 0.18, 1), (0.45, 0.48, 0.54, 1)


def set_bg(w, color):
    with w.canvas.before:
        w.canvas.before.clear()
        Color(*color)
        r = Rectangle(pos=w.pos, size=w.size)
    w.bind(pos=lambda i, v: setattr(r, "pos", i.pos), size=lambda i, v: setattr(r, "size", i.size))


def sanitize_pdf_text(text):
    mapping = {
        "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ё": "yo", "ж": "zh",
        "з": "z", "и": "i", "й": "y", "к": "k", "л": "l", "м": "m", "н": "n", "о": "o",
        "п": "p", "р": "r", "с": "s", "т": "t", "у": "u", "ф": "f", "х": "kh", "ц": "ts",
        "ч": "ch", "ш": "sh", "щ": "shch", "ъ": "", "ы": "y", "ь": "", "э": "e", "ю": "yu", "я": "ya",
        "А": "A", "Б": "B", "В": "V", "Г": "G", "Д": "D", "Е": "E", "Ё": "Yo", "Ж": "Zh",
        "З": "Z", "И": "I", "Й": "Y", "К": "K", "Л": "L", "М": "M", "Н": "N", "О": "O",
        "П": "P", "Р": "R", "С": "S", "Т": "T", "У": "U", "Ф": "F", "Х": "Kh", "Ц": "Ts",
        "Ч": "Ch", "Ш": "Sh", "Щ": "Shch", "Ъ": "", "Ы": "Y", "Ь": "", "Э": "E", "Ю": "Yu", "Я": "Ya",
        "ä": "ae", "Ä": "Ae", "ö": "oe", "Ö": "Oe", "ü": "ue", "Ü": "Ue", "ň": "n", "Ň": "N",
        "ş": "sh", "Ş": "Sh", "ý": "y", "Ý": "Y", "ž": "zh", "Ž": "Zh", "ç": "ch", "Ç": "Ch",
    }
    out = []
    for ch in str(text):
        if ch in mapping:
            out.append(mapping[ch])
        elif 32 <= ord(ch) <= 126:
            out.append(ch)
        else:
            out.append("?")
    return "".join(out).replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def write_simple_pdf(filepath, lines):
    pages_lines = [lines[i:i + 46] for i in range(0, max(len(lines), 1), 46)]
    objects = [
        "1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
    ]
    font_obj_num = 3 + len(pages_lines) * 2
    page_ids = [3 + i * 2 for i in range(len(pages_lines))]
    kids_str = " ".join(f"{pid} 0 R" for pid in page_ids)
    objects.append(f"2 0 obj\n<< /Type /Pages /Kids [{kids_str}] /Count {len(page_ids)} >>\nendobj\n")

    for idx, p_lines in enumerate(pages_lines):
        pid = 3 + idx * 2
        cid = pid + 1
        stream_cmds = ["BT", "/F1 11 Tf", "40 780 Td", "15 TL"]
        for i, ln in enumerate(p_lines):
            safe = sanitize_pdf_text(ln)
            stream_cmds.append(f"({safe}) Tj" if i == 0 else f"T* ({safe}) Tj")
        stream_cmds.append("ET")
        stream_bytes = "\n".join(stream_cmds).encode("latin-1", errors="replace")

        objects.append(
            f"{pid} 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
            f"/Resources << /Font << /F1 {font_obj_num} 0 R >> >> /Contents {cid} 0 R >>\nendobj\n"
        )
        objects.append(
            f"{cid} 0 obj\n<< /Length {len(stream_bytes)} >>\nstream\n".encode("latin-1")
            + stream_bytes + b"\nendstream\nendobj\n"
        )

    objects.append(f"{font_obj_num} 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n")

    pdf_out = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for obj in objects:
        offsets.append(len(pdf_out))
        pdf_out.extend(obj if isinstance(obj, bytes) else obj.encode("latin-1"))

    xref_pos = len(pdf_out)
    pdf_out.extend(f"xref\n0 {len(offsets)}\n0000000000 65535 f \n".encode("latin-1"))
    for off in offsets[1:]:
        pdf_out.extend(f"{off:010d} 00000 n \n".encode("latin-1"))
    pdf_out.extend(f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("latin-1"))

    with open(filepath, "wb") as f:
        f.write(pdf_out)


class Database:
    def __init__(self, path="finance_v3.db"):
        self.conn = sqlite3.connect(path)
        self.conn.row_factory = sqlite3.Row
        self.cur = self.conn.cursor()
        self.cur.execute("CREATE TABLE IF NOT EXISTS accounts (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT UNIQUE)")
        self.cur.execute("CREATE TABLE IF NOT EXISTS transactions (id INTEGER PRIMARY KEY AUTOINCREMENT, account_id INT, tx_type TEXT, amount REAL, category TEXT, pay_type TEXT, comment TEXT, created_at TEXT)")
        self.cur.execute("CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY AUTOINCREMENT, account_id INT, text TEXT, created_at TEXT)")
        self.conn.commit()

    def accounts(self):
        return self.cur.execute("SELECT id, name FROM accounts ORDER BY id").fetchall()

    def add_account(self, name):
        name = name.strip()
        if not name:
            return None
        self.cur.execute("INSERT OR IGNORE INTO accounts(name) VALUES(?)", (name,))
        self.conn.commit()
        r = self.cur.execute("SELECT id FROM accounts WHERE name=?", (name,)).fetchone()
        return r["id"] if r else None

    def rename_account(self, acc_id, name):
        name = name.strip()
        if not name:
            return False
        try:
            self.cur.execute("UPDATE accounts SET name=? WHERE id=?", (name, acc_id))
            self.conn.commit()
        except sqlite3.IntegrityError:
            return False
        return True

    def del_account(self, acc_id):
        for table, col in (("transactions", "account_id"), ("notes", "account_id"), ("accounts", "id")):
            self.cur.execute(f"DELETE FROM {table} WHERE {col}=?", (acc_id,))
        self.conn.commit()

    def add_tx(self, acc_id, tx_type, amount, cat, pay, comment=""):
        dt = datetime.now().strftime("%Y-%m-%d %H:%M")
        self.cur.execute(
            "INSERT INTO transactions(account_id, tx_type, amount, category, pay_type, comment, created_at) VALUES(?,?,?,?,?,?,?)",
            (acc_id, tx_type, float(amount), cat, pay, comment.strip(), dt),
        )
        self.conn.commit()

    def update_tx(self, tx_id, amount, cat, pay, comment):
        self.cur.execute(
            "UPDATE transactions SET amount=?, category=?, pay_type=?, comment=? WHERE id=?",
            (float(amount), cat, pay, comment.strip(), tx_id),
        )
        self.conn.commit()

    def del_tx(self, tx_id):
        self.cur.execute("DELETE FROM transactions WHERE id=?", (tx_id,))
        self.conn.commit()

    def summary(self, acc_id, ym):
        if not acc_id:
            return {"prev": 0.0, "inc": 0.0, "exp": 0.0, "cur": 0.0, "cash_bal": 0.0, "card_bal": 0.0, "items": [], "all_items": []}
        rows = self.cur.execute(
            "SELECT * FROM transactions WHERE account_id=? ORDER BY created_at ASC, id ASC",
            (acc_id,),
        ).fetchall()
        run = prev = inc = exp = cash_bal = card_bal = 0.0
        month_items = []
        all_items = []
        for r in rows:
            amt = float(r["amount"])
            is_inc = r["tx_type"] == "INCOME"
            d = amt if is_inc else -amt
            pay = r["pay_type"] if r["pay_type"] in ("CASH", "CARD") else "CASH"
            if pay == "CASH":
                cash_bal += d
            else:
                card_bal += d

            if r["created_at"][:7] < ym:
                run += d
                prev = run
            elif r["created_at"][:7] == ym:
                if is_inc:
                    inc += amt
                else:
                    exp += amt
                run += d
                month_items.append({**dict(r), "bal": run})
            else:
                run += d
            all_items.append({**dict(r), "bal": run})

        month_items.reverse()
        all_items.reverse()
        return {
            "prev": prev, "inc": inc, "exp": exp,
            "cur": prev + inc - exp, "cash_bal": cash_bal, "card_bal": card_bal,
            "items": month_items, "all_items": all_items,
        }

    def notes(self, acc_id):
        if not acc_id:
            return []
        return self.cur.execute("SELECT * FROM notes WHERE account_id=? ORDER BY id DESC", (acc_id,)).fetchall()

    def add_note(self, acc_id, text):
        if acc_id and text.strip():
            self.cur.execute(
                "INSERT INTO notes(account_id, text, created_at) VALUES(?,?,?)",
                (acc_id, text.strip(), datetime.now().strftime("%Y-%m-%d %H:%M")),
            )
            self.conn.commit()

    def del_note(self, note_id):
        self.cur.execute("DELETE FROM notes WHERE id=?", (note_id,))
        self.conn.commit()


class FinanceScreen(BoxLayout):
    def __init__(self, db, **kw):
        super().__init__(orientation="vertical", **kw)
        self.db, self.lang, self.tab, self.all_ops = db, "RU", "HOME", False
        self.search_query = ""
        now = datetime.now()
        self.year, self.month = now.year, now.month
        accs = self.db.accounts()
        self.acc_id = accs[0]["id"] if accs else None
        set_bg(self, BG)

        top = BoxLayout(size_hint_y=None, height="54dp", padding="6dp", spacing="5dp")
        set_bg(top, BLUE)
        self.btn_acc = Button(background_normal="", background_color=BLUE, color=WHITE, bold=True, font_size="15sp", halign="left")
        self.btn_acc.bind(size=lambda w, s: setattr(w, "text_size", (s[0] - 8, s[1])), on_release=lambda *_: self.popup_accounts())
        top.add_widget(self.btn_acc)
        for c in ("TM", "RU", "EN"):
            b = Button(text=c, size_hint_x=None, width="38dp", background_normal="", background_color=BLUE_D, color=WHITE, bold=True)
            b.bind(on_release=lambda _, x=c: self.set_lang(x))
            top.add_widget(b)
        self.add_widget(top)

        tabs = BoxLayout(size_hint_y=None, height="42dp")
        set_bg(tabs, WHITE)
        self.t_btns = {}
        for k in ("HOME", "CAL", "NOTES"):
            b = Button(background_normal="", background_color=WHITE, bold=True, font_size="13sp")
            b.bind(on_release=lambda _, x=k: self.set_tab(x))
            tabs.add_widget(b)
            self.t_btns[k] = b
        self.add_widget(tabs)

        self.body = BoxLayout(orientation="vertical")
        self.add_widget(self.body)
        self.refresh()

    def t(self): return LANGS[self.lang]
    def ym(self): return f"{self.year:04d}-{self.month:02d}"
    def set_lang(self, c): self.lang = c; self.refresh()
    def set_tab(self, k): self.tab, self.all_ops = k, False; self.refresh()

    def step_month(self, d):
        m = self.month + d
        if m < 1: self.month, self.year = 12, self.year - 1
        elif m > 12: self.month, self.year = 1, self.year + 1
        else: self.month = m
        self.refresh()

    def refresh(self):
        tr = self.t()
        accs = {a["id"]: a["name"] for a in self.db.accounts()}
        if self.acc_id not in accs:
            self.acc_id = next(iter(accs), None)
        self.btn_acc.text = f"▾  {accs.get(self.acc_id, tr['no_acc'])}"
        names = {"HOME": tr["home"], "CAL": tr["cal"], "NOTES": tr["notes"]}
        for k, b in self.t_btns.items():
            b.text = names[k]
            b.color = BLUE if k == self.tab else MUTED
            set_bg(b, (0.90, 0.95, 1, 1) if k == self.tab else WHITE)
        self.body.clear_widgets()
        if self.tab == "HOME": self.render_home()
        elif self.tab == "CAL": self.render_cal()
        else: self.render_notes()

    def render_home(self):
        tr, s = self.t(), self.db.summary(self.acc_id, self.ym())
        sc = ScrollView()
        box = BoxLayout(orientation="vertical", size_hint_y=None, padding="8dp", spacing="8dp")
        box.bind(minimum_height=box.setter("height"))

        g4 = GridLayout(cols=2, size_hint_y=None, height="96dp", spacing="8dp")
        for lbl, fn in (
            (tr["inc"], lambda *_: self.popup_tx("INCOME")),
            (tr["exp"], lambda *_: self.popup_tx("EXPENSE")),
            (tr["trf"], lambda *_: self.popup_tx("TRANSFER")),
            (tr["ops"], lambda *_: self.toggle_ops()),
        ):
            b = Button(text=lbl, background_normal="", background_color=WHITE, color=DARK, bold=True)
            b.bind(on_release=fn)
            g4.add_widget(b)
        box.add_widget(g4)

        card = BoxLayout(orientation="vertical", size_hint_y=None, height="154dp", padding="8dp", spacing="4dp")
        set_bg(card, WHITE)
        nav = BoxLayout(size_hint_y=None, height="30dp", spacing="4dp")
        bp = Button(text="<", size_hint_x=None, width="36dp", background_normal="", background_color=BG, color=DARK, bold=True)
        bn = Button(text=">", size_hint_x=None, width="36dp", background_normal="", background_color=BG, color=DARK, bold=True)
        b_pdf = Button(text="PDF", size_hint_x=None, width="52dp", background_normal="", background_color=BLUE, color=WHITE, bold=True, font_size="12sp")
        bp.bind(on_release=lambda *_: self.step_month(-1))
        bn.bind(on_release=lambda *_: self.step_month(1))
        b_pdf.bind(on_release=lambda *_: self.export_pdf())
        last_d = calendar.monthrange(self.year, self.month)[1]
        nav.add_widget(bp)
        nav.add_widget(Label(text=f"01.{self.month:02d}.{self.year} -> {last_d:02d}.{self.month:02d}.{self.year}", color=DARK, bold=True, font_size="12sp"))
        nav.add_widget(bn)
        nav.add_widget(b_pdf)
        card.add_widget(nav)

        h = GridLayout(cols=3, size_hint_y=None, height="20dp")
        for txt, col in ((tr["t_inc"], GREEN), (tr["t_exp"], RED), (tr["bal"], DARK)):
            h.add_widget(Label(text=txt, color=col, bold=True, font_size="12sp"))
        card.add_widget(h)

        v = GridLayout(cols=3, size_hint_y=None, height="24dp")
        v.add_widget(Label(text=f"{s['inc']:.0f}", color=GREEN, bold=True))
        v.add_widget(Label(text=f"{s['exp']:.0f}", color=RED, bold=True))
        v.add_widget(Label(text=f"{s['cur']:.0f}", color=GREEN if s["cur"] >= 0 else RED, bold=True))
        card.add_widget(v)

        pay_row = BoxLayout(size_hint_y=None, height="22dp")
        pay_row.add_widget(Label(text=f"{tr['cash']}: {s['cash_bal']:.0f}", color=DARK, font_size="12sp", bold=True))
        pay_row.add_widget(Label(text=f"{tr['card']}: {s['card_bal']:.0f}", color=BLUE_D, font_size="12sp", bold=True))
        card.add_widget(pay_row)

        pr = BoxLayout(size_hint_y=None, height="22dp")
        pr.add_widget(Label(text=tr["prev"], color=MUTED, font_size="12sp"))
        pr.add_widget(Label(text=f"{s['prev']:.0f}", color=GREEN if s["prev"] >= 0 else RED, bold=True, size_hint_x=None, width="100dp"))
        card.add_widget(pr)
        box.add_widget(card)

        list_container = BoxLayout(orientation="vertical", size_hint_y=None, spacing="6dp")
        list_container.bind(minimum_height=list_container.setter("height"))

        def fill_list(query_str=""):
            list_container.clear_widgets()
            base_list = s["all_items"] if self.all_ops else s["items"][:10]
            q = query_str.strip().lower()
            if q:
                base_list = [
                    it for it in s["all_items"]
                    if q in (it["comment"] or "").lower() or q in (it["category"] or "").lower()
                ]
            title_txt = tr["all"] if self.all_ops else tr["rec"]
            list_container.add_widget(Label(text=title_txt, size_hint_y=None, height="24dp", color=DARK, bold=True))
            if not base_list:
                list_container.add_widget(Label(text=tr["empty"], size_hint_y=None, height="36dp", color=MUTED))
            for it in base_list:
                list_container.add_widget(self.tx_card(dict(it)))

        if self.all_ops:
            s_inp = TextInput(text=self.search_query, hint_text=tr["search_hint"], multiline=False, size_hint_y=None, height="38dp")
            s_inp.bind(text=lambda _, val: (setattr(self, "search_query", val), fill_list(val)))
            box.add_widget(s_inp)

        box.add_widget(list_container)
        fill_list(self.search_query)

        sc.add_widget(box)
        self.body.add_widget(sc)

    def toggle_ops(self):
        self.all_ops = not self.all_ops
        if not self.all_ops:
            self.search_query = ""
        self.refresh()

    def tx_card(self, it):
        tr = self.t()
        c = BoxLayout(orientation="vertical", size_hint_y=None, height="84dp", padding="6dp", spacing="2dp")
        set_bg(c, WHITE)
        r1 = BoxLayout(size_hint_y=None, height="22dp")
        r1.add_widget(Label(text=it["category"], color=DARK, bold=True, halign="left"))
        inc = it["tx_type"] == "INCOME"
        r1.add_widget(Label(text=f"{'+' if inc else '-'}{it['amount']:.0f}", color=GREEN if inc else RED, bold=True, size_hint_x=None, width="100dp"))
        c.add_widget(r1)

        r2 = BoxLayout(size_hint_y=None, height="20dp")
        pay = tr["cash"] if it["pay_type"] == "CASH" else tr["card"]
        r2.add_widget(Label(text=f"[{pay}] {it['comment'] or ''}", color=BLUE, font_size="12sp", halign="left"))
        r2.add_widget(Label(text=f"{tr['after']} {it['bal']:.0f}", color=MUTED, font_size="12sp", size_hint_x=None, width="120dp"))
        c.add_widget(r2)

        r3 = BoxLayout(size_hint_y=None, height="24dp", spacing="6dp")
        r3.add_widget(Label(text=it["created_at"], color=MUTED, font_size="11sp"))
        be = Button(text=tr["edit"], size_hint_x=None, width="76dp", background_normal="", background_color=(0.82, 0.91, 1, 1), color=BLUE_D, font_size="11sp", bold=True)
        be.bind(on_release=lambda _, rec=it: self.popup_edit_tx(rec))
        bd = Button(text=tr["del"], size_hint_x=None, width="58dp", background_normal="", background_color=(0.96, 0.84, 0.84, 1), color=RED, font_size="11sp", bold=True)
        bd.bind(on_release=lambda _, tid=it["id"]: (self.db.del_tx(tid), self.refresh()))
        r3.add_widget(be)
        r3.add_widget(bd)
        c.add_widget(r3)
        return c

    def render_cal(self):
        tr, s = self.t(), self.db.summary(self.acc_id, self.ym())
        days = {}
        for it in s["items"]:
            d_key = it["created_at"][:10]
            d = days.setdefault(d_key, {"inc": 0.0, "exp": 0.0, "cnt": 0})
            if it["tx_type"] == "INCOME":
                d["inc"] += float(it["amount"])
            else:
                d["exp"] += float(it["amount"])
            d["cnt"] += 1

        sc = ScrollView()
        box = BoxLayout(orientation="vertical", size_hint_y=None, padding="8dp", spacing="6dp")
        box.bind(minimum_height=box.setter("height"))

        nav = BoxLayout(size_hint_y=None, height="38dp", spacing="4dp")
        set_bg(nav, WHITE)
        bp = Button(text="<", size_hint_x=None, width="38dp", background_normal="", background_color=BG, color=DARK, bold=True)
        bn = Button(text=">", size_hint_x=None, width="38dp", background_normal="", background_color=BG, color=DARK, bold=True)
        b_pdf = Button(text="PDF", size_hint_x=None, width="54dp", background_normal="", background_color=BLUE, color=WHITE, bold=True, font_size="12sp")
        bp.bind(on_release=lambda *_: self.step_month(-1))
        bn.bind(on_release=lambda *_: self.step_month(1))
        b_pdf.bind(on_release=lambda *_: self.export_pdf())
        last_d = calendar.monthrange(self.year, self.month)[1]
        nav.add_widget(bp)
        nav.add_widget(Label(text=f"01.{self.month:02d}.{self.year} -> {last_d:02d}.{self.month:02d}.{self.year}", color=DARK, bold=True, font_size="12sp"))
        nav.add_widget(bn)
        nav.add_widget(b_pdf)
        box.add_widget(nav)

        sum_bar = GridLayout(cols=3, size_hint_y=None, height="34dp", padding="4dp")
        set_bg(sum_bar, WHITE)
        sum_bar.add_widget(Label(text=f"{tr['t_inc']}: +{s['inc']:.0f}", color=GREEN, bold=True, font_size="12sp"))
        sum_bar.add_widget(Label(text=f"{tr['t_exp']}: -{s['exp']:.0f}", color=RED, bold=True, font_size="12sp"))
        net_m = s["inc"] - s["exp"]
        sum_bar.add_widget(Label(text=f"{tr['bal']}: {net_m:+.0f}", color=GREEN if net_m >= 0 else RED, bold=True, font_size="12sp"))
        box.add_widget(sum_bar)

        if not days:
            box.add_widget(Label(text=tr["empty"], size_hint_y=None, height="42dp", color=MUTED))
        else:
            for d_key in sorted(days.keys(), reverse=True):
                info = days[d_key]
                net_d = info["inc"] - info["exp"]
                row = BoxLayout(size_hint_y=None, height="46dp", padding="8dp", spacing="4dp")
                set_bg(row, WHITE)
                row.add_widget(Label(text=f"{d_key} ({info['cnt']})", color=DARK, bold=True, font_size="12sp"))
                row.add_widget(Label(text=f"+{info['inc']:.0f}", color=GREEN, bold=True, font_size="12sp"))
                row.add_widget(Label(text=f"-{info['exp']:.0f}", color=RED, bold=True, font_size="12sp"))
                row.add_widget(Label(text=f"{net_d:+.0f}", color=GREEN if net_d >= 0 else RED, bold=True, font_size="12sp", size_hint_x=None, width="72dp"))
                box.add_widget(row)

        sc.add_widget(box)
        self.body.add_widget(sc)

    def render_notes(self):
        tr = self.t()
        box = BoxLayout(orientation="vertical", padding="8dp", spacing="6dp")
        top = BoxLayout(size_hint_y=None, height="40dp", spacing="6dp")
        inp = TextInput(hint_text=tr["n_hint"], multiline=False)
        btn = Button(text=tr["n_add"], size_hint_x=None, width="100dp", background_normal="", background_color=BLUE, color=WHITE, bold=True)
        btn.bind(on_release=lambda *_: (self.db.add_note(self.acc_id, inp.text), self.refresh()))
        top.add_widget(inp); top.add_widget(btn)
        box.add_widget(top)
        sc = ScrollView()
        nl = BoxLayout(orientation="vertical", size_hint_y=None, spacing="6dp")
        nl.bind(minimum_height=nl.setter("height"))
        for n in self.db.notes(self.acc_id):
            c = BoxLayout(orientation="vertical", size_hint_y=None, height="64dp", padding="6dp", spacing="2dp")
            set_bg(c, WHITE)
            c.add_widget(Label(text=n["text"], color=DARK, font_size="13sp"))
            bot = BoxLayout(size_hint_y=None, height="22dp")
            bot.add_widget(Label(text=n["created_at"], color=MUTED, font_size="11sp"))
            bd = Button(text=tr["del"], size_hint_x=None, width="56dp", background_normal="", background_color=(0.96, 0.84, 0.84, 1), color=RED, font_size="11sp")
            bd.bind(on_release=lambda _, nid=n["id"]: (self.db.del_note(nid), self.refresh()))
            bot.add_widget(bd)
            c.add_widget(bot)
            nl.add_widget(c)
        sc.add_widget(nl)
        box.add_widget(sc)
        self.body.add_widget(box)

    def export_pdf(self):
        tr = self.t()
        accs = {a["id"]: a["name"] for a in self.db.accounts()}
        acc_name = accs.get(self.acc_id, tr["app"])
        s = self.db.summary(self.acc_id, self.ym())

        lines = [
            f"{tr['app']} - {acc_name}",
            f"Period: {self.ym()} | Lang: {self.lang}",
            f"{tr['t_inc']}: {s['inc']:.2f} | {tr['t_exp']}: {s['exp']:.2f} | {tr['bal']}: {s['cur']:.2f}",
            f"{tr['cash']}: {s['cash_bal']:.2f} | {tr['card']}: {s['card_bal']:.2f} | {tr['prev']}: {s['prev']:.2f}",
            "------------------------------------------------------------",
        ]
        for it in s["all_items"]:
            sign = "+" if it["tx_type"] == "INCOME" else "-"
            pay_lbl = tr["cash"] if it["pay_type"] == "CASH" else tr["card"]
            com_part = f" ({it['comment']})" if it["comment"] else ""
            lines.append(
                f"{it['created_at']} | {sign}{it['amount']:.2f} [{pay_lbl}] {it['category']}{com_part} -> {tr['after']}: {it['bal']:.2f}"
            )

        filename = f"report_{self.ym()}_{self.acc_id or 0}.pdf"
        saved_path = None
        for d in ("/storage/emulated/0/Download", App.get_running_app().user_data_dir):
            try:
                if os.path.isdir(d) and os.access(d, os.W_OK):
                    full_p = os.path.join(d, filename)
                    write_simple_pdf(full_p, lines)
                    saved_path = full_p
                    break
            except Exception:
                continue

        if not saved_path:
            saved_path = os.path.join(App.get_running_app().user_data_dir, filename)
            write_simple_pdf(saved_path, lines)

        p_box = BoxLayout(orientation="vertical", padding="10dp", spacing="10dp")
        p_box.add_widget(Label(text=f"{tr['pdf_ok']}{saved_path}", color=WHITE, font_size="12sp"))
        b_ok = Button(text=tr["close"], size_hint_y=None, height="40dp", background_normal="", background_color=BLUE, color=WHITE, bold=True)
        pop = Popup(title=tr["pdf"], content=p_box, size_hint=(0.9, 0.45))
        b_ok.bind(on_release=lambda *_: pop.dismiss())
        p_box.add_widget(b_ok)
        pop.open()

    def popup_accounts(self):
        tr = self.t()
        c = BoxLayout(orientation="vertical", padding="8dp", spacing="6dp")
        p = Popup(title=tr["acc"], content=c, size_hint=(0.9, 0.72))

        row = BoxLayout(size_hint_y=None, height="40dp", spacing="6dp")
        inp = TextInput(hint_text=tr["hint_acc"], multiline=False)
        btn = Button(text=tr["add_new"], size_hint_x=None, width="120dp", background_normal="", background_color=BLUE, color=WHITE, bold=True)
        btn.bind(on_release=lambda *_: (setattr(self, "acc_id", self.db.add_account(inp.text) or self.acc_id), p.dismiss(), self.refresh()))
        row.add_widget(inp); row.add_widget(btn); c.add_widget(row)

        quick_pay = BoxLayout(size_hint_y=None, height="38dp", spacing="6dp")
        for p_lbl in (tr["cash"], tr["card"]):
            qb = Button(text=f"+ {p_lbl}", background_normal="", background_color=WHITE, color=DARK, bold=True)
            qb.bind(on_release=lambda _, lbl_name=p_lbl: (setattr(self, "acc_id", self.db.add_account(lbl_name) or self.acc_id), p.dismiss(), self.refresh()))
            quick_pay.add_widget(qb)
        c.add_widget(quick_pay)

        sc = ScrollView()
        al = BoxLayout(orientation="vertical", size_hint_y=None, spacing="5dp")
        al.bind(minimum_height=al.setter("height"))
        for a in self.db.accounts():
            b = Button(text=a["name"], size_hint_y=None, height="42dp", background_normal="", background_color=(0.85, 0.92, 1, 1) if a["id"] == self.acc_id else WHITE, color=DARK)
            b.bind(on_release=lambda _, aid=a["id"]: (setattr(self, "acc_id", aid), p.dismiss(), self.refresh()))
            row_a = BoxLayout(size_hint_y=None, height="42dp", spacing="4dp")
            row_a.add_widget(b)
            be = Button(text=tr["edit"], size_hint_x=None, width="76dp", background_normal="", background_color=(0.82, 0.91, 1, 1), color=BLUE_D, font_size="11sp", bold=True)
            be.bind(on_release=lambda _, aid=a["id"], n=a["name"]: (p.dismiss(), self.popup_rename(aid, n)))
            bd = Button(text=tr["del"], size_hint_x=None, width="64dp", background_normal="", background_color=(0.96, 0.84, 0.84, 1), color=RED, font_size="11sp", bold=True)
            bd.bind(on_release=lambda _, aid=a["id"], n=a["name"]: (p.dismiss(), self.popup_del_account(aid, n)))
            row_a.add_widget(be); row_a.add_widget(bd)
            al.add_widget(row_a)
        sc.add_widget(al); c.add_widget(sc); p.open()

    def popup_rename(self, acc_id, name):
        tr = self.t()
        c = BoxLayout(orientation="vertical", padding="8dp", spacing="8dp")
        p = Popup(title=tr["edit"], content=c, size_hint=(0.9, 0.4))
        inp = TextInput(text=name, multiline=False, size_hint_y=None, height="40dp")
        ar = BoxLayout(size_hint_y=None, height="42dp", spacing="6dp")
        b_no = Button(text=tr["cancel"], background_normal="", background_color=WHITE, color=DARK, bold=True)
        b_ok = Button(text=tr["save"], background_normal="", background_color=GREEN, color=WHITE, bold=True)
        def save(*_):
            # empty or already used name: keep the window open
            if self.db.rename_account(acc_id, inp.text):
                p.dismiss(); self.refresh()
        b_no.bind(on_release=lambda *_: p.dismiss()); b_ok.bind(on_release=save)
        ar.add_widget(b_no); ar.add_widget(b_ok)
        c.add_widget(inp); c.add_widget(ar)
        p.open()

    def popup_del_account(self, acc_id, name):
        tr = self.t()
        c = BoxLayout(orientation="vertical", padding="8dp", spacing="8dp")
        p = Popup(title=name, content=c, size_hint=(0.9, 0.4))
        c.add_widget(Label(text=tr["ask_del"], color=WHITE, font_size="13sp"))
        ar = BoxLayout(size_hint_y=None, height="42dp", spacing="6dp")
        b_no = Button(text=tr["cancel"], background_normal="", background_color=WHITE, color=DARK, bold=True)
        b_ok = Button(text=tr["del"], background_normal="", background_color=RED, color=WHITE, bold=True)
        b_no.bind(on_release=lambda *_: p.dismiss())
        b_ok.bind(on_release=lambda *_: (self.db.del_account(acc_id), p.dismiss(), self.refresh()))
        ar.add_widget(b_no); ar.add_widget(b_ok)
        c.add_widget(ar)
        p.open()

    def popup_tx(self, tx_type):
        tr = self.t()
        if not self.acc_id:
            self.popup_accounts()
            return
        c = BoxLayout(orientation="vertical", padding="8dp", spacing="6dp")
        p = Popup(title=tx_type, content=c, size_hint=(0.9, 0.8))
        c.add_widget(Label(text=tr["amt"], size_hint_y=None, height="20dp", color=WHITE, bold=True))
        amt = TextInput(hint_text="0", input_filter="float", multiline=False, size_hint_y=None, height="40dp")

        c.add_widget(Label(text=tr["cat"], size_hint_y=None, height="20dp", color=WHITE, bold=True))
        cats = CAT_INC[self.lang] if tx_type == "INCOME" else (CAT_EXP[self.lang] if tx_type == "EXPENSE" else [tr["trf"]])
        sp = Spinner(text=cats[0], values=cats, size_hint_y=None, height="40dp")

        c.add_widget(Label(text=tr["pay"], size_hint_y=None, height="20dp", color=WHITE, bold=True))
        pay = {"v": "CASH"}
        pr = BoxLayout(size_hint_y=None, height="38dp", spacing="6dp")
        bc = Button(text=tr["cash"], background_normal="", background_color=BLUE, color=WHITE, bold=True)
        bk = Button(text=tr["card"], background_normal="", background_color=WHITE, color=DARK, bold=True)
        def set_p(v):
            pay["v"] = v
            bc.background_color, bc.color = (BLUE, WHITE) if v == "CASH" else (WHITE, DARK)
            bk.background_color, bk.color = (BLUE, WHITE) if v == "CARD" else (WHITE, DARK)
        bc.bind(on_release=lambda *_: set_p("CASH"))
        bk.bind(on_release=lambda *_: set_p("CARD"))
        pr.add_widget(bc); pr.add_widget(bk)

        c.add_widget(Label(text=tr["com"], size_hint_y=None, height="20dp", color=WHITE, bold=True))
        com = TextInput(hint_text=tr["com"], multiline=False, size_hint_y=None, height="40dp")

        ar = BoxLayout(size_hint_y=None, height="42dp", spacing="6dp")
        b_no = Button(text=tr["cancel"], background_normal="", background_color=WHITE, color=DARK, bold=True)
        b_ok = Button(text=tr["save"], background_normal="", background_color=GREEN, color=WHITE, bold=True)
        def save(*_):
            try: val = float(amt.text.replace(",", ".").strip())
            except ValueError: return
            if val > 0:
                self.db.add_tx(self.acc_id, tx_type, val, sp.text, pay["v"], com.text)
                p.dismiss(); self.refresh()
        b_no.bind(on_release=lambda *_: p.dismiss()); b_ok.bind(on_release=save)
        ar.add_widget(b_no); ar.add_widget(b_ok)
        for w in (amt, sp, pr, com, ar): c.add_widget(w)
        p.open()

    def popup_edit_tx(self, rec):
        tr = self.t()
        c = BoxLayout(orientation="vertical", padding="8dp", spacing="6dp")
        p = Popup(title=tr["edit"], content=c, size_hint=(0.9, 0.82))

        c.add_widget(Label(text=tr["amt"], size_hint_y=None, height="20dp", color=WHITE, bold=True))
        amt_val = float(rec["amount"])
        amt_txt = f"{amt_val:.0f}" if amt_val.is_integer() else f"{amt_val:.2f}"
        amt = TextInput(text=amt_txt, input_filter="float", multiline=False, size_hint_y=None, height="40dp")

        c.add_widget(Label(text=tr["cat"], size_hint_y=None, height="20dp", color=WHITE, bold=True))
        base_cats = CAT_INC[self.lang] if rec["tx_type"] == "INCOME" else (CAT_EXP[self.lang] if rec["tx_type"] == "EXPENSE" else [tr["trf"]])
        cats = list(base_cats)
        if rec["category"] and rec["category"] not in cats:
            cats.insert(0, rec["category"])
        sp = Spinner(text=rec["category"] or cats[0], values=cats, size_hint_y=None, height="40dp")

        c.add_widget(Label(text=tr["pay"], size_hint_y=None, height="20dp", color=WHITE, bold=True))
        pay = {"v": rec["pay_type"] if rec["pay_type"] in ("CASH", "CARD") else "CASH"}
        pr = BoxLayout(size_hint_y=None, height="38dp", spacing="6dp")
        bc = Button(text=tr["cash"], background_normal="", bold=True)
        bk = Button(text=tr["card"], background_normal="", bold=True)
        def set_p(v):
            pay["v"] = v
            bc.background_color, bc.color = (BLUE, WHITE) if v == "CASH" else (WHITE, DARK)
            bk.background_color, bk.color = (BLUE, WHITE) if v == "CARD" else (WHITE, DARK)
        set_p(pay["v"])
        bc.bind(on_release=lambda *_: set_p("CASH"))
        bk.bind(on_release=lambda *_: set_p("CARD"))
        pr.add_widget(bc); pr.add_widget(bk)

        c.add_widget(Label(text=tr["com"], size_hint_y=None, height="20dp", color=WHITE, bold=True))
        com = TextInput(text=rec["comment"] or "", hint_text=tr["com"], multiline=False, size_hint_y=None, height="40dp")

        ar = BoxLayout(size_hint_y=None, height="42dp", spacing="6dp")
        b_no = Button(text=tr["cancel"], background_normal="", background_color=WHITE, color=DARK, bold=True)
        b_ok = Button(text=tr["save"], background_normal="", background_color=GREEN, color=WHITE, bold=True)
        def save_edit(*_):
            try: val = float(amt.text.replace(",", ".").strip())
            except ValueError: return
            if val > 0:
                self.db.update_tx(rec["id"], val, sp.text, pay["v"], com.text)
                p.dismiss(); self.refresh()
        b_no.bind(on_release=lambda *_: p.dismiss()); b_ok.bind(on_release=save_edit)
        ar.add_widget(b_no); ar.add_widget(b_ok)
        for w in (amt, sp, pr, com, ar): c.add_widget(w)
        p.open()


class IncomeExpenseApp(App):
    def build(self):
        os.makedirs(self.user_data_dir, exist_ok=True)
        return FinanceScreen(Database(os.path.join(self.user_data_dir, "finance_v3.db")))


if __name__ == "__main__":
    IncomeExpenseApp().run()
        
