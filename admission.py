import customtkinter as ctk
from tkinter import messagebox
from database import db
from datetime import datetime
from utils.pdf_generator import generate_admission_receipt
import re

class AdmissionModule:
    def __init__(self, parent, user_data):
        self.parent = parent
        self.user_data = user_data
        self.parent.grid_columnconfigure(0, weight=1)
        self.parent.grid_rowconfigure(0, weight=1)
        
        # Main frame with scrollbar
        self.main_frame = ctk.CTkScrollableFrame(self.parent)
        self.main_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_columnconfigure(2, weight=1)
        
        # Title
        title_label = ctk.CTkLabel(
            self.main_frame,
            text="Student Admission",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        title_label.grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 20))
        
        # User info
        user_info_label = ctk.CTkLabel(
            self.main_frame,
            text=f"Operator: {self.user_data['full_name']}",
            font=ctk.CTkFont(size=14),
            text_color="gray"
        )
        user_info_label.grid(row=0, column=3, sticky="e", pady=(0, 20))
        
        # Form fields
        self.create_form_fields()
        
        # Buttons
        button_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        button_frame.grid(row=20, column=0, columnspan=4, sticky="ew", pady=20)
        button_frame.grid_columnconfigure(0, weight=1)
        button_frame.grid_columnconfigure(1, weight=1)
        button_frame.grid_columnconfigure(2, weight=1)
        
        # Save button
        save_btn = ctk.CTkButton(
            button_frame,
            text="Save Admission",
            command=self.save_admission,
            height=45,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color="#4CCD99",
            hover_color="#038C3E"
        )
        save_btn.grid(row=0, column=0, padx=(0, 10))
        
        # Generate receipt button
        receipt_btn = ctk.CTkButton(
            button_frame,
            text="Generate Receipt",
            command=self.generate_receipt,
            height=45,
            font=ctk.CTkFont(size=16),
            fg_color="#2196F3",
            hover_color="#0D47A1"
        )
        receipt_btn.grid(row=0, column=1, padx=10)
        
        # Clear form button
        clear_btn = ctk.CTkButton(
            button_frame,
            text="Clear Form",
            command=self.clear_form,
            height=45,
            font=ctk.CTkFont(size=16),
            fg_color="#FFC107",
            hover_color="#FF9800",
            text_color="black"
        )
        clear_btn.grid(row=0, column=2, padx=(10, 0))
        
        # Auto-generate admission number
        self.generate_admission_no()
        
        # Load classes
        self.load_classes()
    
    def create_form_fields(self):
        # Row counter
        row = 1
        
        # Admission No (auto-generated)
        ctk.CTkLabel(self.main_frame, text="Admission No:", font=ctk.CTkFont(size=14, weight="bold")).grid(
            row=row, column=0, sticky="w", padx=20, pady=10
        )
        self.admission_no_var = ctk.StringVar()
        self.admission_no_entry = ctk.CTkEntry(
            self.main_frame,
            textvariable=self.admission_no_var,
            font=ctk.CTkFont(size=14),
            width=300,
            state="readonly"
        )
        self.admission_no_entry.grid(row=row, column=1, sticky="w", padx=20, pady=10)
        
        # Admission Date
        ctk.CTkLabel(self.main_frame, text="Admission Date:", font=ctk.CTkFont(size=14, weight="bold")).grid(
            row=row, column=2, sticky="w", padx=20, pady=10
        )
        self.admission_date_var = ctk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        self.admission_date_entry = ctk.CTkEntry(
            self.main_frame,
            textvariable=self.admission_date_var,
            font=ctk.CTkFont(size=14),
            width=300,
            state="readonly"
        )
        self.admission_date_entry.grid(row=row, column=3, sticky="w", padx=20, pady=10)
        
        row += 1
        
        # Student Name
        ctk.CTkLabel(self.main_frame, text="Student Name:*", font=ctk.CTkFont(size=14, weight="bold")).grid(
            row=row, column=0, sticky="w", padx=20, pady=10
        )
        self.student_name_entry = ctk.CTkEntry(
            self.main_frame,
            font=ctk.CTkFont(size=14),
            width=300,
            placeholder_text="Enter full name"
        )
        self.student_name_entry.grid(row=row, column=1, sticky="w", padx=20, pady=10)
        
        # Father Name
        ctk.CTkLabel(self.main_frame, text="Father's Name:*", font=ctk.CTkFont(size=14, weight="bold")).grid(
            row=row, column=2, sticky="w", padx=20, pady=10
        )
        self.father_name_entry = ctk.CTkEntry(
            self.main_frame,
            font=ctk.CTkFont(size=14),
            width=300,
            placeholder_text="Enter father's name"
        )
        self.father_name_entry.grid(row=row, column=3, sticky="w", padx=20, pady=10)
        
        row += 1
        
        # Mother Name
        ctk.CTkLabel(self.main_frame, text="Mother's Name:", font=ctk.CTkFont(size=14)).grid(
            row=row, column=0, sticky="w", padx=20, pady=10
        )
        self.mother_name_entry = ctk.CTkEntry(
            self.main_frame,
            font=ctk.CTkFont(size=14),
            width=300,
            placeholder_text="Enter mother's name"
        )
        self.mother_name_entry.grid(row=row, column=1, sticky="w", padx=20, pady=10)
        
        # Gender
        ctk.CTkLabel(self.main_frame, text="Gender:*", font=ctk.CTkFont(size=14, weight="bold")).grid(
            row=row, column=2, sticky="w", padx=20, pady=10
        )
        self.gender_var = ctk.StringVar(value="Male")
        gender_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        gender_frame.grid(row=row, column=3, sticky="w", padx=20, pady=10)
        
        for i, gender in enumerate(["Male", "Female", "Other"]):
            ctk.CTkRadioButton(
                gender_frame,
                text=gender,
                variable=self.gender_var,
                value=gender,
                font=ctk.CTkFont(size=13)
            ).grid(row=0, column=i, padx=10)
        
        row += 1
        
        # Date of Birth
        ctk.CTkLabel(self.main_frame, text="Date of Birth:*", font=ctk.CTkFont(size=14, weight="bold")).grid(
            row=row, column=0, sticky="w", padx=20, pady=10
        )
        dob_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        dob_frame.grid(row=row, column=1, sticky="w", padx=20, pady=10)
        
        self.dob_day = ctk.CTkComboBox(
            dob_frame,
            values=[str(i).zfill(2) for i in range(1, 32)],
            width=80,
            font=ctk.CTkFont(size=13)
        )
        self.dob_day.grid(row=0, column=0, padx=(0, 5))
        
        self.dob_month = ctk.CTkComboBox(
            dob_frame,
            values=["Jan", "Feb", "Mar", "Apr", "May", "Jun", 
                   "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
            width=80,
            font=ctk.CTkFont(size=13)
        )
        self.dob_month.grid(row=0, column=1, padx=5)
        
        self.dob_year = ctk.CTkComboBox(
            dob_frame,
            values=[str(i) for i in range(1990, datetime.now().year + 1)],
            width=100,
            font=ctk.CTkFont(size=13)
        )
        self.dob_year.grid(row=0, column=2, padx=(5, 0))
        
        # Set default DOB (5 years ago)
        current_year = datetime.now().year
        self.dob_day.set("01")
        self.dob_month.set("Jan")
        self.dob_year.set(str(current_year - 5))
        
        # Mobile Number
        ctk.CTkLabel(self.main_frame, text="Mobile Number:*", font=ctk.CTkFont(size=14, weight="bold")).grid(
            row=row, column=2, sticky="w", padx=20, pady=10
        )
        self.mobile_entry = ctk.CTkEntry(
            self.main_frame,
            font=ctk.CTkFont(size=14),
            width=300,
            placeholder_text="10 digits"
        )
        self.mobile_entry.grid(row=row, column=3, sticky="w", padx=20, pady=10)
        
        row += 1
        
        # Aadhar Number
        ctk.CTkLabel(self.main_frame, text="Aadhar Number:", font=ctk.CTkFont(size=14)).grid(
            row=row, column=0, sticky="w", padx=20, pady=10
        )
        self.aadhar_entry = ctk.CTkEntry(
            self.main_frame,
            font=ctk.CTkFont(size=14),
            width=300,
            placeholder_text="12 digits (optional)"
        )
        self.aadhar_entry.grid(row=row, column=1, sticky="w", padx=20, pady=10)
        
        # Email
        ctk.CTkLabel(self.main_frame, text="Email ID:", font=ctk.CTkFont(size=14)).grid(
            row=row, column=2, sticky="w", padx=20, pady=10
        )
        self.email_entry = ctk.CTkEntry(
            self.main_frame,
            font=ctk.CTkFont(size=14),
            width=300,
            placeholder_text="example@email.com"
        )
        self.email_entry.grid(row=row, column=3, sticky="w", padx=20, pady=10)
        
        row += 1
        
        # Address
        ctk.CTkLabel(self.main_frame, text="Address:*", font=ctk.CTkFont(size=14, weight="bold")).grid(
            row=row, column=0, sticky="nw", padx=20, pady=10
        )
        self.address_text = ctk.CTkTextbox(
            self.main_frame,
            font=ctk.CTkFont(size=14),
            width=300,
            height=80
        )
        self.address_text.grid(row=row, column=1, sticky="w", padx=20, pady=10)
        
        # District
        ctk.CTkLabel(self.main_frame, text="District:*", font=ctk.CTkFont(size=14, weight="bold")).grid(
            row=row, column=2, sticky="w", padx=20, pady=10
        )
        self.district_entry = ctk.CTkEntry(
            self.main_frame,
            font=ctk.CTkFont(size=14),
            width=300,
            placeholder_text="Enter district name"
        )
        self.district_entry.grid(row=row, column=3, sticky="w", padx=20, pady=10)
        
        row += 1
        
        # State
        ctk.CTkLabel(self.main_frame, text="State:*", font=ctk.CTkFont(size=14, weight="bold")).grid(
            row=row, column=0, sticky="w", padx=20, pady=10
        )
        self.state_entry = ctk.CTkEntry(
            self.main_frame,
            font=ctk.CTkFont(size=14),
            width=300,
            placeholder_text="Enter state name"
        )
        self.state_entry.grid(row=row, column=1, sticky="w", padx=20, pady=10)
        
        # Pincode
        ctk.CTkLabel(self.main_frame, text="Pincode:*", font=ctk.CTkFont(size=14, weight="bold")).grid(
            row=row, column=2, sticky="w", padx=20, pady=10
        )
        self.pincode_entry = ctk.CTkEntry(
            self.main_frame,
            font=ctk.CTkFont(size=14),
            width=300,
            placeholder_text="6 digits"
        )
        self.pincode_entry.grid(row=row, column=3, sticky="w", padx=20, pady=10)
        
        row += 1
        
        # Class
        ctk.CTkLabel(self.main_frame, text="Class:*", font=ctk.CTkFont(size=14, weight="bold")).grid(
            row=row, column=0, sticky="w", padx=20, pady=10
        )
        self.class_var = ctk.StringVar()
        self.class_combo = ctk.CTkComboBox(
            self.main_frame,
            variable=self.class_var,
            font=ctk.CTkFont(size=14),
            width=300,
            state="readonly"
        )
        self.class_combo.grid(row=row, column=1, sticky="w", padx=20, pady=10)
        
        # Session
        ctk.CTkLabel(self.main_frame, text="Session:", font=ctk.CTkFont(size=14)).grid(
            row=row, column=2, sticky="w", padx=20, pady=10
        )
        self.session_var = ctk.StringVar()
        self.session_entry = ctk.CTkEntry(
            self.main_frame,
            textvariable=self.session_var,
            font=ctk.CTkFont(size=14),
            width=300,
            state="readonly"
        )
        self.session_entry.grid(row=row, column=3, sticky="w", padx=20, pady=10)
        
        row += 1
        
        # Remarks
        ctk.CTkLabel(self.main_frame, text="Remarks:", font=ctk.CTkFont(size=14)).grid(
            row=row, column=0, sticky="nw", padx=20, pady=10
        )
        self.remarks_text = ctk.CTkTextbox(
            self.main_frame,
            font=ctk.CTkFont(size=14),
            width=300,
            height=60
        )
        self.remarks_text.grid(row=row, column=1, sticky="w", padx=20, pady=10)
        
        # Set current session
        session = db.get_active_session()
        if session:
            self.session_var.set(session[1])
    
    def generate_admission_no(self):
        # Generate admission number: ADM-YYYY-XXXX
        year = datetime.now().year
        last_no = db.fetch_one(
            "SELECT admission_no FROM students WHERE admission_no LIKE ? ORDER BY id DESC LIMIT 1",
            (f"ADM-{year}-%",)
        )
        
        if last_no:
            try:
                seq = int(last_no[0].split('-')[-1]) + 1
            except:
                seq = 1
        else:
            seq = 1
        
        admission_no = f"ADM-{year}-{seq:04d}"
        self.admission_no_var.set(admission_no)
    
    def load_classes(self):
        classes = db.fetch_all("SELECT class_name FROM classes ORDER BY id")
        class_names = [c[0] for c in classes]
        self.class_combo.configure(values=class_names)
        if class_names:
            self.class_combo.set(class_names[0])
    
    def validate_form(self):
        errors = []
        
        # Required fields validation
        if not self.student_name_entry.get().strip():
            errors.append("Student Name is required")
        
        if not self.father_name_entry.get().strip():
            errors.append("Father's Name is required")
        
        if not self.class_var.get():
            errors.append("Class is required")
        
        if not self.address_text.get("1.0", "end-1c").strip():
            errors.append("Address is required")
        
        if not self.district_entry.get().strip():
            errors.append("District is required")
        
        if not self.state_entry.get().strip():
            errors.append("State is required")
        
        if not self.pincode_entry.get().strip():
            errors.append("Pincode is required")
        
        # Mobile number validation (10 digits)
        mobile = self.mobile_entry.get().strip()
        if not mobile:
            errors.append("Mobile Number is required")
        elif not re.match(r'^[6-9][0-9]{9}$', mobile):
            errors.append("Mobile number must be 10 digits and start with 6-9")
        
        # Aadhar number validation (12 digits, optional)
        aadhar = self.aadhar_entry.get().strip()
        if aadhar and not re.match(r'^[0-9]{12}$', aadhar):
            errors.append("Aadhar number must be 12 digits")
        
        # Email validation
        email = self.email_entry.get().strip()
        if email and not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email):
            errors.append("Invalid email format")
        
        # Pincode validation (6 digits)
        pincode = self.pincode_entry.get().strip()
        if pincode and not re.match(r'^[1-9][0-9]{5}$', pincode):
            errors.append("Pincode must be 6 digits")
        
        return errors
    
    def save_admission(self):
        # Validate form
        errors = self.validate_form()
        if errors:
            messagebox.showerror("Validation Error", "\n".join(errors))
            return
        
        try:
            # Get class ID
            class_name = self.class_var.get()
            class_data = db.fetch_one("SELECT id FROM classes WHERE class_name = ?", (class_name,))
            if not class_data:
                messagebox.showerror("Error", "Selected class not found!")
                return
            
            class_id = class_data[0]
            
            # Get session ID
            session = db.get_active_session()
            if not session:
                messagebox.showerror("Error", "No active session found!")
                return
            
            session_id = session[0]
            
            # Get class fee
            fee_data = db.fetch_one(
                """SELECT total_fee FROM class_fee_structure 
                   WHERE class_id = ? AND session_id = ? AND is_active = 1""",
                (class_id, session_id)
            )
            total_fee = fee_data[0] if fee_data else 0
            
            # Format date of birth
            dob = None
            if (self.dob_day.get() and self.dob_month.get() and self.dob_year.get()):
                month_map = {"Jan": "01", "Feb": "02", "Mar": "03", "Apr": "04",
                            "May": "05", "Jun": "06", "Jul": "07", "Aug": "08",
                            "Sep": "09", "Oct": "10", "Nov": "11", "Dec": "12"}
                month = month_map.get(self.dob_month.get(), "01")
                dob = f"{self.dob_year.get()}-{month}-{self.dob_day.get()}"
            
            # Save student with all fields and created_by
            student_id = db.execute_query(
                """INSERT INTO students (
                    admission_no, student_name, father_name, mother_name, gender,
                    date_of_birth, mobile_number, aadhar_number, email, address,
                    city, state, pincode, class_id, session_id,
                    admission_date, remarks, total_fee, fee_paid, fee_balance, created_by
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    self.admission_no_var.get(),
                    self.student_name_entry.get().strip(),
                    self.father_name_entry.get().strip(),
                    self.mother_name_entry.get().strip(),
                    self.gender_var.get(),
                    dob,
                    self.mobile_entry.get().strip(),
                    self.aadhar_entry.get().strip(),
                    self.email_entry.get().strip(),
                    self.address_text.get("1.0", "end-1c").strip(),
                    self.district_entry.get().strip(),  # Changed from city to district
                    self.state_entry.get().strip(),
                    self.pincode_entry.get().strip(),
                    class_id,
                    session_id,
                    self.admission_date_var.get(),
                    self.remarks_text.get("1.0", "end-1c").strip(),
                    total_fee,
                    0,
                    total_fee,
                    self.user_data['id']
                )
            )
            
            if student_id:
                messagebox.showinfo("Success", f"Student admitted successfully!\nAdmission No: {self.admission_no_var.get()}")
                self.generate_admission_no()
                self.clear_form()
            else:
                messagebox.showerror("Error", "Failed to save admission!")
                
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")
    
    def generate_receipt(self):
        # Check if we have a student to generate receipt for
        if not self.student_name_entry.get().strip():
            messagebox.showwarning("Warning", "Please fill student details first")
            return
        
        try:
            # Generate PDF receipt
            student_data = {
                'admission_no': self.admission_no_var.get(),
                'student_name': self.student_name_entry.get().strip(),
                'father_name': self.father_name_entry.get().strip(),
                'mother_name': self.mother_name_entry.get().strip(),
                'gender': self.gender_var.get(),
                'class': self.class_var.get(),
                'session': self.session_var.get(),
                'admission_date': self.admission_date_var.get(),
                'mobile': self.mobile_entry.get().strip(),
                'aadhar': self.aadhar_entry.get().strip(),
                'email': self.email_entry.get().strip(),
                'address': self.address_text.get("1.0", "end-1c").strip(),
                'city': self.district_entry.get().strip(),  # Changed from city to district
                'state': self.state_entry.get().strip(),
                'pincode': self.pincode_entry.get().strip(),
                'operator_name': self.user_data['full_name']
            }
            
            file_path = generate_admission_receipt(student_data)
            messagebox.showinfo("Success", f"Receipt generated:\n{file_path}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate receipt: {str(e)}")
    
    def clear_form(self):
        # Clear all fields except auto-generated ones
        self.student_name_entry.delete(0, 'end')
        self.father_name_entry.delete(0, 'end')
        self.mother_name_entry.delete(0, 'end')
        self.gender_var.set("Male")
        self.dob_day.set("01")
        self.dob_month.set("Jan")
        current_year = datetime.now().year
        self.dob_year.set(str(current_year - 5))
        self.mobile_entry.delete(0, 'end')
        self.aadhar_entry.delete(0, 'end')
        self.email_entry.delete(0, 'end')
        self.address_text.delete("1.0", "end")
        self.district_entry.delete(0, 'end')
        self.state_entry.delete(0, 'end')
        self.pincode_entry.delete(0, 'end')
        self.remarks_text.delete("1.0", "end")
        if self.class_combo.cget("values"):
            self.class_combo.set(self.class_combo.cget("values")[0])