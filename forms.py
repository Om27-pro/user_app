from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, BooleanField, FileField, SubmitField
from wtforms.validators import DataRequired

class BlogForm(FlaskForm):
    title = StringField("Title", validators=[DataRequired()])
    image = FileField("Image")
    category = SelectField("Category", choices=[
        ("Mental Health", "Mental Health"),
        ("Heart Disease", "Heart Disease"),
        ("Covid19", "Covid19"),
        ("Immunization", "Immunization")
    ], validators=[DataRequired()])
    summary = TextAreaField("Summary", validators=[DataRequired()])
    content = TextAreaField("Content", validators=[DataRequired()])
    is_draft = BooleanField("Save as Draft")
    submit = SubmitField("Publish")
