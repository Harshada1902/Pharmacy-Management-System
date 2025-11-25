import sqlite3
from tkinter import *
from tkinter import ttk, messagebox
from datetime import datetime

# ---------------- Database Setup ----------------
conn = sqlite3.connect("pharmacy.db")
cursor = conn.cursor()

# Users Table
cursor.execute('''
CREATE TABLE IF NOT EXISTS Users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT
)
''')
cursor.execute("INSERT OR IGNORE INTO Users (username, password) VALUES ('admin', 'admin123')")

# Medicines Table
cursor.execute('''
CREATE TABLE IF NOT EXISTS Medicines (
    medicine_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    brand TEXT,
    category TEXT,
    batch_no TEXT,
    manufacture_date TEXT,
    expiry_date TEXT,
    quantity INTEGER,
    cost_price REAL,
    selling_price REAL
)
''')
conn.commit()

# ---------------- Registration Window ----------------
def register_window():
    reg = Toplevel()
    reg.title("🔐 Register New User")
    reg.geometry("400x400")
    reg.config(bg="#E3F2FD")

    Label(reg, text="🆕 User Registration", font=("Arial", 18, "bold"), bg="#E3F2FD", fg="#1565C0").pack(pady=20)
    
    Label(reg, text="Username:", bg="#E3F2FD", font=("Arial", 12)).pack()
    username_entry = Entry(reg, width=30)
    username_entry.pack(pady=5)

    Label(reg, text="Password:", bg="#E3F2FD", font=("Arial", 12)).pack()
    password_entry = Entry(reg, show="*", width=30)
    password_entry.pack(pady=5)

    Label(reg, text="Confirm Password:", bg="#E3F2FD", font=("Arial", 12)).pack()
    confirm_entry = Entry(reg, show="*", width=30)
    confirm_entry.pack(pady=5)

    def register_user():
        user = username_entry.get().strip()
        pwd = password_entry.get().strip()
        confirm = confirm_entry.get().strip()

        if not user or not pwd or not confirm:
            messagebox.showwarning("Warning", "All fields are required!")
            return
        if pwd != confirm:
            messagebox.showerror("Error", "Passwords do not match!")
            return
        
        try:
            cursor.execute("INSERT INTO Users (username, password) VALUES (?, ?)", (user, pwd))
            conn.commit()
            messagebox.showinfo("Success", "Registration successful! You can now login.")
            reg.destroy()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Username already exists!")

    Button(reg, text="Register", command=register_user, bg="#1976D2", fg="white", font=("Arial", 12), width=15).pack(pady=20)
    Button(reg, text="Cancel", command=reg.destroy, bg="#E53935", fg="white", font=("Arial", 12), width=15).pack()
    reg.mainloop()

# ---------------- Login Window ----------------
def login_window():
    login = Tk()
    login.title("💊 Pharmacy Management Login")
    login.geometry("420x400")
    login.config(bg="#E3F2FD")

    Label(login, text="🏥 Pharmacy Management System", font=("Arial", 18, "bold"), bg="#E3F2FD", fg="#0D47A1").pack(pady=25)
    Label(login, text="Username:", bg="#E3F2FD", font=("Arial", 12)).pack()
    username_entry = Entry(login, width=35)
    username_entry.pack(pady=5)

    Label(login, text="Password:", bg="#E3F2FD", font=("Arial", 12)).pack()
    password_entry = Entry(login, show="*", width=35)
    password_entry.pack(pady=5)

    def do_login():
        user = username_entry.get().strip()
        pwd = password_entry.get().strip()
        cursor.execute("SELECT * FROM Users WHERE username=? AND password=?", (user, pwd))
        result = cursor.fetchone()
        if result:
            messagebox.showinfo("Success", f"Welcome {user}!")
            login.destroy()
            dashboard()
        else:
            messagebox.showerror("Error", "Invalid Username or Password")

    Button(login, text="Login", command=do_login, bg="#1976D2", fg="white", width=15, font=("Arial", 12)).pack(pady=15)
    Label(login, text="Don't have an account?", bg="#E3F2FD", font=("Arial", 10)).pack()
    Button(login, text="Register Here", command=register_window, bg="#43A047", fg="white", width=15, font=("Arial", 10)).pack(pady=5)

    login.mainloop()

# ---------------- Dashboard ----------------
def dashboard():
    dash = Tk()
    dash.title("Pharmacy Dashboard")
    dash.geometry("600x500")
    dash.config(bg="#E8F5E9")

    Label(dash, text="🏥 Pharmacy Management System", font=("Arial", 22, "bold"), bg="#E8F5E9", fg="#1B5E20").pack(pady=30)

    def hover_in(event):
        event.widget.config(bg="#1B5E20")
    def hover_out(event):
        event.widget.config(bg="#43A047")

    btn_style = {"bg": "#43A047", "fg": "white", "font": ("Arial", 14, "bold"), "width": 22, "height": 2, "bd": 0, "relief": "flat"}

    btn_stock = Button(dash, text="💊 Manage Medicine Stock", command=lambda: [dash.destroy(), medicine_stock_window()], **btn_style)
    btn_stock.pack(pady=10)
    btn_stock.bind("<Enter>", hover_in)
    btn_stock.bind("<Leave>", hover_out)

    Button(dash, text="🧾 Sales (Coming Soon)", **btn_style).pack(pady=10)
    Button(dash, text="🛒 Purchase (Coming Soon)", **btn_style).pack(pady=10)
    Button(dash, text="🔙 Logout", command=lambda: [dash.destroy(), login_window()],
           bg="#E53935", fg="white", font=("Arial", 14, "bold"), width=22, height=2).pack(pady=10)

    dash.mainloop()

# ---------------- Medicine Stock ----------------
def medicine_stock_window():
    stock = Tk()
    stock.title("Medicine Stock")
    stock.geometry("1100x650")
    stock.config(bg="#E3F2FD")

    name_var, brand_var, category_var, batch_var = StringVar(), StringVar(), StringVar(), StringVar()
    mfg_var, exp_var, quantity_var, cost_var, sell_var = StringVar(), StringVar(), StringVar(), StringVar(), StringVar()
    search_var = StringVar()

    def update_table(rows):
        for i in tree.get_children():
            tree.delete(i)
        for row in rows:
            qty = row[7]
            exp_date = datetime.strptime(row[6], "%Y-%m-%d")
            days_left = (exp_date - datetime.now()).days

            tag = ""
            if qty < 10:
                tag = "low_stock"
            elif days_left <= 30:
                tag = "near_expiry"
            tree.insert("", "end", values=row, tags=(tag,))
        tree.tag_configure("low_stock", background="#FFEBEE", foreground="red")
        tree.tag_configure("near_expiry", background="#FFF3E0", foreground="orange")

    def refresh_table():
        cursor.execute("SELECT * FROM Medicines")
        update_table(cursor.fetchall())

    def add_medicine():
        try:
            cursor.execute('''INSERT INTO Medicines
            (name, brand, category, batch_no, manufacture_date, expiry_date, quantity, cost_price, selling_price)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''', (
                name_var.get(), brand_var.get(), category_var.get(), batch_var.get(),
                mfg_var.get(), exp_var.get(), int(quantity_var.get()), float(cost_var.get()), float(sell_var.get())
            ))
            conn.commit()
            refresh_table()
            clear_fields()
            messagebox.showinfo("Success", "Medicine added successfully!")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def delete_medicine():
        selected = tree.focus()
        if not selected:
            messagebox.showwarning("Warning", "Select a record to delete!")
            return
        values = tree.item(selected, 'values')
        cursor.execute("DELETE FROM Medicines WHERE medicine_id=?", (values[0],))
        conn.commit()
        refresh_table()
        messagebox.showinfo("Deleted", "Medicine deleted successfully!")

    def update_medicine():
        selected = tree.focus()
        if not selected:
            messagebox.showwarning("Warning", "Select a record to update!")
            return
        values = tree.item(selected, 'values')
        cursor.execute('''UPDATE Medicines SET
            name=?, brand=?, category=?, batch_no=?, manufacture_date=?, expiry_date=?,
            quantity=?, cost_price=?, selling_price=? WHERE medicine_id=?''',
            (name_var.get(), brand_var.get(), category_var.get(), batch_var.get(), mfg_var.get(),
             exp_var.get(), int(quantity_var.get()), float(cost_var.get()), float(sell_var.get()), values[0]))
        conn.commit()
        refresh_table()
        clear_fields()
        messagebox.showinfo("Updated", "Medicine updated successfully!")

    def search_data():
        key = search_var.get()
        cursor.execute("SELECT * FROM Medicines WHERE name LIKE ? OR category LIKE ?", 
                       ('%' + key + '%', '%' + key + '%'))
        update_table(cursor.fetchall())

    def clear_fields():
        for var in [name_var, brand_var, category_var, batch_var, mfg_var, exp_var, quantity_var, cost_var, sell_var]:
            var.set("")

    Label(stock, text="💊 Medicine Stock Management", font=("Arial", 22, "bold"), bg="#E3F2FD", fg="#0D47A1").pack(pady=10)

    search_frame = Frame(stock, bg="#E3F2FD")
    search_frame.pack(pady=5)
    Entry(search_frame, textvariable=search_var, width=30, font=("Arial", 12)).pack(side=LEFT, padx=5)
    Button(search_frame, text="Search", command=search_data, bg="#1565C0", fg="white").pack(side=LEFT, padx=5)
    Button(search_frame, text="Refresh", command=refresh_table, bg="#43A047", fg="white").pack(side=LEFT, padx=5)
    Button(search_frame, text="⬅ Dashboard", command=lambda: [stock.destroy(), dashboard()], bg="#009688", fg="white").pack(side=LEFT, padx=5)

    table_frame = Frame(stock)
    table_frame.pack(fill=BOTH, expand=True, padx=10, pady=10)
    columns = ("ID", "Name", "Brand", "Category", "Batch", "Mfg Date", "Exp Date", "Qty", "Cost", "Sell")
    tree = ttk.Treeview(table_frame, columns=columns, show="headings")
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=100)
    tree.pack(fill=BOTH, expand=True)

    form_frame = Frame(stock, bg="#E3F2FD")
    form_frame.pack(pady=10)
    fields = [
        ("Name", name_var), ("Brand", brand_var), ("Category", category_var),
        ("Batch", batch_var), ("Mfg Date (YYYY-MM-DD)", mfg_var), ("Exp Date (YYYY-MM-DD)", exp_var),
        ("Quantity", quantity_var), ("Cost", cost_var), ("Sell", sell_var)
    ]
    for i, (label, var) in enumerate(fields):
        Label(form_frame, text=label, bg="#E3F2FD").grid(row=i//3, column=(i%3)*2, padx=5, pady=5, sticky=W)
        Entry(form_frame, textvariable=var, width=20).grid(row=i//3, column=(i%3)*2+1, padx=5, pady=5)

    Button(form_frame, text="Add", command=add_medicine, bg="#1565C0", fg="white", width=10).grid(row=4, column=0, pady=10)
    Button(form_frame, text="Update", command=update_medicine, bg="#FF9800", fg="white", width=10).grid(row=4, column=1, pady=10)
    Button(form_frame, text="Delete", command=delete_medicine, bg="#E53935", fg="white", width=10).grid(row=4, column=2, pady=10)
    Button(form_frame, text="Clear", command=clear_fields, bg="#757575", fg="white", width=10).grid(row=4, column=3, pady=10)

    refresh_table()
    stock.mainloop()

# ---------------- Start App ----------------
login_window()
