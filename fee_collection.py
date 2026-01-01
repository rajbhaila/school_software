import customtkinter as ctk
from tkinter import ttk, messagebox
from database import db
from datetime import datetime
from utils.pdf_generator import generate_fee_receipt
import re
import os
import webbrowser
import subprocess
import platform

class FeeCollectionModule:
    def __init__(self, parent, user_data):
        self.parent = parent
        self.user_data = user_data
        self.parent.grid_columnconfigure(0, weight=1)
        self.parent.grid_rowconfigure(0, weight=1)
        
        # Main frame with tabs
        self.tabview = ctk.CTkTabview(self.parent)
        self.tabview.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        
        # Create tabs
        self.tabview.add("Collect Fee")
        self.tabview.add("Payment History")
        self.tabview.add("Reprint Receipt")
        
        # Configure tabs
        self.tabview.tab("Collect Fee").grid_columnconfigure(0, weight=1)
        self.tabview.tab("Collect Fee").grid_rowconfigure(0, weight=1)
        self.tabview.tab("Payment History").grid_columnconfigure(0, weight=1)
        self.tabview.tab("Payment History").grid_rowconfigure(0, weight=1)
        self.tabview.tab("Reprint Receipt").grid_columnconfigure(0, weight=1)
        self.tabview.tab("Reprint Receipt").grid_rowconfigure(0, weight=1)
        
        # Create tabs content
        self.create_collect_fee_tab()
        self.create_history_tab()
        self.create_reprint_tab()
        
        # Load classes
        self.load_classes()
    
    def create_collect_fee_tab(self):
        tab = self.tabview.tab("Collect Fee")
        
        # Main frame with scrollbar
        main_frame = ctk.CTkScrollableFrame(tab)
        main_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        main_frame.grid_columnconfigure(0, weight=1)
        main_frame.grid_columnconfigure(1, weight=1)
        
        # Title
        title_label = ctk.CTkLabel(
            main_frame,
            text="Fee Collection",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        title_label.grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 20))
        
        # User info
        user_info_label = ctk.CTkLabel(
            main_frame,
            text=f"Operator: {self.user_data['full_name']}",
            font=ctk.CTkFont(size=14),
            text_color="gray"
        )
        user_info_label.grid(row=0, column=1, sticky="e", pady=(0, 20))
        
        # Search section
        search_frame = ctk.CTkFrame(main_frame, fg_color="#f0f0f0")
        search_frame.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 20))
        search_frame.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(
            search_frame,
            text="Search Student",
            font=ctk.CTkFont(size=18, weight="bold")
        ).grid(row=0, column=0, columnspan=4, padx=20, pady=15, sticky="w")
        
        # Search by Admission No
        ctk.CTkLabel(search_frame, text="Admission No:", font=ctk.CTkFont(size=14)).grid(
            row=1, column=0, padx=20, pady=5, sticky="w"
        )
        self.search_admission_var = ctk.StringVar()
        self.search_admission_entry = ctk.CTkEntry(
            search_frame,
            textvariable=self.search_admission_var,
            font=ctk.CTkFont(size=14),
            width=250,
            placeholder_text="Enter admission number"
        )
        self.search_admission_entry.grid(row=1, column=1, padx=20, pady=5, sticky="w")
        
        search_btn = ctk.CTkButton(
            search_frame,
            text="Search",
            command=self.search_student,
            width=120,
            height=35
        )
        search_btn.grid(row=1, column=2, padx=20, pady=5)
        
        # Student details section
        details_frame = ctk.CTkFrame(main_frame)
        details_frame.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(0, 20))
        details_frame.grid_columnconfigure(1, weight=1)
        details_frame.grid_columnconfigure(3, weight=1)
        
        ctk.CTkLabel(
            details_frame,
            text="Student Details",
            font=ctk.CTkFont(size=18, weight="bold")
        ).grid(row=0, column=0, columnspan=4, padx=20, pady=15, sticky="w")
        
        # Student info labels
        self.student_info_vars = {}
        info_labels = [
            ("Student Name:", "student_name", 1),
            ("Father's Name:", "father_name", 1),
            ("Class:", "class", 2),
            ("Session:", "session", 2),
            ("Total Fee:", "total_fee", 3),
            ("Paid Amount:", "paid_amount", 3),
            ("Balance:", "balance", 4)
        ]
        
        for i, (label, key, row) in enumerate(info_labels):
            col = (i % 2) * 2
            
            ctk.CTkLabel(details_frame, text=label, font=ctk.CTkFont(size=14, weight="bold")).grid(
                row=row, column=col, padx=20, pady=10, sticky="w"
            )
            
            self.student_info_vars[key] = ctk.StringVar(value="Not Found")
            ctk.CTkLabel(
                details_frame,
                textvariable=self.student_info_vars[key],
                font=ctk.CTkFont(size=14)
            ).grid(row=row, column=col+1, padx=20, pady=10, sticky="w")
        
        # Payment form
        payment_frame = ctk.CTkFrame(main_frame)
        payment_frame.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(0, 20))
        payment_frame.grid_columnconfigure(1, weight=1)
        payment_frame.grid_columnconfigure(3, weight=1)
        
        ctk.CTkLabel(
            payment_frame,
            text="Payment Details",
            font=ctk.CTkFont(size=18, weight="bold")
        ).grid(row=0, column=0, columnspan=4, padx=20, pady=15, sticky="w")
        
        # Amount to pay
        ctk.CTkLabel(payment_frame, text="Amount to Pay:*", font=ctk.CTkFont(size=14, weight="bold")).grid(
            row=1, column=0, padx=20, pady=15, sticky="w"
        )
        self.amount_var = ctk.StringVar()
        self.amount_entry = ctk.CTkEntry(
            payment_frame,
            textvariable=self.amount_var,
            font=ctk.CTkFont(size=14),
            width=250,
            placeholder_text="Enter amount"
        )
        self.amount_entry.grid(row=1, column=1, padx=20, pady=15, sticky="w")
        
        # Payment date
        ctk.CTkLabel(payment_frame, text="Payment Date:", font=ctk.CTkFont(size=14, weight="bold")).grid(
            row=1, column=2, padx=20, pady=15, sticky="w"
        )
        self.payment_date_var = ctk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        self.payment_date_entry = ctk.CTkEntry(
            payment_frame,
            textvariable=self.payment_date_var,
            font=ctk.CTkFont(size=14),
            width=250
        )
        self.payment_date_entry.grid(row=1, column=3, padx=20, pady=15, sticky="w")
        
        # Payment mode
        ctk.CTkLabel(payment_frame, text="Payment Mode:*", font=ctk.CTkFont(size=14, weight="bold")).grid(
            row=2, column=0, padx=20, pady=15, sticky="w"
        )
        self.payment_mode_combo = ctk.CTkComboBox(
            payment_frame,
            values=["Cash", "UPI", "Bank Transfer", "Cheque", "Card", "Online"],
            font=ctk.CTkFont(size=14),
            width=250
        )
        self.payment_mode_combo.grid(row=2, column=1, padx=20, pady=15, sticky="w")
        self.payment_mode_combo.set("Cash")
        
        # Remarks
        ctk.CTkLabel(payment_frame, text="Remarks:", font=ctk.CTkFont(size=14, weight="bold")).grid(
            row=2, column=2, padx=20, pady=15, sticky="w"
        )
        self.payment_remarks_entry = ctk.CTkEntry(
            payment_frame,
            font=ctk.CTkFont(size=14),
            width=250,
            placeholder_text="Enter remarks (optional)"
        )
        self.payment_remarks_entry.grid(row=2, column=3, padx=20, pady=15, sticky="w")
        
        # Buttons
        button_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        button_frame.grid(row=4, column=0, columnspan=2, sticky="ew", pady=20)
        button_frame.grid_columnconfigure(0, weight=1)
        button_frame.grid_columnconfigure(1, weight=1)
        
        # Collect Fee button
        collect_btn = ctk.CTkButton(
            button_frame,
            text="Collect Fee",
            command=self.collect_fee,
            height=50,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color="#4CAF50",
            hover_color="#388E3C"
        )
        collect_btn.grid(row=0, column=0, padx=(0, 10))
        
        # Clear Form button
        clear_btn = ctk.CTkButton(
            button_frame,
            text="Clear Form",
            command=self.clear_form,
            height=50,
            font=ctk.CTkFont(size=16),
            fg_color="#FF9800",
            hover_color="#F57C00",
            text_color="black"
        )
        clear_btn.grid(row=0, column=1, padx=(10, 0))
        
        # Store current student ID and last receipt data
        self.current_student_id = None
        self.current_admission_no = None
        self.current_class_id = None
        self.last_receipt_data = None
        self.last_receipt_path = None
    
    def create_history_tab(self):
        tab = self.tabview.tab("Payment History")
        
        # Main frame
        main_frame = ctk.CTkFrame(tab)
        main_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        main_frame.grid_columnconfigure(0, weight=1)
        main_frame.grid_rowconfigure(1, weight=1)
        
        # Title
        ctk.CTkLabel(
            main_frame,
            text="Payment History",
            font=ctk.CTkFont(size=24, weight="bold")
        ).grid(row=0, column=0, sticky="w", padx=20, pady=(15, 10))
        
        # User info
        user_info_label = ctk.CTkLabel(
            main_frame,
            text=f"Operator: {self.user_data['full_name']}",
            font=ctk.CTkFont(size=14),
            text_color="gray"
        )
        user_info_label.grid(row=0, column=0, sticky="e", padx=20, pady=(15, 10))
        
        # Search filters
        filter_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        filter_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 10))
        
        ctk.CTkLabel(filter_frame, text="Admission No:", font=ctk.CTkFont(size=14)).grid(
            row=0, column=0, padx=(0, 10), pady=5
        )
        self.history_admission_entry = ctk.CTkEntry(
            filter_frame,
            font=ctk.CTkFont(size=14),
            width=200,
            placeholder_text="Enter admission number"
        )
        self.history_admission_entry.grid(row=0, column=1, padx=(0, 20), pady=5)
        
        ctk.CTkLabel(filter_frame, text="Date From:", font=ctk.CTkFont(size=14)).grid(
            row=0, column=2, padx=(0, 10), pady=5
        )
        self.history_date_from = ctk.CTkEntry(
            filter_frame,
            font=ctk.CTkFont(size=14),
            width=150,
            placeholder_text="YYYY-MM-DD"
        )
        self.history_date_from.grid(row=0, column=3, padx=(0, 20), pady=5)
        
        ctk.CTkLabel(filter_frame, text="To:", font=ctk.CTkFont(size=14)).grid(
            row=0, column=4, padx=(0, 10), pady=5
        )
        self.history_date_to = ctk.CTkEntry(
            filter_frame,
            font=ctk.CTkFont(size=14),
            width=150,
            placeholder_text="YYYY-MM-DD"
        )
        self.history_date_to.grid(row=0, column=5, padx=(0, 20), pady=5)
        
        search_btn = ctk.CTkButton(
            filter_frame,
            text="Search",
            command=self.load_payment_history,
            width=120
        )
        search_btn.grid(row=0, column=6, padx=(0, 10))
        
        export_btn = ctk.CTkButton(
            filter_frame,
            text="Export to Excel",
            command=self.export_history,
            width=150,
            fg_color="#2196F3"
        )
        export_btn.grid(row=0, column=7)
        
        # Create a frame for treeview
        tree_frame = ctk.CTkFrame(main_frame)
        tree_frame.grid(row=2, column=0, sticky="nsew", padx=20, pady=(0, 20))
        tree_frame.grid_columnconfigure(0, weight=1)
        tree_frame.grid_rowconfigure(0, weight=1)
        
        # Treeview for history using ttk
        columns = ("Receipt No", "Admission No", "Student Name", "Class", 
                  "Amount", "Date", "Mode", "Remarks")
        
        self.history_tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show="headings",
            height=15
        )
        self.history_tree.grid(row=0, column=0, sticky="nsew")
        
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
        
        # Configure column widths and headings
        col_widths = {
            "Receipt No": 120,
            "Admission No": 120,
            "Student Name": 180,
            "Class": 80,
            "Amount": 100,
            "Date": 100,
            "Mode": 100,
            "Remarks": 150
        }
        
        for col in columns:
            self.history_tree.heading(col, text=col)
            self.history_tree.column(col, width=col_widths[col], anchor="center")
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.history_tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.history_tree.configure(yscrollcommand=scrollbar.set)
        
        # Load initial history
        self.load_payment_history()
    
    def create_reprint_tab(self):
        tab = self.tabview.tab("Reprint Receipt")
        
        # Main frame with scrollbar
        main_frame = ctk.CTkScrollableFrame(tab)
        main_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        main_frame.grid_columnconfigure(0, weight=1)
        main_frame.grid_columnconfigure(1, weight=1)
        
        # Title
        title_label = ctk.CTkLabel(
            main_frame,
            text="Reprint Fee Receipt",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        title_label.grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 20))
        
        # User info
        user_info_label = ctk.CTkLabel(
            main_frame,
            text=f"Operator: {self.user_data['full_name']}",
            font=ctk.CTkFont(size=14),
            text_color="gray"
        )
        user_info_label.grid(row=0, column=1, sticky="e", pady=(0, 20))
        
        # Search section
        search_frame = ctk.CTkFrame(main_frame, fg_color="#f0f0f0")
        search_frame.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 20))
        search_frame.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(
            search_frame,
            text="Search Receipt",
            font=ctk.CTkFont(size=18, weight="bold")
        ).grid(row=0, column=0, columnspan=3, padx=20, pady=15, sticky="w")
        
        # Search by Receipt No
        ctk.CTkLabel(search_frame, text="Receipt No:", font=ctk.CTkFont(size=14)).grid(
            row=1, column=0, padx=20, pady=10, sticky="w"
        )
        self.reprint_receipt_var = ctk.StringVar()
        self.reprint_receipt_entry = ctk.CTkEntry(
            search_frame,
            textvariable=self.reprint_receipt_var,
            font=ctk.CTkFont(size=14),
            width=250,
            placeholder_text="Enter receipt number"
        )
        self.reprint_receipt_entry.grid(row=1, column=1, padx=20, pady=10, sticky="w")
        
        # Or search by Admission No
        ctk.CTkLabel(search_frame, text="OR Admission No:", font=ctk.CTkFont(size=14)).grid(
            row=2, column=0, padx=20, pady=10, sticky="w"
        )
        self.reprint_admission_var = ctk.StringVar()
        self.reprint_admission_entry = ctk.CTkEntry(
            search_frame,
            textvariable=self.reprint_admission_var,
            font=ctk.CTkFont(size=14),
            width=250,
            placeholder_text="Enter admission number"
        )
        self.reprint_admission_entry.grid(row=2, column=1, padx=20, pady=10, sticky="w")
        
        # Buttons
        search_btn = ctk.CTkButton(
            search_frame,
            text="Search Receipts",
            command=self.search_receipts,
            width=200,
            height=40
        )
        search_btn.grid(row=1, column=2, rowspan=2, padx=20, pady=10, sticky="ns")
        
        # Receipts list frame
        list_frame = ctk.CTkFrame(main_frame)
        list_frame.grid(row=2, column=0, columnspan=2, sticky="nsew", pady=(0, 20))
        list_frame.grid_columnconfigure(0, weight=1)
        list_frame.grid_rowconfigure(1, weight=1)
        
        ctk.CTkLabel(
            list_frame,
            text="Found Receipts",
            font=ctk.CTkFont(size=18, weight="bold")
        ).grid(row=0, column=0, padx=20, pady=15, sticky="w")
        
        # Create frame for treeview
        tree_frame = ctk.CTkFrame(list_frame)
        tree_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 10))
        tree_frame.grid_columnconfigure(0, weight=1)
        tree_frame.grid_rowconfigure(0, weight=1)
        
        # Treeview for receipts using ttk
        columns = ("Receipt No", "Admission No", "Student Name", "Class", 
                  "Amount", "Date", "Mode", "Remarks")
        
        self.reprint_tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show="headings",
            height=8
        )
        self.reprint_tree.grid(row=0, column=0, sticky="nsew")
        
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
        
        # Configure column widths and headings
        col_widths = {
            "Receipt No": 120,
            "Admission No": 120,
            "Student Name": 180,
            "Class": 80,
            "Amount": 100,
            "Date": 100,
            "Mode": 100,
            "Remarks": 150
        }
        
        for col in columns:
            self.reprint_tree.heading(col, text=col)
            self.reprint_tree.column(col, width=col_widths[col], anchor="center")
        
        # Bind double-click event
        self.reprint_tree.bind("<Double-1>", self.reprint_selected_receipt)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.reprint_tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.reprint_tree.configure(yscrollcommand=scrollbar.set)
        
        # Action buttons
        button_frame = ctk.CTkFrame(list_frame, fg_color="transparent")
        button_frame.grid(row=2, column=0, sticky="ew", padx=20, pady=(0, 20))
        button_frame.grid_columnconfigure(0, weight=1)
        
        reprint_btn = ctk.CTkButton(
            button_frame,
            text="Reprint Selected Receipt",
            command=lambda: self.reprint_selected_receipt(),
            height=50,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color="#2196F3",
            hover_color="#0D47A1"
        )
        reprint_btn.pack(side="left", padx=(0, 10))
        
        clear_btn = ctk.CTkButton(
            button_frame,
            text="Clear Search",
            command=self.clear_reprint_search,
            height=50,
            font=ctk.CTkFont(size=16),
            fg_color="#9E9E9E",
            hover_color="#616161"
        )
        clear_btn.pack(side="left")
    
    def load_classes(self):
        classes = db.fetch_all("SELECT class_name FROM classes ORDER BY id")
        class_names = [c[0] for c in classes]
    
    def search_student(self):
        admission_no = self.search_admission_var.get().strip()
        if not admission_no:
            messagebox.showwarning("Warning", "Please enter admission number")
            return
        
        student = db.fetch_one(
            """SELECT s.id, s.admission_no, s.student_name, s.father_name, 
                      c.class_name, se.session_name, s.total_fee, s.fee_paid, s.fee_balance
               FROM students s
               JOIN classes c ON s.class_id = c.id
               JOIN sessions se ON s.session_id = se.id
               WHERE s.admission_no = ? AND s.is_active = 1""",
            (admission_no,)
        )
        
        if student:
            self.display_student_info(student)
        else:
            messagebox.showerror("Error", "Student not found!")
    
    def display_student_info(self, student):
        self.current_student_id = student[0]
        self.current_admission_no = student[1]
        
        # Get class ID
        class_data = db.fetch_one("SELECT id FROM classes WHERE class_name = ?", (student[4],))
        self.current_class_id = class_data[0] if class_data else None
        
        # Update labels
        self.student_info_vars['student_name'].set(student[2])
        self.student_info_vars['father_name'].set(student[3])
        self.student_info_vars['class'].set(student[4])
        self.student_info_vars['session'].set(student[5])
        self.student_info_vars['total_fee'].set(f"₹{student[6]:,.2f}")
        self.student_info_vars['paid_amount'].set(f"₹{student[7]:,.2f}")
        self.student_info_vars['balance'].set(f"₹{student[8]:,.2f}")
        
        # Set max amount as balance
        balance = student[8]
        if balance <= 0:
            self.amount_entry.delete(0, 'end')
            self.amount_entry.insert(0, "0")
            self.amount_entry.configure(state="disabled")
            messagebox.showinfo("Info", "Student has no pending fees. Balance is already cleared.")
        else:
            self.amount_entry.delete(0, 'end')
            self.amount_entry.insert(0, str(balance))
            self.amount_entry.configure(state="normal")
    
    def validate_payment(self):
        errors = []
        
        if not self.current_student_id:
            errors.append("Please select a student first")
        
        # Check if balance is already 0
        balance_str = self.student_info_vars['balance'].get().replace('₹', '').replace(',', '')
        try:
            balance = float(balance_str) if balance_str else 0
            if balance <= 0:
                errors.append("Student has no pending fees. Balance is already cleared.")
        except:
            pass
        
        if not self.amount_var.get().strip():
            errors.append("Amount is required")
        else:
            try:
                amount = float(self.amount_var.get())
                if amount <= 0:
                    errors.append("Amount must be greater than 0")
                
                # Check if amount exceeds balance
                if amount > balance:
                    errors.append(f"Amount cannot exceed balance of ₹{balance:,.2f}")
            except ValueError:
                errors.append("Invalid amount")
        
        if not self.payment_mode_combo.get():
            errors.append("Payment mode is required")
        
        return errors
    
    def collect_fee(self):
        # Validate
        errors = self.validate_payment()
        if errors:
            messagebox.showerror("Validation Error", "\n".join(errors))
            return
        
        try:
            amount = float(self.amount_var.get())
            
            # Get current balance
            balance_str = self.student_info_vars['balance'].get().replace('₹', '').replace(',', '')
            balance = float(balance_str) if balance_str else 0
            
            if amount > balance:
                messagebox.showerror("Error", f"Amount (₹{amount:,.2f}) cannot exceed balance (₹{balance:,.2f})")
                return
            
            # Generate receipt number - FIXED VERSION
            year = datetime.now().year
            
            # First, try to get the maximum receipt number for this year
            last_receipt_data = db.fetch_one(
                """SELECT receipt_no FROM fee_payments 
                   WHERE receipt_no LIKE ? 
                   ORDER BY LENGTH(receipt_no) DESC, receipt_no DESC 
                   LIMIT 1""",
                (f"RCPT-{year}-%",)
            )
            
            seq = 1
            if last_receipt_data and last_receipt_data[0]:
                try:
                    # Extract the numeric part from the receipt number
                    receipt_no = last_receipt_data[0]
                    # Split by '-' and get the last part
                    parts = receipt_no.split('-')
                    if len(parts) >= 3:
                        last_part = parts[-1]
                        # Extract numeric part (handle cases like "0001" or "001A")
                        import re
                        numbers = re.findall(r'\d+', last_part)
                        if numbers:
                            seq = int(numbers[0]) + 1
                except (ValueError, IndexError, AttributeError) as e:
                    print(f"Error parsing receipt number: {e}")
                    seq = 1
            
            receipt_no = f"RCPT-{year}-{seq:04d}"
            
            # Save payment with created_by
            payment_id = db.execute_query(
                """INSERT INTO fee_payments (
                    student_id, admission_no, class_id, amount_paid, 
                    payment_date, payment_mode, remarks, receipt_no, created_by
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    self.current_student_id,
                    self.current_admission_no,
                    self.current_class_id,
                    amount,
                    self.payment_date_var.get(),
                    self.payment_mode_combo.get(),
                    self.payment_remarks_entry.get().strip(),
                    receipt_no,
                    self.user_data['id']
                )
            )
            
            if payment_id:
                # Update student fee balance
                db.execute_query(
                    """UPDATE students 
                       SET fee_paid = fee_paid + ?, 
                           fee_balance = fee_balance - ?
                       WHERE id = ?""",
                    (amount, amount, self.current_student_id)
                )
                
                # Get updated student info
                updated_student = db.fetch_one(
                    """SELECT s.total_fee, s.fee_paid, s.fee_balance
                       FROM students s WHERE s.id = ?""",
                    (self.current_student_id,)
                )
                
                if updated_student:
                    # Store receipt data for printing
                    self.last_receipt_data = {
                        'admission_no': self.current_admission_no,
                        'student_name': self.student_info_vars['student_name'].get(),
                        'class': self.student_info_vars['class'].get(),
                        'amount_paid': amount,
                        'payment_date': self.payment_date_var.get(),
                        'payment_mode': self.payment_mode_combo.get(),
                        'receipt_no': receipt_no,
                        'total_fee': updated_student[0],
                        'fee_paid': updated_student[1],
                        'fee_balance': updated_student[2],
                        'operator_name': self.user_data['full_name']
                    }
                    
                    # Generate PDF receipt
                    self.last_receipt_path = generate_fee_receipt(self.last_receipt_data)
                    
                    # Open receipt in browser
                    self.open_receipt_in_browser(self.last_receipt_path)
                    
                    messagebox.showinfo(
                        "Success", 
                        f"Fee collected successfully!\nReceipt No: {receipt_no}\n"
                        f"New Balance: ₹{updated_student[2]:,.2f}\n\n"
                        f"Receipt has been opened in your browser for printing/saving."
                    )
                    
                    # Refresh student info
                    self.search_student()
                    self.load_payment_history()
                    self.clear_form_fields()
                    
                else:
                    messagebox.showerror("Error", "Failed to update student balance!")
                    
            else:
                messagebox.showerror("Error", "Failed to save payment!")
                
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")
    
    def open_receipt_in_browser(self, file_path):
        """Open the receipt PDF in the default browser/PDF viewer"""
        try:
            # Convert to absolute path
            abs_path = os.path.abspath(file_path)
            
            # For Windows
            if platform.system() == "Windows":
                os.startfile(abs_path)
            # For macOS
            elif platform.system() == "Darwin":
                subprocess.run(["open", abs_path])
            # For Linux
            else:
                subprocess.run(["xdg-open", abs_path])
                
        except Exception as e:
            # Fallback to webbrowser
            try:
                webbrowser.open(f"file://{abs_path}")
            except:
                messagebox.showwarning(
                    "Warning", 
                    f"Could not open receipt automatically.\n\n"
                    f"Receipt saved at:\n{abs_path}\n\n"
                    f"Please open it manually."
                )
    
    def clear_form(self):
        """Clear the entire form"""
        self.search_admission_var.set("")
        self.current_student_id = None
        self.current_admission_no = None
        self.current_class_id = None
        
        # Reset student info labels
        for key in self.student_info_vars:
            self.student_info_vars[key].set("Not Found")
        
        # Clear payment form
        self.clear_form_fields()
    
    def clear_form_fields(self):
        """Clear only the payment form fields"""
        self.amount_var.set("")
        self.payment_date_var.set(datetime.now().strftime("%Y-%m-%d"))
        self.payment_mode_combo.set("Cash")
        self.payment_remarks_entry.delete(0, 'end')
    
    def load_payment_history(self):
        # Clear tree
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)
        
        # Build query
        query = """SELECT fp.receipt_no, fp.admission_no, s.student_name, 
                          c.class_name, fp.amount_paid, fp.payment_date, 
                          fp.payment_mode, fp.remarks
                   FROM fee_payments fp
                   JOIN students s ON fp.student_id = s.id
                   JOIN classes c ON s.class_id = c.id
                   WHERE 1=1"""
        
        params = []
        
        admission_no = self.history_admission_entry.get().strip()
        if admission_no:
            query += " AND fp.admission_no LIKE ?"
            params.append(f"%{admission_no}%")
        
        date_from = self.history_date_from.get().strip()
        if date_from:
            query += " AND fp.payment_date >= ?"
            params.append(date_from)
        
        date_to = self.history_date_to.get().strip()
        if date_to:
            query += " AND fp.payment_date <= ?"
            params.append(date_to)
        
        query += " ORDER BY fp.payment_date DESC, fp.created_at DESC"
        
        payments = db.fetch_all(query, params)
        
        # Add to tree
        for payment in payments:
            self.history_tree.insert("", "end", values=payment)
    
    def export_history(self):
        from utils.excel_exporter import export_payments_to_excel
        
        # Get filtered data
        query = """SELECT fp.receipt_no, fp.admission_no, s.student_name, 
                          c.class_name, fp.amount_paid, fp.payment_date, 
                          fp.payment_mode, fp.remarks
                   FROM fee_payments fp
                   JOIN students s ON fp.student_id = s.id
                   JOIN classes c ON s.class_id = c.id
                   WHERE 1=1"""
        
        params = []
        
        admission_no = self.history_admission_entry.get().strip()
        if admission_no:
            query += " AND fp.admission_no LIKE ?"
            params.append(f"%{admission_no}%")
        
        date_from = self.history_date_from.get().strip()
        if date_from:
            query += " AND fp.payment_date >= ?"
            params.append(date_from)
        
        date_to = self.history_date_to.get().strip()
        if date_to:
            query += " AND fp.payment_date <= ?"
            params.append(date_to)
        
        query += " ORDER BY fp.payment_date DESC"
        
        payments = db.fetch_all(query, params)
        
        if payments:
            file_path = export_payments_to_excel(payments)
            messagebox.showinfo("Success", f"Data exported to:\n{file_path}")
        else:
            messagebox.showwarning("Warning", "No data to export")
    
    def search_receipts(self):
        # Clear tree
        for item in self.reprint_tree.get_children():
            self.reprint_tree.delete(item)
        
        # Build query based on search criteria
        query = """SELECT fp.receipt_no, fp.admission_no, s.student_name, 
                          c.class_name, fp.amount_paid, fp.payment_date, 
                          fp.payment_mode, fp.remarks
                   FROM fee_payments fp
                   JOIN students s ON fp.student_id = s.id
                   JOIN classes c ON s.class_id = c.id
                   WHERE 1=1"""
        
        params = []
        
        receipt_no = self.reprint_receipt_var.get().strip()
        admission_no = self.reprint_admission_var.get().strip()
        
        if receipt_no:
            query += " AND fp.receipt_no LIKE ?"
            params.append(f"%{receipt_no}%")
        
        if admission_no and not receipt_no:
            query += " AND fp.admission_no LIKE ?"
            params.append(f"%{admission_no}%")
        
        if not receipt_no and not admission_no:
            messagebox.showwarning("Warning", "Please enter receipt number or admission number")
            return
        
        query += " ORDER BY fp.payment_date DESC LIMIT 50"
        
        receipts = db.fetch_all(query, params)
        
        if receipts:
            for receipt in receipts:
                self.reprint_tree.insert("", "end", values=receipt)
        else:
            messagebox.showinfo("Info", "No receipts found matching the search criteria")
    
    def reprint_selected_receipt(self, event=None):
        selection = self.reprint_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a receipt first")
            return
        
        item = self.reprint_tree.item(selection[0])
        receipt_data = item['values']
        
        # Check if receipt_data has enough elements
        if not receipt_data or len(receipt_data) < 8:
            messagebox.showerror("Error", "Invalid receipt data selected")
            return
        
        try:
            # Get detailed receipt data from database
            detailed_data = db.fetch_one(
                """SELECT fp.receipt_no, fp.admission_no, s.student_name, 
                          c.class_name, fp.amount_paid, fp.payment_date, 
                          fp.payment_mode, s.total_fee, s.fee_paid, s.fee_balance
                   FROM fee_payments fp
                   JOIN students s ON fp.student_id = s.id
                   JOIN classes c ON s.class_id = c.id
                   WHERE fp.receipt_no = ?""",
                (receipt_data[0],)  # receipt_no is first column
            )
            
            if detailed_data and len(detailed_data) >= 10:
                # Prepare data for receipt generation
                receipt_info = {
                    'receipt_no': detailed_data[0],
                    'admission_no': detailed_data[1],
                    'student_name': detailed_data[2],
                    'class': detailed_data[3],
                    'amount_paid': detailed_data[4],
                    'payment_date': detailed_data[5],
                    'payment_mode': detailed_data[6],
                    'total_fee': detailed_data[7] if detailed_data[7] is not None else 0,
                    'fee_paid': detailed_data[8] if detailed_data[8] is not None else 0,
                    'fee_balance': detailed_data[9] if detailed_data[9] is not None else 0,
                    'operator_name': self.user_data['full_name']
                }
                
                # Generate new receipt
                receipt_path = generate_fee_receipt(receipt_info)
                
                # Open receipt in browser
                self.open_receipt_in_browser(receipt_path)
                
                messagebox.showinfo(
                    "Success", 
                    f"Receipt reprinted successfully!\n"
                    f"Receipt No: {receipt_info['receipt_no']}\n"
                    f"Receipt has been opened in your browser for printing/saving."
                )
            else:
                messagebox.showerror("Error", "Could not retrieve receipt details")
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to reprint receipt: {str(e)}")
    
    def clear_reprint_search(self):
        self.reprint_receipt_var.set("")
        self.reprint_admission_var.set("")
        
        # Clear tree
        for item in self.reprint_tree.get_children():
            self.reprint_tree.delete(item)