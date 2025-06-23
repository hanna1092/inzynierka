import sqlite3
import bcrypt

DB_NAME = "app_data.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""CREATE TABLE if not exists users(
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   name TEXT,
                   last_name TEXT,
                   email TEXT UNIQUE,
                   password TEXT,
                   street TEXT,
                   town TEXT,
                   role TEXT
                   )
                """)
    
    cursor.execute("""CREATE TABLE if not exists votes(
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   topic TEXT,
                   start_date TEXT,
                   end_date TEXT,
                   criteria TEXT
                   )
                """)
    
    cursor.execute("""CREATE TABLE if not exists opinions(
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   user_id INTEGER,
                   vote_id INTEGER,
                   opinion TEXT
                   )
                """)
    
    conn.commit()
    conn.close()

def save_user(name, last_name, email, password, street, town, role = 'user'):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

    cursor.execute("""
            INSERT INTO users (name, last_name, email, password, street, town, role)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (name, last_name, email, hashed_password.decode('utf-8'), street, town, role))
    conn.commit()
    conn.close()

def check_login(email, password):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT password FROM users WHERE email = ?", (email,))
    result = cursor.fetchone()
    conn.close()

    if result:
        hashed_password = result[0]
        if bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8')):
            return True
    return False

def check_email(email):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT email FROM users WHERE email = ?", (email,))
    result = cursor.fetchone()
    conn.close()
    if not result:
        return False
    return True