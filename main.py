import customtkinter as ctk
from modules.dashboard import DashboardModule
from modules.admission import AdmissionModule
from modules.fee_collection import FeeCollectionModule
from modules.reports import ReportsModule
from modules.settings import SettingsModule
from modules.user_management import UserManagementModule
import sys
import os

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

class SchoolERP(ctk.CTk):
    def __init__(self, user_data):
        super().__init__()
        
        self.user_data = user_data
        
        # Configure window
        self.title("School/College ERP System")
        self.geometry("1300x750")
        self.minsize(1200, 700)
        
        # Set appearance
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")
        
        # Configure grid
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # Create sidebar
        self.create_sidebar()
        
        # Create main content area
        self.main_container = ctk.CTkFrame(self, corner_radius=0)
        self.main_container.grid(row=0, column=1, sticky="nsew", padx=(0, 10), pady=10)
        self.main_container.grid_columnconfigure(0, weight=1)
        self.main_container.grid_rowconfigure(0, weight=1)
        
        # Load dashboard by default
        self.load_dashboard()
        
        # Bind Ctrl+Q for logout
        self.bind('<Control-q>', lambda event: self.logout())
        self.bind('<Control-Q>', lambda event: self.logout())
    
    def create_sidebar(self):
        # Sidebar frame
        sidebar = ctk.CTkFrame(self, width=250, corner_radius=0)
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_rowconfigure(8, weight=1)
        
        # User info section
        user_frame = ctk.CTkFrame(sidebar, fg_color="transparent")
        user_frame.grid(row=0, column=0, padx=10, pady=(20, 10), sticky="ew")
        
        # User avatar/icon
        avatar_label = ctk.CTkLabel(
            user_frame,
            text="👤",
            font=ctk.CTkFont(size=32)
        )
        avatar_label.pack(pady=(0, 5))
        
        # User name
        name_label = ctk.CTkLabel(
            user_frame,
            text=self.user_data['full_name'],
            font=ctk.CTkFont(size=14, weight="bold"),
            wraplength=200
        )
        name_label.pack(pady=(0, 2))
        
        # User type
        type_label = ctk.CTkLabel(
            user_frame,
            text=f"({self.user_data['user_type'].title()})",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        )
        type_label.pack(pady=(0, 10))
        
        # Navigation buttons
        buttons = [
            ("🏠 Dashboard", "dashboard", self.load_dashboard),
            ("👨‍🎓 Admission", "admission", self.load_admission),
            ("💰 Fee Collection", "fee_collection", self.load_fee_collection),
            ("📊 Reports", "reports", self.load_reports),
        ]
        
        # Add Settings button only for admin or users with settings permission
        if self.user_data['user_type'] == 'admin' or 'settings' in self.user_data['permissions']:
            buttons.append(("⚙️ Settings", "settings", self.load_settings))
        
        # Add User Management button only for admin
        if self.user_data['user_type'] == 'admin':
            buttons.append(("👥 User Management", "user_management", self.load_user_management))
        
        for i, (text, permission, command) in enumerate(buttons, start=1):
            # Check if user has permission to access this module
            if permission not in self.user_data['permissions'] and self.user_data['user_type'] != 'admin':
                continue
                
            btn = ctk.CTkButton(
                sidebar,
                text=text,
                command=command,
                height=40,
                font=ctk.CTkFont(size=16),
                corner_radius=10,
                anchor="w",
                fg_color="transparent",
                text_color=("gray10", "gray90"),
                hover_color=("gray70", "gray30")
            )
            btn.grid(row=i, column=0, padx=20, pady=10, sticky="ew")
        
        # Logout button at bottom
        logout_btn = ctk.CTkButton(
            sidebar,
            text="🚪 Logout",
            command=self.logout,
            height=40,
            font=ctk.CTkFont(size=14),
            corner_radius=10,
            fg_color="#FF6B6B",
            hover_color="#FF5252",
            text_color="white"
        )
        logout_btn.grid(row=9, column=0, padx=20, pady=20, sticky="ew")
        
        # Version info at bottom
        version_label = ctk.CTkLabel(
            sidebar,
            text="v2.1.0",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        )
        version_label.grid(row=10, column=0, padx=20, pady=(0, 20))
    
    def clear_main_container(self):
        for widget in self.main_container.winfo_children():
            widget.destroy()
    
    def load_dashboard(self):
        self.clear_main_container()
        DashboardModule(self.main_container, self.user_data)
    
    def load_admission(self):
        self.clear_main_container()
        AdmissionModule(self.main_container, self.user_data)
    
    def load_fee_collection(self):
        self.clear_main_container()
        FeeCollectionModule(self.main_container, self.user_data)
    
    def load_reports(self):
        self.clear_main_container()
        ReportsModule(self.main_container, self.user_data)
    
    def load_settings(self):
        self.clear_main_container()
        SettingsModule(self.main_container, self.user_data)
    
    def load_user_management(self):
        self.clear_main_container()
        UserManagementModule(self.main_container, self.user_data)
    
    def logout(self):
        self.destroy()
        from login import LoginWindow
        app = LoginWindow()
        app.mainloop()

if __name__ == "__main__":
    # First show login window
    from login import LoginWindow
    
    login_app = LoginWindow()
    login_app.mainloop()
    
    # Check if login was successful
    user_data = login_app.get_user_data()
    if user_data:
        # Start main application
        app = SchoolERP(user_data)
        app.mainloop()
    else:
        print("Login cancelled or failed.")