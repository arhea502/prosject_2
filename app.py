from flask import Flask, render_template, redirect, url_for, flash, request
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, Section
from forms import LoginForm, SectionForm

app = Flask(__name__)
app.config['SECRET_KEY'] = 'supersecretkey'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///learning.db'

db.init_app(app)
login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
def index():
    sections = Section.query.all()
    return render_template('index.html', sections=sections)

@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and check_password_hash(user.password_hash, form.password.data):
            login_user(user)
            return redirect(url_for('admin_dashboard') if user.role=='admin' else url_for('index'))
        flash('Ugyldig brukernavn eller passord')
    return render_template('login.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/admin')
@login_required
def admin_dashboard():
    if current_user.role != 'admin':
        return redirect(url_for('index'))
    sections = Section.query.all()
    return render_template('admin_dashboard.html', sections=sections)

@app.route('/admin/section/add', methods=['GET', 'POST'])
@login_required
def add_section():
    if current_user.role != 'admin':
        return redirect(url_for('index'))
    form = SectionForm()
    if form.validate_on_submit():
        section = Section(title=form.title.data, description=form.description.data)
        db.session.add(section)
        db.session.commit()
        flash('Seksjon lagt til!')
        return redirect(url_for('admin_dashboard'))
    return render_template('section_form.html', form=form)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)