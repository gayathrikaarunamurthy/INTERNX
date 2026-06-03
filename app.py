from flask import Flask, render_template, request, redirect, url_for, session, flash, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, FloatField, TextAreaField, FileField, SubmitField
from wtforms.validators import DataRequired, Email, Length, NumberRange
import os
import json

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///internx.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

db = SQLAlchemy(app)

# Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # 'admin' or 'student'
    cgpa = db.Column(db.Float, nullable=True)
    skills = db.Column(db.Text, nullable=True)
    resume = db.Column(db.String(200), nullable=True)

class Company(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    skills_required = db.Column(db.Text, nullable=False)
    min_cgpa = db.Column(db.Float, nullable=False)

class Application(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    company_id = db.Column(db.Integer, db.ForeignKey('company.id'), nullable=False)
    status = db.Column(db.String(20), default='pending')  # pending, selected, rejected, interview

# Forms
class AdminRegisterForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired(), Length(min=2, max=100)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    submit = SubmitField('Register')

class StudentRegisterForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired(), Length(min=2, max=100)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    skills = StringField('Skills (comma-separated)', validators=[DataRequired()])
    cgpa = FloatField('CGPA', validators=[DataRequired(), NumberRange(min=0, max=10)])
    resume = FileField('Resume (PDF)', validators=[DataRequired()])
    submit = SubmitField('Register')

class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')

class CompanyForm(FlaskForm):
    name = StringField('Company Name', validators=[DataRequired()])
    skills_required = StringField('Required Skills (comma-separated)', validators=[DataRequired()])
    min_cgpa = FloatField('Minimum CGPA', validators=[DataRequired(), NumberRange(min=0, max=10)])
    submit = SubmitField('Add Company')

# Routes
@app.route('/')
def index():
    if 'user_id' in session:
        user = User.query.get(session['user_id'])
        if user.role == 'admin':
            return redirect(url_for('admin_dashboard'))
        else:
            return redirect(url_for('student_dashboard'))
    return redirect(url_for('login'))

@app.route('/register/<role>', methods=['GET', 'POST'])
def register(role):
    if role == 'admin':
        form = AdminRegisterForm()
        if form.validate_on_submit():
            hashed_password = generate_password_hash(form.password.data)
            user = User(name=form.name.data, email=form.email.data, password=hashed_password, role='admin')
            db.session.add(user)
            db.session.commit()
            flash('Admin registered successfully!', 'success')
            return redirect(url_for('login'))
    elif role == 'student':
        form = StudentRegisterForm()
        if form.validate_on_submit():
            file = form.resume.data
            filename = secure_filename(file.filename)
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(file_path)
            hashed_password = generate_password_hash(form.password.data)
            user = User(name=form.name.data, email=form.email.data, password=hashed_password, role='student',
                       cgpa=form.cgpa.data, skills=form.skills.data, resume=filename)
            db.session.add(user)
            db.session.commit()
            flash('Student registered successfully!', 'success')
            return redirect(url_for('login'))
    return render_template('register.html', form=form, role=role)

@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and check_password_hash(user.password, form.password.data):
            session['user_id'] = user.id
            flash('Logged in successfully!', 'success')
            return redirect(url_for('index'))
        flash('Invalid email or password', 'error')
    return render_template('login.html', form=form)

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    flash('Logged out successfully!', 'success')
    return redirect(url_for('login'))

@app.route('/student/dashboard')
def student_dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    if user.role != 'student':
        return redirect(url_for('admin_dashboard'))

    # Get eligible companies
    companies = Company.query.all()
    eligible_companies = []
    for company in companies:
        if user.cgpa >= company.min_cgpa:
            user_skills = set(user.skills.lower().split(','))
            company_skills = set(company.skills_required.lower().split(','))
            if user_skills & company_skills:
                eligible_companies.append(company)

    # Get applications
    applications = Application.query.filter_by(student_id=user.id).all()
    app_data = []
    for app in applications:
        company = Company.query.get(app.company_id)
        app_data.append({'company': company.name, 'status': app.status})

    # Notifications: count eligible companies not applied to
    applied_company_ids = {app.company_id for app in applications}
    new_companies_count = sum(1 for company in eligible_companies if company.id not in applied_company_ids)

    # Analytics
    total_applied = len(applications)
    selected = sum(1 for app in applications if app.status == 'selected')
    rejected = sum(1 for app in applications if app.status == 'rejected')
    pending = sum(1 for app in applications if app.status == 'pending')
    interview = sum(1 for app in applications if app.status == 'interview')

    # Chart data
    status_counts = {'selected': selected, 'rejected': rejected, 'pending': pending, 'interview': interview}
    company_counts = {}
    for app in applications:
        company_name = Company.query.get(app.company_id).name
        company_counts[company_name] = company_counts.get(company_name, 0) + 1

    match_rate = round(((selected + interview) / total_applied * 100) if total_applied else 0, 1)

    return render_template('student_dashboard.html', user=user, eligible_companies=eligible_companies,
                          applications=app_data, total_applied=total_applied, selected=selected,
                          rejected=rejected, pending=pending, interview=interview,
                          status_counts=json.dumps(status_counts), company_counts=json.dumps(company_counts),
                          match_rate=match_rate, new_companies_count=new_companies_count)

@app.route('/apply/<int:company_id>')
def apply(company_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    if user.role != 'student':
        return redirect(url_for('admin_dashboard'))

    # Check if already applied
    existing = Application.query.filter_by(student_id=user.id, company_id=company_id).first()
    if existing:
        flash('Already applied to this company!', 'warning')
    else:
        application = Application(student_id=user.id, company_id=company_id)
        db.session.add(application)
        db.session.commit()
        flash('Application submitted successfully!', 'success')
    return redirect(url_for('student_dashboard'))

@app.route('/admin/dashboard')
def admin_dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    if user.role != 'admin':
        return redirect(url_for('student_dashboard'))

    companies = Company.query.all()
    applications = Application.query.all()
    students = User.query.filter_by(role='student').all()

    # Notifications: count pending applications
    pending_applications_count = sum(1 for app in applications if app.status == 'pending')

    # Analytics
    total_students = len(students)
    total_applications = len(applications)
    selected = sum(1 for app in applications if app.status == 'selected')
    rejected = sum(1 for app in applications if app.status == 'rejected')
    interview = sum(1 for app in applications if app.status == 'interview')
    selection_rate = (selected / total_applications * 100) if total_applications > 0 else 0
    rejection_rate = (rejected / total_applications * 100) if total_applications > 0 else 0

    # Chart data
    company_app_counts = {}
    for app in applications:
        company_name = Company.query.get(app.company_id).name
        company_app_counts[company_name] = company_app_counts.get(company_name, 0) + 1

    status_counts = {'selected': selected, 'rejected': rejected, 'pending': total_applications - selected - rejected - interview, 'interview': interview}

    # Applications with details
    app_details = []
    for app in applications:
        student = User.query.get(app.student_id)
        company = Company.query.get(app.company_id)
        app_details.append({
            'id': app.id,
            'student_name': student.name,
            'cgpa': student.cgpa,
            'skills': student.skills,
            'resume': student.resume,
            'company': company.name,
            'status': app.status
        })

    return render_template('admin_dashboard.html', companies=companies, applications=app_details,
                          total_students=total_students, total_applications=total_applications,
                          selection_rate=round(selection_rate, 2), rejection_rate=round(rejection_rate, 2),
                          interview=interview, company_app_counts=json.dumps(company_app_counts),
                          status_counts=json.dumps(status_counts), pending_applications_count=pending_applications_count, user=user)

@app.route('/admin/add_company', methods=['GET', 'POST'])
def add_company():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    if user.role != 'admin':
        return redirect(url_for('student_dashboard'))

    form = CompanyForm()
    if form.validate_on_submit():
        company = Company(name=form.name.data, skills_required=form.skills_required.data, min_cgpa=form.min_cgpa.data)
        db.session.add(company)
        db.session.commit()
        flash('Company added successfully!', 'success')
        return redirect(url_for('admin_dashboard'))
    return render_template('add_company.html', form=form)

@app.route('/admin/update_status/<int:app_id>/<status>')
def update_status(app_id, status):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    if user.role != 'admin':
        return redirect(url_for('student_dashboard'))

    app = Application.query.get(app_id)
    if app:
        app.status = status
        db.session.commit()
        flash(f'Application status updated to {status}!', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)