import os
from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'super_secret_key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///sites.db'
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max upload

db = SQLAlchemy(app)

# Database Model
class Site(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    url = db.Column(db.String(255), nullable=False)
    image = db.Column(db.String(255), nullable=False)

class Resume(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    email = db.Column(db.String(100))
    github = db.Column(db.String(100))
    education = db.Column(db.Text)
    projects = db.Column(db.Text)

# Initialize Database
with app.app_context():
    db.create_all()
    # Add default resume if none exists
    if not Resume.query.first():
        default_resume = Resume(
            name="CHETHAN",
            phone="8618563764",
            email="mgvrchethan11@gmail.com",
            github="github.com/Chethan77667/",
            education="2023 - 2026 Bachelor of Computer Applications\n2021 - 2023 12th/PUC (82.67%)\n2020 - 2021 10th/SSLC (73%)",
            projects="E-Jnana Setu (Pursuing)"
        )
        db.session.add(default_resume)
        db.session.commit()

# Helper for login
def is_logged_in():
    return 'admin' in session

@app.route('/')
def index():
    sites = Site.query.all()
    resume = Resume.query.first()
    return render_template('index.html', sites=sites, resume=resume)

@app.route('/resume')
def resume_view():
    resume = Resume.query.first()
    return render_template('resume.html', resume=resume)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        # Simple hardcoded check for demo
        if username == 'admin' and password == 'password123':
            session['admin'] = True
            return redirect(url_for('admin'))
        else:
            flash('Invalid credentials!', 'danger')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('admin', None)
    return redirect(url_for('index'))

@app.route('/admin', methods=['GET', 'POST'])
def admin():
    if not is_logged_in():
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        name = request.form.get('name')
        description = request.form.get('description')
        url = request.form.get('url')
        file = request.files.get('image')

        if file and name and url:
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            
            new_site = Site(name=name, description=description, url=url, image=filename)
            db.session.add(new_site)
            db.session.commit()
            flash('Site added successfully!', 'success')
            return redirect(url_for('admin'))

    sites = Site.query.all()
    resume = Resume.query.first()
    return render_template('admin.html', sites=sites, resume=resume)

@app.route('/admin/resume', methods=['POST'])
def update_resume():
    if not is_logged_in():
        return redirect(url_for('login'))
    
    resume = Resume.query.first()
    resume.name = request.form.get('name')
    resume.phone = request.form.get('phone')
    resume.email = request.form.get('email')
    resume.github = request.form.get('github')
    resume.education = request.form.get('education')
    resume.projects = request.form.get('projects')
    
    db.session.commit()
    flash('Resume updated successfully!', 'success')
    return redirect(url_for('admin'))

@app.route('/admin/edit/<int:id>', methods=['GET', 'POST'])
def edit_site(id):
    if not is_logged_in(): return redirect(url_for('login'))
    site = Site.query.get_or_404(id)
    if request.method == 'POST':
        site.name = request.form.get('name')
        site.url = request.form.get('url')
        site.description = request.form.get('description')
        
        file = request.files.get('image')
        if file and file.filename != '':
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            site.image = filename
            
        db.session.commit()
        flash('Project updated successfully!', 'success')
        return redirect(url_for('admin'))
    
    return render_template('edit_site.html', site=site)

@app.route('/delete/<int:id>')
def delete(id):
    if not is_logged_in():
        return redirect(url_for('login'))
    site = Site.query.get(id)
    if site:
        # Delete image file if it exists
        image_path = os.path.join(app.config['UPLOAD_FOLDER'], site.image)
        if os.path.exists(image_path):
            os.remove(image_path)
        db.session.delete(site)
        db.session.commit()
    return redirect(url_for('admin'))

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
