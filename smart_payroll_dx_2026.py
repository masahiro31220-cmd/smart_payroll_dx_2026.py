import sys, subprocess
try: import pandas as pd
except: subprocess.check_call([sys.executable, "-m", "pip", "install", "pandas"])
import pandas as pd, requests, tkinter as tk
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
from tkinter import messagebox, ttk
rates = {"PENSION": 0.0915, "EMPLOYMENT": 0.005, "CHILD_CARE": 0.00115, "HEALTH": 0.0495}
min_wages = {"（選択なし / 全国平均）": 1121, "北海道": 1010, "青森県": 953, "岩手県": 952, "宮城県": 973, "秋田県": 951, "山形県": 955, "福島県": 1000, "茨城県": 1005, "栃木県": 1004, "群馬県": 985, "埼玉県": 1078, "千葉県": 1076, "東京都": 1226, "神奈川県": 1224, "新潟県": 985, "富山県": 998, "石川県": 1024, "福井県": 1024, "山梨県": 988, "長野県": 1000, "岐阜県": 1001, "静岡県": 1034, "愛知県": 1137, "三重県": 1023, "滋賀県": 1017, "京都府": 1058, "大阪府": 1177, "兵庫県": 1052, "奈良県": 981, "和歌山県": 980, "鳥取県": 957, "島根県": 962, "岡山県": 982, "広島県": 1020, "山口県": 979, "徳島県": 980, "香川県": 970, "愛媛県": 956, "高知県": 952, "福岡県": 992, "佐賀県": 956, "長崎県": 953, "熊本県": 952, "大分県": 954, "宮崎県": 952, "鹿児島県": 953, "沖縄県": 952}
df = pd.DataFrame([{"名前": n, "出勤": "0", "退勤": "0", "休憩": "0"} for n in ["佐藤", "栗原", "田中", "鈴木"]])
sub_win = None
def refresh():
for i in tree.get_children(): tree.delete(i)
pref = pref_combo.get()
wage = float(wage_combo.get() if wage_combo.get().strip() else 1121)
for name, group in df.groupby("名前"):
th, to = 0, 0
for _, r in group.iterrows():
try:
if str(r['出勤']) in ['0', '']: continue
s, e = datetime.strptime(str(r['出勤']), '%H:%M'), datetime.strptime(str(r['退勤']), '%H:%M')
if e <= s: e += timedelta(days=1)
h = (e - s).total_seconds() / 3600 - (float(r['休憩']) / 60)
th += h
to += max(0, h - 8)
except: continue
gross = round((th * wage) + (to * wage * 0.25))
soc = round(gross * sum(rates.values()))
tax = round((gross - soc) * 0.03) if (gross - soc) > 148000 else 0
net = gross - soc - tax
min_v = min_wages.get(pref, 1121)
alert = f"⚠️最賃割れ({min_v}円)" if th > 0 and wage < min_v else "正常"
tree.insert("", "end", values=[name, round(th, 1), round(to, 1), gross, soc, tax, net, alert])
def open_editor(event=None):
global sub_win, df
selected = tree.selection()
sel_name = tree.item(selected)["values"][0] if selected and tree.item(selected)["values"] else "佐藤"
if sub_win and tk.Toplevel.winfo_exists(sub_win):
name_box.set(sel_name); sub_win.lift(); return
sub_win = tk.Toplevel(root)
sub_win.title("データ入力"); sub_win.geometry("300x250"); sub_win.attributes("-topmost", True)
fields = ["名前", "出勤", "退勤", "休憩"]
ents = {}
for i, f in enumerate(fields):
tk.Label(sub_win, text=f).grid(row=i, column=0, padx=10, pady=8)
if f == "名前":
global name_box
name_box = ttk.Combobox(sub_win, values=sorted(df["名前"].unique().tolist()), state="readonly")
name_box.set(sel_name); e = name_box
elif f in ["出勤", "退勤"]:
e = ttk.Combobox(sub_win, values=["09:00","18:00"])
e.set("09:00" if f == "出勤" else "18:00")
else:
e = tk.Entry(sub_win); e.insert(0, "60")
e.grid(row=i, column=1, padx=10, pady=8); ents[f] = e
def save():
global df, sub_win
r = {"名前": ents["名前"].get(), "出勤": ents["出勤"].get(), "退勤": ents["退勤"].get(), "休憩": ents["休憩"].get()}
df = df[~((df["名前"] == r["名前"]) & (df["出勤"] == "0"))]
df = pd.concat([df, pd.DataFrame([r])], ignore_index=True)
refresh(); sub_win.destroy(); sub_win = None
tk.Button(sub_win, text="決定して閉じる", command=save).grid(row=4, columnspan=2, pady=15)
sub_win.bind("", lambda e: save())
root = tk.Tk()
root.geometry("850x450"); root.title("給与計算システム")
top = tk.Frame(root); top.pack(fill="x", padx=10, pady=10)
tk.Label(top, text="都道府県:").pack(side="left")
pref_combo = ttk.Combobox(top, values=list(min_wages.keys()), state="readonly", height=15)
pref_combo.set("（選択なし / 全国平均）"); pref_combo.pack(side="left", padx=5)
pref_combo.bind("<>", lambda e: refresh())
tk.Label(top, text="時給:").pack(side="left")
wage_combo = ttk.Combobox(top, values=[str(i) for i in range(1000, 2550, 50)], width=10)
wage_combo.pack(side="left", padx=5); wage_combo.bind("<>", lambda e: refresh())
tk.Button(top, text="データ入力窓を開く", command=open_editor).pack(side="right")
cols = ("n","h","o","g","s","t","net", "alert")
tree = ttk.Treeview(root, columns=cols, show="headings", height=12)
for c, h in zip(cols, ["名前", "実働", "残業", "支給", "社保", "税金", "手取り", "監査"]):
tree.heading(c, text=h); tree.column(c, width=100, anchor="center")
tree.pack(fill="both", expand=True, padx=10, pady=10)
tree.bind("", open_editor)
refresh()
root.mainloop()


