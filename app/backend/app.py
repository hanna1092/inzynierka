from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from routes import bp
from config import Config
from database import db
from models import User, Admin, Vote, Location, Question, Response, OpinionsText, OpinionsCalendar, OpinionsMap, FormResponse
import bcrypt

#db = SQLAlchemy()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    CORS(app, resources={r"/api/*": {"origins": "*"}})
    
    db.init_app(app)
    
    app.register_blueprint(bp, url_prefix='/api')

    return app

    

app = create_app()

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        password = "admin"
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        if not Admin.query.filter_by(email="admin3@admin.com").first():
            first_admin = Admin(
                name="admin",
                last_name="admin",
                email="admin3@admin.com",
                password=hashed_password.decode('utf-8'),
                role="admin"
        )
            db.session.add(first_admin)
        db.session.commit()
    app.run(debug=True,  host="0.0.0.0", port=5000) 