from flask import Flask, render_template, request, redirect, url_for, session, flash
import os

app = Flask(__name__)
app.secret_key = "your_secret_key"

# Temporary storage
users = []

@app.route("/")
def home():
    return redirect(url_for("login"))

# Login Page
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        for user in users:
            if user["username"] == username and user["password"] == password:
                session["user"] = user
                return redirect(url_for("dashboard"))

        flash("Invalid username or password!", "danger")

    return render_template("login.html")

# Signup Page
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        firstname = request.form["firstname"]
        lastname = request.form["lastname"]
        profile_pic = request.files["profile_pic"]
        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]
        confirm_password = request.form["confirm_password"]
        address_line1 = request.form["address_line1"]
        city = request.form["city"]
        state = request.form["state"]
        pincode = request.form["pincode"]
        user_type = request.form["user_type"]

        if password != confirm_password:
            flash("Passwords do not match!", "danger")
            return redirect(url_for("signup"))

        # Save profile picture
        pic_filename = None
        if profile_pic:
            pic_filename = os.path.join("static", profile_pic.filename)
            profile_pic.save(pic_filename)

        user = {
            "firstname": firstname,
            "lastname": lastname,
            "profile_pic": pic_filename,
            "username": username,
            "email": email,
            "password": password,
            "address": {
                "line1": address_line1,
                "city": city,
                "state": state,
                "pincode": pincode
            },
            "user_type": user_type
        }
        users.append(user)
        flash("Signup successful! Please login.", "success")
        return redirect(url_for("login"))

    return render_template("signup.html")

# Dashboard
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("dashboard.html", user=session["user"])

# Logout
@app.route("/logout")
def logout():
    session.pop("user", None)
    flash("You have logged out!", "info")
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(debug=True)
