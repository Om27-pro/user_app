# create_categories.py

from app import app, db  # import Flask app and db instance
from models import Category  # import your Category model

# List of categories to create
categories = ["Mental Health", "Heart Disease", "Covid19", "Immunization"]

# Flask app context is required to access the database
with app.app_context():
    for name in categories:
        # Check if category already exists
        if not Category.query.filter_by(name=name).first():
            db.session.add(Category(name=name))
            print(f"Added category: {name}")
        else:
            print(f"Category already exists: {name}")

    # Commit changes to the database
    db.session.commit()
    print("All categories created successfully!")
