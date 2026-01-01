import sqlite3
import os
from datetime import datetime
import hashlib

class Database:
    def __init__(self, db_path="school_erp.db"):
        self.db_path = db_path
        self.init_db()
        
    def get_connection(self):
        return sqlite3.connect(self.db_path)
    
    def check_and_add_missing_columns(self, cursor):
        """Check for missing columns and add them if needed"""
        try:
            # Check which columns exist
            cursor.execute("PRAGMA table_info(students)")
            existing_columns = [col[1] for col in cursor.fetchall()]
            
            # List of required columns
            required_columns = [
                ('aadhar_number', 'TEXT'),
                ('email', 'TEXT'),
                ('city', 'TEXT NOT NULL DEFAULT ""'),
                ('state', 'TEXT NOT NULL DEFAULT ""'),
                ('pincode', 'TEXT NOT NULL DEFAULT ""'),
                ('mother_name', 'TEXT'),
                ('gender', 'TEXT')
            ]
            
            # Add missing columns
            for column_name, column_type in required_columns:
                if column_name not in existing_columns:
                    try:
                        cursor.execute(f"ALTER TABLE students ADD COLUMN {column_name} {column_type}")
                        print(f"Added missing column: {column_name}")
                    except Exception as e:
                        print(f"Error adding column {column_name}: {e}")
                        
        except Exception as e:
            print(f"Error checking/adding columns: {e}")
    
    @staticmethod
    def hash_password(password):
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def init_db(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                full_name TEXT NOT NULL,
                user_type TEXT NOT NULL DEFAULT 'operator', -- 'admin' or 'operator'
                permissions TEXT DEFAULT 'dashboard,admission,fee_collection,reports',
                is_active INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP,
                created_by INTEGER,
                FOREIGN KEY (created_by) REFERENCES users (id)
            )
        ''')
        
        # System Settings
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS system_settings (
                id INTEGER PRIMARY KEY,
                setting_key TEXT UNIQUE,
                setting_value TEXT,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Sessions
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_name TEXT UNIQUE NOT NULL,
                is_active INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Classes
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS classes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                class_name TEXT UNIQUE NOT NULL,
                class_code TEXT UNIQUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Class Fee Structure
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS class_fee_structure (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                class_id INTEGER NOT NULL,
                session_id INTEGER NOT NULL,
                tuition_fee REAL DEFAULT 0,
                admission_fee REAL DEFAULT 0,
                exam_fee REAL DEFAULT 0,
                library_fee REAL DEFAULT 0,
                other_fee REAL DEFAULT 0,
                other_fee_name TEXT,
                total_fee REAL DEFAULT 0,
                is_active INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (class_id) REFERENCES classes (id),
                FOREIGN KEY (session_id) REFERENCES sessions (id)
            )
        ''')
        
        # Students - UPDATED with all required fields
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                admission_no TEXT UNIQUE NOT NULL,
                student_name TEXT NOT NULL,
                father_name TEXT NOT NULL,
                mother_name TEXT,
                gender TEXT,
                date_of_birth DATE,
                mobile_number TEXT NOT NULL,
                aadhar_number TEXT,
                email TEXT,
                address TEXT NOT NULL,
                city TEXT NOT NULL DEFAULT "",
                state TEXT NOT NULL DEFAULT "",
                pincode TEXT NOT NULL DEFAULT "",
                class_id INTEGER NOT NULL,
                session_id INTEGER NOT NULL,
                admission_date DATE DEFAULT CURRENT_DATE,
                remarks TEXT,
                total_fee REAL DEFAULT 0,
                fee_paid REAL DEFAULT 0,
                fee_balance REAL DEFAULT 0,
                is_active INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                created_by INTEGER,
                FOREIGN KEY (class_id) REFERENCES classes (id),
                FOREIGN KEY (session_id) REFERENCES sessions (id),
                FOREIGN KEY (created_by) REFERENCES users (id)
            )
        ''')
        
        # Fee Payments
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS fee_payments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                admission_no TEXT NOT NULL,
                class_id INTEGER NOT NULL,
                amount_paid REAL NOT NULL,
                payment_date DATE DEFAULT CURRENT_DATE,
                payment_mode TEXT DEFAULT 'Cash',
                remarks TEXT,
                receipt_no TEXT UNIQUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                created_by INTEGER,
                FOREIGN KEY (student_id) REFERENCES students (id),
                FOREIGN KEY (class_id) REFERENCES classes (id),
                FOREIGN KEY (created_by) REFERENCES users (id)
            )
        ''')
        
        # Check and add missing columns to existing tables
        self.check_and_add_missing_columns(cursor)
        
        # Create indexes (only if they don't exist)
        indexes = [
            ('idx_students_admission_no', 'students(admission_no)'),
            ('idx_students_class', 'students(class_id)'),
            ('idx_students_session', 'students(session_id)'),
            ('idx_students_mobile', 'students(mobile_number)'),
            ('idx_students_aadhar', 'students(aadhar_number)'),
            ('idx_payments_student', 'fee_payments(student_id)'),
            ('idx_payments_date', 'fee_payments(payment_date)'),
            ('idx_users_username', 'users(username)'),
            ('idx_users_type', 'users(user_type)')
        ]
        
        for index_name, index_columns in indexes:
            try:
                cursor.execute(f'CREATE INDEX IF NOT EXISTS {index_name} ON {index_columns}')
            except Exception as e:
                print(f"Warning: Could not create index {index_name}: {e}")
        
        # Insert default data
        self.insert_default_data(cursor)
        
        conn.commit()
        conn.close()
    
    def insert_default_data(self, cursor):
        # Create default admin user if not exists
        cursor.execute("SELECT COUNT(*) FROM users WHERE username = 'admin'")
        if cursor.fetchone()[0] == 0:
            admin_hash = self.hash_password("admin123")
            cursor.execute(
                "INSERT INTO users (username, password_hash, full_name, user_type, permissions) VALUES (?, ?, ?, ?, ?)",
                ('admin', admin_hash, 'System Administrator', 'admin', 'dashboard,admission,fee_collection,reports,settings,user_management')
            )
        
        # Insert current session if not exists
        current_year = datetime.now().year
        next_year = current_year + 1
        session_name = f"{current_year}-{next_year}"
        
        cursor.execute("SELECT COUNT(*) FROM sessions WHERE session_name = ?", (session_name,))
        if cursor.fetchone()[0] == 0:
            cursor.execute("INSERT INTO sessions (session_name, is_active) VALUES (?, 1)", (session_name,))
        
        # Insert some default classes
        default_classes = [
            "Nursery", "LKG", "UKG", "1st", "2nd", "3rd", "4th", "5th",
            "6th", "7th", "8th", "9th", "10th", "11th", "12th"
        ]
        
        for class_name in default_classes:
            cursor.execute(
                "INSERT OR IGNORE INTO classes (class_name, class_code) VALUES (?, ?)",
                (class_name, class_name.upper().replace(' ', '_'))
            )
        
        # Insert default system settings for school information
        settings = [
            ('school_name', 'MAHRISHI COLLEGE OF EDUCATION'),
            ('school_address', 'BHARWARI KAUSHAMBI-212201'),
            ('school_phone', '7303858365'),
            ('school_email', 'info@mahrishicollege.edu'),
            ('receipt_prefix', 'RCPT'),
            ('currency', '₹'),
            ('principal_name', 'Dr. Principal Name'),
            ('website', 'www.mahrishicollege.edu'),
            ('gst_number', 'GST123456789'),
            ('bank_account', '123456789012'),
            ('bank_name', 'State Bank of India'),
            ('ifsc_code', 'SBIN0001234')
        ]
        
        for key, value in settings:
            cursor.execute(
                "INSERT OR IGNORE INTO system_settings (setting_key, setting_value) VALUES (?, ?)",
                (key, value)
            )
    
    # User Management Methods
    def authenticate_user(self, username, password):
        """Authenticate user and return user data if successful"""
        password_hash = self.hash_password(password)
        result = self.fetch_one(
            "SELECT id, username, full_name, user_type, permissions FROM users WHERE username = ? AND password_hash = ? AND is_active = 1",
            (username, password_hash)
        )
        
        if result:
            # Update last login
            self.execute_query(
                "UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = ?",
                (result[0],)
            )
            return {
                'id': result[0],
                'username': result[1],
                'full_name': result[2],
                'user_type': result[3],
                'permissions': result[4].split(',') if result[4] else []
            }
        return None
    
    def create_user(self, username, password, full_name, user_type, permissions, created_by):
        """Create a new user"""
        password_hash = self.hash_password(password)
        return self.execute_query(
            """INSERT INTO users (username, password_hash, full_name, user_type, permissions, created_by) 
               VALUES (?, ?, ?, ?, ?, ?)""",
            (username, password_hash, full_name, user_type, ','.join(permissions), created_by)
        )
    
    def update_user(self, user_id, full_name, user_type, permissions, is_active):
        """Update user information"""
        return self.execute_query(
            """UPDATE users SET full_name = ?, user_type = ?, permissions = ?, is_active = ? 
               WHERE id = ?""",
            (full_name, user_type, ','.join(permissions), is_active, user_id)
        )
    
    def update_user_password(self, user_id, new_password):
        """Update user password"""
        password_hash = self.hash_password(new_password)
        return self.execute_query(
            "UPDATE users SET password_hash = ? WHERE id = ?",
            (password_hash, user_id)
        )
    
    def get_all_users(self):
        """Get all users"""
        return self.fetch_all(
            """SELECT u.id, u.username, u.full_name, u.user_type, u.permissions, u.is_active, 
                      u.created_at, u.last_login, creator.full_name as created_by_name
               FROM users u
               LEFT JOIN users creator ON u.created_by = creator.id
               ORDER BY u.user_type DESC, u.created_at DESC"""
        )
    
    def get_user_by_id(self, user_id):
        """Get user by ID"""
        result = self.fetch_one(
            "SELECT id, username, full_name, user_type, permissions, is_active FROM users WHERE id = ?",
            (user_id,)
        )
        if result:
            return {
                'id': result[0],
                'username': result[1],
                'full_name': result[2],
                'user_type': result[3],
                'permissions': result[4].split(',') if result[4] else [],
                'is_active': result[5]
            }
        return None
    
    def delete_user(self, user_id):
        """Delete a user (only if they haven't created any records)"""
        # Check if user has created any records
        students_count = self.fetch_one("SELECT COUNT(*) FROM students WHERE created_by = ?", (user_id,))[0]
        payments_count = self.fetch_one("SELECT COUNT(*) FROM fee_payments WHERE created_by = ?", (user_id,))[0]
        
        if students_count > 0 or payments_count > 0:
            return False, "Cannot delete user who has created records. Deactivate instead."
        
        self.execute_query("DELETE FROM users WHERE id = ? AND user_type != 'admin'", (user_id,))
        return True, "User deleted successfully"
    
    def check_username_exists(self, username, exclude_user_id=None):
        """Check if username already exists"""
        if exclude_user_id:
            result = self.fetch_one(
                "SELECT COUNT(*) FROM users WHERE username = ? AND id != ?",
                (username, exclude_user_id)
            )
        else:
            result = self.fetch_one(
                "SELECT COUNT(*) FROM users WHERE username = ?",
                (username,)
            )
        return result[0] > 0
    
    def execute_query(self, query, params=()):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(query, params)
        conn.commit()
        conn.close()
        return cursor.lastrowid
    
    def fetch_all(self, query, params=()):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(query, params)
        results = cursor.fetchall()
        conn.close()
        return results
    
    def fetch_one(self, query, params=()):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(query, params)
        result = cursor.fetchone()
        conn.close()
        return result
    
    def get_active_session(self):
        result = self.fetch_one("SELECT * FROM sessions WHERE is_active = 1 LIMIT 1")
        return result
    
    def get_school_info(self):
        """Get all school information from system_settings table"""
        settings = self.fetch_all("SELECT setting_key, setting_value FROM system_settings")
        info = {}
        for key, value in settings:
            info[key] = value
        return info

# Create global database instance
db = Database()