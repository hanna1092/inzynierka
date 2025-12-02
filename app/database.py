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
                   type TEXT,
                   topic TEXT,
                   description TEXT,
                   start_date TEXT,
                   end_date TEXT,
                   location TEXT,
                   polygon_location TEXT,
                   admin_id INTEGER
                   )
                """)
    
    cursor.execute("""CREATE TABLE if not exists opinions_text(
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   user_id INTEGER,
                   vote_id INTEGER,
                   opinion TEXT
                   )
                """)
    
    cursor.execute("""CREATE TABLE if not exists opinions_calendar(
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   user_id INTEGER,
                   vote_id INTEGER,
                   start_date TEXT,
                   end_date TEXT
                   )
                """)
    
    cursor.execute("""CREATE TABLE if not exists opinions_map(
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
    
    cursor.execute("""CREATE TABLE if not exists questions(
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   vote_id INTEGER,
                   question TEXT)""")
    
    cursor.execute("""CREATE TABLE if not exists responses(
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   question_id INTEGER,
                   response TEXT)""")
    
    cursor.execute("""CREATE TABLE if not exists form_responses(
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   user_id INTEGER,
                   vote_id INTEGER,
                   question_id INTEGER,
                   response_id INTEGER)""")
    
    password = "admin"
    hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
    cursor.execute("""
            INSERT OR IGNORE INTO admins (name, last_name, email, password, role)
            VALUES (?, ?, ?, ?, ?)
        """, ("admin", "admin", "admin@admin.com", hashed_password.decode('utf-8'), "admin"))
    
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

def save_create_vote(type, topic, description, start_date, end_date, location, admin_id, polygon_location, form):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    polygon_location_save = json.dumps(polygon_location)
    #form_save = json.dumps(form)
    cursor.execute("""
            INSERT INTO votes (type, topic, description, start_date, end_date, location, polygon_location, admin_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (type, topic, description, str(start_date), str(end_date), None, polygon_location_save, admin_id))
    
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

    for q in form:

        question_text = q["question"]
        responses = q["responses"]
        cursor.execute("""
            INSERT INTO questions (vote_id, question)
            VALUES (?, ?)
        """, (vote_id, question_text))

        question_id = cursor.lastrowid 

        for answer in responses:
            cursor.execute("""
                INSERT INTO responses (question_id, response)
                VALUES (?, ?)
            """, (question_id, answer))
    conn.commit()
    conn.close()

def find_votes(town, street, postal_code, user_id):
    today = datetime.datetime.now(ZoneInfo("Europe/Warsaw")).date()
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT v.id, v.type, v.topic, v.description, v.start_date, v.end_date, v.polygon_location, v.admin_id
        FROM votes v
        WHERE v.start_date <= ? AND v.end_date >= ? AND NOT EXISTS (
              SELECT 1 FROM opinions_text ot
              WHERE ot.vote_id = v.id AND ot.user_id = ?
          ) AND NOT EXISTS (SELECT 1 FROM opinions_calendar oc
              WHERE oc.vote_id = v.id AND oc.user_id = ?)
            AND NOT EXISTS (SELECT 1 FROM opinions_map om
              WHERE om.vote_id = v.id AND om.user_id = ?)
        ORDER BY end_date ASC
    """, (today, today, user_id, user_id, user_id))
    votes = cursor.fetchall()
    matching_votes = []
    for vote_id, vote_type, topic, description, start_date, end_date, polygon_location_json, admin_id in votes:
        polygon_location = json.loads(polygon_location_json)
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
                "vote_type": vote_type,
                "topic": topic,
                "description": description,
                "start_date": start_date,
                "end_date": end_date,
                "admin_id": admin_id,
                "polygon_location": polygon_location
            })

    conn.close()
    return matching_votes
#def find_votes_cast(user_id):
    #today = datetime.datetime.now(ZoneInfo("Europe/Warsaw")).date()
    #conn = sqlite3.connect(DB_NAME)
    #cursor = conn.cursor()
    #cursor.execute("""SELECT v.id, v.topic, v.description, v.start_date, v.end_date, v.admin_id, o.opinion FROM opinions as 'o' JOIN votes as 'v' ON o.vote_id = v.id WHERE o.user_id = ? AND v.start_date <= ? AND v.end_date >= ? ORDER BY v.end_date ASC""", (user_id, today, today,))
    #votes = cursor.fetchall()
    #matching_votes = []
    #for vote in votes:
    #   id, topic, description, start_date, end_date, admin_id, opinion = vote
    #
    #    matching_votes.append({
    #                "id": id,
    #                "topic": topic,
    #                "description": description,
    #                "start_date": start_date,
    #                "end_date": end_date,
    #                "admin_id": admin_id,
    #                "opinion" : opinion
    #            }) 
    #return matching_votes


def find_votes_cast(user_id):
    today = datetime.datetime.now(ZoneInfo("Europe/Warsaw")).date()
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    results = []

    cursor.execute("""
        SELECT v.id, v.topic, v.description, v.start_date, v.end_date, v.admin_id, 'text', o.opinion
        FROM votes v
        JOIN opinions_text o ON o.vote_id = v.id
        WHERE o.user_id = ? AND v.start_date <= ? AND v.end_date >= ?
    """, (user_id, today, today))
    for row in cursor.fetchall():
        id, topic, description, start_date, end_date, admin_id, vote_type, opinion = row
        results.append({
            "id": id, "topic": topic, "description": description,
            "start_date": start_date, "end_date": end_date, "admin_id": admin_id,
            "opinion": opinion, "vote_type": vote_type
        })

    cursor.execute("""
        SELECT v.id, v.topic, v.description, v.start_date, v.end_date, v.admin_id, 'calendar', o.start_date, o.end_date
        FROM votes v
        JOIN opinions_calendar o ON o.vote_id = v.id
        WHERE o.user_id = ? AND v.start_date <= ? AND v.end_date >= ?
    """, (user_id, today, today))
    for row in cursor.fetchall():
        id, topic, description, start_date, end_date, admin_id, vote_type, sel_start, sel_end = row
        results.append({
            "id": id, "topic": topic, "description": description,
            "start_date": start_date, "end_date": end_date, "admin_id": admin_id,
            "opinion": {"start_date": sel_start, "end_date": sel_end}, "vote_type": vote_type
        })

    cursor.execute("""
        SELECT v.id, v.topic, v.description, v.start_date, v.end_date, v.polygon_location, v.admin_id, 'map', o.opinion
        FROM votes v
        JOIN opinions_map o ON o.vote_id = v.id
        WHERE o.user_id = ? AND v.start_date <= ? AND v.end_date >= ?
    """, (user_id, today, today))
    for row in cursor.fetchall():
        id, topic, description, start_date, end_date, polygon_location_json, admin_id, vote_type, opinion = row
        polygon_location = json.loads(polygon_location_json)
        results.append({
            "id": id, "topic": topic, "description": description,
            "start_date": start_date, "end_date": end_date, "polygon_location": polygon_location, "admin_id": admin_id,
            "opinion": opinion, "vote_type": vote_type
        })

    conn.close()
    return results

def get_vote_form(vote_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, question FROM questions
        WHERE vote_id = ?
    """, (vote_id,))
    questions = cursor.fetchall()

    result = []

    for q_id, question_text in questions:

        cursor.execute("""
            SELECT id, response FROM responses
            WHERE question_id = ?
        """, (q_id,))
        answers = cursor.fetchall()

        result.append({
            "question_id": q_id,
            "question": question_text,
            "responses": [
                {"response_id": resp_id, "response": resp_text}
                for resp_id, resp_text in answers
            ]
        })

    conn.close()
    return result


def save_opinion_text(user_id, vote_id, opinion):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""SELECT id FROM opinions_text WHERE user_id=? AND vote_id=?""", (user_id, vote_id))
    opinion_id = cursor.fetchone()

    if opinion_id is None:
        cursor.execute("""INSERT INTO opinions_text (user_id, vote_id, opinion) VALUES (?, ?, ?)""",
                   (user_id, vote_id, opinion))
    else:
        cursor.execute("""UPDATE opinions_text SET opinion=? WHERE id=?""",
                   (opinion, opinion_id[0]))

    conn.commit()
    conn.close()

def save_opinion_calendar(user_id, vote_id, start_date, end_date):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""SELECT id FROM opinions_calendar WHERE user_id=? AND vote_id=?""", (user_id, vote_id))
    opinion_id = cursor.fetchone()

    if opinion_id is None:
        cursor.execute("""INSERT INTO opinions_calendar (user_id, vote_id, start_date, end_date) VALUES (?, ?, ?, ?)""",
                   (user_id, vote_id, start_date, end_date))
    else:
        cursor.execute("""UPDATE opinions_calendar SET start_date = ?, end_date = ? WHERE id=?""",
                   (start_date, end_date, opinion_id[0]))

    conn.commit()
    conn.close()

def save_opinion_map(user_id, vote_id, area_index):
    #area_points_json = json.dumps(area_points)
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""SELECT id FROM opinions_map WHERE user_id=? AND vote_id=?""", (user_id, vote_id))
    opinion_id = cursor.fetchone()

    if opinion_id is None:
        cursor.execute("""INSERT INTO opinions_map (user_id, vote_id, opinion) VALUES (?, ?, ?)""",
                   (user_id, vote_id, area_index))
    else:
        cursor.execute("""UPDATE opinions_map SET opinion = ? WHERE id=?""",
                   (area_index, opinion_id[0]))

    conn.commit()
    conn.close()

def save_form(user_id, vote_id, answers):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    for question_id, response_id in answers.items():
        cursor.execute("""
            SELECT id FROM form_responses
            WHERE user_id = ? AND question_id = ?
        """, (user_id, question_id))
        existing = cursor.fetchone()

        if existing:
            cursor.execute("""
                UPDATE form_responses
                SET response_id = ?
                WHERE id = ?
            """, (response_id, existing[0]))
        else:
            cursor.execute("""
                INSERT INTO form_responses (user_id, vote_id, question_id, response_id)
                VALUES (?, ?, ?, ?)
            """, (user_id, vote_id, question_id, response_id))

    conn.commit()
    conn.close()

def find_admins_votes(admin_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""SELECT * FROM votes WHERE admin_id = ?""", (admin_id,) )
    votes = cursor.fetchall()

    matching_votes = []
    for vote in votes:
        id, type, topic, description, start_date, end_date, location_list, polygon_location_json, admin_id = vote
        polygon_location = json.loads(polygon_location_json)
        #form = json.loads(form_json)
        matching_votes.append({
                            "id": id,
                            "type": type,
                            "topic": topic,
                            "description": description,
                            "start_date": start_date,
                            "end_date": end_date,
                            "location": location_list,
                            "polygon_location": polygon_location,
                            "admin_id": admin_id
                        })
    conn.close()
    return matching_votes

def vote_stats_info(admin_id, vote_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""SELECT COUNT(DISTINCT u.id) FROM users u JOIN locations l ON u.town = l.town AND u.postal_code = l.postal_code AND (l.street IS NULL OR u.street = l.street) WHERE l.vote_id = ?""", (vote_id,) )
    all_users = cursor.fetchone()
    cursor.execute("""SELECT COUNT(*) FROM votes AS v JOIN opinions_text AS ot ON v.id = ot.vote_id WHERE v.id = ?""", (vote_id,))
    given_opinions = cursor.fetchone()[0]
    cursor.execute("""SELECT COUNT(*) FROM votes AS v JOIN opinions_calendar AS oc ON v.id = oc.vote_id WHERE v.id = ?""", (vote_id,))
    given_opinions += cursor.fetchone()[0]
    cursor.execute("""SELECT COUNT(*) FROM votes AS v JOIN opinions_map AS om ON v.id = om.vote_id WHERE v.id = ?""", (vote_id,))
    given_opinions += cursor.fetchone()[0]
    conn.close()
    all_users_number = all_users[0]
    given_opinions_number = given_opinions

    #print("xd", all_users_number, given_opinions_number)
    return all_users_number, given_opinions_number

def map_summary(vote_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""SELECT polygon_location FROM votes as v  WHERE v.id = ?""", (vote_id,))
    locations_json = cursor.fetchone()
    locations = json.loads(locations_json[0])
    conn.close()
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""SELECT opinion, COUNT(*) FROM opinions_map WHERE vote_id = ? GROUP BY opinion""", (vote_id,))
    counts = dict(cursor.fetchall())
    conn.close()
    return counts, locations



def calendar_summary(vote_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT start_date, end_date FROM opinions_calendar
        WHERE vote_id = ?
    """, (vote_id,))
    
    counts = {} 
    for start_str, end_str in cursor.fetchall():
        start = datetime.datetime.strptime(start_str, "%Y-%m-%d").date()
        end = datetime.datetime.strptime(end_str, "%Y-%m-%d").date()
        delta = (end - start).days
        for i in range(delta + 1):
            day = start + datetime.timedelta(days=i)
            counts[day] = counts.get(day, 0) + 1

    conn.close()
    return counts

def text_summary(vote_id):
    opinions = []
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""SELECT topic, description FROM votes as v  WHERE v.id = ?""", (vote_id,))
    topic, description = cursor.fetchone()
    cursor.execute("""SELECT opinion FROM opinions_text WHERE vote_id = ?""", (vote_id,))
    opinions_result = cursor.fetchall()
    for opinion in opinions_result:
        opinion = str(opinion)
        print(opinion)
        opinion = opinion[2:(len(opinion) - 3)]
        print(opinion)
        opinions.append(opinion)

    return topic, description, opinions


def form_summary(vote_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, question FROM questions WHERE vote_id = ?
    """, (vote_id,))
    questions = cursor.fetchall()

    summary = []

    for q_id, question_text in questions:
        cursor.execute("""
            SELECT id, response FROM responses WHERE question_id = ?
        """, (q_id,))
        responses = cursor.fetchall()

        cursor.execute("""
            SELECT response_id, COUNT(*) 
            FROM form_responses
            WHERE question_id = ?
            GROUP BY response_id
        """, (q_id,))
        counts = dict(cursor.fetchall())


        summary.append({
            "question": question_text,
            "responses": [
                {
                    "response": resp_text,
                    "response_id": resp_id,
                    "count": counts.get(resp_id, 0)
                }
                for resp_id, resp_text in responses
            ]
        })

    conn.close()
    return summary