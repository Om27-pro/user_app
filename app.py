from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import os
from datetime import datetime

# --------------------------
# Initialize Flask
# --------------------------
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///blog.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'your_secret_key'
app.config['UPLOAD_FOLDER'] = 'static/images'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# --------------------------
# Initialize DB
# --------------------------
db = SQLAlchemy(app)

# --------------------------
# Models
# --------------------------
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(10))  # "doctor" or "patient"

class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)

class BlogPost(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    image = db.Column(db.String(200))
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'))
    summary = db.Column(db.Text, nullable=False)
    content = db.Column(db.Text, nullable=False)
    is_draft = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    author = db.Column(db.String(100), default="doctor1")
    category = db.relationship('Category', backref='posts')

# --------------------------
# Create tables and pre-populate categories
# --------------------------
with app.app_context():
    db.create_all()
    categories_list = ["Mental Health", "Heart Disease", "Covid19", "Immunization"]
    for name in categories_list:
        if not Category.query.filter_by(name=name).first():
            db.session.add(Category(name=name))
    db.session.commit()

# --------------------------
# Routes
# --------------------------

# Home page
@app.route("/")
def home():
    if "user_id" not in session:
        return redirect(url_for("login"))
    categories = Category.query.all()
    return render_template("home.html", username=session["username"], role=session["role"], categories=categories)

# Signup
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        confirm_password = request.form.get("confirm_password")
        user_type = request.form.get("user_type")  # Doctor or Patient

        if password != confirm_password:
            flash("Passwords do not match!", "danger")
            return redirect(url_for("signup"))

        if User.query.filter_by(username=username).first():
            flash("Username already exists!", "danger")
            return redirect(url_for("signup"))

        user = User(username=username, password=generate_password_hash(password), role=user_type.lower())
        db.session.add(user)
        db.session.commit()
        flash("Account created successfully!", "success")
        return redirect(url_for("login"))

    return render_template("signup.html")

# Login
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password, password):
            session["user_id"] = user.id
            session["username"] = user.username
            session["role"] = user.role
            flash("Logged in successfully!", "success")
            return redirect(url_for("home"))
        else:
            flash("Invalid credentials!", "danger")
            return redirect(url_for("login"))

    return render_template("login.html")

# Logout
@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out successfully!", "success")
    return redirect(url_for("login"))

# Doctor upload page
@app.route("/upload", methods=["GET", "POST"])
def upload():
    if "user_id" not in session or session.get("role") != "doctor":
        flash("You must be logged in as a doctor to upload blogs.", "danger")
        return redirect(url_for("login"))

    categories = Category.query.all()
    if request.method == "POST":
        title = request.form.get("title")
        image_file = request.files.get("image")
        category_id = request.form.get("category")
        summary = request.form.get("summary")
        content = request.form.get("content")
        is_draft = "is_draft" in request.form
        author = session.get("username")

        filename = None
        if image_file and image_file.filename != "":
            filename = secure_filename(image_file.filename)
            image_file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

        post = BlogPost(title=title, image=filename, category_id=category_id,
                        summary=summary, content=content, is_draft=is_draft, author=author)
        db.session.add(post)
        db.session.commit()
        flash("Blog uploaded successfully!", "success")
        return redirect(url_for("upload"))

    return render_template("upload.html", categories=categories)

# Patient view of blogs (non-draft)
@app.route("/blogs")
def blogs():
    categories = Category.query.all()
    posts_by_category = {}
    for cat in categories:
        posts = BlogPost.query.filter_by(category_id=cat.id, is_draft=False).all()
        for post in posts:
            words = post.summary.split()
            if len(words) > 15:
                post.summary = " ".join(words[:15]) + "..."
        posts_by_category[cat.name] = posts

    return render_template("blogs.html", posts_by_category=posts_by_category)

# --------------------------
# Run the app
# --------------------------
if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5050)
