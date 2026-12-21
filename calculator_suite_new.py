"""Tabbed calculator app: normal, scientific, age, and loan calculators."""
import ast
import math
import operator
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date

BG, PANEL, ACCENT, TEXT = "#10131a", "#191e29", "#6c8cff", "#f1f4fb"


class CalculatorApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Calculator Suite")
        self.geometry("600x650")
        self.minsize(500, 560)
        self.configure(bg=BG)
        self.container = tk.Frame(self, bg=BG)
        self.container.pack(fill="both", expand=True)
        self.pages = {}
        for name in ("Home", "Normal", "Scientific", "Age", "Loan", "BMI", "Tip", "Percentage", "Unit Converter"):
            page = tk.Frame(self.container, bg=BG)
            page.grid(row=0, column=0, sticky="nsew")
            self.pages[name] = page
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)
        self._build_home()
        self.normal_tab = self.pages["Normal"]
        self.science_tab = self.pages["Scientific"]
        self.age_tab = self.pages["Age"]
        self.loan_tab = self.pages["Loan"]
        self._build_math(self.normal_tab, False)
        self._build_math(self.science_tab, True)
        self._build_age()
        self._build_loan()
        self._build_simple_tools()
        self.show_page("Home")
        self.bind("<Return>", lambda _e: self._active_enter())

    def show_page(self, name):
        self.pages[name].tkraise()
        self.current_page = name

    def _build_home(self):
        f = self.pages["Home"]
        tk.Label(f, text="CALCULATOR SUITE", bg=BG, fg=TEXT, font=("Segoe UI", 24, "bold")).pack(pady=(35, 8))
        tk.Label(f, text="Choose a calculator", bg=BG, fg="#9ba6b8", font=("Segoe UI", 12)).pack(pady=(0, 20))
        grid = tk.Frame(f, bg=BG)
        grid.pack(fill="both", expand=True, padx=30, pady=10)
        for col in range(2): grid.grid_columnconfigure(col, weight=1)
        for i, (name, desc) in enumerate([
            ("Normal", "Everyday arithmetic"), ("Scientific", "Trig, roots, powers, logs"),
            ("Age", "Age from date of birth"), ("Loan", "EMI and interest estimate"),
            ("BMI", "Body mass index"), ("Tip", "Tip and bill split"),
            ("Percentage", "Find a percent or change"), ("Unit Converter", "Length, weight, temperature")]):
            b = tk.Frame(grid, bg=PANEL, padx=12, pady=10, cursor="hand2")
            b.grid(row=i//2, column=i%2, sticky="nsew", padx=7, pady=7)
            grid.grid_rowconfigure(i//2, weight=1)
            for widget in (b,):
                widget.bind("<Button-1>", lambda _e, n=name: self.show_page(n))
            title = tk.Label(b, text=name, bg=PANEL, fg=ACCENT, font=("Segoe UI", 15, "bold"), cursor="hand2")
            title.pack(anchor="w"); title.bind("<Button-1>", lambda _e, n=name: self.show_page(n))
            sub = tk.Label(b, text=desc, bg=PANEL, fg=TEXT, font=("Segoe UI", 9), cursor="hand2")
            sub.pack(anchor="w", pady=(5,0)); sub.bind("<Button-1>", lambda _e, n=name: self.show_page(n))

    def _page_header(self, page, title):
        bar=tk.Frame(page,bg=BG); bar.pack(fill="x",padx=14,pady=(12,4))
        tk.Button(bar,text="← Home",command=lambda:self.show_page("Home"),bg=PANEL,fg=TEXT,relief="flat",font=("Segoe UI",10,"bold"),padx=12,pady=7).pack(side="left")
        tk.Label(bar,text=title,bg=BG,fg=TEXT,font=("Segoe UI",16,"bold")).pack(side="left",padx=16)
        tk.Button(bar,text="Clear",command=lambda:self.clear_page(page),bg="#343b49",fg=TEXT,relief="flat",font=("Segoe UI",10,"bold"),padx=12,pady=7).pack(side="right")
        body=tk.Frame(page,bg=BG)
        body.pack(fill="both",expand=True)
        return body

    def label(self, parent, text, row, col=0):
        tk.Label(parent, text=text, bg=BG, fg=TEXT, font=("Segoe UI", 11)).grid(row=row, column=col, sticky="w", padx=12, pady=9)

    def _build_math(self, parent, scientific):
        parent = self._page_header(parent, "Scientific" if scientific else "Normal")
        for col in range(4): parent.grid_columnconfigure(col, weight=1)
        self.expr = getattr(self, "expr", {})
        entry = tk.StringVar()
        display = tk.Entry(parent, textvariable=entry, bg=PANEL, fg=TEXT, insertbackground=TEXT,
                           relief="flat", justify="right", font=("Segoe UI", 24))
        display.grid(row=0, column=0, columnspan=4, sticky="ew", padx=10, pady=(18, 8), ipady=12)
        result = tk.StringVar(value="Ready")
        tk.Label(parent, textvariable=result, bg=BG, fg="#9ba6b8", anchor="e", font=("Segoe UI", 11)).grid(row=1, column=0, columnspan=4, sticky="ew", padx=14, pady=(0, 8))
        if not hasattr(self, "math_states"): self.math_states = {}
        page_name = "Scientific" if scientific else "Normal"
        self.math_states[self.pages[page_name]] = (entry, result)
        keys = (["sin", "cos", "tan", "sqrt", "log", "ln", "π", "e"] if scientific else [])
        keys += ["⌫", "Clear", "(", ")", "7", "8", "9", "÷", "4", "5", "6", "×", "1", "2", "3", "−", "0", ".", "%", "+", "x²", "1/x", "^", "="]
        for i, key in enumerate(keys):
            r, c = 2 + i // 4, i % 4
            color = ACCENT if key == "=" else PANEL
            tk.Button(parent, text=key, command=lambda k=key, e=entry, out=result: self._math_key(k,e,out),
                      bg=color, fg=TEXT, activebackground="#38445a", relief="flat", font=("Segoe UI", 12, "bold")).grid(row=r, column=c, sticky="nsew", padx=3, pady=3, ipady=9)

    def _math_key(self, key, entry, result):
        s = entry.get()
        if key in ("AC", "Clear"): entry.set(""); result.set("Ready")
        elif key == "⌫": entry.set(s[:-1])
        elif key == "=":
            try:
                value = self._safe_eval(s)
                text = f"{value:.12g}" if isinstance(value, float) else str(value)
                result.set("= " + text); entry.set(text)
            except Exception: result.set("Invalid expression")
        elif key == "x²": entry.set(f"({s})**2")
        elif key == "1/x": entry.set(f"1/({s})")
        elif key in ("sin", "cos", "tan", "sqrt", "log", "ln"): entry.set(s + key + "(")
        elif key == "π": entry.set(s + "pi")
        else: entry.set(s + {"÷":"/", "×":"*", "−":"-", "^":"**"}.get(key,key))

    @staticmethod
    def _safe_eval(text):
        if not text.strip(): return 0
        funcs = {"sin": math.sin, "cos": math.cos, "tan": math.tan, "sqrt": math.sqrt, "log": math.log10, "ln": math.log}
        ops = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv, ast.Pow: operator.pow, ast.Mod: operator.mod}
        def go(n):
            if isinstance(n, ast.Expression): return go(n.body)
            if isinstance(n, ast.Constant) and type(n.value) in (int,float): return n.value
            if isinstance(n, ast.Name) and n.id in {"pi","e"}: return math.pi if n.id == "pi" else math.e
            if isinstance(n, ast.BinOp) and type(n.op) in ops: return ops[type(n.op)](go(n.left), go(n.right))
            if isinstance(n, ast.UnaryOp) and isinstance(n.op,(ast.USub,ast.UAdd)): return -go(n.operand) if isinstance(n.op,ast.USub) else go(n.operand)
            if isinstance(n, ast.Call) and isinstance(n.func,ast.Name) and n.func.id in funcs and len(n.args)==1: return funcs[n.func.id](go(n.args[0]))
            raise ValueError("bad expression")
        val = go(ast.parse(text, mode="eval"))
        if not math.isfinite(val): raise ValueError("not finite")
        return val

    def _build_age(self):
        f=self._page_header(self.age_tab,"Age Calculator"); f.grid_columnconfigure(0,weight=1)
        tk.Label(f,text="Age Calculator",bg=BG,fg=TEXT,font=("Segoe UI",20,"bold")).grid(row=0,column=0,pady=(30,12))
        tk.Label(f,text="Enter your birth date",bg=BG,fg="#9ba6b8",font=("Segoe UI",11)).grid(row=1,column=0)
        self.birth=tk.StringVar()
        tk.Entry(f,textvariable=self.birth,font=("Segoe UI",16),justify="center").grid(row=2,column=0,padx=35,pady=10,sticky="ew",ipady=8)
        tk.Label(f,text="Format: YYYY-MM-DD",bg=BG,fg="#9ba6b8").grid(row=3,column=0)
        self.age_result=tk.StringVar(value="")
        tk.Button(f,text="Calculate Age",command=self._age,bg=ACCENT,fg="white",relief="flat",font=("Segoe UI",12,"bold")).grid(row=4,column=0,pady=18,ipadx=18,ipady=8)
        tk.Label(f,textvariable=self.age_result,bg=BG,fg=TEXT,font=("Segoe UI",14),justify="center").grid(row=5,column=0,padx=20,pady=10)

    def _age(self):
        try:
            born=date.fromisoformat(self.birth.get().strip()); today=date.today()
            if born>today: raise ValueError()
            years=today.year-born.year-((today.month,today.day)<(born.month,born.day))
            months=(today.year-born.year)*12+today.month-born.month- (today.day<born.day)
            days=(today-born).days
            self.age_result.set(f"{years} years old\n{months} months\n{days:,} days")
        except ValueError: self.age_result.set("Enter a valid date (YYYY-MM-DD).")

    def clear_page(self, page):
        if page is self.pages.get("Normal") or page is self.pages.get("Scientific"):
            entry, result = self.math_states[page]; entry.set(""); result.set("Ready")
        elif page is self.age_tab:
            self.birth.set(""); self.age_result.set("")
        elif page is self.loan_tab:
            for value in self.loan_vars: value.set("")
            self.loan_result.set("")
        elif page is self.pages["BMI"]:
            self.bmi_h.set(""); self.bmi_w.set(""); self.bmi_out.set("")
        elif page is self.pages["Tip"]:
            self.tip_bill.set(""); self.tip_pct.set(""); self.tip_people.set(""); self.tip_out.set("")
        elif page is self.pages["Percentage"]:
            self.pct_a.set(""); self.pct_b.set(""); self.pct_out.set("")
        elif page is self.pages["Unit Converter"]:
            self.unit_value.set(""); self.unit_out.set("")

    def _build_loan(self):
        f=self._page_header(self.loan_tab,"Loan / EMI"); f.grid_columnconfigure(1,weight=1)
        tk.Label(f,text="Loan / EMI Calculator",bg=BG,fg=TEXT,font=("Segoe UI",20,"bold")).grid(row=0,column=0,columnspan=2,pady=(28,18))
        self.loan_vars=[]
        for row,(label,default) in enumerate([("Loan amount", "1000000"),("Annual interest rate (%)", "8.5"),("Duration (years)", "20")],1):
            self.label(f,label,row,0); v=tk.StringVar(value=default); self.loan_vars.append(v)
            tk.Entry(f,textvariable=v,font=("Segoe UI",13)).grid(row=row,column=1,sticky="ew",padx=14,pady=7,ipady=6)
        tk.Button(f,text="Calculate EMI",command=self._loan,bg=ACCENT,fg="white",relief="flat",font=("Segoe UI",12,"bold")).grid(row=4,column=0,columnspan=2,pady=20,ipadx=16,ipady=8)
        self.loan_result=tk.StringVar(value="")
        tk.Label(f,textvariable=self.loan_result,bg=BG,fg=TEXT,font=("Segoe UI",13),justify="center").grid(row=5,column=0,columnspan=2,padx=12,pady=8)

    def _loan(self):
        try:
            principal, annual, years=(float(v.get()) for v in self.loan_vars)
            if principal<=0 or annual<0 or years<=0: raise ValueError()
            n=round(years*12); rate=annual/1200
            emi=principal/n if rate==0 else principal*rate*(1+rate)**n/((1+rate)**n-1)
            total=emi*n
            self.loan_result.set(f"Monthly EMI: {emi:,.2f}\nTotal payment: {total:,.2f}\nTotal interest: {total-principal:,.2f}")
        except (ValueError,OverflowError): self.loan_result.set("Enter valid positive loan and duration values.")

    def _active_enter(self):
        if self.current_page == "Age": self._age()
        elif self.current_page == "Loan": self._loan()
        elif self.current_page in ("Normal", "Scientific"):
            entry,result=self.math_states[self.pages[self.current_page]]
            self._math_key("=",entry,result)

    def _build_simple_tools(self):
        # BMI
        f=self.pages["BMI"]; self._page_header(f,"BMI Calculator")
        self.bmi_h=tk.StringVar(value="170"); self.bmi_w=tk.StringVar(value="70"); self.bmi_out=tk.StringVar()
        self._field(f,"Height (cm)",self.bmi_h,1); self._field(f,"Weight (kg)",self.bmi_w,2)
        self._action(f,"Calculate BMI",self._bmi,3)
        tk.Label(f,textvariable=self.bmi_out,bg=BG,fg=TEXT,font=("Segoe UI",14)).pack(pady=15)
        # Tip
        f=self.pages["Tip"]; self._page_header(f,"Tip Calculator")
        self.tip_bill=tk.StringVar(value="1000"); self.tip_pct=tk.StringVar(value="10"); self.tip_people=tk.StringVar(value="2"); self.tip_out=tk.StringVar()
        self._field(f,"Bill amount",self.tip_bill,1); self._field(f,"Tip (%)",self.tip_pct,2); self._field(f,"People",self.tip_people,3)
        self._action(f,"Calculate Tip",self._tip,4)
        tk.Label(f,textvariable=self.tip_out,bg=BG,fg=TEXT,font=("Segoe UI",14),justify="center").pack(pady=15)
        # Percentage
        f=self.pages["Percentage"]; self._page_header(f,"Percentage Calculator")
        self.pct_a=tk.StringVar(value="20"); self.pct_b=tk.StringVar(value="150"); self.pct_out=tk.StringVar()
        self._field(f,"Percentage",self.pct_a,1); self._field(f,"Number",self.pct_b,2)
        self._action(f,"Calculate",self._percentage,3)
        tk.Label(f,textvariable=self.pct_out,bg=BG,fg=TEXT,font=("Segoe UI",14),justify="center").pack(pady=15)
        # Unit conversion
        f=self.pages["Unit Converter"]; self._page_header(f,"Unit Converter")
        self.unit_value=tk.StringVar(value="1"); self._field(f,"Value",self.unit_value,1)
        row=tk.Frame(f,bg=BG); row.pack(pady=6)
        self.unit_from=tk.StringVar(value="km"); self.unit_to=tk.StringVar(value="m")
        choices=["km","m","cm","mi","kg","g","lb","C","F"]
        ttk.Combobox(row,textvariable=self.unit_from,values=choices,width=8,state="readonly").pack(side="left",padx=5)
        tk.Label(row,text="to",bg=BG,fg=TEXT).pack(side="left",padx=5)
        ttk.Combobox(row,textvariable=self.unit_to,values=choices,width=8,state="readonly").pack(side="left",padx=5)
        self.unit_out=tk.StringVar(); self._action(f,"Convert",self._convert,3)
        tk.Label(f,textvariable=self.unit_out,bg=BG,fg=TEXT,font=("Segoe UI",14)).pack(pady=15)

    def _field(self,parent,label,var,row):
        line=tk.Frame(parent,bg=BG); line.pack(fill="x",padx=60,pady=8)
        tk.Label(line,text=label,bg=BG,fg=TEXT,font=("Segoe UI",11),width=22,anchor="w").pack(side="left")
        tk.Entry(line,textvariable=var,font=("Segoe UI",12),width=16).pack(side="left",ipady=5)

    def _action(self,parent,text,command,row):
        tk.Button(parent,text=text,command=command,bg=ACCENT,fg="white",relief="flat",font=("Segoe UI",12,"bold")).pack(pady=14,ipadx=14,ipady=7)

    def _bmi(self):
        try:
            h=float(self.bmi_h.get())/100; w=float(self.bmi_w.get())
            if h<=0 or w<=0: raise ValueError()
            bmi=w/(h*h); category="Underweight" if bmi<18.5 else "Normal range" if bmi<25 else "Overweight" if bmi<30 else "Obesity range"
            self.bmi_out.set(f"BMI: {bmi:.1f}\n{category}")
        except ValueError: self.bmi_out.set("Enter valid positive height and weight.")

    def _tip(self):
        try:
            bill, pct, people=map(float,(self.tip_bill.get(),self.tip_pct.get(),self.tip_people.get()))
            if bill<0 or pct<0 or people<1: raise ValueError()
            tip=bill*pct/100; self.tip_out.set(f"Tip: {tip:,.2f}\nTotal bill: {bill+tip:,.2f}\nEach pays: {(bill+tip)/people:,.2f}")
        except ValueError: self.tip_out.set("Enter valid bill, tip and number of people.")

    def _percentage(self):
        try: self.pct_out.set(f"{self.pct_a.get()}% of {self.pct_b.get()} = {float(self.pct_a.get())*float(self.pct_b.get())/100:,.4g}")
        except ValueError: self.pct_out.set("Enter valid numbers.")

    def _convert(self):
        try:
            v=float(self.unit_value.get()); a=self.unit_from.get(); b=self.unit_to.get()
            groups={"length":{"km":1000,"m":1,"cm":.01,"mi":1609.344},"weight":{"kg":1,"g":.001,"lb":.45359237}}
            group=next((g for g in groups.values() if a in g and b in g),None)
            if group: out=v*group[a]/group[b]
            elif a=="C" and b=="F": out=v*9/5+32
            elif a=="F" and b=="C": out=(v-32)*5/9
            elif a==b: out=v
            else: self.unit_out.set("Those units cannot be converted."); return
            self.unit_out.set(f"{v:g} {a} = {out:.8g} {b}")
        except ValueError: self.unit_out.set("Enter a valid number.")


if __name__ == "__main__":
    CalculatorApp().mainloop()
