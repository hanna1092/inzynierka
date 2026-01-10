
import requests
import socket

hostname = socket.gethostname()
IPAddr = socket.gethostbyname(hostname)
API_URL = "https://konsultacje-czeshucdcpg5cdac.germanywestcentral-01.azurewebsites.net"
#API_URL = f"http://{IPAddr}:5000"  

def safe_post(endpoint, payload):
    try:
        resp = requests.post(f"{API_URL}{endpoint}", json=payload, timeout=10000)
        resp.raise_for_status()
    
        return resp.json() if resp.content else None
    except requests.exceptions.HTTPError as e:
        print(f"HTTP error on {endpoint}: {e}, response: {resp.text}")
        return None
    except requests.exceptions.RequestException as e:
        print(f"Request failed on {endpoint}: {e}")
        return None
    
def check_backend_connection(timeout=3):
    try:
        resp = requests.get(f"{API_URL}/api/ping", timeout=timeout)
        return resp.status_code == 200
    except requests.exceptions.RequestException:
        return False


def save_user(name, last_name, email, password, street, town, postal_code):
    data = {"name":name, "last_name": last_name, "email": email, "password":password, "street": street, "town":town, "postal_code": postal_code}
    return safe_post("/api/register", data)

def check_login(email, password):
    data = {"email": email, "password":password}
    return safe_post("/api/login", data)

def check_email(email):
    return safe_post("/api/check_email", {"email": email})

def save_create_vote(type, topic, description, start_date, end_date, location, admin_id, polygon_location, form):
    data = {"type":type, "topic":topic, "description":description,"start_date":start_date, "end_date":end_date, "location":location, "admin_id":admin_id, "polygon_location":polygon_location, "form":form}
    return safe_post("/api/save_created_vote", data)

def find_votes(user_id, town, street, postal_code):
    data = {"user_id": user_id, "town": town, "street": street, "postal_code": postal_code}
    return safe_post("/api/find_votes", data)

def find_votes_cast(user_id):
    data = {"user_id": user_id}
    return safe_post("/api/find_votes_cast", data)

def get_vote_form(vote_id):
    data = {"vote_id": vote_id}
    return safe_post("/api/vote_form", data)

def save_opinion_text(user_id, vote_id, opinion):
    data = {"user_id": user_id, "vote_id": vote_id, "opinion": opinion}
    return safe_post("/api/save_opinion_text", data)

def save_opinion_calendar(user_id, vote_id, start_date, end_date, comment=""):
    data = {"user_id": user_id, "vote_id": vote_id, "start_date": start_date, "end_date": end_date, "comment": comment}
    return safe_post("/api/save_opinion_calendar", data)

def save_opinion_map(user_id, vote_id, area_index, comment=""):
    data = {"user_id": user_id, "vote_id": vote_id, "area_index": area_index, "comment":comment}
    return safe_post("/api/save_opinion_map", data)

def save_form(user_id, vote_id, answers):
    data = {"user_id": user_id, "vote_id": vote_id, "answers": answers}
    return safe_post("/api/save_form", data)

def find_admins_votes(admin_id):
    data = {"admin_id": admin_id}
    return safe_post("/api/admin_votes", data)

def vote_stats_info(admin_id, vote_id):
    data = {"admin_id": admin_id, "vote_id": vote_id}
    return safe_post("/api/vote_stats", data)

def map_summary(vote_id):
    data = {"vote_id": vote_id}
    return safe_post("/api/map_summary", data)

def calendar_summary(vote_id):
    data = {"vote_id": vote_id}
    return safe_post("/api/calendar_summary", data)

def text_summary(vote_id):
    data = {"vote_id": vote_id}
    return safe_post("/api/text_summary", data)

def form_summary(vote_id):
    data = {"vote_id": vote_id}
    return safe_post("/api/form_summary", data)

def save_summary(vote_id, summary):
    data = {'vote_id':vote_id, 'summary':summary}
    return safe_post("/api/save_summary", data)

def check_summary(vote_id):
    data = {'vote_id': vote_id}
    return safe_post("/api/check_summary", data)

def delete(vote_id):
    data = {'vote_id': vote_id}
    return safe_post("/api/delete", data)



def chunk_opinions(opinions, max_chars=40000):
    chunks = []
    current_chunk = []
    current_length = 0

    for opinion in opinions:
        op_len = len(opinion)
        if current_length + op_len > max_chars and current_chunk:
            chunks.append(current_chunk)
            current_chunk = []
            current_length = 0
        
        current_chunk.append(opinion)
        current_length += op_len

    if current_chunk:
        chunks.append(current_chunk)
    return chunks


def generate_summary(topic, description, opinions):
   system = """
       Jesteś asystentem specjalizującym się w podsumowywaniu opinii użytkowników.
       Tworzysz krótkie, rzeczowe i neutralne podsumowania w języku polskim.
       Wskazujesz najczęściej powtarzające się zalety i wady.
       Nie dodajesz własnych opinii.
       Odpowiadasz w trzeciej osobie liczby mnogiej.
       Mówisz co myślą mieszkańcy.
       Nie komentujesz tego co napisałeś.
       """


   all_opinions_text = "\n".join(opinions)
   if len(all_opinions_text) < 60000:
    prompt = f"""Przeanalizuj poniższe teksty i wygeneruj podsumowanie.
        ## Temat: {topic}
        ## Opis: {description}
        ## Opinie:
        {all_opinions_text}
        ## Podsumowanie:"""
    data = {'prompt': prompt, 'system': system}
    result = safe_post("/api/generate", data)
    return {"response": result['response']}
   
   fragments = chunk_opinions(opinions, max_chars=40000)
   fragment_summaries = []
   for fragment in fragments:
       fragment_text = "\n".join(fragment)
       prompt = f"""Przeanalizuj poniższe teksty i wygeneruj podsumowanie. 

        ## Temat projektu:
       {topic}
        ## Opis projektu:
       {description}
        ## Treść do analizy:
       {fragment_text}
        ## Podsumowanie:
       """
        
       data = {'prompt': prompt, 'system': system}
       summary = safe_post("/api/generate", data)
       fragment_summaries.append(summary['response'])

    
    
   return generate_summary(topic, description, fragment_summaries)







    

