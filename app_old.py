from flask import Flask, render_template, redirect, url_for, request, flash, jsonify
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, Section, Subsection, LearningItem, UserProgress, SubsectionVisit, UserAnswer
import json

app = Flask(__name__)
app.config['SECRET_KEY'] = 'bytt-meg-til-noe-hemmelig'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)



@app.template_filter('from_json')
def from_json_filter(value):
    return json.loads(value) if value else []

login_manager = LoginManager(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def admin_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash('Du må være administrator.')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated

with app.app_context():
    db.create_all()
    if not User.query.filter_by(username='admin').first():
        db.session.add(User(
            username='admin',
            password_hash=generate_password_hash('admin123'),
            role='admin'
        ))
        db.session.commit()

# ── Bruker-sider ───────────────────────────────────────────────────────────────

@app.route('/')
@login_required
def index():
    return render_template('index.html', sections=Section.query.all())

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form['username']).first()
        if user and check_password_hash(user.password_hash, request.form['password']):
            login_user(user)
            return redirect(url_for('index'))
        flash('Feil brukernavn eller passord')
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']
        confirm  = request.form['confirm']
        if not username or not password:
            flash('Brukernavn og passord er påkrevd.')
        elif password != confirm:
            flash('Passordene er ikke like.')
        elif len(password) < 6:
            flash('Passordet må være minst 6 tegn.')
        elif User.query.filter_by(username=username).first():
            flash('Brukernavnet er allerede tatt.')
        else:
            db.session.add(User(username=username, password_hash=generate_password_hash(password)))
            db.session.commit()
            login_user(User.query.filter_by(username=username).first())
            return redirect(url_for('index'))
    return render_template('register.html')

@app.route('/section/<int:sid>')
@login_required
def section(sid):
    return render_template('section.html', section=Section.query.get_or_404(sid))

@app.route('/subsection/<int:sub_id>')
@login_required
def subsection(sub_id):
    sub = Subsection.query.get_or_404(sub_id)
    if not SubsectionVisit.query.filter_by(user_id=current_user.id, subsection_id=sub_id).first():
        db.session.add(SubsectionVisit(user_id=current_user.id, subsection_id=sub_id))
        db.session.commit()
    item_ids = [i.id for i in sub.items]
    progress = {}
    answers = {}
    if item_ids:
        for p in UserProgress.query.filter(UserProgress.user_id==current_user.id, UserProgress.item_id.in_(item_ids)).all():
            progress[p.item_id] = p
        for a in UserAnswer.query.filter(UserAnswer.user_id==current_user.id, UserAnswer.item_id.in_(item_ids)).all():
            answers[a.item_id] = a
    return render_template('subsection.html', sub=sub, progress=progress, answers=answers)

@app.route('/profile')
@login_required
def profile():
    prog_rows   = UserProgress.query.filter_by(user_id=current_user.id).all()
    visits      = SubsectionVisit.query.filter_by(user_id=current_user.id).all()
    done_ids    = {p.item_id for p in prog_rows if p.completed}
    correct_ids = {p.item_id for p in prog_rows if p.correct}
    visited_ids = {v.subsection_id for v in visits}
    total_tasks = LearningItem.query.filter(LearningItem.item_type.in_(['quiz','open'])).count()
    total_subs  = Subsection.query.count()
    return render_template('profile.html',
        done_ids=done_ids, correct_ids=correct_ids, visited_ids=visited_ids,
        total_tasks=total_tasks, total_subs=total_subs,
        sections=Section.query.all())

# ── Item-svar API ──────────────────────────────────────────────────────────────

@app.route('/item/<int:item_id>/check', methods=['POST'])
@login_required
def check_item(item_id):
    item = LearningItem.query.get_or_404(item_id)
    data = request.get_json() or {}
    is_correct = False

    if item.item_type == 'quiz':
        is_correct = int(data.get('answer', -1)) == item.correct_option
        result = {'correct': is_correct, 'correct_option': item.correct_option}

    elif item.item_type == 'open':
        answer_text = data.get('answer_text', '').strip()
        # Lagre svaret
        ua = UserAnswer.query.filter_by(user_id=current_user.id, item_id=item_id).first()
        if not ua:
            ua = UserAnswer(user_id=current_user.id, item_id=item_id)
            db.session.add(ua)
        ua.answer_text = answer_text
        result = {'ok': True}

    else:
        result = {'ok': True}

    # Lagre progress
    prog = UserProgress.query.filter_by(user_id=current_user.id, item_id=item_id).first()
    if not prog:
        prog = UserProgress(user_id=current_user.id, item_id=item_id)
        db.session.add(prog)
    prog.completed = True
    prog.correct   = is_correct
    db.session.commit()
    return jsonify(result)

# ── Admin-oppsett ──────────────────────────────────────────────────────────────

@app.route('/admin/setup', methods=['GET', 'POST'])
def admin_setup():
    if request.method == 'POST':
        admin = User.query.filter_by(role='admin').first()
        if not admin or not check_password_hash(admin.password_hash, request.form['old_password']):
            flash('Feil gammelt passord.')
            return render_template('admin_setup.html')
        new_u = request.form['new_username'].strip()
        new_p = request.form['new_password']
        if new_p != request.form['confirm']:
            flash('Passordene er ikke like.')
            return render_template('admin_setup.html')
        if len(new_p) < 6:
            flash('Passordet må være minst 6 tegn.')
            return render_template('admin_setup.html')
        existing = User.query.filter_by(username=new_u).first()
        if existing and existing.id != admin.id:
            flash('Det brukernavnet er tatt.')
            return render_template('admin_setup.html')
        admin.username      = new_u
        admin.password_hash = generate_password_hash(new_p)
        db.session.commit()
        flash(f'Admin oppdatert! Logg inn som "{new_u}".')
        return redirect(url_for('login'))
    return render_template('admin_setup.html')

# ── Admin-panel ────────────────────────────────────────────────────────────────

@app.route('/admin')
@login_required
@admin_required
def admin_panel():
    return render_template('admin/panel.html', sections=Section.query.all(), users=User.query.all())

# Admin: se brukersvar for ett element
@app.route('/admin/item/<int:item_id>/answers')
@login_required
@admin_required
def admin_item_answers(item_id):
    item = LearningItem.query.get_or_404(item_id)
    users = User.query.filter_by(role='user').all()
    rows = []
    for user in users:
        prog = UserProgress.query.filter_by(user_id=user.id, item_id=item_id).first()
        ans  = UserAnswer.query.filter_by(user_id=user.id, item_id=item_id).first()
        if prog and prog.completed:
            rows.append({
                'username': user.username,
                'completed': prog.completed,
                'correct': prog.correct,
                'answer_text': ans.answer_text if ans else None
            })
    return render_template('admin/item_answers.html', item=item, rows=rows)

# Seksjoner
@app.route('/admin/section/new', methods=['GET','POST'])
@login_required
@admin_required
def new_section():
    if request.method == 'POST':
        db.session.add(Section(title=request.form['title'], description=request.form['description'], icon=request.form.get('icon','📁')))
        db.session.commit()
        flash('Seksjon opprettet!')
        return redirect(url_for('admin_panel'))
    return render_template('admin/section_form.html', section=None)

@app.route('/admin/section/<int:sid>/edit', methods=['GET','POST'])
@login_required
@admin_required
def edit_section(sid):
    s = Section.query.get_or_404(sid)
    if request.method == 'POST':
        s.title = request.form['title']
        s.description = request.form['description']
        s.icon = request.form.get('icon', s.icon)
        db.session.commit()
        flash('Oppdatert!')
        return redirect(url_for('admin_panel'))
    return render_template('admin/section_form.html', section=s)

@app.route('/admin/section/<int:sid>/delete', methods=['POST'])
@login_required
@admin_required
def delete_section(sid):
    db.session.delete(Section.query.get_or_404(sid))
    db.session.commit()
    flash('Seksjon slettet.')
    return redirect(url_for('admin_panel'))

# Subseksjoner
@app.route('/admin/section/<int:sid>/subsection/new', methods=['GET','POST'])
@login_required
@admin_required
def new_subsection(sid):
    sec = Section.query.get_or_404(sid)
    if request.method == 'POST':
        db.session.add(Subsection(section_id=sid, title=request.form['title'], description=request.form['description']))
        db.session.commit()
        flash('Emne opprettet!')
        return redirect(url_for('admin_panel'))
    return render_template('admin/subsection_form.html', section=sec, sub=None)

@app.route('/admin/subsection/<int:sub_id>/edit', methods=['GET','POST'])
@login_required
@admin_required
def edit_subsection(sub_id):
    sub = Subsection.query.get_or_404(sub_id)
    if request.method == 'POST':
        sub.title = request.form['title']
        sub.description = request.form['description']
        db.session.commit()
        flash('Oppdatert!')
        return redirect(url_for('admin_panel'))
    return render_template('admin/subsection_form.html', section=sub.section, sub=sub)

@app.route('/admin/subsection/<int:sub_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_subsection(sub_id):
    db.session.delete(Subsection.query.get_or_404(sub_id))
    db.session.commit()
    flash('Emne slettet.')
    return redirect(url_for('admin_panel'))

# LearningItems
@app.route('/admin/subsection/<int:sub_id>/item/new', methods=['GET','POST'])
@login_required
@admin_required
def new_item(sub_id):
    sub = Subsection.query.get_or_404(sub_id)
    if request.method == 'POST':
        itype = request.form['item_type']
        count = LearningItem.query.filter_by(subsection_id=sub_id).count()
        item = LearningItem(
            subsection_id=sub_id,
            item_type=itype,
            title=request.form.get('title',''),
            content=request.form['content'],
            order=count
        )
        if itype == 'quiz':
            opts = [request.form.get(f'opt{i}','') for i in range(4)]
            item.options = json.dumps(opts)
            item.correct_option = int(request.form.get('correct_option', 0))
        elif itype == 'open':
            item.answer_key = request.form.get('answer_key','')
        db.session.add(item)
        db.session.commit()
        flash('Element lagt til!')
        return redirect(url_for('admin_panel'))
    return render_template('admin/item_form.html', sub=sub, item=None)

@app.route('/admin/item/<int:item_id>/edit', methods=['GET','POST'])
@login_required
@admin_required
def edit_item(item_id):
    item = LearningItem.query.get_or_404(item_id)
    if request.method == 'POST':
        item.item_type = request.form['item_type']
        item.title     = request.form.get('title','')
        item.content   = request.form['content']
        if item.item_type == 'quiz':
            opts = [request.form.get(f'opt{i}','') for i in range(4)]
            item.options = json.dumps(opts)
            item.correct_option = int(request.form.get('correct_option',0))
            item.answer_key = None
        elif item.item_type == 'open':
            item.answer_key = request.form.get('answer_key','')
            item.options = None
            item.correct_option = None
        else:
            item.options = None
            item.correct_option = None
            item.answer_key = None
        db.session.commit()
        flash('Element oppdatert!')
        return redirect(url_for('admin_panel'))
    opts = json.loads(item.options) if item.options else ['','','','']
    return render_template('admin/item_form.html', sub=item.subsection, item=item, opts=opts)

@app.route('/admin/item/<int:item_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_item(item_id):
    db.session.delete(LearningItem.query.get_or_404(item_id))
    db.session.commit()
    flash('Element slettet.')
    return redirect(url_for('admin_panel'))

if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5000, debug=True)
