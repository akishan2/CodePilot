from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from database.db import initialize_database, get_db_connection
from agent.ai_engine import generate_code

app = Flask(__name__)

app.config.from_object("config.Config")

app.secret_key = "codepilot-development-secret"

initialize_database()


@app.route("/")
def home():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if "user_id" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not username or not email or not password:
            flash("All fields are required.", "error")
            return redirect(url_for("register"))

        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "error")
            return redirect(url_for("register"))

        password_hash = generate_password_hash(password)
        connection = get_db_connection()

        try:
            connection.execute(
                """
                INSERT INTO users (username, email, password_hash)
                VALUES (?, ?, ?)
                """,
                (username, email, password_hash)
            )
            connection.commit()
            flash("Account created successfully. Please log in.", "success")
            return redirect(url_for("login"))

        except Exception as error:
            if "UNIQUE constraint failed" in str(error):
                flash("Username or email already exists.", "error")
            else:
                flash("Could not create your account.", "error")
        finally:
            connection.close()

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        connection = get_db_connection()
        user = connection.execute(
            "SELECT * FROM users WHERE email = ?",
            (email,)
        ).fetchone()
        connection.close()

        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            flash("Login successful.", "success")
            return redirect(url_for("dashboard"))

        flash("Invalid email or password.", "error")

    return render_template("login.html")


@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        flash("Please log in first.", "error")
        return redirect(url_for("login"))

    return render_template(
        "dashboard.html",
        username=session["username"]
    )


@app.route("/generate", methods=["POST"])
def generate():
    if "user_id" not in session:
        flash("Please log in first.", "error")
        return redirect(url_for("login"))

    prompt = request.form.get("prompt", "").strip()

    if not prompt:
        flash("Please enter a coding instruction.", "error")
        return redirect(url_for("dashboard"))

    if len(prompt) > 4000:
        flash("Your instruction must be 4,000 characters or less.", "error")
        return redirect(url_for("dashboard"))

    try:
        generated_response = generate_code(prompt)

        return render_template(
            "dashboard.html",
            username=session["username"],
            prompt=prompt,
            generated_response=generated_response
        )

    except Exception:
        app.logger.exception("Code generation failed.")

        flash(
            "Code generation failed. Check your Gemini setup and try again.",
            "error"
        )

        return render_template(
            "dashboard.html",
            username=session["username"],
            prompt=prompt
        )


@app.route("/logout")
def logout():
    session.clear()
    flash("You have logged out.", "success")
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True)