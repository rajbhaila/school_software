import customtkinter as ctk
from tkinter import ttk
from database import db
from datetime import datetime, date
import pandas as pd

class DashboardModule:
    def __init__(self, parent):
        self.parent = parent
        self.parent.grid_columnconfigure(0, weight=1)
        self.parent.grid_rowconfigure(1, weight=1)
        
        # Title
        title_frame = ctk.CTkFrame(self.parent, fg_color="transparent")
        title_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=(10, 5))
        title_frame.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(
            title_frame,
            text="Dashboard",
            font=ctk.CTkFont(size=28, weight="bold")
        ).grid(row=0, column=0, sticky="w")
        
        # Stats cards
        self.create_stats_cards()
        
        # Recent transactions
        self.create_recent_transactions()
        
        # Refresh button
        refresh_btn = ctk.CTkButton(
            self.parent,
            text="🔄 Refresh Dashboard",
            command=self.refresh_stats,
            height=40,
            corner_radius=10
        )
        refresh_btn.grid(row=3, column=0, padx=20, pady=10, sticky="e")
        
        # Initial load
        self.refresh_stats()
    
    def create_stats_cards(self):
        cards_frame = ctk.CTkFrame(self.parent, fg_color="transparent")
        cards_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=10)
        
        for i in range(4):
            cards_frame.grid_columnconfigure(i, weight=1)
        
        # Card colors
        card_colors = [
            ("#4CCD99", "#038C3E"),  # Green
            ("#FFC107", "#FF9800"),  # Orange
            ("#2196F3", "#0D47A1"),  # Blue
            ("#9C27B0", "#4A148C")   # Purple
        ]
        
        self.card_widgets = []
        
        for i, (title, bg_color, fg_color) in enumerate([
            ("Total Students", *card_colors[0]),
            ("Total Fee Assigned", *card_colors[1]),
            ("Total Fee Collected", *card_colors[2]),
            ("Pending Fee", *card_colors[3])
        ]):
            card = ctk.CTkFrame(
                cards_frame,
                fg_color=bg_color,
                corner_radius=15,
                height=120
            )
            card.grid(row=0, column=i, padx=10, pady=5, sticky="nsew")
            
            # Title
            title_label = ctk.CTkLabel(
                card,
                text=title,
                font=ctk.CTkFont(size=16, weight="bold"),
                text_color=fg_color
            )
            title_label.pack(pady=(20, 5))
            
            # Value
            value_label = ctk.CTkLabel(
                card,
                text="0",
                font=ctk.CTkFont(size=32, weight="bold"),
                text_color=fg_color
            )
            value_label.pack()
            
            self.card_widgets.append(value_label)
    
    def create_recent_transactions(self):
        # Recent transactions frame
        trans_frame = ctk.CTkFrame(self.parent)
        trans_frame.grid(row=2, column=0, sticky="nsew", padx=20, pady=10)
        trans_frame.grid_columnconfigure(0, weight=1)
        trans_frame.grid_rowconfigure(1, weight=1)
        
        # Title
        ctk.CTkLabel(
            trans_frame,
            text="Recent Fee Collections",
            font=ctk.CTkFont(size=20, weight="bold")
        ).grid(row=0, column=0, sticky="w", padx=20, pady=(15, 10))
        
        # Create a frame for treeview and scrollbar
        tree_frame = ctk.CTkFrame(trans_frame)
        tree_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 20))
        tree_frame.grid_columnconfigure(0, weight=1)
        tree_frame.grid_rowconfigure(0, weight=1)
        
        # Create treeview using ttk (compatible with tkinter)
        columns = ("Receipt No", "Student Name", "Class", "Amount", "Date", "Mode")
        self.tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show="headings",
            height=8
        )
        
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
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150, anchor="center")
        
        self.tree.grid(row=0, column=0, sticky="nsew")
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=scrollbar.set)
    
    def refresh_stats(self):
        # Get active session
        session = db.get_active_session()
        session_id = session[0] if session else None
        
        # Total Students
        total_students = db.fetch_one(
            "SELECT COUNT(*) FROM students WHERE session_id = ? AND is_active = 1",
            (session_id,)
        )[0] if session_id else 0
        
        # Total Fee Assigned
        total_fee_assigned = db.fetch_one(
            "SELECT COALESCE(SUM(total_fee), 0) FROM students WHERE session_id = ? AND is_active = 1",
            (session_id,)
        )[0] if session_id else 0
        
        # Total Fee Collected
        total_fee_collected = db.fetch_one(
            """SELECT COALESCE(SUM(fp.amount_paid), 0) 
               FROM fee_payments fp
               JOIN students s ON fp.student_id = s.id
               WHERE s.session_id = ?""",
            (session_id,)
        )[0] if session_id else 0
        
        # Pending Fee
        pending_fee = total_fee_assigned - total_fee_collected
        
        # Update cards
        self.card_widgets[0].configure(text=str(total_students))
        self.card_widgets[1].configure(text=f"₹{total_fee_assigned:,.2f}")
        self.card_widgets[2].configure(text=f"₹{total_fee_collected:,.2f}")
        self.card_widgets[3].configure(text=f"₹{pending_fee:,.2f}")
        
        # Update recent transactions
        self.update_recent_transactions()
    
    def update_recent_transactions(self):
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Get recent transactions
        transactions = db.fetch_all(
            """SELECT fp.receipt_no, s.student_name, c.class_name, 
                      fp.amount_paid, fp.payment_date, fp.payment_mode
               FROM fee_payments fp
               JOIN students s ON fp.student_id = s.id
               JOIN classes c ON s.class_id = c.id
               ORDER BY fp.created_at DESC LIMIT 10"""
        )
        
        # Add to treeview
        for trans in transactions:
            self.tree.insert("", "end", values=trans)