import sqlite3
from datetime import datetime


class Database:
    def __init__(self, db_name="academic_system.db"):
        self.db_name = db_name
        self.init_database()

    def get_connection(self):
        return sqlite3.connect(self.db_name)

    def init_database(self):
        conn = self.get_connection()
        cursor = conn.cursor()

        # Таблица пользователей
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                full_name TEXT NOT NULL,
                role TEXT NOT NULL,
                group_name TEXT NOT NULL
            )
        ''')

        # Таблица предметов
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS subjects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL
            )
        ''')

        # Таблица оценок
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS grades (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                subject_id INTEGER NOT NULL,
                grade INTEGER NOT NULL,
                date TEXT NOT NULL,
                teacher_name TEXT NOT NULL,
                FOREIGN KEY (student_id) REFERENCES users (id),
                FOREIGN KEY (subject_id) REFERENCES subjects (id)
            )
        ''')

        # Таблица посещаемости
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                subject_id INTEGER NOT NULL,
                date TEXT NOT NULL,
                present BOOLEAN NOT NULL,
                FOREIGN KEY (student_id) REFERENCES users (id),
                FOREIGN KEY (subject_id) REFERENCES subjects (id)
            )
        ''')

        # Добавляем основные предметы
        subjects = [
            'Математика', 'Физика', 'Программирование',
            'Английский язык', 'История'
        ]

        for subject in subjects:
            cursor.execute(
                "INSERT OR IGNORE INTO subjects (name) VALUES (?)",
                (subject,)
            )

        # Добавляем тестовых пользователей
        test_users = [
            ('student1', '123456', 'Иванов Иван Иванович', 'student', 'Группа 101'),
            ('student2', '123456', 'Петров Петр Петрович', 'student', 'Группа 101'),
            ('headman1', '123456', 'Сидоров Алексей', 'headman', 'Группа 101')
        ]

        for user in test_users:
            cursor.execute(
                '''INSERT OR IGNORE INTO users 
                (username, password, full_name, role, group_name) 
                VALUES (?, ?, ?, ?, ?)''',
                user
            )

        conn.commit()
        conn.close()

    def authenticate_user(self, username, password):
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE username = ? AND password = ?",
            (username, password)
        )

        user = cursor.fetchone()
        conn.close()

        if user:
            return {
                'id': user[0],
                'username': user[1],
                'full_name': user[3],
                'role': user[4],
                'group_name': user[5]
            }
        return None

    def get_student_grades(self, student_id):
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            SELECT s.name, g.grade, g.date, g.teacher_name 
            FROM grades g
            JOIN subjects s ON g.subject_id = s.id
            WHERE g.student_id = ?
            ORDER BY s.name, g.date
        ''', (student_id,))

        grades = cursor.fetchall()
        conn.close()
        return grades

    def get_student_attendance(self, student_id):
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            SELECT s.name, a.date, a.present 
            FROM attendance a
            JOIN subjects s ON a.subject_id = s.id
            WHERE a.student_id = ?
            ORDER BY a.date DESC
        ''', (student_id,))

        attendance = cursor.fetchall()
        conn.close()
        return attendance

    def get_group_students(self, group_name):
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            SELECT id, full_name, username 
            FROM users 
            WHERE group_name = ? AND role = 'student'
            ORDER BY full_name
        ''', (group_name,))

        students = cursor.fetchall()
        conn.close()
        return students

    def get_group_grades(self, group_name):
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            SELECT u.full_name, s.name, g.grade, g.date, g.teacher_name
            FROM grades g
            JOIN users u ON g.student_id = u.id
            JOIN subjects s ON g.subject_id = s.id
            WHERE u.group_name = ?
            ORDER BY u.full_name, s.name
        ''', (group_name,))

        grades = cursor.fetchall()
        conn.close()
        return grades

    def add_grade(self, student_id, subject_name, grade, teacher_name):
        conn = self.get_connection()
        cursor = conn.cursor()

        # Получаем ID предмета
        cursor.execute("SELECT id FROM subjects WHERE name = ?", (subject_name,))
        subject = cursor.fetchone()

        if subject:
            cursor.execute('''
                INSERT INTO grades (student_id, subject_id, grade, date, teacher_name)
                VALUES (?, ?, ?, ?, ?)
            ''', (student_id, subject[0], grade, datetime.now().strftime("%Y-%m-%d"), teacher_name))

            conn.commit()
            conn.close()
            return True

        conn.close()
        return False

    def add_attendance(self, student_id, subject_name, present):
        conn = self.get_connection()
        cursor = conn.cursor()

        # Получаем ID предмета
        cursor.execute("SELECT id FROM subjects WHERE name = ?", (subject_name,))
        subject = cursor.fetchone()

        if subject:
            cursor.execute('''
                INSERT INTO attendance (student_id, subject_id, date, present)
                VALUES (?, ?, ?, ?)
            ''', (student_id, subject[0], datetime.now().strftime("%Y-%m-%d"), present))

            conn.commit()
            conn.close()
            return True

        conn.close()
        return False