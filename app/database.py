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
                   description TEXT,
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
    cursor.execute("""CREATE TABLE if not exists locations(
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   vote_id INTEGER,
                   town TEXT,
                   postal_code TEXT,
                   street TEXT)""")
    #password = "admin"
    #hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
    #cursor.execute("""
    #        INSERT INTO admins (name, last_name, email, password, role)
    #        VALUES (?, ?, ?, ?, ?)
    #    """, ("admin", "admin", "admin2@admin.com", hashed_password.decode('utf-8'), "admin"))
    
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
    #name, last_name, email, hashed_password, admin_id = result
    if result:
        name, last_name, email, hashed_password, admin_id = result
        #hashed_password = hashed_password
        if bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8')):
            conn.close()
            return {
                'name': name,
                'last_name': last_name,
                'email': email,
                'role': 'admin',
                'admin_id': admin_id
            }

    cursor.execute("SELECT name, last_name, email, password, id, town, street, postal_code FROM users WHERE email = ?", (email,))
    result = cursor.fetchone()
    print(result)
    conn.close()
    #name, last_name, email, password, user_id, town, street, postal_code = result
    if result:
        name, last_name, email, hashed_password, user_id, town, street, postal_code = result
        if bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8')):
            return {
                'name': name,
                'last_name': last_name,
                'email': email,
                'role': 'user',
                'user_id': user_id,
                'town' : town,
                'street': street,
                'postal_code': postal_code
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

def save_create_vote(topic, description, start_date, end_date, location, admin_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
            INSERT INTO votes (topic, description, start_date, end_date, location, admin_id)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (topic, description, str(start_date), str(end_date), None, admin_id))
    
    vote_id = cursor.lastrowid
    for loc in location:
        town = loc["town"]
        postal_code = loc["postal_code"]
        streets = loc["streets"]

        if streets: 
            for street in streets:
                cursor.execute("""
                    INSERT INTO locations (vote_id, town, postal_code, street)
                    VALUES (?, ?, ?, ?)
                """, (vote_id, town, postal_code, street))
        else: 
            cursor.execute("""
                INSERT INTO locations (vote_id, town, postal_code, street)
                VALUES (?, ?, ?, NULL)
            """, (vote_id, town, postal_code))
    conn.commit()
    conn.close()

def find_votes(town, street, postal_code, user_id):
    today = datetime.datetime.now(ZoneInfo("Europe/Warsaw")).date()
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT v.id, v.topic, v.description, v.start_date, v.end_date, v.admin_id
        FROM votes v
        WHERE v.start_date <= ? AND v.end_date >= ? AND NOT EXISTS (
              SELECT 1 FROM opinions o
              WHERE o.vote_id = v.id AND o.user_id = ?
          )
        ORDER BY end_date ASC
    """, (today, today, user_id))
    votes = cursor.fetchall()

    matching_votes = []
    for vote_id, topic, description, start_date, end_date, admin_id in votes:
        cursor.execute("""
            SELECT 1 FROM locations
            WHERE vote_id = ?
              AND town = ?
              AND postal_code = ?
              AND (street IS NULL OR street = ?)
            LIMIT 1
        """, (vote_id, town, postal_code, street))
        if cursor.fetchone():
            matching_votes.append({
                "id": vote_id,
                "topic": topic,
                "description": description,
                "start_date": start_date,
                "end_date": end_date,
                "admin_id": admin_id
            })

    conn.close()
    return matching_votes

def find_votes_cast(user_id):
    today = datetime.datetime.now(ZoneInfo("Europe/Warsaw")).date()
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
                   SELECT v.id, v.topic, v.description, v.start_date, v.end_date, v.admin_id, o.opinion FROM opinions as 'o' JOIN votes as 'v' ON o.vote_id = v.id WHERE o.user_id = ? AND v.start_date <= ? AND v.end_date >= ? ORDER BY v.end_date ASC""", (user_id, today, today,))
    votes = cursor.fetchall()
    matching_votes = []
    for vote in votes:
       id, topic, description, start_date, end_date, admin_id, opinion = vote
       matching_votes.append({
                    "id": id,
                    "topic": topic,
                    "description": description,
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

def find_admins_votes(admin_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""SELECT * FROM votes WHERE admin_id = ?""", (admin_id,) )
    votes = cursor.fetchall()

    matching_votes = []
    for vote in votes:
        id, topic, description, start_date, end_date, location_list, admin_id = vote
        matching_votes.append({
                            "id": id,
                            "topic": topic,
                            "description": description,
                            "start_date": start_date,
                            "end_date": end_date,
                            "location": location_list,
                            "admin_id": admin_id
                        })
    conn.close()
    return matching_votes

def vote_stats_info(admin_id, vote_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""SELECT COUNT(DISTINCT u.id) FROM users u JOIN locations l ON u.town = l.town AND u.postal_code = l.postal_code AND (l.street IS NULL OR u.street = l.street) WHERE l.vote_id = ?""", (vote_id,) )
    all_users = cursor.fetchone()
    cursor.execute("""SELECT COUNT(*) FROM votes AS v JOIN opinions AS o ON v.id = o.vote_id WHERE v.id = ?""", (vote_id,))
    given_opinions = cursor.fetchone()
    conn.close()
    all_users_number = all_users[0]
    given_opinions_number = given_opinions[0]

    #print(all_users_number, given_opinions_number)
    return all_users_number, given_opinions_number
