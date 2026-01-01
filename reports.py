import customtkinter as ctk
from tkinter import ttk, filedialog, messagebox
from database import db
from datetime import datetime, timedelta
from utils.excel_exporter import (
    export_admissions_to_excel,
    export_payments_to_excel,
    export_pending_fees_to_excel
)
from utils.pdf_generator import generate_admission_report_pdf, generate_fee_report_pdf
import pandas as pd

class ReportsModule:
    def __init__(self, parent):
        self.parent = parent
        self.parent.grid_columnconfigure(0, weight=1)
        self.parent.grid_rowconfigure(0, weight=1)
        
        # Main frame with tabs
        self.tabview = ctk.CTkTabview(self.parent)
        self.tabview.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        
        # Create tabs
        self.tabview.add("Admission Reports")
        self.tabview.add("Fee Collection Reports")
        self.tabview.add("Pending Fees")
        
        # Configure tabs
        for tab_name in ["Admission Reports", "Fee Collection Reports", "Pending Fees"]:
            self.tabview.tab(tab_name).grid_columnconfigure(0, weight=1)
            self.tabview.tab(tab_name).grid_rowconfigure(1, weight=1)
        
        # Create tabs content
        self.create_admission_reports_tab()
        self.create_fee_reports_tab()
        self.create_pending_fees_tab()
        
        # Load initial data
        self.load_admission_data()
        self.load_fee_collection_data()
        self.load_pending_fees_data()
    
    def create_admission_reports_tab(self):
        tab = self.tabview.tab("Admission Reports")
        
        # Main frame
        main_frame = ctk.CTkFrame(tab)
        main_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        main_frame.grid_columnconfigure(0, weight=1)
        main_frame.grid_rowconfigure(1, weight=1)
        
        # Filters frame
        filter_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        filter_frame.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        
        # Session filter
        ctk.CTkLabel(filter_frame, text="Session:", font=ctk.CTkFont(size=14)).grid(
            row=0, column=0, padx=(0, 10), pady=5
        )
        self.adm_session_combo = ctk.CTkComboBox(
            filter_frame,
            font=ctk.CTkFont(size=14),
            width=120,
            state="readonly"
        )
        self.adm_session_combo.grid(row=0, column=1, padx=(0, 20), pady=5)
        
        # Class filter
        ctk.CTkLabel(filter_frame, text="Class:", font=ctk.CTkFont(size=14)).grid(
            row=0, column=2, padx=(0, 10), pady=5
        )
        self.adm_class_combo = ctk.CTkComboBox(
            filter_frame,
            font=ctk.CTkFont(size=14),
            width=120,
            state="readonly"
        )
        self.adm_class_combo.grid(row=0, column=3, padx=(0, 20), pady=5)
        
        # Date range
        ctk.CTkLabel(filter_frame, text="From:", font=ctk.CTkFont(size=14)).grid(
            row=0, column=4, padx=(0, 10), pady=5
        )
        self.adm_date_from = ctk.CTkEntry(
            filter_frame,
            font=ctk.CTkFont(size=14),
            width=120,
            placeholder_text="YYYY-MM-DD"
        )
        self.adm_date_from.grid(row=0, column=5, padx=(0, 10), pady=5)
        
        ctk.CTkLabel(filter_frame, text="To:", font=ctk.CTkFont(size=14)).grid(
            row=0, column=6, padx=(0, 10), pady=5
        )
        self.adm_date_to = ctk.CTkEntry(
            filter_frame,
            font=ctk.CTkFont(size=14),
            width=120,
            placeholder_text="YYYY-MM-DD"
        )
        self.adm_date_to.grid(row=0, column=7, padx=(0, 20), pady=5)
        
        # Action buttons
        search_btn = ctk.CTkButton(
            filter_frame,
            text="Search",
            command=self.load_admission_data,
            width=100
        )
        search_btn.grid(row=0, column=8, padx=(0, 10))
        
        export_excel_btn = ctk.CTkButton(
            filter_frame,
            text="Export to Excel",
            command=self.export_admissions_excel,
            width=120,
            fg_color="#4CAF50"
        )
        export_excel_btn.grid(row=0, column=9, padx=(0, 10))
        
        export_pdf_btn = ctk.CTkButton(
            filter_frame,
            text="Generate PDF",
            command=self.export_admissions_pdf,
            width=120,
            fg_color="#F44336"
        )
        export_pdf_btn.grid(row=0, column=10)
        
        # Load sessions and classes
        self.load_sessions_classes()
        
        # Create frame for treeview
        tree_frame = ctk.CTkFrame(main_frame)
        tree_frame.grid(row=1, column=0, sticky="nsew", pady=(0, 10))
        tree_frame.grid_columnconfigure(0, weight=1)
        tree_frame.grid_rowconfigure(0, weight=1)
        
        # Treeview for data using ttk
        columns = ("Admission No", "Student Name", "Father Name", "Class", 
                  "Session", "Admission Date", "Mobile", "Total Fee")
        
        self.adm_tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show="headings",
            height=15
        )
        self.adm_tree.grid(row=0, column=0, sticky="nsew")
        
        # Configure style
        style = ttk.Style()
        style.theme_use("default")
        
        # Configure colors based on theme
        if ctk.get_appearance_mode() == "Dark":
            style.configure("Treeview", 
                          background="#2b2b2b",
                          foreground="white",
                          fieldbackground="#2b2b2b",
                          borderwidth=0)
            style.configure("Treeview.Heading", 
                          background="#3b3b3b",
                          foreground="white",
                          borderwidth=0)
            style.map('Treeview', background=[('selected', '#1f6aa5')])
        else:
            style.configure("Treeview", 
                          background="white",
                          foreground="black",
                          fieldbackground="white",
                          borderwidth=0)
            style.configure("Treeview.Heading", 
                          background="#f0f0f0",
                          foreground="black",
                          borderwidth=0)
            style.map('Treeview', background=[('selected', '#d9d9d9')])
        
        for col in columns:
            self.adm_tree.heading(col, text=col)
            self.adm_tree.column(col, width=120, anchor="center")
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.adm_tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.adm_tree.configure(yscrollcommand=scrollbar.set)
        
        # Summary frame
        summary_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        summary_frame.grid(row=2, column=0, sticky="ew", pady=(0, 10))
        
        self.adm_total_var = ctk.StringVar(value="Total Students: 0")
        ctk.CTkLabel(
            summary_frame,
            textvariable=self.adm_total_var,
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(side="left", padx=20)
        
        self.adm_fee_var = ctk.StringVar(value="Total Fee Assigned: ₹0.00")
        ctk.CTkLabel(
            summary_frame,
            textvariable=self.adm_fee_var,
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(side="right", padx=20)
    
    def create_fee_reports_tab(self):
        tab = self.tabview.tab("Fee Collection Reports")
        
        # Main frame
        main_frame = ctk.CTkFrame(tab)
        main_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        main_frame.grid_columnconfigure(0, weight=1)
        main_frame.grid_rowconfigure(1, weight=1)
        
        # Filters frame
        filter_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        filter_frame.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        
        # Date range
        ctk.CTkLabel(filter_frame, text="From Date:", font=ctk.CTkFont(size=14)).grid(
            row=0, column=0, padx=(0, 10), pady=5
        )
        self.fee_date_from = ctk.CTkEntry(
            filter_frame,
            font=ctk.CTkFont(size=14),
            width=120,
            placeholder_text="YYYY-MM-DD"
        )
        self.fee_date_from.grid(row=0, column=1, padx=(0, 20), pady=5)
        
        ctk.CTkLabel(filter_frame, text="To Date:", font=ctk.CTkFont(size=14)).grid(
            row=0, column=2, padx=(0, 10), pady=5
        )
        self.fee_date_to = ctk.CTkEntry(
            filter_frame,
            font=ctk.CTkFont(size=14),
            width=120,
            placeholder_text="YYYY-MM-DD"
        )
        self.fee_date_to.grid(row=0, column=3, padx=(0, 20), pady=5)
        
        # Class filter
        ctk.CTkLabel(filter_frame, text="Class:", font=ctk.CTkFont(size=14)).grid(
            row=0, column=4, padx=(0, 10), pady=5
        )
        self.fee_class_combo = ctk.CTkComboBox(
            filter_frame,
            font=ctk.CTkFont(size=14),
            width=120,
            state="readonly"
        )
        self.fee_class_combo.grid(row=0, column=5, padx=(0, 20), pady=5)
        
        # Payment mode
        ctk.CTkLabel(filter_frame, text="Payment Mode:", font=ctk.CTkFont(size=14)).grid(
            row=0, column=6, padx=(0, 10), pady=5
        )
        self.fee_mode_combo = ctk.CTkComboBox(
            filter_frame,
            values=["All", "Cash", "UPI", "Bank Transfer", "Cheque", "Card"],
            font=ctk.CTkFont(size=14),
            width=120
        )
        self.fee_mode_combo.grid(row=0, column=7, padx=(0, 20), pady=5)
        self.fee_mode_combo.set("All")
        
        # Action buttons
        search_btn = ctk.CTkButton(
            filter_frame,
            text="Search",
            command=self.load_fee_collection_data,
            width=100
        )
        search_btn.grid(row=0, column=8, padx=(0, 10))
        
        export_excel_btn = ctk.CTkButton(
            filter_frame,
            text="Export to Excel",
            command=self.export_fee_collection_excel,
            width=120,
            fg_color="#4CAF50"
        )
        export_excel_btn.grid(row=0, column=9, padx=(0, 10))
        
        export_pdf_btn = ctk.CTkButton(
            filter_frame,
            text="Generate PDF",
            command=self.export_fee_collection_pdf,
            width=120,
            fg_color="#F44336"
        )
        export_pdf_btn.grid(row=0, column=10)
        
        # Load classes
        self.load_fee_classes()
        
        # Set default dates (current month)
        today = datetime.now()
        first_day = today.replace(day=1)
        self.fee_date_from.delete(0, 'end')
        self.fee_date_from.insert(0, first_day.strftime("%Y-%m-%d"))
        self.fee_date_to.delete(0, 'end')
        self.fee_date_to.insert(0, today.strftime("%Y-%m-%d"))
        
        # Create frame for treeview
        tree_frame = ctk.CTkFrame(main_frame)
        tree_frame.grid(row=1, column=0, sticky="nsew", pady=(0, 10))
        tree_frame.grid_columnconfigure(0, weight=1)
        tree_frame.grid_rowconfigure(0, weight=1)
        
        # Treeview for data using ttk
        columns = ("Receipt No", "Admission No", "Student Name", "Class", 
                  "Amount", "Date", "Mode", "Remarks")
        
        self.fee_tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show="headings",
            height=15
        )
        self.fee_tree.grid(row=0, column=0, sticky="nsew")
        
        # Configure style
        style = ttk.Style()
        style.theme_use("default")
        
        # Configure colors based on theme
        if ctk.get_appearance_mode() == "Dark":
            style.configure("Treeview", 
                          background="#2b2b2b",
                          foreground="white",
                          fieldbackground="#2b2b2b",
                          borderwidth=0)
            style.configure("Treeview.Heading", 
                          background="#3b3b3b",
                          foreground="white",
                          borderwidth=0)
            style.map('Treeview', background=[('selected', '#1f6aa5')])
        else:
            style.configure("Treeview", 
                          background="white",
                          foreground="black",
                          fieldbackground="white",
                          borderwidth=0)
            style.configure("Treeview.Heading", 
                          background="#f0f0f0",
                          foreground="black",
                          borderwidth=0)
            style.map('Treeview', background=[('selected', '#d9d9d9')])
        
        for col in columns:
            self.fee_tree.heading(col, text=col)
            self.fee_tree.column(col, width=120, anchor="center")
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.fee_tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.fee_tree.configure(yscrollcommand=scrollbar.set)
        
        # Summary frame
        summary_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        summary_frame.grid(row=2, column=0, sticky="ew", pady=(0, 10))
        
        self.fee_total_var = ctk.StringVar(value="Total Collections: 0")
        ctk.CTkLabel(
            summary_frame,
            textvariable=self.fee_total_var,
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(side="left", padx=20)
        
        self.fee_amount_var = ctk.StringVar(value="Total Amount: ₹0.00")
        ctk.CTkLabel(
            summary_frame,
            textvariable=self.fee_amount_var,
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(side="right", padx=20)
    
    def create_pending_fees_tab(self):
        tab = self.tabview.tab("Pending Fees")
        
        # Main frame
        main_frame = ctk.CTkFrame(tab)
        main_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        main_frame.grid_columnconfigure(0, weight=1)
        main_frame.grid_rowconfigure(1, weight=1)
        
        # Filters frame
        filter_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        filter_frame.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        
        # Session filter
        ctk.CTkLabel(filter_frame, text="Session:", font=ctk.CTkFont(size=14)).grid(
            row=0, column=0, padx=(0, 10), pady=5
        )
        self.pending_session_combo = ctk.CTkComboBox(
            filter_frame,
            font=ctk.CTkFont(size=14),
            width=120,
            state="readonly"
        )
        self.pending_session_combo.grid(row=0, column=1, padx=(0, 20), pady=5)
        
        # Class filter
        ctk.CTkLabel(filter_frame, text="Class:", font=ctk.CTkFont(size=14)).grid(
            row=0, column=2, padx=(0, 10), pady=5
        )
        self.pending_class_combo = ctk.CTkComboBox(
            filter_frame,
            font=ctk.CTkFont(size=14),
            width=120,
            state="readonly"
        )
        self.pending_class_combo.grid(row=0, column=3, padx=(0, 20), pady=5)
        
        # Min balance filter
        ctk.CTkLabel(filter_frame, text="Min Balance:", font=ctk.CTkFont(size=14)).grid(
            row=0, column=4, padx=(0, 10), pady=5
        )
        self.min_balance_var = ctk.StringVar(value="0")
        self.min_balance_entry = ctk.CTkEntry(
            filter_frame,
            textvariable=self.min_balance_var,
            font=ctk.CTkFont(size=14),
            width=100
        )
        self.min_balance_entry.grid(row=0, column=5, padx=(0, 20), pady=5)
        
        # Action buttons
        search_btn = ctk.CTkButton(
            filter_frame,
            text="Search",
            command=self.load_pending_fees_data,
            width=100
        )
        search_btn.grid(row=0, column=6, padx=(0, 10))
        
        export_excel_btn = ctk.CTkButton(
            filter_frame,
            text="Export to Excel",
            command=self.export_pending_fees_excel,
            width=120,
            fg_color="#4CAF50"
        )
        export_excel_btn.grid(row=0, column=7, padx=(0, 10))
        
        send_reminder_btn = ctk.CTkButton(
            filter_frame,
            text="Send Reminders",
            command=self.send_pending_reminders,
            width=120,
            fg_color="#FF9800",
            text_color="black"
        )
        send_reminder_btn.grid(row=0, column=8)
        
        # Load sessions and classes
        self.load_pending_sessions_classes()
        
        # Create frame for treeview
        tree_frame = ctk.CTkFrame(main_frame)
        tree_frame.grid(row=1, column=0, sticky="nsew", pady=(0, 10))
        tree_frame.grid_columnconfigure(0, weight=1)
        tree_frame.grid_rowconfigure(0, weight=1)
        
        # Treeview for data using ttk
        columns = ("Admission No", "Student Name", "Father Name", "Class", 
                  "Session", "Total Fee", "Paid", "Balance", "Mobile")
        
        self.pending_tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show="headings",
            height=15
        )
        self.pending_tree.grid(row=0, column=0, sticky="nsew")
        
        # Configure style
        style = ttk.Style()
        style.theme_use("default")
        
        # Configure colors based on theme
        if ctk.get_appearance_mode() == "Dark":
            style.configure("Treeview", 
                          background="#2b2b2b",
                          foreground="white",
                          fieldbackground="#2b2b2b",
                          borderwidth=0)
            style.configure("Treeview.Heading", 
                          background="#3b3b3b",
                          foreground="white",
                          borderwidth=0)
            style.map('Treeview', background=[('selected', '#1f6aa5')])
        else:
            style.configure("Treeview", 
                          background="white",
                          foreground="black",
                          fieldbackground="white",
                          borderwidth=0)
            style.configure("Treeview.Heading", 
                          background="#f0f0f0",
                          foreground="black",
                          borderwidth=0)
            style.map('Treeview', background=[('selected', '#d9d9d9')])
        
        for col in columns:
            self.pending_tree.heading(col, text=col)
            self.pending_tree.column(col, width=100, anchor="center")
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.pending_tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.pending_tree.configure(yscrollcommand=scrollbar.set)
        
        # Summary frame
        summary_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        summary_frame.grid(row=2, column=0, sticky="ew", pady=(0, 10))
        
        self.pending_total_var = ctk.StringVar(value="Total Students: 0")
        ctk.CTkLabel(
            summary_frame,
            textvariable=self.pending_total_var,
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(side="left", padx=20)
        
        self.pending_amount_var = ctk.StringVar(value="Total Pending: ₹0.00")
        ctk.CTkLabel(
            summary_frame,
            textvariable=self.pending_amount_var,
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(side="right", padx=20)
    
    def load_sessions_classes(self):
        # Load sessions
        sessions = db.fetch_all("SELECT session_name FROM sessions ORDER BY session_name DESC")
        session_names = ["All"] + [s[0] for s in sessions]
        self.adm_session_combo.configure(values=session_names)
        self.adm_session_combo.set("All")
        
        # Load classes
        classes = db.fetch_all("SELECT class_name FROM classes ORDER BY id")
        class_names = ["All"] + [c[0] for c in classes]
        self.adm_class_combo.configure(values=class_names)
        self.adm_class_combo.set("All")
    
    def load_fee_classes(self):
        classes = db.fetch_all("SELECT class_name FROM classes ORDER BY id")
        class_names = ["All"] + [c[0] for c in classes]
        self.fee_class_combo.configure(values=class_names)
        self.fee_class_combo.set("All")
    
    def load_pending_sessions_classes(self):
        # Load sessions
        sessions = db.fetch_all("SELECT session_name FROM sessions ORDER BY session_name DESC")
        session_names = ["All"] + [s[0] for s in sessions]
        self.pending_session_combo.configure(values=session_names)
        self.pending_session_combo.set("All")
        
        # Load classes
        classes = db.fetch_all("SELECT class_name FROM classes ORDER BY id")
        class_names = ["All"] + [c[0] for c in classes]
        self.pending_class_combo.configure(values=class_names)
        self.pending_class_combo.set("All")
    
    def load_admission_data(self):
        # Clear tree
        for item in self.adm_tree.get_children():
            self.adm_tree.delete(item)
        
        # Build query
        query = """SELECT s.admission_no, s.student_name, s.father_name, 
                          c.class_name, se.session_name, s.admission_date, 
                          s.mobile_number, s.total_fee
                   FROM students s
                   JOIN classes c ON s.class_id = c.id
                   JOIN sessions se ON s.session_id = se.id
                   WHERE s.is_active = 1"""
        
        params = []
        
        session = self.adm_session_combo.get()
        if session and session != "All":
            query += " AND se.session_name = ?"
            params.append(session)
        
        class_name = self.adm_class_combo.get()
        if class_name and class_name != "All":
            query += " AND c.class_name = ?"
            params.append(class_name)
        
        date_from = self.adm_date_from.get().strip()
        if date_from:
            query += " AND s.admission_date >= ?"
            params.append(date_from)
        
        date_to = self.adm_date_to.get().strip()
        if date_to:
            query += " AND s.admission_date <= ?"
            params.append(date_to)
        
        query += " ORDER BY s.admission_date DESC, s.student_name"
        
        admissions = db.fetch_all(query, params)
        
        # Add to tree
        total_students = 0
        total_fee = 0
        
        for adm in admissions:
            self.adm_tree.insert("", "end", values=adm)
            total_students += 1
            total_fee += adm[7] if adm[7] else 0
        
        # Update summary
        self.adm_total_var.set(f"Total Students: {total_students}")
        self.adm_fee_var.set(f"Total Fee Assigned: ₹{total_fee:,.2f}")
    
    def load_fee_collection_data(self):
        # Clear tree
        for item in self.fee_tree.get_children():
            self.fee_tree.delete(item)
        
        # Build query
        query = """SELECT fp.receipt_no, fp.admission_no, s.student_name, 
                          c.class_name, fp.amount_paid, fp.payment_date, 
                          fp.payment_mode, fp.remarks
                   FROM fee_payments fp
                   JOIN students s ON fp.student_id = s.id
                   JOIN classes c ON s.class_id = c.id
                   WHERE 1=1"""
        
        params = []
        
        date_from = self.fee_date_from.get().strip()
        if date_from:
            query += " AND fp.payment_date >= ?"
            params.append(date_from)
        
        date_to = self.fee_date_to.get().strip()
        if date_to:
            query += " AND fp.payment_date <= ?"
            params.append(date_to)
        
        class_name = self.fee_class_combo.get()
        if class_name and class_name != "All":
            query += " AND c.class_name = ?"
            params.append(class_name)
        
        payment_mode = self.fee_mode_combo.get()
        if payment_mode and payment_mode != "All":
            query += " AND fp.payment_mode = ?"
            params.append(payment_mode)
        
        query += " ORDER BY fp.payment_date DESC, fp.receipt_no"
        
        payments = db.fetch_all(query, params)
        
        # Add to tree
        total_collections = 0
        total_amount = 0
        
        for payment in payments:
            self.fee_tree.insert("", "end", values=payment)
            total_collections += 1
            total_amount += payment[4] if payment[4] else 0
        
        # Update summary
        self.fee_total_var.set(f"Total Collections: {total_collections}")
        self.fee_amount_var.set(f"Total Amount: ₹{total_amount:,.2f}")
    
    def load_pending_fees_data(self):
        # Clear tree
        for item in self.pending_tree.get_children():
            self.pending_tree.delete(item)
        
        # Build query
        query = """SELECT s.admission_no, s.student_name, s.father_name, 
                          c.class_name, se.session_name, s.total_fee, 
                          s.fee_paid, s.fee_balance, s.mobile_number
                   FROM students s
                   JOIN classes c ON s.class_id = c.id
                   JOIN sessions se ON s.session_id = se.id
                   WHERE s.is_active = 1 AND s.fee_balance > 0"""
        
        params = []
        
        session = self.pending_session_combo.get()
        if session and session != "All":
            query += " AND se.session_name = ?"
            params.append(session)
        
        class_name = self.pending_class_combo.get()
        if class_name and class_name != "All":
            query += " AND c.class_name = ?"
            params.append(class_name)
        
        min_balance = self.min_balance_var.get().strip()
        if min_balance:
            try:
                query += " AND s.fee_balance >= ?"
                params.append(float(min_balance))
            except:
                pass
        
        query += " ORDER BY s.fee_balance DESC, s.class_id, s.student_name"
        
        pending = db.fetch_all(query, params)
        
        # Add to tree
        total_students = 0
        total_pending = 0
        
        for student in pending:
            self.pending_tree.insert("", "end", values=student)
            total_students += 1
            total_pending += student[7] if student[7] else 0
        
        # Update summary
        self.pending_total_var.set(f"Total Students: {total_students}")
        self.pending_amount_var.set(f"Total Pending: ₹{total_pending:,.2f}")
    
    def export_admissions_excel(self):
        # Get filtered data
        query = """SELECT s.admission_no, s.student_name, s.father_name, s.mother_name,
                          s.gender, s.date_of_birth, s.mobile_number, s.address,
                          c.class_name, se.session_name, s.admission_date, 
                          s.total_fee, s.fee_paid, s.fee_balance, s.remarks
                   FROM students s
                   JOIN classes c ON s.class_id = c.id
                   JOIN sessions se ON s.session_id = se.id
                   WHERE s.is_active = 1"""
        
        params = []
        
        session = self.adm_session_combo.get()
        if session and session != "All":
            query += " AND se.session_name = ?"
            params.append(session)
        
        class_name = self.adm_class_combo.get()
        if class_name and class_name != "All":
            query += " AND c.class_name = ?"
            params.append(class_name)
        
        date_from = self.adm_date_from.get().strip()
        if date_from:
            query += " AND s.admission_date >= ?"
            params.append(date_from)
        
        date_to = self.adm_date_to.get().strip()
        if date_to:
            query += " AND s.admission_date <= ?"
            params.append(date_to)
        
        query += " ORDER BY s.admission_date DESC"
        
        admissions = db.fetch_all(query, params)
        
        if admissions:
            file_path = export_admissions_to_excel(admissions)
            messagebox.showinfo("Success", f"Data exported to:\n{file_path}")
        else:
            messagebox.showwarning("Warning", "No data to export")
    
    def export_admissions_pdf(self):
        # Get filtered data
        query = """SELECT s.admission_no, s.student_name, s.father_name,
                          c.class_name, se.session_name, s.admission_date, 
                          s.total_fee, s.fee_paid, s.fee_balance
                   FROM students s
                   JOIN classes c ON s.class_id = c.id
                   JOIN sessions se ON s.session_id = se.id
                   WHERE s.is_active = 1"""
        
        params = []
        
        session = self.adm_session_combo.get()
        if session and session != "All":
            query += " AND se.session_name = ?"
            params.append(session)
        
        class_name = self.adm_class_combo.get()
        if class_name and class_name != "All":
            query += " AND c.class_name = ?"
            params.append(class_name)
        
        date_from = self.adm_date_from.get().strip()
        if date_from:
            query += " AND s.admission_date >= ?"
            params.append(date_from)
        
        date_to = self.adm_date_to.get().strip()
        if date_to:
            query += " AND s.admission_date <= ?"
            params.append(date_to)
        
        query += " ORDER BY s.admission_date DESC"
        
        admissions = db.fetch_all(query, params)
        
        if admissions:
            file_path = generate_admission_report_pdf(admissions)
            messagebox.showinfo("Success", f"PDF generated:\n{file_path}")
        else:
            messagebox.showwarning("Warning", "No data to export")
    
    def export_fee_collection_excel(self):
        # Get filtered data
        query = """SELECT fp.receipt_no, fp.admission_no, s.student_name, 
                          c.class_name, fp.amount_paid, fp.payment_date, 
                          fp.payment_mode, fp.remarks
                   FROM fee_payments fp
                   JOIN students s ON fp.student_id = s.id
                   JOIN classes c ON s.class_id = c.id
                   WHERE 1=1"""
        
        params = []
        
        date_from = self.fee_date_from.get().strip()
        if date_from:
            query += " AND fp.payment_date >= ?"
            params.append(date_from)
        
        date_to = self.fee_date_to.get().strip()
        if date_to:
            query += " AND fp.payment_date <= ?"
            params.append(date_to)
        
        class_name = self.fee_class_combo.get()
        if class_name and class_name != "All":
            query += " AND c.class_name = ?"
            params.append(class_name)
        
        payment_mode = self.fee_mode_combo.get()
        if payment_mode and payment_mode != "All":
            query += " AND fp.payment_mode = ?"
            params.append(payment_mode)
        
        query += " ORDER BY fp.payment_date DESC"
        
        payments = db.fetch_all(query, params)
        
        if payments:
            file_path = export_payments_to_excel(payments)
            messagebox.showinfo("Success", f"Data exported to:\n{file_path}")
        else:
            messagebox.showwarning("Warning", "No data to export")
    
    def export_fee_collection_pdf(self):
        # Get filtered data
        query = """SELECT fp.receipt_no, fp.admission_no, s.student_name, 
                          c.class_name, fp.amount_paid, fp.payment_date, 
                          fp.payment_mode
                   FROM fee_payments fp
                   JOIN students s ON fp.student_id = s.id
                   JOIN classes c ON s.class_id = c.id
                   WHERE 1=1"""
        
        params = []
        
        date_from = self.fee_date_from.get().strip()
        if date_from:
            query += " AND fp.payment_date >= ?"
            params.append(date_from)
        
        date_to = self.fee_date_to.get().strip()
        if date_to:
            query += " AND fp.payment_date <= ?"
            params.append(date_to)
        
        class_name = self.fee_class_combo.get()
        if class_name and class_name != "All":
            query += " AND c.class_name = ?"
            params.append(class_name)
        
        payment_mode = self.fee_mode_combo.get()
        if payment_mode and payment_mode != "All":
            query += " AND fp.payment_mode = ?"
            params.append(payment_mode)
        
        query += " ORDER BY fp.payment_date DESC"
        
        payments = db.fetch_all(query, params)
        
        if payments:
            file_path = generate_fee_report_pdf(payments)
            messagebox.showinfo("Success", f"PDF generated:\n{file_path}")
        else:
            messagebox.showwarning("Warning", "No data to export")
    
    def export_pending_fees_excel(self):
        # Get filtered data
        query = """SELECT s.admission_no, s.student_name, s.father_name, 
                          c.class_name, se.session_name, s.total_fee, 
                          s.fee_paid, s.fee_balance, s.mobile_number
                   FROM students s
                   JOIN classes c ON s.class_id = c.id
                   JOIN sessions se ON s.session_id = se.id
                   WHERE s.is_active = 1 AND s.fee_balance > 0"""
        
        params = []
        
        session = self.pending_session_combo.get()
        if session and session != "All":
            query += " AND se.session_name = ?"
            params.append(session)
        
        class_name = self.pending_class_combo.get()
        if class_name and class_name != "All":
            query += " AND c.class_name = ?"
            params.append(class_name)
        
        min_balance = self.min_balance_var.get().strip()
        if min_balance:
            try:
                query += " AND s.fee_balance >= ?"
                params.append(float(min_balance))
            except:
                pass
        
        query += " ORDER BY s.fee_balance DESC"
        
        pending = db.fetch_all(query, params)
        
        if pending:
            file_path = export_pending_fees_to_excel(pending)
            messagebox.showinfo("Success", f"Data exported to:\n{file_path}")
        else:
            messagebox.showwarning("Warning", "No data to export")
    
    def send_pending_reminders(self):
        # Get filtered pending fees
        query = """SELECT s.student_name, s.father_name, s.mobile_number,
                          c.class_name, s.fee_balance
                   FROM students s
                   JOIN classes c ON s.class_id = c.id
                   WHERE s.is_active = 1 AND s.fee_balance > 0 
                   AND s.mobile_number IS NOT NULL 
                   AND LENGTH(s.mobile_number) = 10"""
        
        params = []
        
        session = self.pending_session_combo.get()
        if session and session != "All":
            query += " AND s.session_id IN (SELECT id FROM sessions WHERE session_name = ?)"
            params.append(session)
        
        class_name = self.pending_class_combo.get()
        if class_name and class_name != "All":
            query += " AND c.class_name = ?"
            params.append(class_name)
        
        min_balance = self.min_balance_var.get().strip()
        if min_balance:
            try:
                query += " AND s.fee_balance >= ?"
                params.append(float(min_balance))
            except:
                pass
        
        pending = db.fetch_all(query, params)
        
        if not pending:
            messagebox.showinfo("Info", "No pending fees with valid mobile numbers")
            return
        
        # Count students
        count = len(pending)
        
        # For now, just show a message. In a real application, you would integrate with SMS API
        messagebox.showinfo(
            "Send Reminders", 
            f"Ready to send fee reminders to {count} students.\n\n"
            f"In a production system, this would:\n"
            f"1. Integrate with SMS gateway (like Twilio, TextLocal)\n"
            f"2. Send personalized messages with fee details\n"
            f"3. Track SMS delivery status\n"
            f"4. Schedule automatic reminders\n\n"
            f"Student data has been prepared for SMS sending."
        )