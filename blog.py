import os
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.utils import secure_filename
from models import db, Blog

blog = Blueprint('blog', __name__)

UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@blog.route('/blogs')
def view_blogs():
    categories = ['Mental Health', 'Heart Disease', 'Covid19', 'Immunization']
    blogs_by_category = {}
    for category in categories:
        blogs = Blog.query.filter_by(category=category, is_draft=False).order_by(Blog.created_at.desc()).all()
        blogs_by_category[category] = blogs
    return render_template('blogs.html', blogs_by_category=blogs_by_category)

@blog.route('/blog/new', methods=['GET', 'POST'])
def new_blog():
    if 'user_id' not in session or session.get('role') != 'doctor':
        flash("Only doctors can create blog posts.", "danger")
        return redirect(url_for('blog.view_blogs'))

    if request.method == 'POST':
        title = request.form['title']
        category = request.form['category']
        summary = request.form['summary']
        content = request.form['content']
        is_draft = 'is_draft' in request.form

        image_file = request.files['image']
        image_filename = None
        if image_file and allowed_file(image_file.filename):
            filename = secure_filename(image_file.filename)
            image_path = os.path.join(UPLOAD_FOLDER, filename)
            os.makedirs(UPLOAD_FOLDER, exist_ok=True)
            image_file.save(image_path)
            image_filename = image_path

        blog_post = Blog(
            title=title,
            category=category,
            summary=summary,
            content=content,
            is_draft=is_draft,
            image=image_filename,
            author_id=session['user_id']
        )
        db.session.add(blog_post)
        db.session.commit()
        flash("Blog post created successfully!", "success")
        return redirect(url_for('blog.view_blogs'))

    categories = ['Mental Health', 'Heart Disease', 'Covid19', 'Immunization']
    return render_template('new_blog.html', categories=categories)

@blog.route('/blog/my')
def my_blogs():
    if 'user_id' not in session or session.get('role') != 'doctor':
        flash("Only doctors can view this page.", "danger")
        return redirect(url_for('blog.view_blogs'))

    blogs = Blog.query.filter_by(author_id=session['user_id']).order_by(Blog.created_at.desc()).all()
    return render_template('my_blogs.html', blogs=blogs)
