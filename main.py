from tkinter import Tk, Button, Frame, Label, ttk, GROOVE, DoubleVar, LabelFrame, RIGHT, X, TOP,LEFT, BOTH, Text, END, StringVar, Spinbox, Toplevel, Entry, messagebox, Menu, OptionMenu, Canvas, Scrollbar
from tkinter import font as tkfont
import json, os, sqlite3
from PIL import Image, ImageTk
from datetime import datetime
from hashlib import md5
import webbrowser
import pandas as pd

class Native:
    def native_to_casher(self):
        self.window.destroy()
        App(role=self.role)
    def native_to_loans(self):
        self.window.destroy()
        LoansSystem(self.role)
    def native_to_storage(self):
        # pass
        self.window.destroy()
        InventoryManager(self.role)
    def native_to_total(self):
        # pass
        self.window.destroy()
        Dashboard(self.role)
    def logout(self):
        self.window.destroy()
        ProfessionalLogin()

    def menu_bar(self, window, role):
        self.window = window
        self.role = role
        menu = Menu(self.window)
        self.window.config(menu=menu)
        if role == 'admin':
            menu.add_command(label='مخزن',command=self.native_to_storage)
            menu.add_command(label='المجموع',command=self.native_to_total)
        menu.add_command(label='كاشير',command=self.native_to_casher)
        menu.add_command(label='الديون',command=self.native_to_loans)
        menu.add_command(label='تسجيل الخروج',command=self.logout)


class InventoryManager(Tk,Native):
    def __init__(self, role):
        super().__init__()
        self.role = role
        self.DATABASE_FILE = 'config/data.db'
        self.vars()
        self.menu_bar(self, self.role)
        self.init_database()
        self.ui()
        self.settings()

    def init_database(self):
        """تهيئة قاعدة البيانات وإنشاء الجداول إذا لم تكن موجودة"""
        # التأكد من وجود مجلد config
        os.makedirs(os.path.dirname(self.DATABASE_FILE), exist_ok=True)
        
        # الاتصال بقاعدة البيانات وإنشاء الجداول إذا لزم الأمر
        self.conn = sqlite3.connect(self.DATABASE_FILE)
        self.cursor = self.conn.cursor()
        
        # إنشاء جدول المنتجات مع الحقول الجديدة
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS products (
                code TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                stock REAL NOT NULL,
                sale_price INTEGER NOT NULL,
                purchase_price INTEGER NOT NULL,
                unit_type TEXT NOT NULL
            )
        ''')
        
        # إنشاء جدول الإعدادات
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
        ''')
        
        # التحقق من وجود إعدادات المطعم
        self.cursor.execute("SELECT value FROM settings WHERE key = 'restaurant_name'")
        restaurant_name = self.cursor.fetchone()
        
        if not restaurant_name:
            # إعدادات افتراضية إذا لم تكن موجودة
            self.cursor.execute(
                "INSERT INTO settings (key, value) VALUES (?, ?)",
                ('restaurant_name', 'إدارة المخزون')
            )
            self.cursor.execute(
                "INSERT INTO settings (key, value) VALUES (?, ?)",
                ('restaurant_icon', '')
            )
        
        self.conn.commit()
        
        # جلب اسم المطعم للإعدادات
        self.cursor.execute("SELECT value FROM settings WHERE key = 'restaurant_name'")
        result = self.cursor.fetchone()
        self.restaurant_name = result[0] if result else 'إدارة المخزون'
        
        # جلب أيقونة المطعم للإعدادات
        self.cursor.execute("SELECT value FROM settings WHERE key = 'restaurant_icon'")
        result = self.cursor.fetchone()
        self.restaurant_icon = result[0] if result else ''

    def ui(self):
        # ====== تخطيط الواجهة =======
        # الصف 0: اسم المنتج
        Label(self, text="اسم المنتج:", bg='white', fg='black', font=('Arial', 12)).grid(row=0, column=0, padx=15, pady=8, sticky='w')
        self.name_entry = Entry(self, textvariable=self.name_var, font=('Arial', 12), bg='#262626', fg='white', insertbackground='white')
        self.name_entry.grid(row=0, column=1, padx=10, pady=8, sticky='ew')

        # الصف 1: كود المنتج
        Label(self, text="كود المنتج:", bg='white', fg='black', font=('Arial', 12)).grid(row=1, column=0, padx=15, pady=8, sticky='w')
        self.code_entry = Entry(self, textvariable=self.code_var, font=('Arial', 12), bg='#262626', fg='white', insertbackground='white')
        self.code_entry.grid(row=1, column=1, padx=10, pady=8, sticky='ew')

        # الصف 2: الكمية
        Label(self, text="الكمية:", bg='white', fg='black', font=('Arial', 12)).grid(row=2, column=0, padx=15, pady=8, sticky='w')
        self.volume_entry = Entry(self, textvariable=self.volume_var, font=('Arial', 12), bg='#262626', fg='white', insertbackground='white')
        self.volume_entry.grid(row=2, column=1, padx=10, pady=8, sticky='ew')
        # التحقق من صحة الإدخال للكمية (أرقام صحيحة أو عشرية)
        self.volume_entry.configure(validate="key", validatecommand=(self.register(self.validate_numeric), '%P'))

        # الصف 3: نوع المادة
        Label(self, text="نوع المادة:", bg='white', fg='black', font=('Arial', 12)).grid(row=3, column=0, padx=15, pady=8, sticky='w')
        
        # قائمة منسدلة لأنواع المواد
        self.unit_type_combo = ttk.Combobox(self, textvariable=self.unit_type_var, 
                                           values=["تكه", "كيلو", "باكيت", "اراكيل", "اكسوارات"],
                                           state="readonly", font=('Arial', 12))
        self.unit_type_combo.grid(row=3, column=1, padx=10, pady=8, sticky='ew')
        self.unit_type_combo.set("تكه")  # قيمة افتراضية

        # الصف 4: سعر الشراء
        Label(self, text="سعر الشراء:", bg='white', fg='black', font=('Arial', 12)).grid(row=4, column=0, padx=15, pady=8, sticky='w')
        self.purchase_price_entry = Entry(self, textvariable=self.purchase_price_var, font=('Arial', 12), bg='#262626', fg='white', insertbackground='white')
        self.purchase_price_entry.grid(row=4, column=1, padx=10, pady=8, sticky='ew')
        # التحقق من صحة الإدخال لسعر الشراء (أرقام صحيحة فقط)
        self.purchase_price_entry.configure(validate="key", validatecommand=(self.register(self.validate_integer), '%P'))

        # الصف 5: سعر البيع
        Label(self, text="سعر البيع:", bg='white', fg='black', font=('Arial', 12)).grid(row=5, column=0, padx=15, pady=8, sticky='w')
        self.sale_price_entry = Entry(self, textvariable=self.sale_price_var, font=('Arial', 12), bg='#262626', fg='white', insertbackground='white')
        self.sale_price_entry.grid(row=5, column=1, padx=10, pady=8, sticky='ew')
        # التحقق من صحة الإدخال لسعر البيع (أرقام صحيحة فقط)
        self.sale_price_entry.configure(validate="key", validatecommand=(self.register(self.validate_integer), '%P'))

        # === جدول المنتجات ===
        self.tree_frame = ttk.Frame(self)
        self.tree_frame.grid(row=6, column=0, columnspan=2, sticky='nsew', padx=15, pady=10)

        self.tree_scroll = Scrollbar(self.tree_frame)
        self.tree_scroll.pack(side='right', fill='y')

        # إضافة أعمدة جديدة للجدول
        columns = ('name', 'code', 'stock', 'unit_type', 'purchase_price', 'sale_price')
        self.tree = ttk.Treeview(
            self.tree_frame, columns=columns, show='headings', yscrollcommand=self.tree_scroll.set, selectmode='browse'
        )
        self.tree.heading('name', text='اسم المنتج')
        self.tree.heading('code', text='كود المنتج')
        self.tree.heading('stock', text='الكمية المتبقية')
        self.tree.heading('unit_type', text='نوع المادة')
        self.tree.heading('purchase_price', text='سعر الشراء')
        self.tree.heading('sale_price', text='سعر البيع')

        self.tree.column('name', width=150, anchor='center')
        self.tree.column('code', width=100, anchor='center')
        self.tree.column('stock', width=80, anchor='center')
        self.tree.column('unit_type', width=80, anchor='center')
        self.tree.column('purchase_price', width=80, anchor='center')
        self.tree.column('sale_price', width=80, anchor='center')

        self.tree.pack(fill='both', expand=True)
        self.tree_scroll.config(command=self.tree.yview)

        # === الأزرار ===
        btn_frame = ttk.Frame(self)
        btn_frame.grid(row=7, column=0, columnspan=2, pady=10, sticky='ew', padx=15)
        btn_frame.columnconfigure((0, 1, 2), weight=1)

        self.add_button = Button(btn_frame, text="إضافة / تعديل", command=self.add_item, bg='#2CB63F', fg='white', font=('Arial', 11, 'bold'))
        self.add_button.grid(row=0, column=0, padx=5, sticky='ew')

        self.delete_button = Button(btn_frame, text="حذف", command=self.delete_item, bg='#D42929', fg='white', font=('Arial', 11, 'bold'))
        self.delete_button.grid(row=0, column=1, padx=5, sticky='ew')

        self.clear_button = Button(btn_frame, text="مسح الحقول", command=self.clear_entries, bg='#5BC0DE', fg='white', font=('Arial', 11, 'bold'))
        self.clear_button.grid(row=0, column=2, padx=5, sticky='ew')

        # === تنسيقات ===
        style = ttk.Style(self)
        style.theme_use('default')
        style.configure("Treeview", background="#262626", foreground="white", fieldbackground="#262626", font=('Arial', 10))
        style.map('Treeview', background=[('selected', '#2CB63F')], foreground=[('selected', 'white')])

        self.tree.bind('<Double-1>', self.fill_entries_from_treeview)

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(6, weight=1)

        self.bind('<Return>', lambda event: self.add_item())

        self.load_inventory()

    def validate_numeric(self, new_value):
        """دالة للتحقق من أن الإدخال رقم صحيح أو عشري (أو حقل فارغ)"""
        if new_value == "":
            return True
        try:
            float(new_value)
            return True
        except ValueError:
            return False

    def validate_integer(self, new_value):
        """دالة للتحقق من أن الإدخال رقم صحيح فقط (أو حقل فارغ)"""
        if new_value == "":
            return True
        if '.' in new_value:  # منع النقاط العشرية
            return False
        try:
            int(new_value)
            return True
        except ValueError:
            return False

    def load_inventory(self):
        """تحميل البيانات من قاعدة البيانات"""
        for i in self.tree.get_children():
            self.tree.delete(i)

        # جلب جميع المنتجات من قاعدة البيانات
        self.cursor.execute("SELECT name, code, stock, unit_type, purchase_price, sale_price FROM products ORDER BY name")
        products = self.cursor.fetchall()

        for product in products:
            name, code, stock, unit_type, purchase_price, sale_price = product
            # عرض الكمية العشرية إذا كانت كذلك
            stock_display = f"{stock:.2f}" if stock % 1 != 0 else str(int(stock))
            # عرض الأسعار كأعداد صحيحة
            purchase_price_display = f"{purchase_price:,}"
            sale_price_display = f"{sale_price:,}"
            
            self.tree.insert('', 'end', values=(name, code, stock_display, unit_type, purchase_price_display, sale_price_display))

    def add_item(self):
        name = self.name_var.get().strip()
        code = self.code_var.get().strip()
        volume = self.volume_var.get().strip()
        unit_type = self.unit_type_var.get().strip()
        purchase_price = self.purchase_price_var.get().strip()
        sale_price = self.sale_price_var.get().strip()

        if not name:
            messagebox.showerror("خطأ", "يرجى إدخال اسم المنتج")
            return
        if not code:
            messagebox.showerror("خطأ", "يرجى إدخال كود المنتج")
            return
        if not volume:
            messagebox.showerror("خطأ", "يرجى إدخال الكمية")
            return
        if not unit_type:
            messagebox.showerror("خطأ", "يرجى اختيار نوع المادة")
            return
        if not purchase_price:
            messagebox.showerror("خطأ", "يرجى إدخال سعر الشراء")
            return
        if not sale_price:
            messagebox.showerror("خطأ", "يرجى إدخال سعر البيع")
            return

        try:
            volume = float(volume)  # الكمية يمكن أن تكون عشرية
            purchase_price = int(purchase_price)  # سعر الشراء يجب أن يكون صحيحًا
            sale_price = int(sale_price)  # سعر البيع يجب أن يكون صحيحًا
        except ValueError:
            messagebox.showerror("خطأ", "يرجى إدخال:\n- كمية يمكن أن تكون عشرية\n- أسعار يجب أن تكون أرقامًا صحيحة")
            return

        # التحقق مما إذا كان المنتج موجودًا بالفعل
        self.cursor.execute("SELECT stock FROM products WHERE code = ?", (code,))
        existing_product = self.cursor.fetchone()

        if existing_product:
            # إذا كان المنتج موجودًا، نحدث الكمية
            current_stock = existing_product[0]
            new_stock = current_stock + volume
            
            # تحديث المنتج في قاعدة البيانات
            self.cursor.execute(
                "UPDATE products SET name = ?, stock = ?, unit_type = ?, purchase_price = ?, sale_price = ? WHERE code = ?",
                (name, new_stock, unit_type, purchase_price, sale_price, code)
            )
        else:
            # إذا كان المنتج جديدًا، نضيفه
            self.cursor.execute(
                "INSERT INTO products (code, name, stock, unit_type, purchase_price, sale_price) VALUES (?, ?, ?, ?, ?, ?)",
                (code, name, volume, unit_type, purchase_price, sale_price)
            )

        self.conn.commit()
        self.load_inventory()
        self.clear_entries()
        messagebox.showinfo("نجاح", "تم حفظ المنتج بنجاح")

    def delete_item(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showerror('خطأ','قم بأختيار عنصر اول شيء')
            return
            
        item_values = self.tree.item(selected[0])['values']
        product_code = item_values[1]
        
        # تأكيد الحذف
        confirm = messagebox.askyesno("تأكيد الحذف", f"هل أنت متأكد من حذف المنتج '{item_values[0]}'؟")
        if not confirm:
            return
        
        # حذف المنتج من قاعدة البيانات
        self.cursor.execute("DELETE FROM products WHERE code = ?", (product_code,))
        self.conn.commit()
        
        self.load_inventory()
        self.clear_entries()
        messagebox.showinfo("نجاح", "تم حذف المنتج بنجاح")

    def fill_entries_from_treeview(self, event):
        selected = self.tree.selection()
        if selected:
            item_values = self.tree.item(selected[0])['values']
            self.name_var.set(item_values[0])
            self.code_var.set(item_values[1])
            self.volume_var.set('0')  # عند التعديل نضع الكمية المضافة صفر افتراضيًا
            self.unit_type_var.set(item_values[3])
            # إزالة الفواصل من الأسعار عند التحميل
            purchase_price = item_values[4].replace(',', '')
            sale_price = item_values[5].replace(',', '')
            self.purchase_price_var.set(purchase_price)
            self.sale_price_var.set(sale_price)

    def clear_entries(self):
        self.name_var.set('')
        self.code_var.set('')
        self.volume_var.set('')
        self.unit_type_var.set('تكه')  # إعادة التعيين إلى القيمة الافتراضية
        self.purchase_price_var.set('')
        self.sale_price_var.set('')

    def vars(self):
        self.name_var = StringVar()
        self.code_var = StringVar()
        self.volume_var = StringVar()
        self.unit_type_var = StringVar()
        self.purchase_price_var = StringVar()
        self.sale_price_var = StringVar()

    def settings(self):
        self.title('Diamond')
        self.iconbitmap('assest/smoke_taha.ico')
        if self.restaurant_icon and os.path.exists(self.restaurant_icon):
            try:
                self.iconbitmap(self.restaurant_icon)
            except:
                pass  # تجاهل الخطأ إذا لم يتم تحميل الأيقونة
        self.state('zoomed')
        self.config(bg='white')
        self.resizable(True, True)
        self.mainloop()
        
    def __del__(self):
        """إغلاق اتصال قاعدة البيانات عند إغلاق التطبيق"""
        if hasattr(self, 'conn'):
            self.conn.close()


class Dashboard(Tk,Native):
    def __init__(self, role):
        super().__init__()
        self.role = role
        self.DATABASE_FILE = 'config/data.db'
        self.title("Diamond")
        self.state('zoomed')
        self.configure(bg='#f5f7fa')
        
        self.menu_bar(self, self.role)
        # تهيئة الواجهة
        self.create_widgets()
        self.load_statistics()
        self.iconbitmap('assest/smoke_taha.ico')
        self.mainloop()
        
    def create_widgets(self):
        # الإطار الرئيسي
        main_frame = Frame(self, bg='#f5f7fa')
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # عنوان اللوحة
        title_label = Label(main_frame, text="لوحة تحكم إحصاءات المطعم", 
                          font=('Arial', 24, 'bold'), bg='#f5f7fa', fg='#2c3e50')
        title_label.pack(pady=(0, 20))
        
        # بطاقات الإحصاءات السريعة
        self.create_stats_cards(main_frame)
        
        # منطقة التقارير التفصيلية
        self.create_reports_section(main_frame)
        
    def create_stats_cards(self, parent):
        # إطار البطاقات
        cards_frame = Frame(parent, bg='#f5f7fa')
        cards_frame.pack(fill='x', pady=(0, 20))

        # البطاقات الأربع
        cards_data = [
            {'title': 'إجمالي المبيعات', 'value': '0', 'color': '#27ae60', 'key': 'total_sales'},
            {'title': 'إجمالي الديون', 'value': '0', 'color': '#e74c3c', 'key': 'total_loans'},
            {'title': 'عدد العملاء', 'value': '0', 'color': '#3498db', 'key': 'total_customers'},
            {'title': 'صافي الأرباح', 'value': '0', 'color': '#f39c12', 'key': 'net_profit'}
        ]
        
        self.cards = {}
        for i, card_data in enumerate(cards_data):
            card = Frame(cards_frame, bg=card_data['color'], relief='raised', bd=2)
            card.grid(row=0, column=i, padx=10, sticky='nsew')
            
            title_label = Label(card, text=card_data['title'], 
                              font=('Arial', 14, 'bold'), 
                              bg=card_data['color'], fg='white')
            title_label.pack(pady=(10, 5))
            
            value_label = Label(card, text=card_data['value'], 
                              font=('Arial', 18, 'bold'), 
                              bg=card_data['color'], fg='white')
            value_label.pack(pady=(5, 10))
            
            self.cards[card_data['key']] = value_label
            
            # جعل الأعمدة متساوية
            cards_frame.columnconfigure(i, weight=1)
    
    def create_reports_section(self, parent):
        # إطار التقارير
        reports_frame = Frame(parent, bg='#f5f7fa')
        reports_frame.pack(fill='both', expand=True)
        
        # تبويبات التقارير
        self.notebook = ttk.Notebook(reports_frame)
        self.notebook.pack(fill='both', expand=True)
        
        # إنشاء التبويبات
        self.create_loans_tab()
        self.create_customers_tab()
        self.create_products_tab()
        self.create_daily_report_tab()
        self.create_monthly_report_tab()  # إضافة تبويب التقرير الشهري
        
    def create_loans_tab(self):
        # تبويب الديون
        loans_frame = Frame(self.notebook, bg='#f5f7fa')
        self.notebook.add(loans_frame, text='الديون')
        
        # جدول الديون
        columns = ('date', 'customer', 'total', 'paid_amount', 'remaining_amount')
        self.loans_tree = ttk.Treeview(loans_frame, columns=columns, show='headings', height=15)
        
        self.loans_tree.heading('date', text='التاريخ')
        self.loans_tree.heading('customer', text='العميل')
        self.loans_tree.heading('total', text='المبلغ الإجمالي')
        self.loans_tree.heading('paid_amount', text='المبلغ المدفوع')
        self.loans_tree.heading('remaining_amount', text='المبلغ المتبقي')
        
        self.loans_tree.column('date', width=100, anchor='center')
        self.loans_tree.column('customer', width=150, anchor='center')
        self.loans_tree.column('total', width=100, anchor='center')
        self.loans_tree.column('paid_amount', width=100, anchor='center')
        self.loans_tree.column('remaining_amount', width=100, anchor='center')
        
        scrollbar = ttk.Scrollbar(loans_frame, orient='vertical', command=self.loans_tree.yview)
        self.loans_tree.configure(yscrollcommand=scrollbar.set)
        
        self.loans_tree.pack(side='left', fill='both', expand=True, padx=(0, 5))
        scrollbar.pack(side='right', fill='y')
        
    def create_customers_tab(self):
        # تبويب العملاء
        customers_frame = Frame(self.notebook, bg='#f5f7fa')
        self.notebook.add(customers_frame, text='العملاء')
        
        # جدول العملاء
        columns = ('name', 'total_loans', 'total_paid', 'total_remaining', 'loans_count')
        self.customers_tree = ttk.Treeview(customers_frame, columns=columns, show='headings', height=15)
        
        self.customers_tree.heading('name', text='اسم العميل')
        self.customers_tree.heading('total_loans', text='إجمالي الديون')
        self.customers_tree.heading('total_paid', text='إجمالي المدفوع')
        self.customers_tree.heading('total_remaining', text='إجمالي المتبقي')
        self.customers_tree.heading('loans_count', text='عدد الديون')
        
        self.customers_tree.column('name', width=150, anchor='center')
        self.customers_tree.column('total_loans', width=100, anchor='center')
        self.customers_tree.column('total_paid', width=100, anchor='center')
        self.customers_tree.column('total_remaining', width=100, anchor='center')
        self.customers_tree.column('loans_count', width=80, anchor='center')
        
        scrollbar = ttk.Scrollbar(customers_frame, orient='vertical', command=self.customers_tree.yview)
        self.customers_tree.configure(yscrollcommand=scrollbar.set)
        
        self.customers_tree.pack(side='left', fill='both', expand=True, padx=(0, 5))
        scrollbar.pack(side='right', fill='y')
        
    def create_products_tab(self):
        # تبويب المنتجات
        products_frame = Frame(self.notebook, bg='#f5f7fa')
        self.notebook.add(products_frame, text='المنتجات')
        
        # جدول المنتجات
        columns = ('name', 'code', 'stock', 'unit_type', 'purchase_price', 'sale_price', 'profit_margin')
        self.products_tree = ttk.Treeview(products_frame, columns=columns, show='headings', height=15)
        
        self.products_tree.heading('name', text='اسم المنتج')
        self.products_tree.heading('code', text='الكود')
        self.products_tree.heading('stock', text='المخزون')
        self.products_tree.heading('unit_type', text='نوع الوحدة')
        self.products_tree.heading('purchase_price', text='سعر الشراء')
        self.products_tree.heading('sale_price', text='سعر البيع')
        self.products_tree.heading('profit_margin', text='هامش الربح')
        
        self.products_tree.column('name', width=150, anchor='center')
        self.products_tree.column('code', width=100, anchor='center')
        self.products_tree.column('stock', width=80, anchor='center')
        self.products_tree.column('unit_type', width=80, anchor='center')
        self.products_tree.column('purchase_price', width=100, anchor='center')
        self.products_tree.column('sale_price', width=100, anchor='center')
        self.products_tree.column('profit_margin', width=100, anchor='center')
        
        scrollbar = ttk.Scrollbar(products_frame, orient='vertical', command=self.products_tree.yview)
        self.products_tree.configure(yscrollcommand=scrollbar.set)
        
        self.products_tree.pack(side='left', fill='both', expand=True, padx=(0, 5))
        scrollbar.pack(side='right', fill='y')
        
    def create_daily_report_tab(self):
        # تبويب التقرير اليومي
        daily_frame = Frame(self.notebook, bg='#f5f7fa')
        self.notebook.add(daily_frame, text='التقرير اليومي')
        
        # إطار الفلترة
        filter_frame = Frame(daily_frame, bg='#f5f7fa')
        filter_frame.pack(fill='x', pady=(0, 10))
        
        # اختيار التاريخ
        Label(filter_frame, text="اختر التاريخ:", font=('Arial', 10), bg='#f5f7fa').pack(side='right', padx=5)
        
        self.daily_date_var = StringVar(value=datetime.now().strftime("%Y/%m/%d"))
        daily_date_entry = ttk.Entry(filter_frame, textvariable=self.daily_date_var, width=12)
        daily_date_entry.pack(side='right', padx=5)
        
        # زر تحديث التقرير اليومي
        ttk.Button(filter_frame, text="تحديث التقرير", command=self.load_daily_report).pack(side='left', padx=5)
        
        # جدول التقرير اليومي - إضافة أعمدة جديدة
        columns = (
            'cash_sales',
            'loan_sales',
            'total_sales',
            'items_sold',
            'debts'
        )
        self.daily_tree = ttk.Treeview(daily_frame, columns=columns, show='headings', height=15)
        # جدول التقرير الشهري - إضافة أعمدة جديدة
        
        # عناوين الأعمدة
        self.daily_tree.heading('cash_sales', text='المبيعات نقداً')
        self.daily_tree.heading('loan_sales', text='المبيعات آجلاً')
        self.daily_tree.heading('total_sales', text='إجمالي المبيعات')
        self.daily_tree.heading('items_sold', text='عدد القطع المباعة')
        self.daily_tree.heading('debts', text='الديون')
        
        # عرض الأعمدة
        self.daily_tree.column('cash_sales', width=100, anchor='center')
        self.daily_tree.column('loan_sales', width=100, anchor='center')
        self.daily_tree.column('total_sales', width=100, anchor='center')
        self.daily_tree.column('items_sold', width=100, anchor='center')
        self.daily_tree.column('debts', width=100, anchor='center')
        
        
        scrollbar = ttk.Scrollbar(daily_frame, orient='vertical', command=self.daily_tree.yview)
        self.daily_tree.configure(yscrollcommand=scrollbar.set)
        
        self.daily_tree.pack(side='left', fill='both', expand=True, padx=(0, 5))
        scrollbar.pack(side='right', fill='y')

    def create_monthly_report_tab(self):
        # تبويب التقرير الشهري
        monthly_frame = Frame(self.notebook, bg='#f5f7fa')
        self.notebook.add(monthly_frame, text='التقرير الشهري')
        
        # إطار الفلترة
        filter_frame = Frame(monthly_frame, bg='#f5f7fa')
        filter_frame.pack(fill='x', pady=(0, 10))
        
        # اختيار الشهر والسنة
        Label(filter_frame, text="اختر الشهر:", font=('Arial', 10), bg='#f5f7fa').pack(side='right', padx=5)
        
        self.month_var = StringVar(value='0'+str(datetime.now().month) if datetime.now().month < 10 else str(datetime.now().month))
        month_combo = ttk.Combobox(filter_frame, textvariable=self.month_var, width=5, state="readonly")
        month_combo['values'] = [str(i).zfill(2) for i in range(1, 13)]
        month_combo.pack(side='right', padx=5)
        
        Label(filter_frame, text="اختر السنة:", font=('Arial', 10), bg='#f5f7fa').pack(side='right', padx=5)
        
        self.year_var = StringVar(value=str(datetime.now().year))
        year_combo = ttk.Combobox(filter_frame, textvariable=self.year_var, width=6, state="readonly")
        year_combo['values'] = [str(i) for i in range(2025, datetime.now().year + 1)]
        year_combo.pack(side='right', padx=5)
        
        # زر تحديث التقرير الشهري
        ttk.Button(filter_frame, text="تحديث التقرير", command=self.load_monthly_report).pack(side='left', padx=5)
        
        # جدول التقرير الشهري - إضافة أعمدة جديدة
        columns = (
            'cash_sales',
            'loan_sales',
            'total_sales',
            'items_sold',
            'debts'
        )
        self.monthly_tree = ttk.Treeview(monthly_frame, columns=columns, show='headings', height=15)
        
        # عناوين الأعمدة
        self.monthly_tree.heading('cash_sales', text='المبيعات نقداً')
        self.monthly_tree.heading('loan_sales', text='المبيعات آجلاً')
        self.monthly_tree.heading('total_sales', text='إجمالي المبيعات')
        self.monthly_tree.heading('items_sold', text='عدد القطع المباعة')
        self.monthly_tree.heading('debts', text='الديون')
        
        # عرض الأعمدة
        self.monthly_tree.column('cash_sales', width=100, anchor='center')
        self.monthly_tree.column('loan_sales', width=100, anchor='center')
        self.monthly_tree.column('total_sales', width=100, anchor='center')
        self.monthly_tree.column('items_sold', width=100, anchor='center')
        self.monthly_tree.column('debts', width=100, anchor='center')
        
        scrollbar = ttk.Scrollbar(monthly_frame, orient='vertical', command=self.monthly_tree.yview)
        self.monthly_tree.configure(yscrollcommand=scrollbar.set)
        
        self.monthly_tree.pack(side='left', fill='both', expand=True, padx=(0, 5))
        scrollbar.pack(side='right', fill='y')
    
    def load_statistics(self):
        """تحميل الإحصاءات من قاعدة البيانات"""
        # try:
        conn = sqlite3.connect(self.DATABASE_FILE)
        cursor = conn.cursor()
        
        # إجمالي المبيعات
        cursor.execute("SELECT COALESCE(SUM(total), 0) FROM history")
        total_sales = cursor.fetchone()[0]
        self.cards['total_sales'].config(text=f"{total_sales:,}")
        
        # إجمالي الديون (استبعاد taha smoke)
        cursor.execute("SELECT COALESCE(SUM(remaining_amount), 0) FROM loans WHERE person != 'taha smoke'")
        total_loans = cursor.fetchone()[0]
        self.cards['total_loans'].config(text=f"{total_loans:,}")
        
        # عدد العملاء الفريدين
        cursor.execute("SELECT COUNT(DISTINCT person) FROM loans WHERE person != 'taha smoke'")
        total_customers = cursor.fetchone()[0]
        self.cards['total_customers'].config(text=f"{total_customers:,}")
        
        # صافي الأرباح (تقديري)
        # حساب من سجل المبيعات نقداً + المبالغ المدفوعة من الديون
        cursor.execute("SELECT COALESCE(SUM(total), 0) FROM history WHERE type = 'cash'")
        cash_sales = cursor.fetchone()[0]
        
        cursor.execute("SELECT COALESCE(SUM(paid_amount), 0) FROM loans")
        paid_loans = cursor.fetchone()[0]
        
        # تقدير تكلفة البضاعة المباعة (هذا تقدير بسيط)
        cursor.execute("""
            SELECT COALESCE(SUM(p.purchase_price * (h.items LIKE '%' || p.code || '%')), 0)
            FROM history h, products p
            WHERE h.type = 'cash' OR h.type = 'loan'
        """)
        cost_of_goods = cursor.fetchone()[0] or 0
        
        net_profit = (cash_sales + paid_loans) - cost_of_goods
        self.cards['net_profit'].config(text=f"{net_profit:,}")
        
        # تحميل البيانات في الجداول
        self.load_loans_data(cursor)
        self.load_customers_data(cursor)
        self.load_products_data(cursor)
        self.load_daily_report()
        self.load_monthly_report()
        
        conn.close()
        
        # except Exception as e:
            # messagebox.showerror("خطأ", f"حدث خطأ أثناء تحميل البيانات: {str(e)}")
    
    def load_loans_data(self, cursor):
        """تحميل بيانات الديون"""
        for item in self.loans_tree.get_children():
            self.loans_tree.delete(item)
        
        # استعلام معدل لاسترجاع جميع الديون
        cursor.execute("""
            SELECT date, person, total, paid_amount, remaining_amount
            FROM loans 
            WHERE person != 'taha smoke'
            ORDER BY date DESC
        """)
        
        for row in cursor.fetchall():
            date, person, total, paid, remaining = row
            self.loans_tree.insert('', 'end', values=(
                date,
                person,
                f"{total:,}",
                f"{paid:,}",
                f"{remaining:,}"
            ))
    
    def load_customers_data(self, cursor):
        """تحميل بيانات العملاء"""
        for item in self.customers_tree.get_children():
            self.customers_tree.delete(item)
        
        cursor.execute("""
            SELECT 
                person as name,
                SUM(total) as total_loans,
                SUM(paid_amount) as total_paid,
                SUM(remaining_amount) as total_remaining,
                COUNT(*) as loans_count
            FROM loans 
            WHERE person != 'taha smoke'
            GROUP BY person
            ORDER BY total_remaining DESC
        """)
        
        for row in cursor.fetchall():
            name, total_loans, total_paid, total_remaining, loans_count = row
            self.customers_tree.insert('', 'end', values=(
                name,
                f"{total_loans:,}",
                f"{total_paid:,}",
                f"{total_remaining:,}",
                loans_count
            ))
    
    def load_products_data(self, cursor):
        """تحميل بيانات المنتجات"""
        for item in self.products_tree.get_children():
            self.products_tree.delete(item)
        
        cursor.execute("SELECT name, code, stock, unit_type, purchase_price, sale_price FROM products")
        
        for row in cursor.fetchall():
            name, code, stock, unit_type, purchase_price, sale_price = row
            profit_margin = sale_price - purchase_price
            self.products_tree.insert('', 'end', values=(
                name,
                code,
                stock,
                unit_type,
                f"{purchase_price:,}",
                f"{sale_price:,}",
                f"{profit_margin:,}"
            ))
    
    def load_daily_report(self):
        """تحميل التقرير اليومي"""
        connect = sqlite3.connect(self.DATABASE_FILE,check_same_thread=False)
        cursor = connect.cursor()
        cash_sale = len(cursor.execute(f'SELECT * FROM history WHERE date = "{self.daily_date_var.get()}" AND type = "cash"').fetchall())
        lona_sale = len(cursor.execute(f'SELECT * FROM history WHERE date = "{self.daily_date_var.get()}" AND type = "loan"').fetchall())
        sale_number = 0
        sale_mouny = 0
        for index, data in enumerate(cursor.execute(f'SELECT quantity,total FROM loans WHERE date="{self.daily_date_var.get()}"').fetchall()):
            sale_number += data[0]
            sale_mouny += data[1]
        
        total = cash_sale + lona_sale

        for item in self.daily_tree.get_children():
            self.daily_tree.delete(item)
        
        self.daily_tree.insert('', 'end', values=(
                cash_sale,
                lona_sale,
                total,
                sale_number,
                sale_mouny))

    def load_monthly_report(self):
        """تحميل التقرير الشهري"""
        connect = sqlite3.connect(self.DATABASE_FILE,check_same_thread=False)
        cursor = connect.cursor()
        selected_month = self.month_var.get()
        selected_year = self.year_var.get()

        cash_sale = len(cursor.execute(f'SELECT * FROM history WHERE date LIKE "{selected_year}/{selected_month}/%" AND type = "cash"').fetchall())
        lona_sale = len(cursor.execute(f'SELECT * FROM history WHERE date LIKE "{selected_year}/{selected_month}/%" AND type = "loan"').fetchall())
        sale_number = 0
        sale_mouny = 0
        for index, data in enumerate(cursor.execute(f'SELECT quantity,total FROM loans WHERE date LIKE "{selected_year}/{selected_month}/%"').fetchall()):
            # sale_number += quantity
            sale_number += data[0]
            sale_mouny += data[1]
            
        total = cash_sale + lona_sale

        for item in self.monthly_tree.get_children():
            self.monthly_tree.delete(item)
        
        self.monthly_tree.insert('', 'end', values=(
                cash_sale,
                lona_sale,
                total,
                sale_number,
                sale_mouny))


class LoansSystem(Tk, Native):
    __db_file = r'config\data.db'
    
    def __init__(self, role):
        self.role = role
        super().__init__()
        # تعريف متغيرات التصفية
        self.filter_name = StringVar()
        self.filter_date_from = StringVar()
        self.filter_date_to = StringVar()
        self.menu_bar(self, self.role)
        # متغيرات البحث المتقدم
        self.search_query = None
        self.min_amount = None
        self.max_amount = None
        self.item_type_var = None
        self.date_from = None
        self.date_to = None
        self.payment_status = None
        
        self.iconbitmap('assest/smoke_taha.ico')
        self.title('Diamond')
        self.state('zoomed')
        self.configure(bg='#f5f7fa')
        self.custom_font = tkfont.nametofont("TkDefaultFont")
        self.custom_font.configure(size=12, family='Arial')
        
        # قائمة العناصر الثابتة
        self.items_list = ["تكه", "فل", "باكيت", "نركيلة", "اكسوارات"]
        
        # تهيئة المتغيرات
        self.total_loans = 0
        self.loans_data = {}
        self.contacts_data = {}
        
        self.init_database()
        self.load_data()
        self.create_main_ui()
        self.mainloop()
    
    def init_database(self):
        """تهيئة قاعدة البيانات وإنشاء الجداول إذا لم تكن موجودة"""
        os.makedirs(os.path.dirname(self.__db_file), exist_ok=True)
        
        self.conn = sqlite3.connect(self.__db_file)
        self.cursor = self.conn.cursor()
        
        # إنشاء جدول الديون
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS loans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                person TEXT NOT NULL,
                item_type TEXT NOT NULL,
                item_name TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                unit_price REAL NOT NULL,
                total REAL NOT NULL,
                paid_amount REAL DEFAULT 0,
                remaining_amount REAL NOT NULL
            )
        ''')
        
        # إنشاء جدول جهات الاتصال
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS contacts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                person TEXT UNIQUE NOT NULL,
                phone TEXT
            )
        ''')
        
        # إنشاء جدول سجلات الدفع
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS payment_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                person TEXT NOT NULL,
                payment_date TEXT NOT NULL,
                amount REAL NOT NULL,
                remaining_balance REAL NOT NULL
            )
        ''')
        
        self.conn.commit()
    
    def load_data(self):
        """تحميل البيانات من قاعدة البيانات"""
        try:
            # جلب إجمالي الديون (استبعاد taha smoke فقط من الحساب)
            self.cursor.execute("SELECT COALESCE(SUM(remaining_amount), 0) FROM loans WHERE person != 'taha smoke'")
            self.total_loans = self.cursor.fetchone()[0]
            
            # جلب جميع الديون (بما في ذلك taha smoke للعرض)
            self.cursor.execute("SELECT date, person, item_type, item_name, quantity, unit_price, total, paid_amount, remaining_amount FROM loans ORDER BY date DESC")
            loans = self.cursor.fetchall()
            
            # تنظيم البيانات بنفس هيكل JSON السابق للتوافق
            self.loans_data = {"total": self.total_loans}
            
            for loan in loans:
                date, person, item_type, item_name, quantity, unit_price, total, paid_amount, remaining_amount = loan
                
                if date not in self.loans_data:
                    self.loans_data[date] = {}
                
                if person not in self.loans_data[date]:
                    self.loans_data[date][person] = {
                        "items": {},
                        "total": 0,
                        "paid_amount": 0,
                        "remaining_amount": 0
                    }
                
                # استخدام اسم العنصر كمفتاح بدلاً من نوع العنصر
                self.loans_data[date][person]["items"][item_name] = {
                    "item_type": item_type,
                    "quantity": quantity,
                    "unit_price": unit_price
                }
                self.loans_data[date][person]["total"] += total
                self.loans_data[date][person]["paid_amount"] += paid_amount
                self.loans_data[date][person]["remaining_amount"] += remaining_amount
            
            # جلب جهات الاتصال
            self.cursor.execute("SELECT person, phone FROM contacts")
            contacts = self.cursor.fetchall()
            self.contacts_data = {person: {"phone": phone} for person, phone in contacts}
            
        except sqlite3.Error as e:
            messagebox.showerror("خطأ في قاعدة البيانات", f"حدث خطأ أثناء تحميل البيانات: {str(e)}")
            self.loans_data = {"total": 0}
            self.contacts_data = {}
    
    def save_loan(self, date, name, item_type, item_name, quantity, unit_price):
        """حفظ دين جديد في قاعدة البيانات"""
        try:
            total = quantity * unit_price
            
            self.cursor.execute(
                "INSERT INTO loans (date, person, item_type, item_name, quantity, unit_price, total, remaining_amount) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (date, name, item_type, item_name, quantity, unit_price, total, total)
            )
            
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            messagebox.showerror("خطأ في قاعدة البيانات", f"حدث خطأ أثناء حفظ البيانات: {str(e)}")
            return False
    
    def delete_loan_record(self, date, person):
        """حذف دين من قاعدة البيانات"""
        try:
            self.cursor.execute(
                "DELETE FROM loans WHERE date = ? AND person = ?",
                (date, person)
            )
            
            # حذف سجلات الدفع المرتبطة بهذا الدين
            self.cursor.execute(
                "DELETE FROM payment_history WHERE date = ? AND person = ?",
                (date, person)
            )
            
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            messagebox.showerror("خطأ في قاعدة البيانات", f"حدث خطأ أثناء حذف البيانات: {str(e)}")
            return False
    
    def update_loan(self, old_date, old_person, new_date, new_person, items):
        """تحديث دين في قاعدة البيانات"""
        try:
            # جلب المبلغ المدفوع المتبقي من السجل القديم
            self.cursor.execute(
                "SELECT paid_amount FROM loans WHERE date = ? AND person = ?",
                (old_date, old_person)
            )
            paid_amount_result = self.cursor.fetchone()
            paid_amount = paid_amount_result[0] if paid_amount_result else 0
            
            # حذف السجلات القديمة
            self.cursor.execute(
                "DELETE FROM loans WHERE date = ? AND person = ?",
                (old_date, old_person)
            )
            
            # حساب المجموع الجديد
            new_total = sum(details["quantity"] * details["unit_price"] for details in items.values())
            remaining_amount = new_total - paid_amount
            
            # إضافة السجلات الجديدة
            for item_name, details in items.items():
                total = details["quantity"] * details["unit_price"]
                self.cursor.execute(
                    "INSERT INTO loans (date, person, item_type, item_name, quantity, unit_price, total, paid_amount, remaining_amount) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    (new_date, new_person, details["item_type"], item_name, details["quantity"], details["unit_price"], total, paid_amount, remaining_amount)
                )
            
            # تحديث سجلات الدفع لتغيير الاسم/التاريخ إذا لزم الأمر
            if old_date != new_date or old_person != new_person:
                self.cursor.execute(
                    "UPDATE payment_history SET date = ?, person = ? WHERE date = ? AND person = ?",
                    (new_date, new_person, old_date, old_person)
                )
            
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            messagebox.showerror("خطأ في قاعدة البيانات", f"حدث خطأ أثناء تحديث البيانات: {str(e)}")
            return False
    
    def add_payment(self, date, person, amount):
        """إضافة دفعة جديدة للدين"""
        try:
            # التحقق من أن المبلغ المدخل صحيح
            amount = float(amount)
            if amount <= 0:
                raise ValueError("المبلغ يجب أن يكون أكبر من الصفر")
            
            # جلب المعلومات الحالية للدين
            self.cursor.execute(
                "SELECT total, paid_amount, remaining_amount FROM loans WHERE date = ? AND person = ?",
                (date, person)
            )
            loan_info = self.cursor.fetchone()
            
            if not loan_info:
                raise ValueError("لم يتم العثور على الدين")
            
            total, paid_amount, remaining_amount = loan_info
            
            # التحقق من أن المبلغ لا يتجاوز المتبقي
            print(amount, remaining_amount)
            if amount > remaining_amount:
                raise ValueError(f"المبلغ المدخل ({amount}) أكبر من المبلغ المتبقي ({remaining_amount})")
            
            # تحديث المبالغ
            new_paid_amount = paid_amount + amount
            new_remaining_amount = remaining_amount - amount
            
            self.cursor.execute(
                "UPDATE loans SET paid_amount = ?, remaining_amount = ? WHERE date = ? AND person = ?",
                (new_paid_amount, new_remaining_amount, date, person)
            )
            
            # إضافة سجل في تاريخ الدفع
            payment_date = datetime.now().strftime("%Y/%m/%d %H:%M")
            self.cursor.execute(
                "INSERT INTO payment_history (date, person, payment_date, amount, remaining_balance) VALUES (?, ?, ?, ?, ?)",
                (date, person, payment_date, amount, new_remaining_amount)
            )
            
            self.conn.commit()
            return True, new_remaining_amount
        except ValueError as e:
            return False, str(e)
        except sqlite3.Error as e:
            return False, f"خطأ في قاعدة البيانات: {str(e)}"
    
    def get_payment_history(self, date, person):
        """جلب سجل الدفع للدين"""
        try:
            self.cursor.execute(
                "SELECT payment_date, amount, remaining_balance FROM payment_history WHERE date = ? AND person = ? ORDER BY payment_date DESC",
                (date, person)
            )
            return self.cursor.fetchall()
        except sqlite3.Error:
            return []
    
    def get_unique_persons(self):
        """جلب أسماء الأشخاص الفريدة من قاعدة البيانات"""
        try:
            self.cursor.execute("SELECT DISTINCT person FROM loans ORDER BY person")
            return [row[0] for row in self.cursor.fetchall()]
        except sqlite3.Error:
            return []
    
    def calculate_total(self):
        """حساب إجمالي الديون (استبعاد taha smoke فقط من الحساب)"""
        try:
            self.cursor.execute("SELECT COALESCE(SUM(remaining_amount), 0) FROM loans WHERE person != 'taha smoke'")
            self.total_loans = self.cursor.fetchone()[0]
            self.loans_data["total"] = self.total_loans
        except sqlite3.Error as e:
            messagebox.showerror("خطأ في قاعدة البيانات", f"حدث خطأ أثناء حساب الإجمالي: {str(e)}")
            self.total_loans = 0

    def clear_search(self):
        """مسح نتائج البحث وعرض جميع البيانات"""
        self.refresh_data()
        try:
            # إغلاق أي نافذة بحث مفتوحة أولاً
            for widget in self.winfo_children():
                if isinstance(widget, Toplevel) and "البحث المتقدم" in widget.title():
                    widget.destroy()
                    break
            
            # عرض جميع البيانات
            self.display_loans_data()
            messagebox.showinfo("تم المسح", "تم عرض جميع السجلات")
            
        except Exception as e:
            print(f"Error in clear_search: {e}")
            # في حالة حدوث أي خطأ، نعرض جميع البيانات على أي حال
            self.display_loans_data()


    def perform_advanced_search(self, search_window=None):
        """تنفيذ البحث المتقدم"""
        try:
            # جمع معايير البحث
            query = self.search_query.get().strip() if self.search_query else ""
            min_amount_val = self.min_amount.get() if self.min_amount else ""
            max_amount_val = self.max_amount.get() if self.max_amount else ""
            
            min_amount = float(min_amount_val) if min_amount_val and min_amount_val.replace('.', '').isdigit() else None
            max_amount = float(max_amount_val) if max_amount_val and max_amount_val.replace('.', '').isdigit() else None
            
            item_type = self.item_type_var.get() if self.item_type_var and self.item_type_var.get() != "الكل" else None
            payment_status = self.payment_status.get() if self.payment_status else "الكل"
            
            # معالجة التواريخ
            date_from = None
            date_to = None
            if self.date_from and self.date_from.get():
                try:
                    date_from = datetime.strptime(self.date_from.get(), "%Y/%m/%d")
                except ValueError:
                    messagebox.showerror("خطأ", "صيغة تاريخ البداية غير صحيحة. استخدم YYYY/MM/DD")
                    return
            
            if self.date_to and self.date_to.get():
                try:
                    date_to = datetime.strptime(self.date_to.get(), "%Y/%m/%d")
                except ValueError:
                    messagebox.showerror("خطأ", "صيغة تاريخ النهاية غير صحيحة. استخدم YYYY/MM/DD")
                    return
            
            # تنفيذ البحث
            results = {}
            total_remaining = 0
            result_count = 0
            
            for date_str, people in self.loans_data.items():
                if date_str == "total":
                    continue
                
                # تصفية حسب التاريخ
                if date_from or date_to:
                    try:
                        loan_date = datetime.strptime(date_str, "%Y/%m/%d")
                        if date_from and loan_date < date_from:
                            continue
                        if date_to and loan_date > date_to:
                            continue
                    except ValueError:
                        continue
                
                filtered_people = {}
                for person, data in people.items():
                    # تصفية حسب حالة السداد
                    if payment_status != "الكل":
                        remaining = data.get("remaining_amount", 0)
                        paid = data.get("paid_amount", 0)
                        total = data.get("total", 0)
                        
                        if payment_status == "مسدد بالكامل" and remaining > 0:
                            continue
                        elif payment_status == "غير مسدد" and paid > 0:
                            continue
                        elif payment_status == "مسدد جزئياً" and (paid == 0 or remaining == 0):
                            continue
                    
                    # تصفية حسب المبلغ المتبقي
                    remaining_amount = data.get("remaining_amount", 0)
                    if min_amount is not None and remaining_amount < min_amount:
                        continue
                    if max_amount is not None and remaining_amount > max_amount:
                        continue
                    
                    # تصفية حسب نوع العنصر
                    if item_type:
                        has_item_type = False
                        for item_details in data.get("items", {}).values():
                            if item_details.get("item_type") == item_type:
                                has_item_type = True
                                break
                        if not has_item_type:
                            continue
                    
                    # تصفية حسب كلمة البحث
                    matches_query = False
                    if not query:  # إذا لم يتم إدخال كلمة بحث
                        matches_query = True
                    else:
                        # البحث في اسم العميل
                        if query.lower() in person.lower():
                            matches_query = True
                        
                        # البحث في أسماء العناصر وأنواعها
                        if not matches_query:
                            for item_name, item_details in data.get("items", {}).items():
                                if (query.lower() in item_name.lower() or 
                                    query.lower() in item_details.get("item_type", "").lower()):
                                    matches_query = True
                                    break
                    
                    if matches_query:
                        filtered_people[person] = data
                        # حساب المتبقي فقط إذا لم يكن taha smoke
                        if person.lower() != "taha smoke":
                            total_remaining += remaining_amount
                        result_count += 1
                
                if filtered_people:
                    results[date_str] = filtered_people
            
            results["total"] = total_remaining
            
            # عرض النتائج
            self.display_loans_data(results)
            
            # إغلاق نافذة البحث إذا كانت مفتوحة
            if search_window:
                search_window.destroy()
                    
            messagebox.showinfo("نتائج البحث", f"تم العثور على {result_count} سجل دين")
            
        except ValueError as e:
            messagebox.showerror("خطأ", "يرجى إدخال قيم صحيحة في الحقول الرقمية")
        except Exception as e:
            messagebox.showerror("خطأ", f"حدث خطأ أثناء البحث: {str(e)}")
    def open_advanced_search(self):
        """فتح نافذة البحث المتقدم"""
        self.refresh_data()
        search_window = Toplevel(self)
        search_window.title("البحث المتقدم في الديون")
        search_window.geometry("500x500")
        search_window.grab_set()
        self.refresh_data()
        
        # عنوان النافذة
        Label(search_window, text="البحث المتقدم في الديون", 
            font=('Arial', 18, 'bold')).pack(pady=20)
        
        # إطار حقول البحث
        search_frame = Frame(search_window)
        search_frame.pack(pady=10, padx=20, fill='x')
        
        # حقل البحث النصي
        Label(search_frame, text="كلمة البحث:", font=('Arial', 14)).grid(row=0, column=0, sticky='w', pady=10)
        self.search_query = Entry(search_frame, font=('Arial', 14))
        self.search_query.grid(row=0, column=1, sticky='ew', pady=10, padx=10)
        
        # حقل نطاق المبلغ
        Label(search_frame, text="نطاق المبلغ:", font=('Arial', 14)).grid(row=1, column=0, sticky='w', pady=10)
        
        amount_frame = Frame(search_frame)
        amount_frame.grid(row=1, column=1, sticky='ew', pady=10, padx=10)
        
        Label(amount_frame, text="من:", font=('Arial', 12)).pack(side='left')
        self.min_amount = Entry(amount_frame, font=('Arial', 12), width=10)
        self.min_amount.pack(side='left', padx=5)
        
        Label(amount_frame, text="إلى:", font=('Arial', 12)).pack(side='left', padx=(10,0))
        self.max_amount = Entry(amount_frame, font=('Arial', 12), width=10)
        self.max_amount.pack(side='left', padx=5)
        
        # حقل نوع العنصر
        Label(search_frame, text="نوع الصنف:", font=('Arial', 14)).grid(row=2, column=0, sticky='w', pady=10)
        self.item_type_var = StringVar()
        self.item_type_var.set("الكل")
        item_types = ["الكل"] + self.items_list
        OptionMenu(search_frame, self.item_type_var, *item_types).grid(row=2, column=1, sticky='w', pady=10, padx=10)
        
        # حقل التاريخ
        Label(search_frame, text="الفترة الزمنية:", font=('Arial', 14)).grid(row=3, column=0, sticky='w', pady=10)
        
        date_frame = Frame(search_frame)
        date_frame.grid(row=3, column=1, sticky='ew', pady=10, padx=10)
        
        Label(date_frame, text="من:", font=('Arial', 12)).pack(side='left')
        self.date_from = Entry(date_frame, font=('Arial', 12), width=12)
        self.date_from.pack(side='left', padx=5)
        
        Label(date_frame, text="إلى:", font=('Arial', 12)).pack(side='left', padx=(10,0))
        self.date_to = Entry(date_frame, font=('Arial', 12), width=12)
        self.date_to.pack(side='left', padx=5)
        
        # حقل حالة السداد
        Label(search_frame, text="حالة السداد:", font=('Arial', 14)).grid(row=4, column=0, sticky='w', pady=10)
        self.payment_status = StringVar()
        self.payment_status.set("الكل")
        status_options = ["الكل", "مسدد بالكامل", "غير مسدد", "مسدد جزئياً"]
        OptionMenu(search_frame, self.payment_status, *status_options).grid(row=4, column=1, sticky='w', pady=10, padx=10)
        
        # تكبير العمود الثاني
        search_frame.columnconfigure(1, weight=1)
        
        # توجيهات للمستخدم
        tips_frame = Frame(search_window)
        tips_frame.pack(pady=10, padx=20, fill='x')
        
        tips_text = "• اترك الحقل فارغاً لتجاهله\n• يمكن البحث بأي جزء من النص\n• استخدم التاريخ بصيغة YYYY/MM/DD"
        Label(tips_frame, text=tips_text, font=('Arial', 10), 
            justify='right', fg='#7f8c8d').pack(anchor='w')
        
        # إطار الأزرار
        buttons_frame = Frame(search_window)
        buttons_frame.pack(pady=20)
        
        Button(buttons_frame, text="بحث", font=('Arial', 14), 
            bg='#3498db', fg='white', command=lambda: self.perform_advanced_search(search_window)).pack(side='right', padx=10)
        
        Button(buttons_frame, text="إلغاء", font=('Arial', 14), 
            bg='#e74c3c', fg='white', command=search_window.destroy).pack(side='left', padx=10)
        
        # ربط زر Enter بالبحث
        self.search_query.bind('<Return>', lambda e: self.perform_advanced_search(search_window))


    def create_main_ui(self):
        # لوحة المعلومات الرئيسية
        dashboard = Frame(self, bg='#ecf0f1')
        dashboard.pack(fill='x', pady=10, padx=20)
        
        # بطاقة إجمالي الديون
        total_card = Frame(dashboard, bg='#2ecc71', relief='raised', bd=2)
        total_card.pack(side='right', padx=10, ipadx=20, ipady=10)
        
        self.total_label = Label(total_card, 
                            text=f'إجمالي الديون: {self.total_loans:,} دينار', 
                            font=('Arial', 18, 'bold'), 
                            bg='#2ecc71',
                            fg='white')
        self.total_label.pack(pady=5)
        
        # بطاقة عدد العملاء
        clients_card = Frame(dashboard, bg='#3498db', relief='raised', bd=2)
        clients_card.pack(side='right', padx=10, ipadx=20, ipady=10)
        
        client_count = len(self.get_unique_persons())
        
        self.costmer_number = Label(clients_card, 
            text=f'عدد العملاء: {client_count}', 
            font=('Arial', 18, 'bold'), 
            bg='#3498db',
            fg='white')
        self.costmer_number.pack(pady=5)
        
        # لوحة التصفية والبحث
        filter_panel = Frame(self, bg='#f5f7fa')
        filter_panel.pack(fill='x', pady=(0,10), padx=20)
        
        # أزرار البحث المتقدم ومسح البحث
        Button(filter_panel, text="🗑️ مسح البحث", font=('Arial', 14), 
            bg='#95a5a6', fg='white', command=self.clear_search).pack(side='left', padx=5)
        
        Button(filter_panel, text="🔍 بحث متقدم", font=('Arial', 14), 
            bg='#e67e22', fg='white', command=self.open_advanced_search).pack(side='left', padx=5)
        
        Label(filter_panel, text="تصفية البيانات:", font=('Arial', 14), bg='#f5f7fa').pack(side='right', padx=10)
        
        # تصفية حسب الاسم
        names = self.get_unique_persons()
        names.insert(0, "الكل")
        self.filter_name.set("الكل")
        
        OptionMenu(filter_panel, self.filter_name, *names).pack(side='right', padx=10)
        
        # تصفية حسب التاريخ
        Label(filter_panel, text="إلى:", font=('Arial', 14), bg='#f5f7fa').pack(side='right', padx=5)
        Entry(filter_panel, textvariable=self.filter_date_to, width=12, font=('Arial', 14)).pack(side='right', padx=5)
        
        Label(filter_panel, text="من:", font=('Arial', 14), bg='#f5f7fa').pack(side='right', padx=5)
        Entry(filter_panel, textvariable=self.filter_date_from, width=12, font=('Arial', 14)).pack(side='right', padx=5)
        
        Button(filter_panel, text="تطبيق التصفية", font=('Arial', 14), 
            bg='#16a085', fg='white', command=self.apply_filters).pack(side='right', padx=10)
        
        # زر إضافة دين جديد
        Button(filter_panel, text="+ إضافة دين جديد", font=('Arial', 14), 
            bg='#9b59b6', fg='white', command=self.add_new_loan).pack(side='left', padx=10)
        
        # منطقة عرض البيانات
        self.create_data_display_area()
    
    def add_new_loan(self):
        """فتح نافذة لإضافة دين جديد"""
        self.refresh_data()
        loan_window = Toplevel(self)
        loan_window.title("إضافة دين جديد")
        loan_window.geometry("600x500")
        loan_window.grab_set()
        
        # عنوان النافذة
        Label(loan_window, text="إضافة دين جديد", font=('Arial', 18, 'bold')).pack(pady=20)
        
        # إطار الحقول
        fields_frame = Frame(loan_window)
        fields_frame.pack(pady=10, padx=20, fill='x')
        
        # حقل التاريخ
        Label(fields_frame, text="التاريخ (YYYY/MM/DD):", font=('Arial', 14)).grid(row=0, column=0, padx=5, pady=10, sticky='w')
        date_entry = Entry(fields_frame, font=('Arial', 14))
        date_entry.grid(row=0, column=1, padx=5, pady=10, sticky='ew')
        date_entry.insert(0, datetime.now().strftime("%Y/%m/%d"))
        
        # حقل اسم العميل
        Label(fields_frame, text="اسم العميل:", font=('Arial', 14)).grid(row=1, column=0, padx=5, pady=10, sticky='w')
        name_entry = Entry(fields_frame, font=('Arial', 14))
        name_entry.grid(row=1, column=1, padx=5, pady=10, sticky='ew')
        
        # حقل نوع الصنف (قائمة منسدلة)
        Label(fields_frame, text="نوع الصنف:", font=('Arial', 14)).grid(row=2, column=0, padx=5, pady=10, sticky='w')
        item_type_var = StringVar()
        item_type_var.set(self.items_list[0])  # القيمة الافتراضية
        item_type_dropdown = OptionMenu(fields_frame, item_type_var, *self.items_list)
        item_type_dropdown.config(font=('Arial', 14), width=15)
        item_type_dropdown.grid(row=2, column=1, padx=5, pady=10, sticky='w')
        
        # حقل اسم العنصر المباع
        Label(fields_frame, text="اسم العنصر المباع:", font=('Arial', 14)).grid(row=3, column=0, padx=5, pady=10, sticky='w')
        item_name_entry = Entry(fields_frame, font=('Arial', 14))
        item_name_entry.grid(row=3, column=1, padx=5, pady=10, sticky='ew')
        
        # حقل الكمية
        Label(fields_frame, text="الكمية:", font=('Arial', 14)).grid(row=4, column=0, padx=5, pady=10, sticky='w')
        quantity_entry = Entry(fields_frame, font=('Arial', 14))
        quantity_entry.grid(row=4, column=1, padx=5, pady=10, sticky='ew')
        quantity_entry.insert(0, "1")
        
        # حقل سعر الوحدة
        Label(fields_frame, text="سعر الوحدة:", font=('Arial', 14)).grid(row=5, column=0, padx=5, pady=10, sticky='w')
        price_entry = Entry(fields_frame, font=('Arial', 14))
        price_entry.grid(row=5, column=1, padx=5, pady=10, sticky='ew')
        
        # إطار الأزرار
        buttons_frame = Frame(loan_window)
        buttons_frame.pack(pady=20)
        
        Button(buttons_frame, text="حفظ", font=('Arial', 14), 
              bg='#27ae60', fg='white', command=lambda: self.save_new_loan(
                  date_entry.get(), name_entry.get(), item_type_var.get(), item_name_entry.get(),
                  quantity_entry.get(), price_entry.get(), loan_window
              )).pack(side='right', padx=10)
        
        Button(buttons_frame, text="إلغاء", font=('Arial', 14), 
              bg='#e74c3c', fg='white', command=loan_window.destroy).pack(side='left', padx=10)
    
    def create_data_display_area(self):
        container = Frame(self, bg='#f5f7fa')
        container.pack(fill='both', expand=True, padx=20, pady=(0,20))
        
        self.canvas = Canvas(container, bg='#f5f7fa', highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = Frame(self.canvas, bg='#f5f7fa')
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(
                scrollregion=self.canvas.bbox("all")
            )
        )
        
        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw", width=self.winfo_screenwidth()-40)
        self.canvas.configure(yscrollcommand=scrollbar.set)
        
        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        self.display_loans_data()
    
    def display_loans_data(self, filtered_data=None):
        # مسح المحتوى القديم
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        
        # إضافة عنوان يظهر عدد النتائج
        if filtered_data and filtered_data != self.loans_data:
            result_count = sum(len(people) for date, people in filtered_data.items() if date != "total")
            title_text = f"نتائج البحث ({result_count} نتيجة)"
            title_color = '#e67e22'
        else:
            title_text = "جميع الديون"
            title_color = '#2c3e50'
        
        title_label = Label(self.scrollable_frame, text=title_text, 
                        font=('Arial', 20, 'bold'), bg='#f5f7fa', fg=title_color)
        title_label.pack(pady=10)
        
        data_to_display = filtered_data if filtered_data else self.loans_data
        
        if len(data_to_display) <= 1:
            Label(self.scrollable_frame, 
                text="لا توجد سجلات ديون متاحة", 
                font=('Arial', 24), 
                bg='#f5f7fa').pack(pady=100)
            return
        # مسح المحتوى القديم
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        
        data_to_display = filtered_data if filtered_data else self.loans_data
        
        if len(data_to_display) <= 1:
            Label(self.scrollable_frame, 
                 text="لا توجد سجلات ديون متاحة", 
                 font=('Arial', 24), 
                 bg='#f5f7fa').pack(pady=100)
            return
        
        sorted_dates = sorted(
            [d for d in data_to_display.keys() if d != "total"], 
            key=lambda x: datetime.strptime(x, "%Y/%m/%d"), 
            reverse=True
        )
        
        for date in sorted_dates:
            date_frame = Frame(self.scrollable_frame, bg='#bdc3c7', relief='raised', borderwidth=1)
            date_frame.pack(fill='x', pady=10, padx=0)
            
            Label(date_frame, 
                 text=f"📅 {date}", 
                 font=('Arial', 20, 'bold'), 
                 bg='#bdc3c7').pack(pady=10, padx=20, anchor='w')
            
            for person, data in data_to_display[date].items():
                items = data["items"]
                total = data["total"]
                paid_amount = data.get("paid_amount", 0)
                remaining_amount = data.get("remaining_amount", total)
                
                person_frame = Frame(self.scrollable_frame, bg='#ffffff', relief='groove', borderwidth=1)
                person_frame.pack(fill='x', pady=5, padx=0)
                
                # رأس بطاقة العميل
                person_header = Frame(person_frame, bg='#e74c3c')
                person_header.pack(fill='x')
                
                Label(person_header, 
                     text=f"👤 {person}", 
                     font=('Arial', 18, 'bold'), 
                     bg='#e74c3c', 
                     fg='white').pack(side='right', padx=20, pady=10)
                
                # معلومات الاتصال إذا كانت متاحة
                if person in self.contacts_data:
                    contact_info = self.contacts_data[person]
                    phone = contact_info.get('phone', '')
                    if phone:
                        btn_phone = Button(person_header, 
                                         text=f"📞 {phone}", 
                                         font=('Arial', 14), 
                                         bg='#e74c3c', 
                                         fg='white', 
                                         bd=0,
                                         command=lambda p=phone: self.call_number(p))
                        btn_phone.pack(side='right', padx=10)
                
                # تفاصيل العناصر
                items_frame = Frame(person_frame, bg='#ffffff')
                items_frame.pack(fill='x', padx=30, pady=10)
                
                # إنشاء جدول للعناصر
                columns = ('item_type', 'item_name', 'quantity', 'unit_price', 'item_total')
                tree = ttk.Treeview(items_frame, columns=columns, show='headings', height=len(items))
                
                tree.heading('item_type', text='نوع الصنف')
                tree.heading('item_name', text='اسم العنصر')
                tree.heading('quantity', text='الكمية')
                tree.heading('unit_price', text='سعر الوحدة')
                tree.heading('item_total', text='المجموع')
                
                tree.column('item_type', width=150, anchor='center')
                tree.column('item_name', width=200, anchor='center')
                tree.column('quantity', width=100, anchor='center')
                tree.column('unit_price', width=150, anchor='center')
                tree.column('item_total', width=150, anchor='center')
                
                for item_name, details in items.items():
                    item_type = details["item_type"]
                    quantity = details["quantity"]
                    unit_price = details["unit_price"]
                    item_total = quantity * unit_price
                    
                    tree.insert('', 'end', values=(
                        item_type,
                        item_name,
                        quantity,
                        f"{unit_price:,}",
                        f"{item_total:,}"
                    ))
                
                tree.pack(fill='x')
                
                # معلومات المدفوعات والمتبقي
                payment_info_frame = Frame(person_frame, bg='#f0f0f0')
                payment_info_frame.pack(fill='x', padx=30, pady=(10, 5))
                
                Label(payment_info_frame, 
                     text=f"المبلغ الإجمالي: {total:,} دينار", 
                     font=('Arial', 14, 'bold'), 
                     bg='#f0f0f0').pack(side='right', padx=10)
                
                Label(payment_info_frame, 
                     text=f"المبلغ المدفوع: {paid_amount:,} دينار", 
                     font=('Arial', 14), 
                     bg='#f0f0f0').pack(side='right', padx=10)
                
                Label(payment_info_frame, 
                     text=f"المبلغ المتبقي: {remaining_amount:,} دينار", 
                     font=('Arial', 14, 'bold'), 
                     fg='#e74c3c' if remaining_amount > 0 else '#27ae60',
                     bg='#f0f0f0').pack(side='right', padx=10)
                
                # المجموع والتحكم
                total_frame = Frame(person_frame, bg='#f9f9f9')
                total_frame.pack(fill='x', pady=(0,10))
                
                Button(total_frame, 
                      text="تسديد", 
                      font=('Arial', 14), 
                      bg='#27ae60', 
                      fg='white',
                      command=lambda d=date, p=person, ramnt=remaining_amount: self.make_payment(d, p, ramnt)).pack(side='left', padx=10)
                
                Button(total_frame, 
                      text="سجل الدفع", 
                      font=('Arial', 14), 
                      bg='#3498db', 
                      fg='white',
                      command=lambda d=date, p=person: self.show_payment_history(d, p)).pack(side='left', padx=10)
                
                Button(total_frame, 
                      text="تعديل", 
                      font=('Arial', 14), 
                      bg='#f39c12', 
                      fg='white',
                      command=lambda d=date, p=person: self.edit_loan(d, p)).pack(side='left', padx=10)
                
                Button(total_frame, 
                      text="حذف", 
                      font=('Arial', 14), 
                      bg='#e74c3c', 
                      fg='white',
                      command=lambda d=date, p=person: self.delete_loan(d, p)).pack(side='left', padx=10)
    
    def make_payment(self, date, person, remaining_amount):
        """فتح نافذة لتسديد دفعة"""
        payment_window = Toplevel(self)
        payment_window.title(f"تسديد دفعة - {person}")
        payment_window.geometry("400x500")
        payment_window.grab_set()
        
        # عنوان النافذة
        Label(payment_window, 
             text=f"تسديد دفعة للعميل {person}", 
             font=('Arial', 16, 'bold')).pack(pady=20)
        
        # إطار معلومات الدين
        info_frame = Frame(payment_window)
        info_frame.pack(pady=10, padx=20, fill='x')
        
        Label(info_frame, text=f"تاريخ الدين: {date}", font=('Arial', 14)).pack(anchor='w')
        Label(info_frame, text=f"المبلغ المتبقي: {remaining_amount:,} دينار", font=('Arial', 14, 'bold')).pack(anchor='w')
        
        # إطار إدخال المبلغ
        amount_frame = Frame(payment_window)
        amount_frame.pack(pady=20, padx=20, fill='x')
        
        Label(amount_frame, text="المبلغ المدفوع:", font=('Arial', 14)).pack(anchor='w')
        
        amount_var = StringVar()
        amount_entry = Entry(amount_frame, textvariable=amount_var, font=('Arial', 14), width=15)
        amount_entry.pack(pady=10, fill='x')
        
        # إطار الأزرار
        buttons_frame = Frame(payment_window)
        buttons_frame.pack(pady=20)
        
        Button(buttons_frame, text="تسديد الدفعة", font=('Arial', 14), 
              bg='#27ae60', fg='white', command=lambda: self.process_payment(date, person, amount_var.get(), payment_window)).pack(side='right', padx=10)
        
        Button(buttons_frame, text="إلغاء", font=('Arial', 14), 
              bg='#e74c3c', fg='white', command=payment_window.destroy).pack(side='left', padx=10)
    
    def process_payment(self, date, person, amount, window):
        """معالجة الدفعة"""
        if not amount or not amount.replace('.', '').isdigit():
            messagebox.showerror("خطأ", "يرجى إدخال مبلغ صحيح")
            return
        
        success, result = self.add_payment(date, person, amount)
        
        if success:
            messagebox.showinfo("تم التسديد", f"تم تسديد {amount} دينار بنجاح")
            window.destroy()
            self.refresh_data()
        else:
            messagebox.showerror("خطأ", result)
    
    def show_payment_history(self, date, person):
        """عرض سجل الدفع للدين"""
        history_window = Toplevel(self)
        history_window.title(f"سجل الدفع - {person}")
        history_window.geometry("600x400")
        history_window.grab_set()
        
        # عنوان النافذة
        Label(history_window, 
             text=f"سجل الدفع للعميل {person} - تاريخ الدين: {date}", 
             font=('Arial', 16, 'bold')).pack(pady=20)
        
        # إنشاء جدول لعرض سجل الدفع
        columns = ('payment_date', 'amount', 'remaining_balance')
        tree = ttk.Treeview(history_window, columns=columns, show='headings', height=15)
        
        tree.heading('payment_date', text='تاريخ الدفع')
        tree.heading('amount', text='المبلغ المدفوع')
        tree.heading('remaining_balance', text='المتبقي بعد الدفع')
        
        tree.column('payment_date', width=200, anchor='center')
        tree.column('amount', width=150, anchor='center')
        tree.column('remaining_balance', width=150, anchor='center')
        
        # جلب سجل الدفع وعرضه
        payment_history = self.get_payment_history(date, person)
        
        if not payment_history:
            Label(history_window, text="لا توجد مدفوعات مسجلة", font=('Arial', 14)).pack(pady=50)
        else:
            for payment in payment_history:
                payment_date, amount, remaining_balance = payment
                tree.insert('', 'end', values=(
                    payment_date,
                    f"{amount:,} دينار",
                    f"{remaining_balance:,} دينار"
                ))
            
            tree.pack(fill='both', expand=True, padx=20, pady=10)
        
        Button(history_window, text="إغلاق", font=('Arial', 14), 
              command=history_window.destroy).pack(pady=10)
    
    def apply_filters(self):
        """تطبيق التصفية الأساسية (للتوافق مع النظام القديم)"""
        self.refresh_data()
        # إذا كان هناك بحث متقدم active، نعطيه الأولوية
        if (hasattr(self, 'search_query') and self.search_query and self.search_query.get().strip()):
            self.perform_advanced_search()
            return
        
        # الكود الأصلي للتصفية الأساسية
        filtered_data = {}
        total = 0
        
        for date, people in self.loans_data.items():
            if date == "total":
                continue
        filtered_data = {}
        total = 0
        
        for date, people in self.loans_data.items():
            if date == "total":
                continue
            
            # تصفية حسب التاريخ
            if self.filter_date_from.get() or self.filter_date_to.get():
                try:
                    loan_date = datetime.strptime(date, "%Y/%m/%d")
                    date_from = datetime.strptime(self.filter_date_from.get(), "%Y/%m/%d") if self.filter_date_from.get() else None
                    date_to = datetime.strptime(self.filter_date_to.get(), "%Y/%m/%d") if self.filter_date_to.get() else None
                    
                    if date_from and loan_date < date_from:
                        continue
                    if date_to and loan_date > date_to:
                        continue
                except ValueError:
                    messagebox.showerror("خطأ", "صيغة التاريخ غير صحيحة. استخدم YYYY/MM/DD")
                    return
            
            filtered_people = {}
            for person, data in people.items():
                # تصفية حسب الاسم
                if self.filter_name.get() != "الكل" and person != self.filter_name.get():
                    continue
                
                filtered_people[person] = data
                # حساب المتبقي فقط إذا لم يكن taha smoke
                if person.lower() != "taha smoke":
                    total += data.get("remaining_amount", 0)
            
            if filtered_people:
                filtered_data[date] = filtered_people
        
        filtered_data["total"] = total
        self.display_loans_data(filtered_data)
    
    def save_new_loan(self, date, name, item_type, item_name, quantity, unit_price, window):
        try:
            # تحقق من صحة البيانات
            datetime.strptime(date, "%Y/%m/%d")
            quantity = float(quantity)
            unit_price = float(unit_price)
            
            if not item_name.strip():
                raise ValueError("يرجى إدخال اسم العنصر المباع")
            
            # حفظ في قاعدة البيانات
            if self.save_loan(date, name, item_type, item_name, quantity, unit_price):
                # حفظ البيانات وتحديث العرض
                self.refresh_data()
                window.destroy()
                self.refresh_data()
                messagebox.showinfo("تم الحفظ", "تمت إضافة الدين بنجاح")
        except ValueError as e:
            messagebox.showerror("خطأ", f"الرجاء إدخال بيانات صحيحة: {str(e)}")
        self.refresh_data()
    def edit_loan(self, date, person):
        edit_window = Toplevel(self)
        edit_window.title(f"تعديل دين {person}")
        edit_window.geometry("1000x700")
        edit_window.grab_set()
        
        # محتوى نافذة التعديل
        Label(edit_window, 
            text=f"تعديل دين {person} بتاريخ {date}", 
            font=('Arial', 20, 'bold')).pack(pady=20)
        
        # عرض بيانات الدين الحالية للتحرير
        loan_data = self.loans_data[date][person]
        
        # إطار الحقول الأساسية
        info_frame = Frame(edit_window)
        info_frame.pack(pady=10, padx=20, fill='x')
        
        # حقل التاريخ
        Label(info_frame, text="التاريخ:", font=('Arial', 14)).grid(row=0, column=1, padx=5, sticky='e')
        date_entry = Entry(info_frame, font=('Arial', 14))
        date_entry.grid(row=0, column=0, padx=5, sticky='w')
        date_entry.insert(0, date)
        
        # حقل اسم العميل
        Label(info_frame, text="اسم العميل:", font=('Arial', 14)).grid(row=1, column=1, padx=5, sticky='e')
        name_entry = Entry(info_frame, font=('Arial', 14))
        name_entry.grid(row=1, column=0, padx=5, sticky='w')
        name_entry.insert(0, person)
        
        # إطار العناصر
        items_frame = Frame(edit_window)
        items_frame.pack(pady=10, padx=20, fill='both', expand=True)
        
        # شريط التمرير للعناصر
        canvas = Canvas(items_frame, height=300)
        scrollbar = ttk.Scrollbar(items_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(
                scrollregion=canvas.bbox("all")
            )
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # عناوين الأعمدة
        headers_frame = Frame(scrollable_frame)
        headers_frame.pack(fill='x', pady=5)
        
        Label(headers_frame, text="نوع الصنف", font=('Arial', 14, 'bold'), width=15, anchor='w').pack(side='left')
        Label(headers_frame, text="اسم العنصر", font=('Arial', 14, 'bold'), width=20, anchor='w').pack(side='left')
        Label(headers_frame, text="الكمية", font=('Arial', 14, 'bold'), width=10).pack(side='left')
        Label(headers_frame, text="سعر الوحدة", font=('Arial', 14, 'bold'), width=15).pack(side='left')
        Label(headers_frame, text="المجموع", font=('Arial', 14, 'bold'), width=15).pack(side='left')
        Label(headers_frame, text="إجراءات", font=('Arial', 14, 'bold'), width=10).pack(side='left')
        
        # قائمة لحفظ كائنات حقول الإدخال
        self.edit_items_entries = []
        
        # عرض العناصر الحالية للتحرير
        for item_name, details in loan_data["items"].items():
            self.add_edit_item_row(scrollable_frame, details["item_type"], item_name, details["quantity"], details["unit_price"])
        
        # إطار الأزرار
        buttons_frame = Frame(edit_window)
        buttons_frame.pack(pady=20)
        
        # زر إضافة عنصر جديد
        Button(buttons_frame, text="+ إضافة عنصر جديد", font=('Arial', 14), 
            bg='#3498db', fg='white', command=lambda: self.add_edit_item_row(scrollable_frame)).pack(side='right', padx=10)
        
        # زر حفظ التعديلات
        Button(buttons_frame, text="حفظ التعديلات", font=('Arial', 16), 
            bg='#27ae60', fg='white', command=lambda: self.save_edited_loan(
                date, person, 
                date_entry.get(), 
                name_entry.get(),
                self.edit_items_entries
            )).pack(side='right', padx=10)
        
        # زر الإلغاء
        Button(buttons_frame, text="إلغاء", font=('Arial', 16), 
            bg='#e74c3c', fg='white', command=edit_window.destroy).pack(side='left', padx=10)
    
    def add_edit_item_row(self, parent_frame, item_type="", item_name="", quantity=1, unit_price=0):
        item_frame = Frame(parent_frame)
        item_frame.pack(fill='x', pady=5)
        
        # حقل نوع الصنف (قائمة منسدلة)
        item_type_var = StringVar()
        item_type_var.set(item_type if item_type else self.items_list[0])
        item_type_dropdown = OptionMenu(item_frame, item_type_var, *self.items_list)
        item_type_dropdown.config(font=('Arial', 12), width=12)
        item_type_dropdown.pack(side='left', padx=5)
        
        # حقل اسم العنصر المباع
        item_name_entry = Entry(item_frame, font=('Arial', 12), width=20)
        item_name_entry.insert(0, item_name)
        item_name_entry.pack(side='left', padx=5)
        
        # حقل الكمية
        quantity_entry = Entry(item_frame, font=('Arial', 12), width=8)
        quantity_entry.insert(0, str(quantity))
        quantity_entry.pack(side='left', padx=5)
        
        # حقل سعر الوحدة
        price_entry = Entry(item_frame, font=('Arial', 12), width=12)
        price_entry.insert(0, str(unit_price))
        price_entry.pack(side='left', padx=5)
        
        # حساب المجموع التلقائي
        total_label = Label(item_frame, text=f"{float(quantity) * float(unit_price):,}", font=('Arial', 12), width=12)
        total_label.pack(side='left', padx=5)
        
        # زر حذف العنصر
        Button(item_frame, text="حذف", font=('Arial', 10), 
            bg='#e74c3c', fg='white', command=lambda: item_frame.destroy()).pack(side='left', padx=5)
        
        # إضافة وظيفة لحساب المجموع عند تغيير القيم
        def calculate_total(event):
            try:
                qty = float(quantity_entry.get())
                price = float(price_entry.get())
                total_label.config(text=f"{qty * price:,}")
            except ValueError:
                pass
        
        quantity_entry.bind("<KeyRelease>", calculate_total)
        price_entry.bind("<KeyRelease>", calculate_total)
        
        # حفظ المرجع إلى حقول الإدخال
        self.edit_items_entries.append({
            'frame': item_frame,
            'item_type_var': item_type_var,
            'item_name': item_name_entry,
            'quantity': quantity_entry,
            'price': price_entry,
            'total': total_label
        })

    def save_edited_loan(self, old_date, old_person, new_date, new_person, items_entries):
        try:
            # التحقق من صحة التاريخ
            datetime.strptime(new_date, "%Y/%m/%d")
            
            if not new_person.strip():
                raise ValueError("اسم العميل مطلوب")
                
            # جمع بيانات العناصر المعدلة
            new_items = {}
            
            for entry in items_entries:
                item_type = entry['item_type_var'].get()
                item_name = entry['item_name'].get()
                
                if not item_name.strip():
                    continue  # تخطي العناصر الفارغة
                    
                try:
                    quantity = float(entry['quantity'].get())
                    unit_price = float(entry['price'].get())
                except ValueError:
                    raise ValueError("الكمية وسعر الوحدة يجب أن يكونا أرقامًا صحيحة")
                    
                new_items[item_name] = {
                    "item_type": item_type,
                    "quantity": quantity,
                    "unit_price": unit_price
                }
            
            if not new_items:
                raise ValueError("يجب إدخال عنصر واحد على الأقل")
            
            # تحديث البيانات في قاعدة البيانات
            if self.update_loan(old_date, old_person, new_date, new_person, new_items):
                # إعادة حساب الإجمالي الكلي
                self.calculate_total()
                
                # حفظ البيانات وتحديث العرض
                self.refresh_data()
                
                # إغلاق نافذة التعديل
                for widget in self.winfo_children():
                    if isinstance(widget, Toplevel):
                        widget.destroy()
                
                messagebox.showinfo("تم التعديل", "تم تعديل الدين بنجاح")
            
        except ValueError as e:
            messagebox.showerror("خطأ في المدخلات", str(e))
        except Exception as e:
            messagebox.showerror("خطأ", f"حدث خطأ أثناء حفظ التعديلات: {str(e)}")
    
    def delete_loan(self, date, person):
        if messagebox.askyesno("حذف دين", f"هل تريد حذف دين {person} بتاريخ {date}؟"):
            # حذف الدين من قاعدة البيانات
            if self.delete_loan_record(date, person):
                # إعادة حساب الإجمالي
                self.calculate_total()
                
                # حفظ البيانات وتحديث العرض
                self.refresh_data()
                messagebox.showinfo("تم الحذف", "تم حذف الدين بنجاح")
    
    def call_number(self, phone):
        # يمكن تطوير هذه الوظيفة للاتصال بالرقم
        webbrowser.open(f"tel:{phone}")
    
    def refresh_data(self):
        self.load_data()
        self.total_label.config(text=f'إجمالي الديون: {self.total_loans:,} دينار')
        self.costmer_number.config(text=f'عدد العملاء: {len(self.get_unique_persons())}')
        self.display_loans_data()


class ProfessionalLogin(Tk):
    def __init__(self):
        super().__init__()
        self.create_styles()
        self.load_assets()
        self.setup_ui()
        self.connect()
        self.setup_window()
    
    def connect(self):
        connect = sqlite3.connect('config/data.db', check_same_thread=False)
        cursor = connect.cursor()
        cursor.execute('CREATE TABLE IF NOT EXISTS users (username TEXT PRIMARY KEY, password TEXT, role TEXT)')
        cursor.execute('REPLACE INTO users VALUES(?,?,?)',('mohammed', 'c13367945d5d4c91047b3b50234aa7ab', 'admin'))
        cursor.execute('REPLACE INTO users VALUES(?,?,?)',('abrahim', '75d2af3b6498a479f3dc9fe1d20f56c0', 'admin'))
        cursor.execute('REPLACE INTO users VALUES(?,?,?)',('taha', '1144d23ce9c57fba499d0cdb024a4b6a', 'admin'))
        cursor.execute('REPLACE INTO users VALUES(?,?,?)',('ammer', '81dc9bdb52d04dc20036dbd8313ed055', 'cashier'))
        connect.commit()
        cursor.close()
        
    def setup_window(self):
        self.iconbitmap('assest/smoke_taha.ico')
        self.title('Diamond')
        self.state('zoomed')
        self.resizable(False, False)
        self.configure(bg='#f0f2f5')
        self.center_window()
        self.mainloop()
        
    def center_window(self):
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'+{x}+{y}')
    
    def create_styles(self):
        self.style = ttk.Style()
        
        # تخصيص الأنماط
        self.style.configure('TFrame', background='#ffffff')
        self.style.configure('TLabel', background='#ffffff', font=('Arial', 12))
        self.style.configure('Header.TLabel', font=('Arial', 24, 'bold'), foreground='#2c3e50')
        
        # تحسين أزرار تسجيل الدخول
        self.style.configure('Login.TButton', 
                           font=('Arial', 14, 'bold'),
                           background='#4285F4',  # أزرق غوغل
                           foreground='black',    # نص أبيض لتحسين التباين
                           padding=15,            # زيادة الحشوة
                           borderwidth=0,         # إزالة الحدود
                           focusthickness=0,      # إزالة حدود التركيز
                           focuscolor='none')     # إزالة لون التركيز
        self.style.map('Login.TButton',
                      background=[('active', '#3367D6'), ('pressed', '#2A56C6')],
                      foreground=[('active', 'black'), ('pressed', 'black')])
        
        # تحسين أزرار الاتصال بالمطور
        self.style.configure('Contact.TButton', 
                           font=('Arial', 12),    # زيادة حجم الخط
                           background='#34A853',  # أخضر غوغل
                           foreground='black',    # نص أبيض لتحسين التباين
                           padding=10,           # زيادة الحشوة
                           borderwidth=0,
                           focusthickness=0,
                           focuscolor='none')
        self.style.map('Contact.TButton',
                      background=[('active', '#2D8E49'), ('pressed', '#268041')],
                      foreground=[('active', 'white'), ('pressed', 'white')])
    
    def load_assets(self):
        try:
            self.bg_image = Image.open("assest/login.png") if os.path.exists("assest/login.png") else None
            if self.bg_image:
                self.bg_image = ImageTk.PhotoImage(self.bg_image.resize((400, 400), Image.Resampling.LANCZOS))
        except:
            self.bg_image = None
    
    def setup_ui(self):
        Label(self,text='This program was developed by Mohammed Hamza.', bg='black', fg='white').pack(side='bottom', fill='x')

        # الإطار الرئيسي
        self.main_frame = ttk.Frame(self)
        self.main_frame.pack(fill=BOTH, expand=True)
        
        # الجانب الأيسر (الصورة)
        self.left_frame = ttk.Frame(self.main_frame, width=500)
        self.left_frame.pack(side=LEFT, fill=BOTH)
        
        if self.bg_image:
            self.bg_label = ttk.Label(self.left_frame, image=self.bg_image)
            self.bg_label.pack(fill=BOTH, expand=True)
        else:
            ttk.Label(self.left_frame, text="نظام المطعم الذكي", 
                     style='Header.TLabel', background='#2c3e50', 
                     foreground='white').pack(expand=True, fill=BOTH)
        
        # الجانب الأيمن (النموذج)
        self.right_frame = ttk.Frame(self.main_frame)
        self.right_frame.pack(side=RIGHT, fill=BOTH, expand=True, padx=50)
        
        # عنوان النموذج
        ttk.Label(self.right_frame, text="تسجيل الدخول", 
                 style='Header.TLabel').pack(pady=(50, 30))
        
        # حقل اسم المستخدم
        self.username_frame = ttk.Frame(self.right_frame)
        self.username_frame.pack(fill=X, pady=10)
        
        ttk.Label(self.username_frame, text="اسم المستخدم:").pack(side=TOP, anchor='w')
        self.username_entry = ttk.Entry(self.username_frame, font=('Arial', 12))
        self.username_entry.pack(fill=X, ipady=8, pady=5)
        self.username_entry.bind('<Return>',lambda event: self.password_entry.focus())
        # حقل كلمة المرور
        self.password_frame = ttk.Frame(self.right_frame)
        self.password_frame.pack(fill=X, pady=10)
        
        ttk.Label(self.password_frame, text="كلمة المرور:").pack(side=TOP, anchor='w')
        self.password_entry = ttk.Entry(self.password_frame, show="•", font=('Arial', 12))
        self.password_entry.pack(fill=X, ipady=8, pady=5)
        
        # زر تسجيل الدخول
        self.login_button = ttk.Button(
            self.right_frame, 
            text="تسجيل الدخول", 
            style='Login.TButton', 
            command=self.authenticate
        )
        self.login_button.pack(fill=X, pady=(30, 15))  # زيادة المسافة
        
        # زر الاتصال بالمطور
        self.contact_button = ttk.Button(
            self.right_frame,
            text="الاتصال بالمطور",
            style='Contact.TButton',
            command=self.contact_developer
        )
        self.contact_button.pack(fill=X, pady=(0, 30))  # زيادة المسافة
        
        # ربط زر Enter بتسجيل الدخول
        self.password_entry.bind('<Return>',self.to_authenticate)
    
    # تشغيل دالة تسجيل الدخول في حالة قام المستخدم بالغلط على زر Enter في الكيبورد وحقل اسم المستخدم وكلمة المرور يوجد بها حروف واذا كان المستخدم المستخدم او كلمة المرور لا تحتوي على حروف سوف يضهر له اشعار خطأ ينبه بأنه يحتاج الى ادخال المعلومات في الحقول
    def to_authenticate(self,event):
        if event.keysym == 'Return' and len(self.username_entry.get()) > 0 and len(self.password_entry.get()) > 0:
            self.authenticate()
        elif event.keysym == 'Return' and len(self.username_entry.get()) <= 0 or len(self.password_entry.get()) <= 0:
            messagebox.showerror("خطأ", "يرجى إدخال اسم المستخدم وكلمة المرور")

    def authenticate(self):
        username = self.username_entry.get()  # استخدام الحقل الحقيقي الآن
        password = self.password_entry.get()  # استخدام الحقل الحقيقي الآن
        
        if not username or not password:
            messagebox.showerror("خطأ", "يرجى إدخال اسم المستخدم وكلمة المرور")
            return
        
        try:
            # الاتصال بقاعدة البيانات
            db_path = os.path.join('config', 'data.db')
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            # البحث عن المستخدم في قاعدة البيانات
            cursor.execute("SELECT username, password, role FROM users WHERE username = ?", (username,))
            user_data = cursor.fetchone()
            
            conn.close()
            
            if not user_data:
                messagebox.showerror("فشل تسجيل الدخول", "اسم المستخدم غير صحيح")
                return
            
            # التحقق من كلمة المرور
            if md5(password.encode()).hexdigest() == user_data[1]:
                self.destroy()
                # print('Login success')
                App(role=user_data[2])  # تمرير دور المستخدم
            else:
                messagebox.showerror("خطأ", "بيانات الدخول غير صحيحة")
                
        except sqlite3.Error as e:
            messagebox.showerror("خطأ في قاعدة البيانات", f"حدث خطأ في الاتصال بقاعدة البيانات: {str(e)}")
        except Exception as e:
            messagebox.showerror("خطأ", f"حدث خطأ غير متوقع: {str(e)}")

    def contact_developer(self):
        try:
            webbrowser.open("https://t.me/lw_w7")
        except:
            messagebox.showinfo("الاتصال بالمطور", "حساب تليكرام: @lw_w7")


class ExcelCreatorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Diamond")
        self.root.geometry("900x650")
        self.items = []  # قائمة لتخزين العناصر المضافة
        self.unit_type_var = StringVar()
        
        # الاتصال بقاعدة البيانات لتحميل قائمة المنتجات
        self.connect = sqlite3.connect('config/data.db', check_same_thread=False)
        self.cursor = self.connect.cursor()
        
        self.price = StringVar()
        self.name = ''
        
        # تحميل بيانات المنتجات من قاعدة البيانات
        self.products_data = self.cursor.execute('SELECT code, sale_price, name, unit_type FROM products').fetchall()
        
        # إنشاء واجهة المستخدم
        self.create_widgets()
        self.root.iconbitmap('assest/smoke_taha.ico')

    def on_change(self, *args):
        """عند تغيير كود المنتج"""
        code = self.price.get().strip()
        if code:
            for product in self.products_data:
                if product[0] == code:
                    self.price_per_unit.delete(0, 'end')
                    self.price_per_unit.insert(0, product[1])  # سعر البيع
                    self.name = product[2]  # اسم المنتج
                    self.unit_type_var.set(product[3])
                    self.unit_type_combo.set(product[3])
                    self.item_name.delete(0, 'end')
                    self.item_name.insert(0, self.name)  # تعبئة اسم المنتج تلقائياً
                    self.quantity.focus()  # نقل التركيز إلى حقل الكمية
                    break
            else:
                # إذا لم يتم العثور على الكود
                self.name = ""
                self.price_per_unit.delete(0, 'end')

    def create_widgets(self):
        # إطار العنوان الرئيسي
        header_frame = Frame(self.root, bg="#2c3e50", height=80)
        header_frame.pack(fill="x", pady=(0, 10))
        header_frame.pack_propagate(False)
        
        # العنوان
        title_label = Label(header_frame, text="نظام إدارة المبيعات وتصدير التقارير", 
                              font=("Arial", 18, "bold"), fg="white", bg="#2c3e50")
        title_label.pack(pady=20)
        
        # إطار الإدخال الرئيسي
        main_frame = Frame(self.root)
        main_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # إطار الإدخال
        input_frame = LabelFrame(main_frame, text="إدخال بيانات المنتج", font=("Arial", 12, "bold"), padx=10, pady=10)
        input_frame.pack(fill="x", pady=(0, 10))
        
        # حقول الإدخال
        Label(input_frame, text="كود المنتج:", font=("Arial", 10)).grid(row=0, column=0, padx=5, pady=8, sticky="e")
        self.item_code = Entry(input_frame, width=30, textvariable=self.price, font=("Arial", 10))
        self.item_code.grid(row=0, column=1, padx=5, pady=8)
        self.price.trace_add('write', self.on_change)
        
        Label(input_frame, text="اسم العنصر:", font=("Arial", 10)).grid(row=0, column=2, padx=5, pady=8, sticky="e")
        self.item_name = Entry(input_frame, width=30, font=("Arial", 10))
        self.item_name.grid(row=0, column=3, padx=5, pady=8)
        
        Label(input_frame, text="العدد:", font=("Arial", 10)).grid(row=1, column=0, padx=5, pady=8, sticky="e")
        self.quantity = Entry(input_frame, width=30, font=("Arial", 10))
        self.quantity.grid(row=1, column=1, padx=5, pady=8)
        
        # ربط حدث الضغط على Enter في حقل الكمية
        self.quantity.bind('<Return>', lambda e: self.add_item())
        
        # قائمة منسدلة لأنواع المواد
        Label(input_frame, text="نوع المادة:", font=("Arial", 10)).grid(row=1, column=2, padx=5, pady=8, sticky="e")
        self.unit_type_combo = ttk.Combobox(input_frame, textvariable=self.unit_type_var, 
                                           values=["تكه", "كيلو", "باكيت", "اراكيل", "اكسوارات"],
                                           state="readonly", font=('Arial', 10), width=15)
        self.unit_type_combo.grid(row=1, column=3, padx=5, pady=8, sticky='ew')
        self.unit_type_combo.set('تكه')
        self.unit_type_var.set('تكه')
        
        Label(input_frame, text="سعر الواحدة:", font=("Arial", 10)).grid(row=2, column=0, padx=5, pady=8, sticky="e")
        self.price_per_unit = Entry(input_frame, width=30, font=("Arial", 10))
        self.price_per_unit.grid(row=2, column=1, padx=5, pady=8)
        
        # أزرار
        button_frame = Frame(main_frame)
        button_frame.pack(pady=10)
        
        self.add_button = Button(button_frame, text="إضافة عنصر (Enter)", command=self.add_item, 
                                   font=("Arial", 10, "bold"), bg="#3498db", fg="white", width=15, height=1)
        self.add_button.pack(side="left", padx=5)
        
        self.save_button = Button(button_frame, text="حفظ في Excel", command=self.save_to_excel,
                                    font=("Arial", 10, "bold"), bg="#27ae60", fg="white", width=15, height=1)
        self.save_button.pack(side="left", padx=5)
        
        self.clear_button = Button(button_frame, text="مسح الكل", command=self.clear_all,
                                     font=("Arial", 10, "bold"), bg="#e74c3c", fg="white", width=15, height=1)
        self.clear_button.pack(side="left", padx=5)
        
        # إطار لعرض المجموع
        total_frame = Frame(main_frame, relief=GROOVE, bd=2, bg="#f8f9fa")
        total_frame.pack(pady=5, fill="x", padx=20)
        
        self.total_label = Label(total_frame, text="المجموع الكلي: 0.0 دينار", 
                                   font=("Arial", 12, "bold"), fg="#2c3e50", bg="#f8f9fa")
        self.total_label.pack(pady=8)
        
        # إطار جدول البيانات
        table_frame = LabelFrame(main_frame, text="قائمة العناصر المضافة", font=("Arial", 12, "bold"))
        table_frame.pack(fill="both", expand=True, pady=(10, 0))
        
        # جدول العرض
        columns = ("item_name", "quantity", "unit_type", "price", "total")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=12)
        
        # عناوين الأعمدة بالعربية
        self.tree.heading("item_name", text="اسم العنصر")
        self.tree.heading("quantity", text="العدد")
        self.tree.heading("unit_type", text="نوع المادة")
        self.tree.heading("price", text="سعر الواحدة")
        self.tree.heading("total", text="السعر الإجمالي")
        
        # عرض الأعمدة
        self.tree.column("item_name", width=200, anchor="center")
        self.tree.column("quantity", width=120, anchor="center")
        self.tree.column("unit_type", width=120, anchor="center")
        self.tree.column("price", width=120, anchor="center")
        self.tree.column("total", width=150, anchor="center")
        
        # شريط التمرير
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True, padx=5, pady=5)
        scrollbar.pack(side="right", fill="y", pady=5)
        
        # ربط حدث النقر المزدوج
        self.tree.bind("<Double-1>", self.on_item_double_click)
        
        # ربط حدث حذف العنصر المحدد
        self.tree.bind("<Delete>", self.delete_selected_item)
        
        # تلميح للمستخدم
        tooltip_frame = Frame(main_frame, bg="#f1f2f6")
        tooltip_frame.pack(fill="x", pady=5)
        
        tooltip_label = Label(tooltip_frame, text="تلميح: يمكنك الضغط على Delete لحذف العنصر المحدد | اضغط Enter بعد إدخال الكمية للإضافة", 
                                font=("Arial", 9), fg="#7f8c8d", bg="#f1f2f6")
        tooltip_label.pack(pady=3)
        
        # تذييل الصفحة
        footer_frame = Frame(self.root, bg="#2c3e50", height=30)
        footer_frame.pack(fill="x", side="bottom")
        footer_frame.pack_propagate(False)
        
        footer_label = Label(footer_frame, text="© 2024 نظام إدارة المبيعات - الإصدار 1.0", 
                               font=("Arial", 9), fg="white", bg="#2c3e50")
        footer_label.pack(pady=5)

    def delete_selected_item(self, event):
        """حذف العنصر المحدد من الجدول"""
        selected_item = self.tree.selection()
        if selected_item:
            result = messagebox.askyesno("تأكيد", "هل تريد حذف العنصر المحدد؟")
            if result:
                # العثور على العنصر في القائمة وحذفه
                item_values = self.tree.item(selected_item[0], "values")
                for i, item in enumerate(self.items):
                    if item[0] == item_values[0] and str(item[1]) == item_values[1] and item[2] == item_values[2]:
                        del self.items[i]
                        break
                
                # حذف العنصر من الجدول
                self.tree.delete(selected_item[0])
                
                # تحديث المجموع الكلي
                self.update_total()

    def update_total(self):
        """تحديث المجموع الكلي المعروض"""
        total = sum(item[4] for item in self.items)
        self.total_label.config(text=f"المجموع الكلي: {total:.2f} دينار")

    def on_item_double_click(self, event):
        """عند النقر المزدوج على عنصر في الجدول"""
        item = self.tree.selection()[0]  # الحصول على العنصر المحدد
        item_values = self.tree.item(item, "values")  # الحصول على قيم العنصر
        
        if item_values:
            product_name = item_values[0]  # اسم المنتج من العمود الأول
            self.show_product_details(product_name)
    
    def show_product_details(self, product_name):
        """عرض تفاصيل المنتج من قاعدة البيانات"""
        # البحث عن المنتج في قاعدة البيانات
        self.cursor.execute(
            "SELECT code, name, stock, sale_price, purchase_price, unit_type FROM products WHERE name = ?", 
            (product_name,)
        )
        product = self.cursor.fetchone()
        
        if product:
            # إنشاء نافذة جديدة
            details_window = Toplevel(self.root)
            details_window.title(f"تفاصيل المنتج: {product_name}")
            details_window.geometry("400x300")
            details_window.transient(self.root)
            details_window.grab_set()
            
            # مركزية النافذة
            details_window.update_idletasks()
            x = self.root.winfo_x() + (self.root.winfo_width() - details_window.winfo_width()) // 2
            y = self.root.winfo_y() + (self.root.winfo_height() - details_window.winfo_height()) // 2
            details_window.geometry(f"+{x}+{y}")
            
            # إطار التفاصيل
            details_frame = Frame(details_window, padx=20, pady=20)
            details_frame.pack(fill="both", expand=True)
            
            # عنوان النافذة
            title_label = Label(
                details_frame, 
                text=f"تفاصيل المنتج: {product_name}", 
                font=("Arial", 14, "bold")
            )
            title_label.pack(pady=(0, 20))
            
            # تفاصيل المنتج
            details_text = Text(
                details_frame, 
                height=10, 
                width=40,
                font=("Arial", 10)
            )
            details_text.pack(fill="both", expand=True)
            
            # إضافة التفاصيل
            code, name, stock, sale_price, purchase_price, unit_type = product
            details = f"""كود المنتج: {code}
الاسم: {name}
المخزون الحالي: {stock} {unit_type}
سعر البيع: {sale_price} دينار
سعر الشراء: {purchase_price} دينار
نوع الوحدة: {unit_type}"""
            
            details_text.insert("1.0", details)
            details_text.config(state="disabled")
            
            # زر الإغلاق
            close_button = Button(
                details_frame, 
                text="إغلاق", 
                command=details_window.destroy,
                width=15
            )
            close_button.pack(pady=10)
        else:
            messagebox.showinfo("المعلومات", "لم يتم العثور على تفاصيل للمنتج في قاعدة البيانات")
        
    def add_item(self):
        """إضافة عنصر جديد إلى القائمة"""
        # التحقق من صحة البيانات
        if not self.item_name.get() or not self.quantity.get() or not self.price_per_unit.get():
            messagebox.showerror("خطأ", "يرجى ملء جميع الحقول")
            return
        
        try:
            name = self.item_name.get()
            qty = float(self.quantity.get())
            price = float(self.price_per_unit.get())
            unit_type = self.unit_type_var.get()
            total = qty * price
            
            # إضافة البيانات إلى القائمة
            item_data = (name, qty, unit_type, price, total)
            self.items.append(item_data)
            
            # إضافة العنصر إلى الجدول
            self.tree.insert("", "end", values=item_data)
            
            # تحديث المجموع الكلي
            self.update_total()
            
            # مسح حقول الإدخال
            self.item_code.delete(0, END)
            self.item_name.delete(0, END)
            self.quantity.delete(0, END)
            self.price_per_unit.delete(0, END)
            
            # إعادة التركيز على حقل الكود
            self.item_code.focus()
            
        except ValueError:
            messagebox.showerror("خطأ", "يرجى إدخال أرقام صحيحة في حقول العدد والسعر")
    
    def update_stock(self):
        """تحديث المخزون في قاعدة البيانات بعد البيع"""
        try:
            for item in self.items:
                name, qty, unit_type, price, total = item
                
                # الحصول على المخزون الحالي للمنتج
                self.cursor.execute("SELECT stock FROM products WHERE name = ?", (name,))
                result = self.cursor.fetchone()
                
                if result:
                    current_stock = result[0]
                    new_stock = current_stock - qty
                    
                    # تحديث المخزون في قاعدة البيانات
                    self.cursor.execute("UPDATE products SET stock = ? WHERE name = ?", (new_stock, name))
            
            # حفظ التغييرات في قاعدة البيانات
            self.connect.commit()
            return True
        except Exception as e:
            messagebox.showerror("خطأ", f"حدث خطأ أثناء تحديث المخزون: {str(e)}")
            return False
    
    def save_to_excel(self):
        """حفظ البيانات في ملف Excel"""
        if not self.items:
            messagebox.showerror("خطأ", "لا توجد بيانات لحفظها")
            return
        
        try:
            # تحديث المخزون أولاً
            if not self.update_stock():
                return
            
            # إنشاء اسم الملف بالتاريخ والوقت الحالي
            now = datetime.now()
            filename = f"المخزون_{now.strftime('%Y-%m-%d_%H-%M-%S')}.xlsx"
            
            # التأكد من وجود مجلد exports
            if not os.path.exists("exports"):
                os.makedirs("exports")
            
            filepath = os.path.join("exports", filename)
            
            # إنشاء DataFrame من البيانات
            data = []
            for item in self.items:
                data.append({
                    "اسم العنصر": item[0],
                    "العدد": item[1],
                    "نوع المادة": item[2],
                    "سعر الواحدة": item[3],
                    "السعر الأجمالي": item[4]
                })
            
            df = pd.DataFrame(data)
            
            # حساب الإجماليات
            total_qty = df["العدد"].sum()
            total_price = df["السعر الأجمالي"].sum()
            
            # استخدام ExcelWriter مع xlsxwriter لمحاذاة النص العربي
            with pd.ExcelWriter(filepath, engine='xlsxwriter') as writer:
                # كتابة البيانات الرئيسية
                df.to_excel(writer, sheet_name='المخزون', index=False, startrow=0)
                
                # الحصول على ورقة العمل
                workbook = writer.book
                worksheet = writer.sheets['المخزون']
                
                # إضافة صفوف الإجمالي
                last_row = len(df) + 2  # +2 لأن الصفوف تبدأ من 1 وهناك سطر الرأس
                
                # إنشاء تنسيقات مختلفة
                center_bold_format = workbook.add_format({
                    'bold': True, 
                    'align': 'center',
                    'valign': 'vcenter'
                })
                
                center_format = workbook.add_format({
                    'align': 'center',
                    'valign': 'vcenter'
                })
                
                # صف العناوين (نجعلها عريضة وفي المنتصف)
                for col_num, value in enumerate(df.columns.values):
                    worksheet.write(0, col_num, value, center_bold_format)
                
                # كتابة البيانات مع المحاذاة في المنتصف
                for row_num in range(len(df)):
                    for col_num in range(len(df.columns)):
                        worksheet.write(row_num + 1, col_num, df.iloc[row_num, col_num], center_format)
                
                # إضافة صفوف الإجمالي
                # صف العناوين
                worksheet.write(last_row, 0, "", center_format)
                worksheet.write(last_row, 1, "العدد الكلي", center_bold_format)
                worksheet.write(last_row, 2, "", center_format)
                worksheet.write(last_row, 3, "", center_format)
                worksheet.write(last_row, 4, "السعر الكلي", center_bold_format)
                
                # صف القيم
                worksheet.write(last_row + 1, 0, "", center_format)
                worksheet.write(last_row + 1, 1, total_qty, center_bold_format)
                worksheet.write(last_row + 1, 2, "", center_format)
                worksheet.write(last_row + 1, 3, "", center_format)
                worksheet.write(last_row + 1, 4, total_price, center_bold_format)
                
                # ضبط عرض الأعمدة
                worksheet.set_column('A:A', 30)  # اسم العنصر
                worksheet.set_column('B:B', 15)  # العدد
                worksheet.set_column('C:C', 15)  # نوع المادة
                worksheet.set_column('D:D', 15)  # سعر الواحدة
                worksheet.set_column('E:E', 15)  # السعر الأجمالي
                
                # تعيين اتجاه الورقة من اليمين إلى اليسار
                worksheet.right_to_left()
            
            messagebox.showinfo("نجاح", f"تم حفظ الملف باسم: {filename}\nفي مجلد: exports")
            
            # مسح العناصر بعد الحفظ الناجح
            self.items = []
            for item in self.tree.get_children():
                self.tree.delete(item)
            self.update_total()
            
        except Exception as e:
            messagebox.showerror("خطأ", f"حدث خطأ أثناء حفظ الملف: {str(e)}")
    
    def clear_all(self):
        """مسح جميع البيانات"""
        result = messagebox.askyesno("تأكيد", "هل تريد مسح جميع العناصر؟")
        if result:
            self.items = []
            for item in self.tree.get_children():
                self.tree.delete(item)
            self.update_total()
    
    def __del__(self):
        """إغلاق الاتصال بقاعدة البيانات عند إغلاق التطبيق"""
        if hasattr(self, 'connect'):
            self.connect.close()


class App(Tk, Native):
    def __init__(self, zoomed='zoomed', role=None):
        super().__init__()
        # تعريف المتغيرات الأساسية
        self.total_var = StringVar()
        self.role = role
        self.zoomed = zoomed
        self.data = {}  # إضافة هذا السطر
        self.menu_bar(self,self.role)
        self.setup_database()
        self.load_data()
        self.total_var.set("المجموع الكلي: 000")
        self.after_id = None  # لمؤقت التحقق من الكود
        self.setup_ui()
        self.setup_state()
        self.load_data()
        self.settings()

    def setup_database(self):
        """تهيئة قاعدة البيانات"""
        # إنشاء مجلد config إذا لم يكن موجوداً
        if not os.path.exists('config'):
            os.makedirs('config')
            
        # الاتصال بقاعدة البيانات
        self.conn = sqlite3.connect('config/data.db')
        self.cursor = self.conn.cursor()
        
        # إنشاء جدول المنتجات
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS products (
                code TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                stock REAL NOT NULL,
                sale_price INTEGER NOT NULL,
                purchase_price INTEGER NOT NULL,
                unit_type TEXT NOT NULL
            )
        ''')
        
        # إنشاء جدول الديون
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS loans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                person TEXT NOT NULL,
                item_type TEXT NOT NULL,
                item_name TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                unit_price REAL NOT NULL,
                total REAL NOT NULL,
                paid_amount REAL DEFAULT 0,
                remaining_amount REAL NOT NULL
            )
        ''')
        
        # إنشاء جدول الإعدادات
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
        ''')
        
        # إنشاء جدول السجل التاريخي
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                type TEXT NOT NULL,
                total REAL NOT NULL,
                items TEXT NOT NULL
            )
        ''')
        
        self.conn.commit()

    def load_data(self):
        """تحميل البيانات من قاعدة البيانات"""
        try:
            # تحميل المنتجات
            self.cursor.execute("SELECT * FROM products")
            products_data = self.cursor.fetchall()
            self.products = {}
            
            for product in products_data:
                code, name, stock, sale_price, purchase_price, unit_type = product
                self.products[code] = {
                    'Name': name,
                    'Stock': stock,
                    'Price': sale_price,
                    'PurchasePrice': purchase_price,
                    'UnitType': unit_type
                }
                
            # تحميل إعدادات المطعم
            self.cursor.execute("SELECT * FROM settings WHERE key IN ('name', 'icon')")
            settings_data = self.cursor.fetchall()
            self.data['restaurant'] = {}
            
            for setting in settings_data:
                key, value = setting
                self.data['restaurant'][key] = value
                
        except Exception as e:
            messagebox.showerror("خطأ", f"لا يمكن تحميل البيانات: {str(e)}")
            self.products = {}
            self.data['restaurant'] = {'name': 'نظام المطعم', 'icon': ''}

    def setup_ui(self):
        """تهيئة واجهة المستخدم"""
        self.configure_ui_frames()
        self.configure_entries_labels()
        self.configure_buttons()
        self.tree_view()

    def setup_state(self):
        """تهيئة حالة التطبيق"""
        self.name_entry_has_focus = False
        self.name_entry_has_content = False
        self.code_entry_has_focus = False
        self.code_entry_has_content = False
        self.cart = []  # لتخزين العناصر المضافة

    def configure_ui_frames(self):
        """تكوين إطارات الواجهة"""
        self.frame_buttons = Frame(self, bg='#0CC7C7', bd=2)
        self.frame_buttons.place(relwidth=0.25, relheight=0.535, relx=0.74, rely=0.45)
        
        self.frame_contact = Frame(self, bg='#0CC7C7', bd=2)
        self.frame_contact.place(relwidth=0.25, relheight=0.3, relx=0.74, rely=0.015)

        self.frame_tree = Frame(self, bg='#0CC7C7', bd=2)
        self.frame_tree.place(relwidth=0.72, relheight=0.97, x=7, y=10)
    
    def handle_label_interaction(self, entry_type, command):
        """معالجة تفاعلات التسمية"""
        if entry_type == 'name':
            if command == 'leave':
                self.name_entry_has_focus = False
                if not self.name_entry_has_content:
                    self.show_label('name')
                    
            elif command == 'click':
                self.hide_label('name')
                self.focus_entry('name')
                
            elif command == 'key':
                self.name_entry_has_content = bool(self.name_entry.get())
                if not self.name_entry_has_content and not self.name_entry_has_focus:
                    self.show_label('name')

        elif entry_type == 'code':
            if command == 'leave':
                self.code_entry_has_focus = False
                if not self.code_entry_has_content:
                    self.show_label('code')
                    
            elif command == 'click':
                self.hide_label('code')
                self.focus_entry('code')
                
            elif command == 'key':
                self.code_entry_has_content = bool(self.code_entry.get())
                
                # إلغاء المؤقت السابق إذا كان موجوداً
                if self.after_id:
                    self.after_cancel(self.after_id)
                
                # تأخير التحقق من صحة الكود لمدة ثانية واحدة (1000 مللي ثانية)
                self.after_id = self.after(1000, self.check_product_code)

    def check_product_code(self):
        """التحقق من صحة كود المنتج بعد التأخير"""
        try:
            code = self.code_entry.get().strip()
            if code:
                self.add_product_to_cart()
                # إعادة ضبط المؤقت بعد إضافة المنتج
                self.after_id = None
                self.code_entry.delete(0, 'end')
                self.count.delete(0, 'end')
                self.count.insert(0, '0.1')
                self.code_entry_has_content = False
        except Exception as e:
            messagebox.showerror("خطأ", f"حدث خطأ أثناء التحقق من الكود: {str(e)}")

    def tree_view(self):
        """تهيئة عرض الشجرة"""
        columns = ('item', 'count', 'price', 'total price')
        self.tree = ttk.Treeview(self.frame_tree, columns=columns, show='headings')
                
        self.tree.heading('item', text='العنصر')
        self.tree.heading('count', text='الكمية')
        self.tree.heading('price', text='سعر الوحدة')
        self.tree.heading('total price', text='المجموع')
        
        self.tree.column('item', width=150, anchor='center')
        self.tree.column('count', width=150, anchor='center')
        self.tree.column('price', width=150, anchor='center')
        self.tree.column('total price', width=150, anchor='center')
        self.tree.place(x=0, y=0, relheight=1, relwidth=1)
        self.tree.bind('<Double-1>', self.show_item_details)  
    
    def show_item_details(self, event):
        """عرض تفاصيل العنصر عند النقر المزدوج"""
        try:
            # الحصول على العنصر المحدد
            selected_item = self.tree.selection()
            if not selected_item:
                return
                
            # الحصول على قيم العنصر
            item_values = self.tree.item(selected_item[0], 'values')
            if not item_values or len(item_values) < 4:
                return
                
            # استخراج المعلومات من القيم
            item_name = item_values[0]
            quantity = item_values[1]
            price = item_values[2]
            total_price = item_values[3]
            
            # البحث عن الكود الأصلي للمنتج
            product_code = None
            for code, product_info in self.products.items():
                if product_info['Name'] == item_name:
                    product_code = code
                    break
            
            # إنشاء نافذة جديدة
            details_window = Toplevel(self)
            details_window.title(f"تفاصيل العنصر: {item_name}")
            details_window.geometry("400x300")
            details_window.configure(bg='white')
            
            # إطار للمحتوى
            content_frame = Frame(details_window, bg='white', padx=20, pady=20)
            content_frame.pack(fill=BOTH, expand=True)
            
            # عرض المعلومات
            Label(content_frame, text="تفاصيل المنتج", font=('Arial', 16, 'bold'), 
                bg='white', fg='#0CC7C7').pack(pady=10)
            
            info_text = f"""
            اسم المنتج: {item_name}
            الكود: {product_code if product_code else 'غير معروف'}
            الكمية: {quantity}
            سعر الوحدة: {price} دينار
            السعر الإجمالي: {total_price} دينار
            """
            
            Label(content_frame, text=info_text, font=('Arial', 12), 
                bg='white', justify=LEFT).pack(pady=10)
            
            # إذا وجدنا الكود، نعرض معلومات إضافية من قاعدة البيانات
            if product_code:
                product_info = self.products[product_code]
                additional_info = f"""
                معلومات إضافية:
                المخزون الحالي: {product_info['Stock']}
                نوع الوحدة: {product_info['UnitType']}
                سعر الشراء: {product_info['PurchasePrice']} دينار
                """
                
                Label(content_frame, text=additional_info, font=('Arial', 10), 
                    bg='white', fg='gray', justify=LEFT).pack(pady=10)
            
            # زر الإغلاق
            Button(content_frame, text="إغلاق", command=details_window.destroy,
                bg='#0CC7C7', fg='white', font=('Arial', 12)).pack(pady=10)
            
        except Exception as e:
            messagebox.showerror("خطأ", f"حدث خطأ أثناء عرض التفاصيل: {str(e)}")

    def show_label(self, label_type):
        """إظهار التسمية"""
        if label_type == 'code':
            self.code_label.place(y=27, x=0, relwidth=1)
        elif label_type == 'name':
            self.name_label.place(y=52, x=0, relwidth=1)

    def hide_label(self, label_type):
        """إخفاء التسمية"""
        if label_type == 'name':
            self.name_label.place_forget()
        elif label_type == 'code':
            self.code_label.place_forget()

    def focus_entry(self, entry_type):
        """تركيز على حقل الإدخال"""
        if entry_type == 'name':
            self.name_entry.focus()
            self.name_entry_has_focus = True
        elif entry_type == 'code':
            self.code_entry.focus()
            self.code_entry_has_focus = True

    def configure_entries_labels(self):
        """تكوين حقول الإدخال والتسميات"""
        self.quantity = DoubleVar()
        self.count = Spinbox(
            self.frame_buttons, 
            justify='center',
            textvariable=self.quantity, 
            from_=0.1, 
            to=100.0, 
            increment=0.1,
            format="%.1f"  # لعرض منزلة عشرية واحدة
        )
        self.count.pack(fill='x', pady=3)
        self.code_entry = Entry(self.frame_buttons, justify='center')
        self.code_entry.pack(fill='x', pady=3)

        # تسمية المجموع الكلي
        self.total_label = Label(self, textvariable=self.total_var, 
                               font=('Arial', 12, 'bold'), bg='white', fg='black')
        self.total_label.place(relx=0.85, rely=0.4, anchor='center')
        
        self.name_entry = Entry(self.frame_buttons, justify='center')
        self.name_entry.pack(fill='x', pady=3)
        
        self.name_label = Label(self.frame_buttons, text='اسم العميل', bd=2, border=2)
        self.code_label = Label(self.frame_buttons, text='كود المنتج', bd=2, border=2)
        
        self.show_label('name')
        self.show_label('code')
        
        Label(self.frame_contact,text='التواصل مع المطور',bg='#0CC7C7',fg='black',font=('tajwal',16,'bold')).pack(pady=3)

        self.name_label.config(cursor="hand2") 
        self.code_label.config(cursor="hand2") 
        
        # ربط الأحداث لحقل اسم العميل
        self.name_label.bind('<Button-1>', lambda e: self.handle_label_interaction('name', 'click'))
        self.name_entry.bind('<FocusIn>', lambda e: setattr(self, 'name_entry_has_focus', True))
        self.name_entry.bind('<Leave>', lambda e: self.handle_label_interaction('name', 'leave'))
        self.name_entry.bind('<KeyRelease>', lambda e: self.handle_label_interaction('name', 'key'))
        
        # ربط الأحداث لحقل كود المنتج
        self.code_label.bind('<Button-1>', lambda e: self.handle_label_interaction('code', 'click'))
        self.code_entry.bind('<FocusIn>', lambda e: setattr(self, 'code_entry_has_focus', True))
        self.code_entry.bind('<Leave>', lambda e: self.handle_label_interaction('code', 'leave'))
        self.code_entry.bind('<KeyRelease>', lambda e: self.handle_label_interaction('code', 'key'))
        self.code_entry.bind('<Return>', lambda e: self.add_product_to_cart())

    def add_product_to_cart(self):
        try:
            code = self.code_entry.get().strip()
            if not code:
                return
            
            product = self.products.get(code)
            if not product:
                messagebox.showerror("خطأ", "كود المنتج غير موجود")
                return
            
            quantity = float(self.count.get())  # الكمية من Spinbox
            price = product['Price']         # السعر من قاعدة البيانات
            
            # تحديث السلة
            found = False
            for item in self.cart:
                if item['code'] == code:
                    item['quantity'] += quantity
                    found = True
                    break
            
            if not found:
                self.cart.append({
                    'code': code,
                    'name': product['Name'],
                    'price': price,  # تأكد من استخدام السعر الصحيح
                    'quantity': quantity
                })
            
            self.update_treeview()
            self.code_entry.delete(0, 'end')
            self.count.delete(0, 'end')
            self.count.insert(0, '0.1')
        except Exception as e:
            print(e)
            messagebox.showerror("خطأ", f"حدث خطأ: {str(e)}")

    def update_treeview(self):
        """تحديث عرض الشجرة"""
        try:
            # مسح المحتوى الحالي
            for item in self.tree.get_children():
                self.tree.delete(item)
                
            # إضافة العناصر الجديدة
            total = 0
            for item in self.cart:
                item_total = item['price'] * item['quantity']
                total += item_total
                self.tree.insert('', 'end', values=(
                    item['name'],
                    item['quantity'],
                    item['price'],
                    item_total
                ))
            
            # تحديث المجموع الكلي
            self.total_var.set(f"المجموع الكلي: {total}")
            
        except Exception as e:
            messagebox.showerror("خطأ", f"حدث خطأ أثناء تحديث العرض: {str(e)}")

    def cancel(self):
        """إلغاء العملية الحالية وإعادة تعيين كل الحقول"""
        try:
            # 1. مسح حقول الإدخال
            self.code_entry.delete(0, 'end')
            self.name_entry.delete(0, 'end')
            self.count.delete(0, 'end')
            self.count.insert(0, '0.1')  # إعادة تعيين الكمية إلى القيمة الافتراضية
            
            # 2. إعادة تعيين السلة والمجموع الكلي
            self.cart = []
            self.total_var.set("المجموع الكلي: 0.00")
            
            # 3. مسح Treeview
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            # 4. إعادة تعيين حالة الحقول
            self.name_entry_has_content = False
            self.code_entry_has_content = False
            
            # 5. إعادة إظهار التسميات إذا كانت الحقول فارغة
            if not self.name_entry_has_focus:
                self.show_label('name')
            if not self.code_entry_has_focus:
                self.show_label('code')
                
            # 6. إلغاء أي مؤقتات نشطة
            if self.after_id:
                self.after_cancel(self.after_id)
                self.after_id = None
                
            # 7. إعادة التركيز على حقل الكود
            self.code_entry.focus()
            
        except Exception as e:
            messagebox.showerror("خطأ", f"حدث خطأ أثناء الإلغاء: {str(e)}")


    def open_excel_creator(self):
        """فتح نافذة منشئ Excel"""
        try:
            # إخفاء النافذة الرئيسية مؤقتاً
            
            # إنشاء نافذة Toplevel جديدة
            excel_window = Toplevel(self)
            excel_app = ExcelCreatorApp(excel_window)
            
            # عند إغلاق نافذة Excel، إعادة عرض النافذة الرئيسية
            excel_window.protocol("WM_DELETE_WINDOW", lambda: self.on_excel_close(excel_window))
            
        except Exception as e:
            messagebox.showerror("خطأ", f"حدث خطأ أثناء فتح نافذة الجملة: {str(e)}")
            self.deiconify()  # إعادة عرض النافذة الرئيسية في حالة الخطأ

    def on_excel_close(self, excel_window):
        """عند إغلاق نافذة Excel"""
        excel_window.destroy()
        self.focus_force()  # إعادة التركيز على النافذة الرئيسية


    def configure_buttons(self):
        """تكوين الأزرار"""
        Button(self.frame_buttons, text='كاش', bg="#A6FF00", 
              command=self.process_cash).pack(pady=3, fill='x')
              
        Button(self.frame_buttons, text='قرض', bg="#FF9100", 
              command=self.process_loan).pack(pady=3, fill='x')
        
        Button(self.frame_buttons, text='جملة', bg="#FF9100", 
              command=self.open_excel_creator).pack(pady=3, fill='x')
        
        
        Button(self.frame_buttons, text='نافذة جديدة', bg="#FF9100", 
              command=lambda:App(zoomed='normal')).pack(pady=3, fill='x')
        
        Button(self.frame_buttons, text='الغاء', bg="red", 
              command=self.cancel).pack(pady=3, fill='x')
        
        Button(self.frame_contact,
              text='WhatsApp',
              command=lambda: webbrowser.open('https://wa.me/+9647712446906'),
              bg='#FF3040',
              fg='white').pack(pady=5, fill='x')

        Button(self.frame_contact,
              text='Telegram',
              command=lambda: webbrowser.open('https://t.me/lw_w7'), 
              bg='#279FDA',
              fg='white').pack(pady=5, fill='x')

    def process_cash(self):
        """معالجة الدفع نقداً"""
        try:
            if not self.cart:
                messagebox.showerror("خطأ", "لا توجد عناصر في السلة")
                return
                
            # تحديث المخزون أولاً
            if not self.update_stock():
                return
                
            total = sum(item['price'] * item['quantity'] for item in self.cart)
            self._save_to_history(total, 'cash')
            
            messagebox.showinfo("تمت العملية", f"تمت عملية الدفع نقداً بقيمة: {total}")
            self.reset_after_payment()
            
        except Exception as e:
            messagebox.showerror("خطأ", f"حدث خطأ أثناء معالجة الدفع: {str(e)}")

    def save_to_loans(self, customer_name):
        """حفظ بيانات القرض في قاعدة البيانات"""
        try:
            today = datetime.now().strftime("%Y/%m/%d")
            
            # إضافة كل عنصر في السلة كقرض
            for item in self.cart:
                total_price = item['price'] * item['quantity']
                
                # الحصول على نوع الوحدة من قاعدة البيانات
                product_code = item['code']
                unit_type = self.products[product_code]['UnitType']  # استخدام نوع الوحدة الحقيقي
                
                self.cursor.execute('''
                    INSERT INTO loans (date, person, item_type, item_name, quantity, unit_price, total, remaining_amount)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    today,
                    customer_name,
                    unit_type,  # استخدام نوع الوحدة الفعلي بدلاً من 'product'
                    item['name'],
                    item['quantity'],
                    item['price'],
                    total_price,
                    total_price  # المبلغ المتبقي يساوي المبلغ الكلي في البداية
                ))
            
            self.conn.commit()
                
        except Exception as e:
            messagebox.showerror("خطأ", f"حدث خطأ أثناء حفظ القرض: {str(e)}")
            raise

    def update_stock(self):
        """تحديث كمية المخزون للمنتجات المباعة"""
        try:
            # تحديث المخزون لكل عنصر في السلة
            for item in self.cart:
                product_id = item['code']
                quantity = item['quantity']
                
                # التحقق من وجود المنتج
                if product_id not in self.products:
                    continue
                    
                # التحقق من وجود كمية كافية
                if self.products[product_id]['Stock'] < quantity:
                    messagebox.showerror("خطأ", f"لا يوجد كمية كافية من {self.products[product_id]['Name']}")
                    return False
                    
                # تحديث المخزون في قاعدة البيانات
                new_stock = self.products[product_id]['Stock'] - quantity
                self.cursor.execute(
                    "UPDATE products SET stock = ? WHERE code = ?",
                    (new_stock, product_id)
                )
                
                # تحديث المخزون في الذاكرة
                self.products[product_id]['Stock'] = new_stock

            self.conn.commit()
            return True
            
        except Exception as e:
            messagebox.showerror("خطأ", f"حدث خطأ أثناء تحديث المخزون: {str(e)}")
            return False

    def _save_to_history(self, total, payment_type):
        """حفظ بيانات التاريخ في قاعدة البيانات"""
        try:
            today = datetime.now().strftime("%Y/%m/%d")
            
            # تحويل العناصر إلى JSON لتخزينها
            items_json = json.dumps(self.cart, ensure_ascii=False)
            
            self.cursor.execute('''
                INSERT INTO history (date, type, total, items)
                VALUES (?, ?, ?, ?)
            ''', (today, payment_type, total, items_json))
            
            self.conn.commit()
                
        except Exception as e:
            print(e)
            messagebox.showerror("خطأ", f"حدث خطأ أثناء حفظ السجل التاريخي: {str(e)}")
            raise

    def process_loan(self):
        """معالجة التقسيط"""
        try:
            if not self.cart:
                messagebox.showerror("خطأ", "لا توجد عناصر في السلة")
                return
                
            customer_name = self.name_entry.get().strip()
            if not customer_name:
                messagebox.showerror("خطأ", "يرجى إدخال اسم العميل")
                return
            
            if not self.update_stock():
                return
                
            # حساب المجموع الكلي للعناصر الحالية
            current_total = sum(item['price'] * item['quantity'] for item in self.cart)
            
            # حفظ القرض أولاً
            self.save_to_loans(customer_name)
            
            # ثم حفظ في السجل التاريخي
            self._save_to_history(current_total, 'loan')
            
            messagebox.showinfo("تمت العملية", 
                            f"تمت عملية التقسيط للعميل {customer_name}\nقيمة الدين المضاف: {current_total}")
            self.reset_after_payment()
            
        except Exception as e:
            print(e)
            messagebox.showerror("خطأ", f"حدث خطأ أثناء معالجة التقسيط: {str(e)}")

    def reset_after_payment(self):
        """إعادة التعيين بعد الدفع"""
        try:
            self.cart = []
            self.update_treeview()
            self.total_var.set("المجموع الكلي: 000")
            self.name_entry.delete(0, 'end')
            self.code_entry.delete(0, 'end')
            self.count.delete(0, 'end')
            self.count.insert(0, '0.1')
            self.name_entry_has_content = False
            self.code_entry_has_content = False
            self.show_label('name')
            
        except Exception as e:
            messagebox.showerror("خطأ", f"حدث خطأ أثناء إعادة التعيين: {str(e)}")

    def settings(self):
        """إعدادات النافذة"""
        self.title('Diamond')
        self.iconbitmap('assest/smoke_taha.ico')
        self.minsize(900,500)
        if self.zoomed != 'zoomed':
            self.geometry('1000x500')
        self.state(self.zoomed)
        self.config(bg='white')
        self.mainloop()


if __name__ == "__main__":
    ProfessionalLogin()