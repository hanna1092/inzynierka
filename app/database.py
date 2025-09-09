import sqlite3
import bcrypt
import json
import datetime
from zoneinfo import ZoneInfo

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
                   postal_code TEXT,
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
                   location TEXT,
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

def save_user(name, last_name, email, password, street, town, postal_code, role = 'user'):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

    cursor.execute("""
            INSERT INTO users (name, last_name, email, password, street, town, postal_code, role)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (name, last_name, email, hashed_password.decode('utf-8'), street, town, postal_code, role))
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

    cursor.execute("SELECT name, last_name, email, password, id, town, street, postal_code FROM users WHERE email = ?", (email,))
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
                'user_id': result[4],
                'town' : result[5],
                'street': result[6],
                'postal_code': result[7]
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

def save_create_vote(topic, start_date, end_date, location, admin_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    location_json = json.dumps(location)   
    cursor.execute("""
            INSERT INTO votes (topic, start_date, end_date, location, admin_id)
            VALUES (?, ?, ?, ?, ?)
        """, (topic, str(start_date), str(end_date), location_json, admin_id))
    conn.commit()
    conn.close()

def find_votes(town, street, postal_code):
    today = datetime.datetime.now(ZoneInfo("Europe/Warsaw")).date()
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
                   SELECT * FROM votes WHERE id NOT IN (SELECT vote_id FROM opinions) AND start_date <= ? AND end_date >= ? ORDER BY end_date ASC""", (today, today))
    votes = cursor.fetchall()

    matching_votes = []
    for vote in votes:
        id, topic, start_date, end_date, location, admin_id = vote
        location_list = json.loads(location)
        for loc in location_list:
            if loc["town"] == town and postal_code == loc["postal_code"]:
                allowed_streets = loc["streets"]
                if allowed_streets is None or street in allowed_streets:
                    matching_votes.append({
                        "id": id,
                        "topic": topic,
                        "start_date": start_date,
                        "end_date": end_date,
                        "location": location_list,
                        "admin_id": admin_id
                    })
    conn.close()
    return matching_votes

def find_votes_cast(user_id):
    today = datetime.datetime.now(ZoneInfo("Europe/Warsaw")).date()
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
                   SELECT v.id, v.topic, v.start_date, v.end_date, v.admin_id, o.opinion FROM opinions as 'o' JOIN votes as 'v' ON o.vote_id = v.id WHERE o.user_id = ? AND v.start_date <= ? AND v.end_date >= ? ORDER BY v.end_date ASC""", (user_id, today, today,))
    votes = cursor.fetchall()
    matching_votes = []
    for vote in votes:
       id, topic, start_date, end_date, admin_id, opinion = vote
       matching_votes.append({
                    "id": id,
                    "topic": topic,
                    "start_date": start_date,
                    "end_date": end_date,
                    "admin_id": admin_id,
                    "opinion" : opinion
                }) 
    return matching_votes


def save_opinion(user_id, vote_id, opinion):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""SELECT id FROM opinions WHERE user_id=? AND vote_id=?""", (user_id, vote_id))
    opinion_id = cursor.fetchone()

    if opinion_id is None:
        cursor.execute("""INSERT INTO opinions (user_id, vote_id, opinion) VALUES (?, ?, ?)""",
                   (user_id, vote_id, opinion))
    else:
        cursor.execute("""UPDATE opinions SET opinion=? WHERE id=?""",
                   (opinion, opinion_id[0]))

    conn.commit()
    conn.close()