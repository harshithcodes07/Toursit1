import os
from flask import Flask, render_template, request, redirect, session, url_for, flash, send_from_directory, abort
from jinja2 import ChoiceLoader, FileSystemLoader
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# static_folder=None: we serve static files ourselves (below) so the site works whether
# files are in templates/ + static/ folders OR all loose in the repo's top level.
app = Flask(__name__, static_folder=None)
app.jinja_loader = ChoiceLoader([
    FileSystemLoader(os.path.join(BASE_DIR, "templates")),
    FileSystemLoader(BASE_DIR),
])

_STATIC_DIRS = [
    os.path.join(BASE_DIR, "static"),
    os.path.join(BASE_DIR, "static", "images"),
    os.path.join(BASE_DIR, "static", "images", "static"),
    os.path.join(BASE_DIR, "images"),
    BASE_DIR,
]
_STATIC_EXT = (".css", ".js", ".jpg", ".jpeg", ".png", ".svg", ".webp", ".gif", ".ico")

@app.route("/static/<path:filename>", endpoint="static")
def static(filename):
    if not filename.lower().endswith(_STATIC_EXT):
        abort(404)
    name = os.path.basename(filename)
    for d in _STATIC_DIRS:
        if os.path.isfile(os.path.join(d, name)):
            return send_from_directory(d, name)
    abort(404)
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-secret-key")  # set SECRET_KEY on Render

# -----------------------------
# Database Connection Function
# -----------------------------
DB_PATH = os.environ.get("DB_PATH", os.path.join(BASE_DIR, "guide.db"))

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

# -----------------------------
# Create Database Tables
# -----------------------------
def create_tables():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL UNIQUE,
        email TEXT NOT NULL UNIQUE,
        password TEXT NOT NULL
    )
    """)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS contact (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT NOT NULL,
        phone TEXT,
        city TEXT,
        message TEXT
    )
    """)
    conn.commit()
    conn.close()

# Make sure tables exist when running under gunicorn (Render) too
create_tables()

# -----------------------------
# Helper: is user logged in?
# -----------------------------
def current_user():
    return session.get("username")

@app.context_processor
def inject_user():
    # Makes `logged_in_user` available in every template automatically
    return {"logged_in_user": current_user()}

# -----------------------------
# Landing / Welcome page
# -----------------------------
@app.route("/")
def index():
    return render_template("index.html")

# -----------------------------
# Home Page (main dashboard after landing)
# -----------------------------
@app.route("/home")
def home():
    return render_template("home.html")

# -----------------------------
# Signup
# -----------------------------
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not username or not email or not password:
            flash("All fields are required.", "error")
            return redirect(url_for("signup"))

        if password != confirm_password:
            flash("Passwords do not match.", "error")
            return redirect(url_for("signup"))

        hashed_password = generate_password_hash(password)

        conn = get_db_connection()
        try:
            conn.execute(
                "INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
                (username, email, hashed_password),
            )
            conn.commit()
        except sqlite3.IntegrityError:
            flash("Username or email already exists.", "error")
            conn.close()
            return redirect(url_for("signup"))
        conn.close()

        flash("Account created successfully! Please login.", "success")
        return redirect(url_for("login"))

    return render_template("signup.html")

# -----------------------------
# Login
# -----------------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        conn = get_db_connection()
        user = conn.execute(
            "SELECT * FROM users WHERE username = ?", (username,)
        ).fetchone()
        conn.close()

        if user and check_password_hash(user["password"], password):
            session["username"] = user["username"]
            flash("Login successful! Welcome back, " + user["username"] + ".", "success")
            return redirect(url_for("home"))
        else:
            flash("Invalid username or password.", "error")
            return redirect(url_for("login"))

    return render_template("login.html")

# -----------------------------
# Logout
# -----------------------------
@app.route("/logout")
def logout():
    session.pop("username", None)
    flash("You have been logged out.", "success")
    return redirect(url_for("index"))

# -----------------------------
# Explore Page
# -----------------------------
@app.route("/explore")
def explore():
    query = request.args.get("q", "").strip().lower()
    destinations = {
        "hampi": "hampi",
        "mysore": "mysore",
        "mysuru": "mysore",
        "coorg": "coorg",
        "kodagu": "coorg",
    }
    if query in destinations:
        return redirect(url_for(destinations[query]))
    for slug, data in PLACES.items():
        if query in (slug, data["name"].lower()):
            return redirect(url_for("place", slug=slug))
    return render_template("explore.html", query=query, places=PLACES)

# -----------------------------
# Tourist Place Pages
# -----------------------------
@app.route("/hampi")
def hampi():
    return render_template("hampi.html")

@app.route("/mysore")
def mysore():
    return render_template("mysore.html")

@app.route("/coorg")
def coorg():
    return render_template("coorg.html")

# -----------------------------
# More Tourist Places (data-driven, rendered by templates/place.html)
# Photos: put the listed file names inside static/images/
# -----------------------------
PLACES = {
    "gokarna": {
        "name": "Gokarna", "tagline": "Temple town meets untouched beaches",
        "hero": "gokarna.jpg",
        "summary": "Gokarna is a quiet pilgrimage town on the Arabian Sea coast, known for the ancient Mahabaleshwar Temple and a string of beautiful, uncrowded beaches.",
        "attractions": ["Om Beach", "Kudle Beach", "Half Moon & Paradise Beach", "Mahabaleshwar Temple", "Mirjan Fort"],
        "tips": ["Hike the coastal trail between Om, Half Moon and Paradise beaches.",
                 "Dress modestly in the temple area.",
                 "Avoid swimming in monsoon (June-Sept) as the sea is rough.",
                 "Book beach huts early from November to February."],
        "best_time": "October to March", "fee": "Free (beaches & temple)", "hours": "Temple: 6:00 AM - 8:00 PM",
        "map": "Gokarna,+Karnataka",
        "gallery": [("gokarna1.jpg", "Om Beach"), ("gokarna2.jpg", "Kudle Beach"), ("gokarna3.jpg", "Mahabaleshwar Temple"), ("gokarna4.jpg", "Sunset at Gokarna")],
    },
    "badami": {
        "name": "Badami", "tagline": "Rock-cut caves of the Chalukyas",
        "hero": "badami.jpg",
        "summary": "Badami, once the Chalukya capital, is famous for its 6th-century cave temples carved into red sandstone cliffs above the Agastya Lake.",
        "attractions": ["Badami Cave Temples", "Agastya Lake", "Bhutanatha Temples", "Badami Fort", "Pattadakal & Aihole (day trip)"],
        "tips": ["Visit early morning - the sandstone gets very hot by noon.",
                 "Wear shoes with good grip for the cave steps.",
                 "Combine with Pattadakal (UNESCO) and Aihole in one day.",
                 "Carry water; shade is limited."],
        "best_time": "October to February", "fee": "₹40 (Indians) / ₹600 (Foreigners) - caves", "hours": "6:00 AM - 6:00 PM",
        "map": "Badami+Cave+Temples,+Karnataka",
        "gallery": [("badami1.jpg", "Badami cave temples"), ("badami2.jpg", "Agastya Lake"), ("badami3.jpg", "Bhutanatha temples"), ("badami4.jpg", "Pattadakal temples")],
    },
    "jogfalls": {
        "name": "Jog Falls", "tagline": "India's second-highest plunge waterfall",
        "hero": "jog.jpg",
        "summary": "On the Sharavathi River, Jog Falls drops about 253 metres in four distinct streams - Raja, Rani, Roarer and Rocket - and is most spectacular after the monsoon rains.",
        "attractions": ["Jog Falls viewpoint", "Watkins Platform", "Sharavathi River", "Linganamakki Dam", "Sagara town"],
        "tips": ["Visit between July and October for a full-flow fall.",
                 "Go early to beat the mist and the crowds.",
                 "Steps to the base are slippery - wear grippy footwear.",
                 "Nearest big town for stays is Sagara or Shivamogga."],
        "best_time": "July to October", "fee": "Small parking / entry fee", "hours": "6:00 AM - 6:00 PM",
        "map": "Jog+Falls,+Karnataka",
        "gallery": [("jog1.jpg", "Jog Falls in monsoon"), ("jog2.jpg", "Watkins Platform"), ("jog3.jpg", "Sharavathi valley"), ("jog4.jpg", "Linganamakki reservoir")],
    },
    "chikmagalur": {
        "name": "Chikmagalur", "tagline": "Coffee country and the highest peaks of Karnataka",
        "hero": "chikmagalur.jpg",
        "summary": "Birthplace of coffee in India, Chikmagalur is a hill district of misty peaks, coffee and spice estates, waterfalls and great trekking.",
        "attractions": ["Mullayanagiri Peak", "Baba Budangiri", "Hebbe Falls", "Kemmangundi", "Coffee estate tours"],
        "tips": ["Trek Mullayanagiri at sunrise - about 500 steps from the parking area.",
                 "Book a coffee-estate homestay and ask for a plantation walk.",
                 "A jeep is needed for Hebbe Falls.",
                 "Carry a jacket and rain cover outside winter."],
        "best_time": "September to March", "fee": "Free (viewpoints); jeep fees extra", "hours": "Sunrise to sunset",
        "map": "Chikmagalur,+Karnataka",
        "gallery": [("chik1.jpg", "Mullayanagiri peak"), ("chik2.jpg", "Hebbe Falls"), ("chik3.jpg", "Coffee plantation"), ("chik4.jpg", "Baba Budangiri hills")],
    },
}

@app.route("/place/<slug>")
def place(slug):
    data = PLACES.get(slug)
    if not data:
        return redirect(url_for("explore"))
    return render_template("place.html", p=data)

# -----------------------------
# Hotels
# -----------------------------
@app.route("/hotels")
def hotels():
    return render_template("hotels.html")

# -----------------------------
# Restaurants
# -----------------------------
@app.route("/restaurants")
def restaurants():
    return render_template("restaurants.html")

# -----------------------------
# Contact Page
# -----------------------------
@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()
        city = request.form.get("city", "").strip()
        message = request.form.get("message", "").strip()

        if not name or not email or not message:
            flash("Please fill in your name, email, and message.", "error")
            return redirect(url_for("contact"))

        conn = get_db_connection()
        conn.execute(
            "INSERT INTO contact (name, email, phone, city, message) VALUES (?, ?, ?, ?, ?)",
            (name, email, phone, city, message),
        )
        conn.commit()
        conn.close()

        flash("Thank you! Your message has been sent.", "success")
        return redirect(url_for("contact"))

    return render_template("contact.html")

# -----------------------------
# Run Application
# -----------------------------
if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
