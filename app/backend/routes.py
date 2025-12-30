from flask import Blueprint, request, jsonify
from models import User, Admin, Vote, Location, Question, Response, OpinionsText, OpinionsCalendar, OpinionsMap, FormResponse
import bcrypt
import json
from datetime import datetime, date, timedelta
from database import db
import requests

bp = Blueprint('api', __name__)

@bp.route("/ping", methods=["GET"])
def ping():
    return "", 200

@bp.route("/register", methods=["POST"])
def register_user():
    data = request.json
    #if User.query.filter_by(email=data['email']).first():
    #    return jsonify({"error": "Email is already used"}), 400

    hashed_password = bcrypt.hashpw(data['password'].encode('utf-8'), bcrypt.gensalt())
    user = User(
        name=data['name'],
        last_name=data['last_name'],
        email=data['email'],
        password=hashed_password.decode('utf-8'),
        street=data.get('street'),
        town=data.get('town'),
        postal_code=data.get('postal_code')
    )
    db.session.add(user)
    db.session.commit()
    return  "", 201

@bp.route("/login", methods=["POST"])
def login():
    data = request.json
    user = User.query.filter_by(email=data['email']).first()
    admin = Admin.query.filter_by(email=data['email']).first()

    if user and bcrypt.checkpw(data['password'].encode('utf-8'), user.password.encode('utf-8')):
        return jsonify({
            "name": user.name,
            "last_name": user.last_name,
            "email": user.email,
            "role": "user",
            "user_id": user.id,
            "town": user.town,
            "street": user.street,
            "postal_code": user.postal_code
        })

    elif admin and bcrypt.checkpw(data['password'].encode('utf-8'), admin.password.encode('utf-8')):
        return jsonify({
            "name": admin.name,
            "last_name": admin.last_name,
            "email": admin.email,
            "role": "admin",
            "admin_id": admin.id
        })

    else:
        return "", 401
    
@bp.route("/check_email", methods=["POST"])
def check_email():
    data = request.json
    email = data["email"]
    if not email:
        return "", 400

    if User.query.filter_by(email=email).first() or Admin.query.filter_by(email=email).first():
        return jsonify({"exists": True})
    else:
        return jsonify({"exists": False})
    
@bp.route("/save_created_vote", methods = ["POST"])
def save_created_vote():
    data = request.json
    vote = Vote(
        type=data['type'],
        topic=data['topic'],
        description=data['description'],
        start_date=datetime.strptime(data['start_date'], "%Y-%m-%d").date(),
        end_date=datetime.strptime(data['end_date'], "%Y-%m-%d").date(),
        polygon_location=json.dumps(data.get('polygon_location', [])),
        admin_id=data['admin_id']
    )
    db.session.add(vote)
    db.session.commit()

    for loc in data.get('location', []):
        town = loc["town"]
        postal_code = loc["postal_code"]
        streets = loc.get("streets")
        if streets:
            for street in streets:
                location = Location(vote_id=vote.id, town=town, postal_code=postal_code, street=street)
                db.session.add(location)
        else:
            location = Location(vote_id=vote.id, town=town, postal_code=postal_code, street=None)
            db.session.add(location)

    for q in data.get("form", []):
        question = Question(vote_id=vote.id, question=q["question"])
        db.session.add(question)
        db.session.flush()  
        for resp_text in q.get("responses", []):
            response = Response(question_id=question.id, response=resp_text)
            db.session.add(response)

    db.session.commit()
    return "", 201

@bp.route("/find_votes", methods=["POST"])
def find_votes():
    data = request.json
    user_id = data['user_id']
    town = data.get('town')
    street = data.get('street')
    postal_code = data.get('postal_code')

    today = date.today()
    votes = (
        Vote.query
        .filter(Vote.start_date <= today, Vote.end_date >= today)
        .all()
    )

    result = []

    for vote in votes:
        already_voted = (
            next((x for x in vote.opinions_text if x.user_id == user_id), None) or
            next((x for x in vote.opinions_calendar if x.user_id == user_id), None) or
            next((x for x in vote.opinions_map if x.user_id == user_id), None)
        )

        if already_voted:
            continue

        matching_location = False

        for loc in vote.locations:
            if (
                loc.town == town and
                loc.postal_code == postal_code and
                (loc.street is None or loc.street == "" or loc.street == street)
            ):
                matching_location = True
                break

        if not matching_location:
            continue

        if isinstance(vote.polygon_location, str):
            polygon = json.loads(vote.polygon_location)
        else:
            polygon = vote.polygon_location or []

       
        result.append({
            "id": vote.id,
            "vote_type": vote.type,
            "topic": vote.topic,
            "description": vote.description,
            "start_date": vote.start_date.isoformat(),
            "end_date": vote.end_date.isoformat(),
            "admin_id": vote.admin_id,
            "polygon_location": polygon
        })

    return jsonify(result)



@bp.route("/find_votes_cast", methods=["POST"])
def find_votes_cast():
    data = request.json
    user_id = data['user_id']

    today = date.today()
    results = []

    text_votes = (
        db.session.query(Vote, OpinionsText)
        .join(OpinionsText, OpinionsText.vote_id == Vote.id)
        .filter(OpinionsText.user_id == user_id)
        .filter(Vote.start_date <= today, Vote.end_date >= today)
        .all()
    )

    for vote, opinion in text_votes:
        results.append({
            "id": vote.id,
            "topic": vote.topic,
            "description": vote.description,
            "start_date": vote.start_date.isoformat(),
            "end_date": vote.end_date.isoformat(),
            "vote_type": "tekst",
            "opinion": opinion.opinion,
            "admin_id": vote.admin_id
        })

    calendar_votes = (
        db.session.query(Vote, OpinionsCalendar)
        .join(OpinionsCalendar, OpinionsCalendar.vote_id == Vote.id)
        .filter(OpinionsCalendar.user_id == user_id)
        .filter(Vote.start_date <= today, Vote.end_date >= today)
        .all()
    )

    for vote, opinion in calendar_votes:
        results.append({
            "id": vote.id,
            "topic": vote.topic,
            "description": vote.description,
            "start_date": vote.start_date.isoformat(),
            "end_date": vote.end_date.isoformat(),
            "vote_type": "kalendarz",
            "opinion": {
                "start_date": opinion.start_date,
                "end_date": opinion.end_date
            },
            "admin_id": vote.admin_id,
            "comment" : opinion.comment
        })

    map_votes = (
        db.session.query(Vote, OpinionsMap)
        .join(OpinionsMap, OpinionsMap.vote_id == Vote.id)
        .filter(OpinionsMap.user_id == user_id)
        .filter(Vote.start_date <= today, Vote.end_date >= today)
        .all()
    )

    for vote, opinion in map_votes:

        if isinstance(vote.polygon_location, str):
            polygon = json.loads(vote.polygon_location)
        else:
            polygon = vote.polygon_location or []

        results.append({
            "id": vote.id,
            "topic": vote.topic,
            "description": vote.description,
            "start_date": vote.start_date.isoformat(),
            "end_date": vote.end_date.isoformat(),
            "polygon_location": polygon,
            "vote_type": "mapa",
            "opinion": opinion.opinion,
            "admin_id": vote.admin_id,
            "comment" : opinion.comment
        })

    return jsonify(results)


@bp.route("/vote_form", methods=["POST"])
def vote_form():
    data = request.json
    vote_id = data["vote_id"]

    questions = Question.query.filter_by(vote_id=vote_id).all()

    result = []

    for q in questions:
        responses = Response.query.filter_by(question_id=q.id).all()

        result.append({
            "question_id": q.id,
            "question": q.question,
            "responses": [
                {
                    "response_id": r.id,
                    "response": r.response
                }
                for r in responses
            ]
        })

    return jsonify(result)

@bp.route("/save_opinion_text", methods=["POST"])
def save_opinion_text():
    data = request.json
    user_id = data["user_id"]
    vote_id = data["vote_id"]
    opinion = data["opinion"]

    entry = OpinionsText.query.filter_by(user_id=user_id, vote_id=vote_id).first()

    if entry:
        db.session.delete(entry)
    
    entry = OpinionsText(user_id=user_id, vote_id=vote_id, opinion=opinion)

    db.session.add(entry)
    db.session.commit()

    return "", 200

@bp.route("/save_opinion_calendar", methods=["POST"])
def save_opinion_calendar():
    data = request.json
    user_id = data["user_id"]
    vote_id = data["vote_id"]
    start_date = data["start_date"]
    end_date = data["end_date"]
    comment = data["comment"]

    entry = OpinionsCalendar.query.filter_by(user_id=user_id, vote_id=vote_id).first()

    if entry:
        db.session.delete(entry)
    
    entry = OpinionsCalendar(
        user_id=user_id, vote_id=vote_id,
        start_date=start_date, end_date=end_date, comment = comment)

    db.session.add(entry)
    db.session.commit()

    return "", 200

@bp.route("/save_opinion_map", methods=["POST"])
def save_opinion_map():
    data = request.json
    user_id = data["user_id"]
    vote_id = data["vote_id"]
    area_index = data["area_index"]
    comment = data["comment"]

    entry = OpinionsMap.query.filter_by(user_id=user_id, vote_id=vote_id).first()

    if entry:
        db.session.delete(entry)
    
    entry = OpinionsMap(user_id=user_id, vote_id=vote_id, opinion=area_index, comment = comment)
    db.session.add(entry)
    db.session.commit()

    return "", 200

@bp.route("/save_form", methods=["POST"])
def save_form():
    data = request.json
    user_id = data["user_id"]
    vote_id = data["vote_id"]
    answers = data["answers"] 

    answered_question_ids = set(map(int, answers.keys()))

    FormResponse.query.filter(
        FormResponse.user_id == user_id,
        FormResponse.vote_id == vote_id,
        ~FormResponse.question_id.in_(answered_question_ids)
        ).delete(synchronize_session=False)


    for question_id, response_id in answers.items():


        FormResponse.query.filter_by(
            user_id=user_id,
            vote_id=vote_id,
            question_id=question_id
        ).delete()

        entry = FormResponse(
            user_id=user_id,
            vote_id=vote_id,
            question_id=question_id,
            response_id=response_id
        )
        db.session.add(entry)

    db.session.commit()


    return "", 200

@bp.route("/admin_votes", methods=["POST"])
def admin_votes():
    data = request.json
    admin_id = data["admin_id"]

    votes = Vote.query.filter_by(admin_id=admin_id).all()

    result = []
    for v in votes:
        result.append({
            "id": v.id,
            "type": v.type,
            "topic": v.topic,
            "description": v.description,
            "start_date": v.start_date.isoformat(),
            "end_date": v.end_date.isoformat(),
            "polygon_location": json.loads(v.polygon_location) if v.polygon_location else [],
            "admin_id": v.admin_id,
            "comment_summary": v.comment_summary if v.comment_summary else ""
        })

    return jsonify(result)

@bp.route("/vote_stats", methods=["POST"])
def vote_stats():
    data = request.json
    admin_id = data["admin_id"]
    vote_id = data["vote_id"]

    vote = Vote.query.get(vote_id)
    all_users_count = User.query.join(
        Location,
        (User.town == Location.town)
        & (User.postal_code == Location.postal_code)
        & ((Location.street == None) | (User.street == Location.street))
    ).filter(Location.vote_id == vote_id).distinct().count()

    given = (
        OpinionsText.query.filter_by(vote_id=vote_id).count() +
        OpinionsCalendar.query.filter_by(vote_id=vote_id).count() +
        OpinionsMap.query.filter_by(vote_id=vote_id).count()
    )

    return jsonify({
        "all_users": all_users_count,
        "given_opinions": given
    })

@bp.route("/map_summary", methods=["POST"])
def map_summary_route():
    data = request.json
    vote_id = data["vote_id"]

    vote = Vote.query.get(vote_id)
    locations = json.loads(vote.polygon_location) if vote.polygon_location else []

    counts_raw = db.session.query(
        OpinionsMap.opinion,
        db.func.count(OpinionsMap.opinion)
    ).filter_by(vote_id=vote_id).group_by(OpinionsMap.opinion).all()

    counts = {op: cnt for op, cnt in counts_raw}

    return jsonify({
        "counts": counts,
        "locations": locations
    })

@bp.route("/calendar_summary", methods=["POST"])
def calendar_summary_route():
    data = request.json
    vote_id = data["vote_id"]

    entries = OpinionsCalendar.query.filter_by(vote_id=vote_id).all()

    counts = {}

    for e in entries:
        start = datetime.strptime(e.start_date, "%Y-%m-%d").date()
        end = datetime.strptime(e.end_date, "%Y-%m-%d").date()
        delta = (end - start).days

        for i in range(delta + 1):
            day = start + timedelta(days=i)
            day_str = day.isoformat()
            counts[day_str] = counts.get(day_str, 0) + 1
    print(counts)

    return jsonify(counts)

@bp.route("/text_summary", methods=["POST"])
def text_summary_route():
    data = request.json
    vote_id = data["vote_id"]

    vote = Vote.query.get(vote_id)

    opinions_raw = OpinionsText.query.filter_by(vote_id=vote_id).all()
    opinions_text = [o.opinion for o in opinions_raw]

    opinions_map_raw = OpinionsMap.query.filter_by(vote_id=vote_id).all()
    opinions_map = [o.comment for o in opinions_map_raw]

    opinions_calendar_raw = OpinionsCalendar.query.filter_by(vote_id=vote_id).all()
    opinions_calendar = [o.comment for o in opinions_calendar_raw]

    opinions = opinions_text + opinions_map + opinions_calendar

    return jsonify({
        "topic": vote.topic,
        "description": vote.description,
        "opinions": opinions
    })

@bp.route("/form_summary", methods=["POST"])
def form_summary_route():
    data = request.json
    vote_id = data["vote_id"]

    questions = Question.query.filter_by(vote_id=vote_id).all()

    summary = []

    for q in questions:
        responses = Response.query.filter_by(question_id=q.id).all()

        count_raw = db.session.query(
            FormResponse.response_id,
            db.func.count(FormResponse.response_id)
        ).filter(FormResponse.question_id == q.id).group_by(FormResponse.response_id).all()

        counts = {resp_id: cnt for resp_id, cnt in count_raw}

        summary.append({
            "question": q.question,
            "responses": [
                {
                    "response_id": r.id,
                    "response": r.response,
                    "count": counts.get(r.id, 0)
                } for r in responses
            ]
        })

    return jsonify(summary)

@bp.route('/delete', methods=['POST'])
def delete():
    data = request.json
    vote_id = data['vote_id']
    vote = Vote.query.get(vote_id)
    if vote:
        db.session.delete(vote)
        db.session.commit()
    return "", 200

@bp.route('/save_summary', methods=['POST'])
def save_summary():
    data = request.json
    vote_id = data['vote_id']
    summary = data['summary']

    entry = Vote.query.filter_by(id=vote_id).first()

    if entry:
        entry.comment_summary = summary

    db.session.commit()
    return "", 200

@bp.route("/check_summary", methods=["POST"])
def check_summary():
    data = request.json
    vote_id = data["vote_id"]
    if not vote_id:
        return "", 400

    resp = Vote.query.filter_by(id=vote_id).first()
    if resp.comment_summary is not None:
        return jsonify({"exists": True, "summary": resp.comment_summary})
    else:
        return jsonify({"exists": False})

@bp.route('/generate', methods=['POST'])
def generate_text():

    # # Test if Ollama is alive
    # test_url = "https://hanka123-lama_kivy.hf.space/api/tags"
    # res = requests.get(test_url)
    # s = f"Status: {res.status_code}"
    # c = f"Content: {res.text}"
    # print(f"Status: {res.status_code}")
    # print(f"Content: {res.text}")
    # if res.status_code != 2:
    #     return jsonify({"s": s, "c": c}), res.status_code

    HF_TOKEN = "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"
    url1 = "https://hanka123-lama-kivy.hf.space/api/generate"
    url2 = "https://huggingface.co/spaces/hanka123/lama_kivy/proxy"
    data = request.json
    prompt = data.get('prompt', '')
    system = data.get('system', '')
    try:
        response = requests.post(
            url1,
            #headers = {"AUTHORIZATION": f"Bearer {HF_TOKEN}", "Content-Type": "application/json"},
            json={"model": "hf.co/mradermacher/Llama-PLLuM-8B-instruct-GGUF:latest", "prompt": prompt, "system":system},
            stream=True
        )
        print(response.status_code)
        if response.status_code != 200:
            error_msg = f"Upstream Error {response.status_code}: {response.text[:200]}"
            print(error_msg) # Print to server console for debugging
            return jsonify({"error": error_msg, "response": response}), 502 # 502 = Bad Gateway

        full_output = ""
        for line in response.iter_lines():
            if line:
                try:
                    # Decode line
                    decoded_line = line.decode('utf-8')
                    # Parse JSON
                    chunk = json.loads(decoded_line)
                    full_output += chunk.get("response", "")
                except json.JSONDecodeError:
                    print(f"Failed to parse JSON line: {line}")
                    continue

        if "Summary:" in full_output:
            full_output = full_output.split("Summary:")[-1].strip()

        return jsonify({"response": full_output}), 200

    except Exception as e:
        print(f"Server Exception: {str(e)}")
        return jsonify({"error": str(e)}), 500


