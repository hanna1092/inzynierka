from database import db

class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable = False)
    last_name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    street = db.Column(db.String(150), nullable = False)
    town = db.Column(db.String(150), nullable = False)
    postal_code = db.Column(db.String(20), nullable = False)
    role = db.Column(db.String(50), default='user')

class Admin(db.Model):
    __tablename__ = "admins"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable = False)
    last_name = db.Column(db.String(150), nullable = False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(50), default = 'admin')

class Vote(db.Model):
    __tablename__ = "votes"
    id = db.Column(db.Integer, primary_key=True)
    type = db.Column(db.String(50), nullable = False)
    topic = db.Column(db.String(200),nullable = False)
    description = db.Column(db.Text)
    start_date = db.Column(db.Date, nullable = False)
    end_date = db.Column(db.Date, nullable = False)
    polygon_location = db.Column(db.Text)
    comment_summary = db.Column(db.Text)
    admin_id = db.Column(db.Integer, db.ForeignKey('admins.id', ondelete="CASCADE"))
    locations = db.relationship('Location', backref='vote',cascade="all, delete-orphan", lazy=True)
    questions = db.relationship('Question', backref='vote', cascade="all, delete-orphan", lazy=True)
    opinions_text = db.relationship('OpinionsText', backref='vote', cascade="all, delete-orphan", lazy=True)
    opinions_calendar = db.relationship('OpinionsCalendar', backref='vote', cascade="all, delete-orphan", lazy=True)
    opinions_map = db.relationship('OpinionsMap', backref='vote', cascade="all, delete-orphan", lazy=True)
    form_responses = db.relationship('FormResponse', backref='vote', cascade="all, delete-orphan", lazy=True)

class Location(db.Model):
    __tablename__ = "locations"
    id = db.Column(db.Integer, primary_key=True)
    vote_id = db.Column(db.Integer, db.ForeignKey('votes.id',ondelete="CASCADE"))
    town = db.Column(db.String(150))
    postal_code = db.Column(db.String(20))
    street = db.Column(db.String(150))

class Question(db.Model):
    __tablename__ = "questions"
    id = db.Column(db.Integer, primary_key=True)
    vote_id = db.Column(db.Integer, db.ForeignKey('votes.id', ondelete="CASCADE"))
    question = db.Column(db.Text, nullable = False)
    responses = db.relationship('Response', backref='question', cascade="all, delete-orphan", lazy=True)

class Response(db.Model):
    __tablename__ = "responses"
    id = db.Column(db.Integer, primary_key=True)
    question_id = db.Column(db.Integer, db.ForeignKey('questions.id', ondelete="CASCADE"))
    response = db.Column(db.Text, nullable = False)

class OpinionsText(db.Model):
    __tablename__ = "opinions_text"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete="CASCADE"))
    vote_id = db.Column(db.Integer, db.ForeignKey('votes.id', ondelete="CASCADE"))
    opinion = db.Column(db.Text)

class OpinionsCalendar(db.Model):
    __tablename__ = "opinions_calendar"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id',ondelete="CASCADE"))
    vote_id = db.Column(db.Integer, db.ForeignKey('votes.id', ondelete="CASCADE"))
    start_date = db.Column(db.String(20), nullable = False)
    end_date = db.Column(db.String(20), nullable = False)
    comment = db.Column(db.Text)

class OpinionsMap(db.Model):
    __tablename__ = "opinions_map"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete="CASCADE"))
    vote_id = db.Column(db.Integer, db.ForeignKey('votes.id', ondelete="CASCADE"))
    opinion = db.Column(db.Text, nullable = False)
    comment = db.Column(db.Text)

class FormResponse(db.Model):
    __tablename__ = "form_responses"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete="CASCADE"))
    vote_id = db.Column(db.Integer, db.ForeignKey('votes.id', ondelete="CASCADE"))
    question_id = db.Column(db.Integer, db.ForeignKey('questions.id', ondelete="CASCADE"))
    response_id = db.Column(db.Integer, db.ForeignKey('responses.id', ondelete="CASCADE"))
