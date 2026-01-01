import customtkinter as ctk
from tkinter import messagebox
from database import db
import sys
import os

class LoginWindow(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # Configure window
        self.title("School ERP - Login")
        self.geometry("400x500")
        self.resizable(False, False)
        
        # Center window
        self.center_window()
        
        # Set appearance
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")
        
        # Create UI
        self.create_widgets()
        
        # Bind Enter key to login
        self.bind('<Return>', lambda event: self.login())
        
        # Store login result
        self.user_data = None
        
    def center_window(self):
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')
    
    def create_widgets(self):
        # Main frame
        main_frame = ctk.CTkFrame(self, corner_radius=15)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Title
        title_label = ctk.CTkLabel(
            main_frame,
            text="SCHOOL ERP SYSTEM",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title_label.pack(pady=(40, 10))
        
        subtitle_label = ctk.CTkLabel(
            main_frame,
            text="User Login",
            font=ctk.CTkFont(size=16)
        )
        subtitle_label.pack(pady=(0, 30))
        
        # Login form
        form_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        form_frame.pack(fill="both", expand=True, padx=40, pady=10)
        
        # Username
        ctk.CTkLabel(
            form_frame,
            text="Username",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(anchor="w", pady=(0, 5))
        
        self.username_var = ctk.StringVar()
        self.username_entry = ctk.CTkEntry(
            form_frame,
            textvariable=self.username_var,
            font=ctk.CTkFont(size=14),
            height=40,
            placeholder_text="Enter username"
        )
        self.username_entry.pack(fill="x", pady=(0, 15))
        
        # Password
        ctk.CTkLabel(
            form_frame,
            text="Password",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(anchor="w", pady=(0, 5))
        
        self.password_var = ctk.StringVar()
        self.password_entry = ctk.CTkEntry(
            form_frame,
            textvariable=self.password_var,
            font=ctk.CTkFont(size=14),
            height=40,
            placeholder_text="Enter password",
            show="•"
        )
        self.password_entry.pack(fill="x", pady=(0, 20))
        
        # Login button
        login_btn = ctk.CTkButton(
            form_frame,
            text="LOGIN",
            command=self.login,
            height=45,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color="#4CCD99",
            hover_color="#038C3E"
        )
        login_btn.pack(fill="x", pady=(0, 10))
        
        # Show/Hide password checkbox
        self.show_password_var = ctk.BooleanVar(value=False)
        show_password_check = ctk.CTkCheckBox(
            form_frame,
            text="Show Password",
            variable=self.show_password_var,
            command=self.toggle_password_visibility,
            font=ctk.CTkFont(size=12)
        )
        show_password_check.pack(anchor="w", pady=(0, 20))
        
        # Footer
        footer_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        footer_frame.pack(fill="x", padx=40, pady=(0, 20))
        
        ctk.CTkLabel(
            footer_frame,
            text="Default Admin: admin / admin123",
            font=ctk.CTkFont(size=11),
            text_color="gray"
        ).pack()
        
        # Version info
        version_label = ctk.CTkLabel(
            main_frame,
            text="v2.1.0",
            font=ctk.CTkFont(size=10),
            text_color="gray"
        )
        version_label.pack(side="bottom", pady=(0, 10))
        
        # Set focus to username field
        self.username_entry.focus_set()
    
    def toggle_password_visibility(self):
        if self.show_password_var.get():
            self.password_entry.configure(show="")
        else:
            self.password_entry.configure(show="•")
    
    def login(self):
        username = self.username_var.get().strip()
        password = self.password_var.get().strip()
        
        if not username or not password:
            messagebox.showerror("Error", "Please enter both username and password!")
            return
        
        # Authenticate user
        user_data = db.authenticate_user(username, password)
        
        if user_data:
            self.user_data = user_data
            self.destroy()  # Close login window
        else:
            messagebox.showerror("Login Failed", "Invalid username or password!")
            self.password_var.set("")
            self.password_entry.focus_set()
    
    def get_user_data(self):
        return self.user_data