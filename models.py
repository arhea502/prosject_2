from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

db = SQLAlchemy()

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(10), default='user')

class Section(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    icon = db.Column(db.String(10), default='📁')
    subsections = db.relationship('Subsection', backref='section', lazy=True, cascade='all, delete-orphan')

class Subsection(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    section_id = db.Column(db.Integer, db.ForeignKey('section.id'), nullable=False)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    items = db.relationship('LearningItem', backref='subsection', lazy=True, cascade='all, delete-orphan', order_by='LearningItem.order')

class LearningItem(db.Model):
    """
    Ett lærings-element. Kan være:
      - 'markdown'  : forklaringstekst med markdown-formatering
      - 'quiz'      : flervalgsspørsmål med 4 alternativer
      - 'open'      : åpen tekstoppgave med valgfri fasit
    """
    id = db.Column(db.Integer, primary_key=True)
    subsection_id = db.Column(db.Integer, db.ForeignKey('subsection.id'), nullable=False)
    item_type = db.Column(db.String(20), nullable=False)   # 'markdown' | 'quiz' | 'open'
    title = db.Column(db.String(200))                       # valgfri overskrift
    content = db.Column(db.Text, nullable=False)            # markdown-tekst ELLER spørsmålstekst
    answer_key = db.Column(db.Text)                         # fasit for open-oppgave
    options = db.Column(db.Text)                            # JSON: ["A","B","C","D"]
    correct_option = db.Column(db.Integer)                  # 0-3
    order = db.Column(db.Integer, default=0)

class UserProgress(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    item_id = db.Column(db.Integer, db.ForeignKey('learning_item.id'), nullable=False)
    completed = db.Column(db.Boolean, default=False)
    correct = db.Column(db.Boolean, default=False)
    __table_args__ = (db.UniqueConstraint('user_id', 'item_id'),)

class SubsectionVisit(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    subsection_id = db.Column(db.Integer, db.ForeignKey('subsection.id'), nullable=False)
    __table_args__ = (db.UniqueConstraint('user_id', 'subsection_id'),)

class UserAnswer(db.Model):
    """Lagrer hva brukeren faktisk skrev som svar på åpne oppgaver."""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    item_id = db.Column(db.Integer, db.ForeignKey('learning_item.id'), nullable=False)
    answer_text = db.Column(db.Text)
    __table_args__ = (db.UniqueConstraint('user_id', 'item_id'),)
