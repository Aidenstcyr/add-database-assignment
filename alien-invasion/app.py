import os
import sqlite3

from flask import Flask, render_template, request, redirect, url_for, g

app = Flask(__name__)

# The database file lives next to app.py, so data survives server restarts.
DATABASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sightings.db")


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row  # lets templates use s.name instead of s[1]
    return g.db


@app.teardown_appcontext
def close_db(exception):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """Create the sightings table if it doesn't exist yet."""
    with sqlite3.connect(DATABASE) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS sightings (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                name        TEXT    NOT NULL,
                location    TEXT    NOT NULL,
                ship_type   TEXT,
                alien_count INTEGER NOT NULL,
                threat      TEXT    NOT NULL,
                abducted    INTEGER NOT NULL DEFAULT 0,
                description TEXT,
                reported_at TEXT    DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


init_db()


@app.route("/", methods=["GET", "POST"])
def report():
    """Form page: report an alien sighting and save it to the database."""
    error = None
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        location = request.form.get("location", "").strip()
        ship_type = request.form.get("ship_type", "")
        alien_count = request.form.get("alien_count", "")
        threat = request.form.get("threat", "")
        abducted = 1 if request.form.get("abducted") == "yes" else 0
        description = request.form.get("description", "").strip()

        if not name or not location or not alien_count or not threat:
            error = "Name, location, number of aliens, and threat level are required."
        else:
            db = get_db()
            db.execute(
                """
                INSERT INTO sightings
                    (name, location, ship_type, alien_count, threat, abducted, description)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (name, location, ship_type, int(alien_count), threat, abducted, description),
            )
            db.commit()
            return redirect(url_for("sightings_list"))
    return render_template("report.html", error=error)


@app.route("/sightings")
def sightings_list():
    """Data page: shows every sighting stored in the database."""
    sightings = get_db().execute(
        "SELECT * FROM sightings ORDER BY id DESC"
    ).fetchall()
    return render_template("sightings.html", sightings=sightings)


if __name__ == "__main__":
    app.run(debug=True)
