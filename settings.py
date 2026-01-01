import customtkinter as ctk
from tkinter import ttk, messagebox
from database import db

class SettingsModule:
    def __init__(self, parent, user_data):
        self.parent = parent
        self.user_data = user_data
        self.parent.grid_columnconfigure(0, weight=1)
        self.parent.grid_rowconfigure(0, weight=1)
        
        # Main frame with tabs
        self.tabview = ctk.CTkTabview(self.parent)
        self.tabview.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        
        # Create tabs
        self.tabview.add("Session Management")
        self.tabview.add("Class Management")
        self.tabview.add("Fee Structure")
        self.tabview.add("System Settings")
        
        # Configure tabs
        for tab_name in ["Session Management", "Class Management", "Fee Structure", "System Settings"]:
            self.tabview.tab(tab_name).grid_columnconfigure(0, weight=1)
            self.tabview.tab(tab_name).grid_rowconfigure(0, weight=1)
        
        # Create tabs content
        self.create_session_tab()
        self.create_class_tab()
        self.create_fee_structure_tab()
        self.create_system_settings_tab()
        
        # Load initial data
        self.load_sessions()
        self.load_classes()
        self.load_fee_structures()
    
    def create_session_tab(self):
        tab = self.tabview.tab("Session Management")
        
        # Title
        title_frame = ctk.CTkFrame(tab, fg_color="transparent")
        title_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=(10, 5))
        title_frame.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(
            title_frame,
            text="Session Management",
            font=ctk.CTkFont(size=24, weight="bold")
        ).grid(row=0, column=0, sticky="w")
        
        ctk.CTkLabel(
            title_frame,
            text=f"Operator: {self.user_data['full_name']}",
            font=ctk.CTkFont(size=14),
            text_color="gray"
        ).grid(row=0, column=1, sticky="e")
        
        # Main frame with two columns
        main_frame = ctk.CTkFrame(tab)
        main_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        main_frame.grid_columnconfigure(0, weight=1)
        main_frame.grid_columnconfigure(1, weight=1)
        main_frame.grid_rowconfigure(0, weight=1)
        
        # Left frame - Add new session
        left_frame = ctk.CTkFrame(main_frame)
        left_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 5), pady=10)
        left_frame.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(
            left_frame,
            text="Add New Session",
            font=ctk.CTkFont(size=20, weight="bold")
        ).grid(row=0, column=0, sticky="w", padx=20, pady=(20, 10))
        
        # Session name
        ctk.CTkLabel(left_frame, text="Session Name:*", font=ctk.CTkFont(size=14)).grid(
            row=1, column=0, sticky="w", padx=20, pady=10
        )
        self.new_session_var = ctk.StringVar()
        self.new_session_entry = ctk.CTkEntry(
            left_frame,
            textvariable=self.new_session_var,
            font=ctk.CTkFont(size=14),
            placeholder_text="e.g., 2024-25"
        )
        self.new_session_entry.grid(row=2, column=0, sticky="ew", padx=20, pady=(0, 10))
        
        # Set as active session checkbox
        self.set_active_var = ctk.BooleanVar(value=False)
        self.set_active_check = ctk.CTkCheckBox(
            left_frame,
            text="Set as active session",
            variable=self.set_active_var,
            font=ctk.CTkFont(size=14)
        )
        self.set_active_check.grid(row=3, column=0, sticky="w", padx=20, pady=10)
        
        # Add button
        add_btn = ctk.CTkButton(
            left_frame,
            text="Add Session",
            command=self.add_session,
            height=45,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color="#4CCD99",
            hover_color="#038C3E"
        )
        add_btn.grid(row=4, column=0, padx=20, pady=20)
        
        # Right frame - Existing sessions
        right_frame = ctk.CTkFrame(main_frame)
        right_frame.grid(row=0, column=1, sticky="nsew", padx=(5, 0), pady=10)
        right_frame.grid_columnconfigure(0, weight=1)
        right_frame.grid_rowconfigure(1, weight=1)
        
        ctk.CTkLabel(
            right_frame,
            text="Existing Sessions",
            font=ctk.CTkFont(size=20, weight="bold")
        ).grid(row=0, column=0, sticky="w", padx=20, pady=(20, 10))
        
        # Create frame for treeview
        tree_frame = ctk.CTkFrame(right_frame)
        tree_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 10))
        tree_frame.grid_columnconfigure(0, weight=1)
        tree_frame.grid_rowconfigure(0, weight=1)
        
        # Treeview for sessions using ttk
        columns = ("Session Name", "Status", "Created")
        self.session_tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show="headings",
            height=10
        )
        self.session_tree.grid(row=0, column=0, sticky="nsew")
        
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
            self.session_tree.heading(col, text=col)
            self.session_tree.column(col, width=150, anchor="center")
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.session_tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.session_tree.configure(yscrollcommand=scrollbar.set)
        
        # Action buttons for sessions
        action_frame = ctk.CTkFrame(right_frame, fg_color="transparent")
        action_frame.grid(row=2, column=0, sticky="ew", padx=20, pady=(0, 20))
        
        set_active_btn = ctk.CTkButton(
            action_frame,
            text="Set as Active",
            command=self.set_active_session,
            width=120,
            fg_color="#2196F3"
        )
        set_active_btn.pack(side="left", padx=(0, 10))
        
        delete_btn = ctk.CTkButton(
            action_frame,
            text="Delete",
            command=self.delete_session,
            width=120,
            fg_color="#F44336"
        )
        delete_btn.pack(side="left")
    
    def create_class_tab(self):
        tab = self.tabview.tab("Class Management")
        
        # Title
        title_frame = ctk.CTkFrame(tab, fg_color="transparent")
        title_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=(10, 5))
        title_frame.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(
            title_frame,
            text="Class Management",
            font=ctk.CTkFont(size=24, weight="bold")
        ).grid(row=0, column=0, sticky="w")
        
        ctk.CTkLabel(
            title_frame,
            text=f"Operator: {self.user_data['full_name']}",
            font=ctk.CTkFont(size=14),
            text_color="gray"
        ).grid(row=0, column=1, sticky="e")
        
        # Main frame with two columns
        main_frame = ctk.CTkFrame(tab)
        main_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        main_frame.grid_columnconfigure(0, weight=1)
        main_frame.grid_columnconfigure(1, weight=1)
        main_frame.grid_rowconfigure(0, weight=1)
        
        # Left frame - Add/Edit class
        left_frame = ctk.CTkFrame(main_frame)
        left_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 5), pady=10)
        left_frame.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(
            left_frame,
            text="Add/Edit Class",
            font=ctk.CTkFont(size=20, weight="bold")
        ).grid(row=0, column=0, sticky="w", padx=20, pady=(20, 10))
        
        # Class name
        ctk.CTkLabel(left_frame, text="Class Name:*", font=ctk.CTkFont(size=14)).grid(
            row=1, column=0, sticky="w", padx=20, pady=10
        )
        self.class_name_var = ctk.StringVar()
        self.class_name_entry = ctk.CTkEntry(
            left_frame,
            textvariable=self.class_name_var,
            font=ctk.CTkFont(size=14)
        )
        self.class_name_entry.grid(row=2, column=0, sticky="ew", padx=20, pady=(0, 10))
        
        # Class code
        ctk.CTkLabel(left_frame, text="Class Code:", font=ctk.CTkFont(size=14)).grid(
            row=3, column=0, sticky="w", padx=20, pady=10
        )
        self.class_code_var = ctk.StringVar()
        self.class_code_entry = ctk.CTkEntry(
            left_frame,
            textvariable=self.class_code_var,
            font=ctk.CTkFont(size=14),
            placeholder_text="Auto-generated if empty"
        )
        self.class_code_entry.grid(row=4, column=0, sticky="ew", padx=20, pady=(0, 10))
        
        # Buttons
        button_frame = ctk.CTkFrame(left_frame, fg_color="transparent")
        button_frame.grid(row=5, column=0, sticky="ew", padx=20, pady=20)
        button_frame.grid_columnconfigure(0, weight=1)
        button_frame.grid_columnconfigure(1, weight=1)
        
        save_btn = ctk.CTkButton(
            button_frame,
            text="Save",
            command=self.save_class,
            height=45,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color="#4CCD99",
            hover_color="#038C3E"
        )
        save_btn.grid(row=0, column=0, padx=(0, 10))
        
        clear_btn = ctk.CTkButton(
            button_frame,
            text="Clear",
            command=self.clear_class_form,
            height=45,
            font=ctk.CTkFont(size=16)
        )
        clear_btn.grid(row=0, column=1)
        
        # Store current class ID for editing
        self.current_class_id = None
        
        # Right frame - Existing classes
        right_frame = ctk.CTkFrame(main_frame)
        right_frame.grid(row=0, column=1, sticky="nsew", padx=(5, 0), pady=10)
        right_frame.grid_columnconfigure(0, weight=1)
        right_frame.grid_rowconfigure(1, weight=1)
        
        ctk.CTkLabel(
            right_frame,
            text="Existing Classes",
            font=ctk.CTkFont(size=20, weight="bold")
        ).grid(row=0, column=0, sticky="w", padx=20, pady=(20, 10))
        
        # Create frame for treeview
        tree_frame = ctk.CTkFrame(right_frame)
        tree_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 10))
        tree_frame.grid_columnconfigure(0, weight=1)
        tree_frame.grid_rowconfigure(0, weight=1)
        
        # Treeview for classes using ttk
        columns = ("Class Name", "Class Code", "Created")
        self.class_tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show="headings",
            height=10
        )
        self.class_tree.grid(row=0, column=0, sticky="nsew")
        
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
            self.class_tree.heading(col, text=col)
            self.class_tree.column(col, width=150, anchor="center")
        
        # Bind double-click for editing
        self.class_tree.bind("<Double-1>", self.edit_class)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.class_tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.class_tree.configure(yscrollcommand=scrollbar.set)
        
        # Action buttons for classes
        action_frame = ctk.CTkFrame(right_frame, fg_color="transparent")
        action_frame.grid(row=2, column=0, sticky="ew", padx=20, pady=(0, 20))
        
        delete_class_btn = ctk.CTkButton(
            action_frame,
            text="Delete Class",
            command=self.delete_class,
            width=120,
            fg_color="#F44336"
        )
        delete_class_btn.pack()
    
    def create_fee_structure_tab(self):
        tab = self.tabview.tab("Fee Structure")
        
        # Title
        title_frame = ctk.CTkFrame(tab, fg_color="transparent")
        title_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=(10, 5))
        title_frame.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(
            title_frame,
            text="Fee Structure Management",
            font=ctk.CTkFont(size=24, weight="bold")
        ).grid(row=0, column=0, sticky="w")
        
        ctk.CTkLabel(
            title_frame,
            text=f"Operator: {self.user_data['full_name']}",
            font=ctk.CTkFont(size=14),
            text_color="gray"
        ).grid(row=0, column=1, sticky="e")
        
        # Main frame
        main_frame = ctk.CTkScrollableFrame(tab)
        main_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        main_frame.grid_columnconfigure(0, weight=1)
        
        # Selection frame
        selection_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        selection_frame.grid(row=0, column=0, sticky="ew", pady=(0, 20))
        
        ctk.CTkLabel(selection_frame, text="Session:", font=ctk.CTkFont(size=14)).grid(
            row=0, column=0, padx=(0, 10), pady=5
        )
        self.fee_session_combo = ctk.CTkComboBox(
            selection_frame,
            font=ctk.CTkFont(size=14),
            width=150,
            state="readonly"
        )
        self.fee_session_combo.grid(row=0, column=1, padx=(0, 20), pady=5)
        
        ctk.CTkLabel(selection_frame, text="Class:", font=ctk.CTkFont(size=14)).grid(
            row=0, column=2, padx=(0, 10), pady=5
        )
        self.fee_class_combo = ctk.CTkComboBox(
            selection_frame,
            font=ctk.CTkFont(size=14),
            width=150,
            state="readonly"
        )
        self.fee_class_combo.grid(row=0, column=3, padx=(0, 20), pady=5)
        
        load_btn = ctk.CTkButton(
            selection_frame,
            text="Load/New",
            command=self.load_fee_structure,
            width=100
        )
        load_btn.grid(row=0, column=4, padx=(0, 20))
        
        # Fee structure form
        form_frame = ctk.CTkFrame(main_frame)
        form_frame.grid(row=1, column=0, sticky="ew", pady=(0, 20))
        form_frame.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(
            form_frame,
            text="Fee Components",
            font=ctk.CTkFont(size=18, weight="bold")
        ).grid(row=0, column=0, columnspan=2, sticky="w", padx=20, pady=(20, 10))
        
        # Fee fields
        self.fee_vars = {}
        fee_fields = [
            ("Tuition Fee", "tuition_fee"),
            ("Admission Fee", "admission_fee"),
            ("Exam Fee", "exam_fee"),
            ("Library Fee", "library_fee"),
            ("Other Fee", "other_fee")
        ]
        
        for i, (label, key) in enumerate(fee_fields):
            ctk.CTkLabel(form_frame, text=f"{label}:", font=ctk.CTkFont(size=14)).grid(
                row=i+1, column=0, sticky="w", padx=20, pady=10
            )
            
            self.fee_vars[key] = ctk.StringVar(value="0")
            entry = ctk.CTkEntry(
                form_frame,
                textvariable=self.fee_vars[key],
                font=ctk.CTkFont(size=14),
                width=200
            )
            entry.grid(row=i+1, column=1, sticky="w", padx=20, pady=10)
            
            # Bind to calculate total fee
            entry.bind("<KeyRelease>", self.calculate_total_fee)
        
        # Other fee name
        ctk.CTkLabel(form_frame, text="Other Fee Name:", font=ctk.CTkFont(size=14)).grid(
            row=len(fee_fields)+1, column=0, sticky="w", padx=20, pady=10
        )
        self.other_fee_name_var = ctk.StringVar()
        self.other_fee_name_entry = ctk.CTkEntry(
            form_frame,
            textvariable=self.other_fee_name_var,
            font=ctk.CTkFont(size=14),
            width=200,
            placeholder_text="e.g., Sports Fee, Computer Fee"
        )
        self.other_fee_name_entry.grid(row=len(fee_fields)+1, column=1, sticky="w", padx=20, pady=10)
        
        # Total fee
        ctk.CTkLabel(form_frame, text="Total Fee:", font=ctk.CTkFont(size=16, weight="bold")).grid(
            row=len(fee_fields)+2, column=0, sticky="w", padx=20, pady=20
        )
        self.total_fee_var = ctk.StringVar(value="0.00")
        self.total_fee_label = ctk.CTkLabel(
            form_frame,
            textvariable=self.total_fee_var,
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="#4CCD99"
        )
        self.total_fee_label.grid(row=len(fee_fields)+2, column=1, sticky="w", padx=20, pady=20)
        
        # Active checkbox
        self.fee_active_var = ctk.BooleanVar(value=True)
        self.fee_active_check = ctk.CTkCheckBox(
            form_frame,
            text="Active (available for new admissions)",
            variable=self.fee_active_var,
            font=ctk.CTkFont(size=14)
        )
        self.fee_active_check.grid(row=len(fee_fields)+3, column=0, columnspan=2, sticky="w", padx=20, pady=10)
        
        # Save button
        save_fee_btn = ctk.CTkButton(
            main_frame,
            text="Save Fee Structure",
            command=self.save_fee_structure,
            height=50,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color="#4CCD99",
            hover_color="#038C3E"
        )
        save_fee_btn.grid(row=2, column=0, pady=20)
        
        # Store current fee structure ID
        self.current_fee_structure_id = None
        
        # Load sessions and classes
        self.load_fee_selections()
    
    def create_system_settings_tab(self):
        tab = self.tabview.tab("System Settings")
        
        # Title
        title_frame = ctk.CTkFrame(tab, fg_color="transparent")
        title_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=(10, 5))
        title_frame.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(
            title_frame,
            text="System Settings",
            font=ctk.CTkFont(size=24, weight="bold")
        ).grid(row=0, column=0, sticky="w")
        
        ctk.CTkLabel(
            title_frame,
            text=f"Operator: {self.user_data['full_name']}",
            font=ctk.CTkFont(size=14),
            text_color="gray"
        ).grid(row=0, column=1, sticky="e")
        
        # Main frame
        main_frame = ctk.CTkScrollableFrame(tab)
        main_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        main_frame.grid_columnconfigure(1, weight=1)
        
        # School settings
        ctk.CTkLabel(
            main_frame,
            text="School Information",
            font=ctk.CTkFont(size=18, weight="bold")
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 20))
        
        # Settings fields
        self.settings_vars = {}
        settings_fields = [
            ("School Name", "school_name"),
            ("School Address", "school_address"),
            ("School Phone", "school_phone"),
            ("School Email", "school_email"),
            ("Receipt Prefix", "receipt_prefix"),
            ("Currency Symbol", "currency")
        ]
        
        for i, (label, key) in enumerate(settings_fields):
            ctk.CTkLabel(main_frame, text=f"{label}:", font=ctk.CTkFont(size=14)).grid(
                row=i+1, column=0, sticky="w", padx=20, pady=10
            )
            
            self.settings_vars[key] = ctk.StringVar()
            entry = ctk.CTkEntry(
                main_frame,
                textvariable=self.settings_vars[key],
                font=ctk.CTkFont(size=14),
                width=300
            )
            entry.grid(row=i+1, column=1, sticky="w", padx=20, pady=10)
        
        # Additional settings
        ctk.CTkLabel(
            main_frame,
            text="Additional Information",
            font=ctk.CTkFont(size=18, weight="bold")
        ).grid(row=len(settings_fields)+1, column=0, columnspan=2, sticky="w", pady=(20, 10))
        
        # Add more fields for receipt customization
        additional_fields = [
            ("Principal Name", "principal_name"),
            ("Website", "website"),
            ("GST Number", "gst_number"),
            ("Bank Account", "bank_account"),
            ("Bank Name", "bank_name"),
            ("IFSC Code", "ifsc_code")
        ]
        
        for i, (label, key) in enumerate(additional_fields):
            ctk.CTkLabel(main_frame, text=f"{label}:", font=ctk.CTkFont(size=14)).grid(
                row=len(settings_fields)+2+i, column=0, sticky="w", padx=20, pady=10
            )
            
            self.settings_vars[key] = ctk.StringVar()
            entry = ctk.CTkEntry(
                main_frame,
                textvariable=self.settings_vars[key],
                font=ctk.CTkFont(size=14),
                width=300,
                placeholder_text=f"Enter {label}"
            )
            entry.grid(row=len(settings_fields)+2+i, column=1, sticky="w", padx=20, pady=10)
        
        # Load current settings
        self.load_system_settings()
        
        # Note about settings
        note_frame = ctk.CTkFrame(main_frame, fg_color="#FFF3CD")
        note_frame.grid(row=len(settings_fields)+len(additional_fields)+3, column=0, columnspan=2, sticky="ew", padx=20, pady=20)
        
        note_label = ctk.CTkLabel(
            note_frame,
            text="💡 Note: All changes will be reflected in receipts and reports immediately.",
            font=ctk.CTkFont(size=12),
            text_color="#856404",
            wraplength=500
        )
        note_label.pack(padx=20, pady=15)
        
        # Save button
        save_settings_btn = ctk.CTkButton(
            main_frame,
            text="Save Settings",
            command=self.save_system_settings,
            height=50,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color="#2196F3",
            hover_color="#0D47A1"
        )
        save_settings_btn.grid(row=len(settings_fields)+len(additional_fields)+4, column=0, columnspan=2, pady=30)
        
        # Database actions
        ctk.CTkLabel(
            main_frame,
            text="Database Actions",
            font=ctk.CTkFont(size=18, weight="bold")
        ).grid(row=len(settings_fields)+len(additional_fields)+5, column=0, columnspan=2, sticky="w", pady=(20, 10))
        
        action_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        action_frame.grid(row=len(settings_fields)+len(additional_fields)+6, column=0, columnspan=2, sticky="ew", pady=(0, 20))
        
        backup_btn = ctk.CTkButton(
            action_frame,
            text="Backup Database",
            command=self.backup_database,
            width=150,
            fg_color="#FF9800",
            text_color="black"
        )
        backup_btn.pack(side="left", padx=(0, 10))
        
        restore_btn = ctk.CTkButton(
            action_frame,
            text="Restore Database",
            command=self.restore_database,
            width=150,
            fg_color="#9C27B0"
        )
        restore_btn.pack(side="left", padx=(0, 10))
        
        reset_btn = ctk.CTkButton(
            action_frame,
            text="Reset Demo Data",
            command=self.reset_demo_data,
            width=150,
            fg_color="#F44336"
        )
        reset_btn.pack(side="left")
    
    def load_sessions(self):
        # Clear tree
        for item in self.session_tree.get_children():
            self.session_tree.delete(item)
        
        # Load sessions
        sessions = db.fetch_all("SELECT * FROM sessions ORDER BY session_name")
        
        for session in sessions:
            status = "Active" if session[2] else "Inactive"
            self.session_tree.insert("", "end", values=(session[1], status, session[3]))
    
    def load_classes(self):
        # Clear tree
        for item in self.class_tree.get_children():
            self.class_tree.delete(item)
        
        # Load classes
        classes = db.fetch_all("SELECT * FROM classes ORDER BY id")
        
        for class_data in classes:
            self.class_tree.insert("", "end", values=(class_data[1], class_data[2], class_data[3]))
    
    def load_fee_structures(self):
        # This is called from load_fee_structure
        pass
    
    def load_fee_selections(self):
        # Load sessions
        sessions = db.fetch_all("SELECT session_name FROM sessions ORDER BY session_name DESC")
        session_names = [s[0] for s in sessions]
        self.fee_session_combo.configure(values=session_names)
        if session_names:
            self.fee_session_combo.set(session_names[0])
        
        # Load classes
        classes = db.fetch_all("SELECT class_name FROM classes ORDER BY id")
        class_names = [c[0] for c in classes]
        self.fee_class_combo.configure(values=class_names)
        if class_names:
            self.fee_class_combo.set(class_names[0])
    
    def load_system_settings(self):
        settings = db.fetch_all("SELECT setting_key, setting_value FROM system_settings")
        
        for key, value in settings:
            if key in self.settings_vars:
                self.settings_vars[key].set(value if value else "")
        
        # Also load additional settings that might not exist yet
        additional_keys = [
            'principal_name', 'website', 'gst_number',
            'bank_account', 'bank_name', 'ifsc_code'
        ]
        
        for key in additional_keys:
            if key not in self.settings_vars:
                self.settings_vars[key] = ctk.StringVar()
            
            # Check if setting exists in database
            existing = db.fetch_one(
                "SELECT setting_value FROM system_settings WHERE setting_key = ?",
                (key,)
            )
            if existing:
                self.settings_vars[key].set(existing[0] if existing[0] else "")
    
    def add_session(self):
        session_name = self.new_session_var.get().strip()
        if not session_name:
            messagebox.showerror("Error", "Session name is required!")
            return
        
        try:
            # Check if session already exists
            existing = db.fetch_one("SELECT id FROM sessions WHERE session_name = ?", (session_name,))
            if existing:
                messagebox.showerror("Error", "Session already exists!")
                return
            
            # If setting as active, deactivate other sessions
            if self.set_active_var.get():
                db.execute_query("UPDATE sessions SET is_active = 0")
            
            # Insert new session
            db.execute_query(
                "INSERT INTO sessions (session_name, is_active) VALUES (?, ?)",
                (session_name, 1 if self.set_active_var.get() else 0)
            )
            
            messagebox.showinfo("Success", "Session added successfully!")
            self.new_session_var.set("")
            self.set_active_var.set(False)
            self.load_sessions()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add session: {str(e)}")
    
    def set_active_session(self):
        selection = self.session_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a session first")
            return
        
        item = self.session_tree.item(selection[0])
        session_name = item['values'][0]
        
        try:
            # Deactivate all sessions
            db.execute_query("UPDATE sessions SET is_active = 0")
            
            # Activate selected session
            db.execute_query("UPDATE sessions SET is_active = 1 WHERE session_name = ?", (session_name,))
            
            messagebox.showinfo("Success", f"'{session_name}' set as active session")
            self.load_sessions()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to set active session: {str(e)}")
    
    def delete_session(self):
        selection = self.session_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a session first")
            return
        
        item = self.session_tree.item(selection[0])
        session_name = item['values'][0]
        
        # Check if session has students
        count = db.fetch_one(
            "SELECT COUNT(*) FROM students WHERE session_id IN (SELECT id FROM sessions WHERE session_name = ?)",
            (session_name,)
        )[0]
        
        if count > 0:
            messagebox.showerror("Error", f"Cannot delete session '{session_name}' because it has {count} student(s) enrolled!")
            return
        
        # Confirm deletion
        if not messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete session '{session_name}'?"):
            return
        
        try:
            db.execute_query("DELETE FROM sessions WHERE session_name = ?", (session_name,))
            messagebox.showinfo("Success", "Session deleted successfully!")
            self.load_sessions()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete session: {str(e)}")
    
    def save_class(self):
        class_name = self.class_name_var.get().strip()
        if not class_name:
            messagebox.showerror("Error", "Class name is required!")
            return
        
        class_code = self.class_code_var.get().strip()
        if not class_code:
            # Auto-generate code
            class_code = class_name.upper().replace(' ', '_')
        
        try:
            if self.current_class_id:
                # Update existing class
                db.execute_query(
                    "UPDATE classes SET class_name = ?, class_code = ? WHERE id = ?",
                    (class_name, class_code, self.current_class_id)
                )
                messagebox.showinfo("Success", "Class updated successfully!")
            else:
                # Check if class already exists
                existing = db.fetch_one("SELECT id FROM classes WHERE class_name = ?", (class_name,))
                if existing:
                    messagebox.showerror("Error", "Class already exists!")
                    return
                
                # Insert new class
                db.execute_query(
                    "INSERT INTO classes (class_name, class_code) VALUES (?, ?)",
                    (class_name, class_code)
                )
                messagebox.showinfo("Success", "Class added successfully!")
            
            self.clear_class_form()
            self.load_classes()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save class: {str(e)}")
    
    def edit_class(self, event):
        selection = self.class_tree.selection()
        if not selection:
            return
        
        item = self.class_tree.item(selection[0])
        class_name = item['values'][0]
        
        # Get class details
        class_data = db.fetch_one("SELECT id, class_name, class_code FROM classes WHERE class_name = ?", (class_name,))
        
        if class_data:
            self.current_class_id = class_data[0]
            self.class_name_var.set(class_data[1])
            self.class_code_var.set(class_data[2])
    
    def clear_class_form(self):
        self.current_class_id = None
        self.class_name_var.set("")
        self.class_code_var.set("")
    
    def delete_class(self):
        selection = self.class_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a class first")
            return
        
        item = self.class_tree.item(selection[0])
        class_name = item['values'][0]
        
        # Check if class has students
        count = db.fetch_one(
            "SELECT COUNT(*) FROM students WHERE class_id IN (SELECT id FROM classes WHERE class_name = ?)",
            (class_name,)
        )[0]
        
        if count > 0:
            messagebox.showerror("Error", f"Cannot delete class '{class_name}' because it has {count} student(s) enrolled!")
            return
        
        # Confirm deletion
        if not messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete class '{class_name}'?"):
            return
        
        try:
            db.execute_query("DELETE FROM classes WHERE class_name = ?", (class_name,))
            messagebox.showinfo("Success", "Class deleted successfully!")
            self.load_classes()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete class: {str(e)}")
    
    def load_fee_structure(self):
        session_name = self.fee_session_combo.get()
        class_name = self.fee_class_combo.get()
        
        if not session_name or not class_name:
            messagebox.showwarning("Warning", "Please select both session and class")
            return
        
        # Get session and class IDs
        session_data = db.fetch_one("SELECT id FROM sessions WHERE session_name = ?", (session_name,))
        class_data = db.fetch_one("SELECT id FROM classes WHERE class_name = ?", (class_name,))
        
        if not session_data or not class_data:
            messagebox.showerror("Error", "Invalid session or class selected")
            return
        
        session_id = session_data[0]
        class_id = class_data[0]
        
        # Try to load existing fee structure
        fee_data = db.fetch_one(
            """SELECT id, tuition_fee, admission_fee, exam_fee, 
                      library_fee, other_fee, other_fee_name, 
                      total_fee, is_active
               FROM class_fee_structure 
               WHERE class_id = ? AND session_id = ?""",
            (class_id, session_id)
        )
        
        self.current_fee_structure_id = None
        
        if fee_data:
            self.current_fee_structure_id = fee_data[0]
            self.fee_vars['tuition_fee'].set(str(fee_data[1]))
            self.fee_vars['admission_fee'].set(str(fee_data[2]))
            self.fee_vars['exam_fee'].set(str(fee_data[3]))
            self.fee_vars['library_fee'].set(str(fee_data[4]))
            self.fee_vars['other_fee'].set(str(fee_data[5]))
            self.other_fee_name_var.set(fee_data[6] if fee_data[6] else "")
            self.total_fee_var.set(f"{fee_data[7]:,.2f}")
            self.fee_active_var.set(bool(fee_data[8]))
        else:
            # Reset form for new entry
            for key in self.fee_vars:
                self.fee_vars[key].set("0")
            self.other_fee_name_var.set("")
            self.total_fee_var.set("0.00")
            self.fee_active_var.set(True)
        
        self.calculate_total_fee()
    
    def calculate_total_fee(self, event=None):
        try:
            total = 0
            for key in self.fee_vars:
                value = self.fee_vars[key].get().strip()
                if value:
                    total += float(value)
            
            self.total_fee_var.set(f"{total:,.2f}")
        except:
            self.total_fee_var.set("0.00")
    
    def save_fee_structure(self):
        session_name = self.fee_session_combo.get()
        class_name = self.fee_class_combo.get()
        
        if not session_name or not class_name:
            messagebox.showerror("Error", "Please select both session and class")
            return
        
        # Validate fee amounts
        try:
            fees = {}
            for key, var in self.fee_vars.items():
                value = var.get().strip()
                fees[key] = float(value) if value else 0.0
            
            total_fee = sum(fees.values())
            
        except ValueError:
            messagebox.showerror("Error", "Invalid fee amounts. Please enter numbers only.")
            return
        
        # Get session and class IDs
        session_data = db.fetch_one("SELECT id FROM sessions WHERE session_name = ?", (session_name,))
        class_data = db.fetch_one("SELECT id FROM classes WHERE class_name = ?", (class_name,))
        
        if not session_data or not class_data:
            messagebox.showerror("Error", "Invalid session or class selected")
            return
        
        session_id = session_data[0]
        class_id = class_data[0]
        
        try:
            if self.current_fee_structure_id:
                # Update existing fee structure
                db.execute_query(
                    """UPDATE class_fee_structure 
                       SET tuition_fee = ?, admission_fee = ?, exam_fee = ?,
                           library_fee = ?, other_fee = ?, other_fee_name = ?,
                           total_fee = ?, is_active = ?
                       WHERE id = ?""",
                    (
                        fees['tuition_fee'], fees['admission_fee'], fees['exam_fee'],
                        fees['library_fee'], fees['other_fee'], self.other_fee_name_var.get(),
                        total_fee, 1 if self.fee_active_var.get() else 0,
                        self.current_fee_structure_id
                    )
                )
                messagebox.showinfo("Success", "Fee structure updated successfully!")
            else:
                # Insert new fee structure
                # Check if already exists
                existing = db.fetch_one(
                    "SELECT id FROM class_fee_structure WHERE class_id = ? AND session_id = ?",
                    (class_id, session_id)
                )
                
                if existing:
                    messagebox.showerror("Error", "Fee structure already exists for this class and session!")
                    return
                
                db.execute_query(
                    """INSERT INTO class_fee_structure (
                        class_id, session_id, tuition_fee, admission_fee,
                        exam_fee, library_fee, other_fee, other_fee_name,
                        total_fee, is_active
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (
                        class_id, session_id, fees['tuition_fee'], fees['admission_fee'],
                        fees['exam_fee'], fees['library_fee'], fees['other_fee'],
                        self.other_fee_name_var.get(), total_fee,
                        1 if self.fee_active_var.get() else 0
                    )
                )
                messagebox.showinfo("Success", "Fee structure saved successfully!")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save fee structure: {str(e)}")
    
    def save_system_settings(self):
        try:
            for key, var in self.settings_vars.items():
                value = var.get().strip()
                db.execute_query(
                    "INSERT OR REPLACE INTO system_settings (setting_key, setting_value) VALUES (?, ?)",
                    (key, value)
                )
            
            messagebox.showinfo("Success", "Settings saved successfully! These will appear on all receipts and reports.")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save settings: {str(e)}")
    
    def backup_database(self):
        import shutil
        from datetime import datetime
        
        try:
            # Create backup filename with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_file = f"school_erp_backup_{timestamp}.db"
            
            # Copy database file
            shutil.copy2("school_erp.db", backup_file)
            
            messagebox.showinfo("Success", f"Database backed up to:\n{backup_file}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to backup database: {str(e)}")
    
    def restore_database(self):
        from tkinter import filedialog
        
        try:
            file_path = filedialog.askopenfilename(
                title="Select backup file",
                filetypes=[("Database files", "*.db"), ("All files", "*.*")]
            )
            
            if file_path:
                import shutil
                shutil.copy2(file_path, "school_erp.db")
                messagebox.showinfo("Success", "Database restored successfully!\nPlease restart the application.")
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to restore database: {str(e)}")
    
    def reset_demo_data(self):
        if not messagebox.askyesno(
            "Confirm Reset", 
            "This will reset all data to demo state.\nAll current data will be lost!\n\nAre you sure?"
        ):
            return
        
        try:
            # Close current database
            import os
            if os.path.exists("school_erp.db"):
                os.remove("school_erp.db")
            
            # Reinitialize database
            from database import Database
            db = Database()
            
            messagebox.showinfo(
                "Success", 
                "Demo data reset successfully!\nApplication will now close.\nPlease restart."
            )
            
            # Close application
            self.parent.winfo_toplevel().destroy()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to reset data: {str(e)}")