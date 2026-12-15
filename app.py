## I used ChatGPT to check a lot of the logic here and also help with complicated 
## functions/concepts which I had no prior experience with, such as decorators etc.
## Of course, I understand 100% of the code I've written here.
import os
import hmac
import time
## import sqlite so that the flask app can read the db's
import sqlite3
## g is a special Flask object for storing temporary data during one request
from flask import Flask, render_template, g, request, redirect, url_for, session, abort
from datetime import datetime, timedelta
from functools import wraps
from werkzeug.utils import secure_filename
from werkzeug.security import check_password_hash
from flask_wtf.csrf import CSRFProtect
from dotenv import load_dotenv

## read secrets from the .env file (which is NOT uploaded to GitHub)
load_dotenv()

app = Flask(__name__)

## SECURITY: the secret key signs the login cookie. If someone knows it, they can fake being
## logged in, so it must never be in the code. It comes from the .env file / the host's settings.
app.secret_key = os.environ.get("SECRET_KEY")
if not app.secret_key:
    raise RuntimeError("SECRET_KEY is missing. Copy .env.example to .env and fill it in.")

app.config.update(
    ## the browser won't let JavaScript read the login cookie
    SESSION_COOKIE_HTTPONLY=True,
    ## other websites can't send the login cookie along with their requests
    SESSION_COOKIE_SAMESITE="Lax",
    ## only send the cookie over https (turned off locally, since localhost is plain http)
    SESSION_COOKIE_SECURE=os.environ.get("SESSION_COOKIE_SECURE", "1") == "1",
    ## admin gets logged out automatically after 2 hours
    PERMANENT_SESSION_LIFETIME=timedelta(hours=2),
    ## refuse uploads bigger than 10 MB
    MAX_CONTENT_LENGTH=10 * 1024 * 1024,
)

## adds a hidden token to every form so other sites can't submit forms as the admin (CSRF)
csrf = CSRFProtect(app)

## specify admin panel gallery upload consts. For now UPLOAD_FOLDER just consists of
## a string which will later be inserted into a filepath
UPLOAD_FOLDER = "static/uploads"
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}

## admin user and password hash also come from .env, not from the code
ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "")
ADMIN_PASSWORD_HASH = os.environ.get("ADMIN_PASSWORD_HASH", "")

## simple brute force protection: after 5 wrong logins from one IP, wait 15 minutes
MAX_FAILED_LOGINS = 5
LOCKOUT_SECONDS = 15 * 60
failed_logins = {}


@app.after_request
def security_headers(response):
    ## don't let browsers guess file types, and don't let other sites put this site in a frame
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "same-origin"
    return response


## allowed file function
def allowed_file(filename):
    ## make sure filename contains '.' and after splitting from right once, checks whether the result
    ## is an allowed extension
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


## route takes the original function (dashboard etc). Each time login_required is called, it creates
## a new wrapper for that route
def login_required(route):
    ## wraps is needed to keep all the original functions metadata
    @wraps(route)
    ## function that checks login. args and kwargs ensure any arguments can be passed in
    def wrapper(*args, **kwargs):
        ## if the user isn't logged in redirect to log in
        if not session.get("admin_logged_in"):
            return redirect(url_for("admin_login"))
        ## if user is logged in, call original function which was passed in
        return route(*args, **kwargs)
    return wrapper

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/vesture")
def vesture():
    return render_template("vesture.html")

## store the db in a variable
GALLERY = os.path.join(app.root_path, "gallery.db")

def get_db():
    ## check if a database connection has already been made
    if "db" not in g:
        ## connect to database file and store it in g.db
        g.db = sqlite3.connect(GALLERY)
        ## make rows easier to use (changes each row from tuple to dict)
        g.db.row_factory = sqlite3.Row

    return g.db

## run this when done with the database request
@app.teardown_appcontext
def close_db(error):
    ## remove db connection
    db = g.pop("db", None)

    if db is not None:
        db.close()

## loops through the gallery table depending on the filter applied
@app.route("/galerija")
def galerija():
    db = get_db()

    ## get the key value pair of category. If there isn't one, use an empty string
    selected_category = request.args.get("category", "")
    ## get the key value pair of sort. If there isn't one, use the default (desc) - that's how 
    ## get works, it only uses the second provided value if it doesn't receive anything else
    selected_sort = request.args.get("sort", "desc")

    query = "SELECT * FROM gallery_items"
    values = []

    ## if user chose a category
    if selected_category:
        ## add this to the query. Don't trust user input, that's why the ?
        query += " WHERE category = ?"
        ## populate the value list with the selected category
        values.append(selected_category)

    ## add to the query the sort type
    if selected_sort == "asc":
        query += " ORDER BY photo_date ASC"
    else:
        query += " ORDER BY photo_date DESC"

    ## run the actual query by combining everything. Because of the comma SQL automatically knows
    ## that values is simply an argument. 
    ## SELECT * FROM gallery_items WHERE category = ? ORDER BY photo_date ASC, notikumi
    items = db.execute(query, values).fetchall()

    ## pass the selected things in so they can stay selected using html code
    return render_template(
        "galerija.html",
        items=items,
        selected_category=selected_category,
        selected_sort=selected_sort
    )

@app.route("/apskatisana")
def apskatisana():
    return render_template("apskatisana.html")

## ADMIN ROUTES #####################################################################################################

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        ip = request.remote_addr or "unknown"
        count, first_fail = failed_logins.get(ip, (0, time.time()))
        ## forget old failures once the lockout time has passed
        if time.time() - first_fail > LOCKOUT_SECONDS:
            count, first_fail = 0, time.time()
        if count >= MAX_FAILED_LOGINS:
            return render_template("admin_login.html", error="Pārāk daudz mēģinājumu. Mēģini vēlāk."), 429

        username = request.form.get("username", "")
        password = request.form.get("password", "")

        ## compare_digest compares in constant time, so the response time doesn't leak anything
        username_ok = bool(ADMIN_USERNAME) and hmac.compare_digest(username, ADMIN_USERNAME)
        password_ok = bool(ADMIN_PASSWORD_HASH) and check_password_hash(ADMIN_PASSWORD_HASH, password)

        if username_ok and password_ok:
            failed_logins.pop(ip, None)
            ## start a fresh session on login
            session.clear()
            session.permanent = True
            session["admin_logged_in"] = True
            return redirect(url_for("admin_gallery"))

        failed_logins[ip] = (count + 1, first_fail)
        return render_template("admin_login.html", error="Nepareizs lietotājvārds vai parole")

    return render_template("admin_login.html")


## logout is a POST (a button), so another site can't log the admin out with a hidden link
@app.route("/admin/logout", methods=["POST"])
def admin_logout():
    session.clear()
    return redirect(url_for("home"))


@app.route("/admin/gallery")
@login_required
def admin_gallery():
    db = get_db()

    items = db.execute(
        "SELECT * FROM gallery_items ORDER BY photo_date DESC"
    ).fetchall()

    return render_template("admin_gallery.html", items=items)


@app.route("/admin/gallery/new", methods=["GET", "POST"])
@login_required
def admin_gallery_new():
    if request.method == "POST":
        title = request.form.get("title")
        description = request.form.get("description")
        photo_date = request.form.get("photo_date")
        category = request.form.get("category")
        image = request.files.get("image")

        if not title or not description or not photo_date or not category or not image:
            return render_template("admin_gallery_new.html", error="Visi lauki ir obligāti")

        ## date check
        try:
            date = datetime.strptime(photo_date, "%Y-%m-%d")
        except ValueError:
            return render_template(
                "admin_gallery_new.html",
                error="Nepareizs datums."
            )

        ## year check
        if date.year < 1880 or date.year > datetime.now().year:
            return render_template(
                "admin_gallery_new.html",
                error="Nederīgs gads!"
            )
        ## format check
        if not allowed_file(image.filename):
            return render_template("admin_gallery_new.html", error="Atļauti tikai PNG, JPG, JPEG vai WEBP faili")

        ## secure_filename cleans the image filename so it's safe to save
        filename = secure_filename(image.filename)
        ## get the current time and convert that into Unix timestamp. Then attach it to the start of 
        ## the filename. This is done so multiple files with the same original filename can be uploaded.
        filename = f"{int(datetime.now().timestamp())}_{filename}"

        ## specifies where the file should be saved
        image.save(os.path.join(app.root_path, UPLOAD_FOLDER, filename))

        db = get_db()
        ## triple quotes let strings run over multiple lines
        db.execute(
            """
            INSERT INTO gallery_items (title, description, image_filename, photo_date, category)
            VALUES (?, ?, ?, ?, ?)
            """,
            [title, description, filename, photo_date, category]
        )
        db.commit()

        return redirect(url_for("admin_gallery"))

    return render_template("admin_gallery_new.html")


@app.route("/admin/gallery/<int:item_id>/delete", methods=["POST"])
@login_required
def admin_gallery_delete(item_id):
    db = get_db()

    row = db.execute("SELECT image_filename FROM gallery_items WHERE id = ?", [item_id]).fetchone()
    if row is None:
        abort(404)

    db.execute("DELETE FROM gallery_items WHERE id = ?", [item_id])
    db.commit()

    ## also delete the image file itself (basename makes sure it stays inside the uploads folder)
    path = os.path.join(app.root_path, UPLOAD_FOLDER, os.path.basename(row["image_filename"]))
    if os.path.isfile(path):
        os.remove(path)

    return redirect(url_for("admin_gallery"))

if __name__ == "__main__":
    ## debug mode only if FLASK_DEBUG=1 in .env. Never turn it on for the public site.
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
