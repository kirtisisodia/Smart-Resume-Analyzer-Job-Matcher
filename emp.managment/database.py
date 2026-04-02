import sqlite3
import hashlib
from datetime import datetime
from typing import Optional, List, Tuple

class AttendanceDB:
    def __init__(self, db_name: str = "attendance.db"):
        self.db_name = db_name
        self.init_database()
    
    def get_connection(self):
        return sqlite3.connect(self.db_name)
    
    def init_database(self):
        """Initialize database tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Students table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Attendance table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT NOT NULL,
                date DATE NOT NULL,
                status TEXT NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (student_id) REFERENCES students(student_id),
                UNIQUE(student_id, date)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def hash_password(self, password: str) -> str:
        """Hash password using SHA256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def register_student(self, student_id: str, name: str, password: str) -> bool:
        """Register a new student"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            password_hash = self.hash_password(password)
            cursor.execute('''
                INSERT INTO students (student_id, name, password_hash)
                VALUES (?, ?, ?)
            ''', (student_id, name, password_hash))
            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            return False
    
    def verify_login(self, student_id: str, password: str) -> bool:
        """Verify student login credentials"""
        conn = self.get_connection()
        cursor = conn.cursor()
        password_hash = self.hash_password(password)
        cursor.execute('''
            SELECT student_id FROM students
            WHERE student_id = ? AND password_hash = ?
        ''', (student_id, password_hash))
        result = cursor.fetchone()
        conn.close()
        return result is not None
    
    def get_student_name(self, student_id: str) -> Optional[str]:
        """Get student name by student ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT name FROM students WHERE student_id = ?', (student_id,))
        result = cursor.fetchone()
        conn.close()
        return result[0] if result else None
    
    def mark_attendance(self, student_id: str, status: str = "Present") -> bool:
        """Mark attendance for a student"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            today = datetime.now().date()
            cursor.execute('''
                INSERT OR REPLACE INTO attendance (student_id, date, status)
                VALUES (?, ?, ?)
            ''', (student_id, today, status))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error marking attendance: {e}")
            return False
    
    def get_attendance(self, student_id: str) -> List[Tuple]:
        """Get attendance records for a student"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT date, status, timestamp
            FROM attendance
            WHERE student_id = ?
            ORDER BY date DESC
        ''', (student_id,))
        results = cursor.fetchall()
        conn.close()
        return results
    
    def get_all_students(self) -> List[Tuple]:
        """Get all registered students"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT student_id, name FROM students ORDER BY student_id')
        results = cursor.fetchall()
        conn.close()
        return results
    
    def get_today_attendance(self) -> List[Tuple]:
        """Get today's attendance for all students"""
        conn = self.get_connection()
        cursor = conn.cursor()
        today = datetime.now().date()
        cursor.execute('''
            SELECT s.student_id, s.name, a.status, a.timestamp
            FROM students s
            LEFT JOIN attendance a ON s.student_id = a.student_id AND a.date = ?
            ORDER BY s.student_id
        ''', (today,))
        results = cursor.fetchall()
        conn.close()
        return results


