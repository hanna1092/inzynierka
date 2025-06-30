import sqlite3
import bcrypt
import json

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
    cursor.execute("""CREATE TABLE if not exists admins(
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   name TEXT,
                   last_name TEXT,
                   email TEXT UNIQUE,
                   password TEXT,
                   role TEXT
                   )
                """)
    
    cursor.execute("""CREATE TABLE if not exists votes(
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   topic TEXT,
                   start_date TEXT,
                   end_date TEXT,
                   town TEXT,
                   street TEXT,
                   admin_id INTEGER
                   )
                """)
    
    cursor.execute("""CREATE TABLE if not exists opinions(
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   user_id INTEGER,
                   vote_id INTEGER,
                   opinion TEXT
                   )
                """)
    #password = "admin"
    #hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
    #cursor.execute("""
    #        INSERT INTO admins (name, last_name, email, password, role)
    #        VALUES (?, ?, ?, ?, ?)
    #    """, ("admin", "admin", "admin@admin.com", hashed_password.decode('utf-8'), "admin"))
    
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

    cursor.execute("SELECT name, last_name, email, password, id FROM admins WHERE email = ?", (email,))
    result = cursor.fetchone()
    if result:
        hashed_password = result[3]
        if bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8')):
            conn.close()
            return {
                'name': result[0],
                'last_name': result[1],
                'email': result[2],
                'role': 'admin',
                'admin_id': result[4]
            }

    cursor.execute("SELECT name, last_name, email, password, id FROM users WHERE email = ?", (email,))
    result = cursor.fetchone()
    conn.close()

    if result:
        hashed_password = result[3]
        if bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8')):
            return {
                'name': result[0],
                'last_name': result[1],
                'email': result[2],
                'role': 'user',
                'user_id': result[4]
            }

    return None

def check_email(email):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT email FROM users WHERE email = ?", (email,))
    result = cursor.fetchone()
    conn.close()
    if result:
        return False
    return True

def save_create_vote(topic, start_date, end_date, town, street, admin_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    town_json = json.dumps(town)
    street_json = json.dumps(street)    
    cursor.execute("""
            INSERT INTO votes (topic, start_date, end_date, town, street, admin_id)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (topic, str(start_date), str(end_date), town_json, street_json, admin_id))
    conn.commit()
    conn.close()

