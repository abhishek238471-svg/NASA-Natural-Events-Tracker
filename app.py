

import sqlite3
from flask import Flask, render_template, request, redirect, url_for, flash

from models import EventFetcher

app = Flask(__name__)
app.secret_key = "dev-secret-key-change-me"

DB_PATH = "events.db"
fetcher = EventFetcher()



def get_db():

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():

    conn = get_db()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS watched_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            eonet_id TEXT NOT NULL UNIQUE,
            title TEXT NOT NULL,
            category TEXT,
            status TEXT,
            latitude REAL,
            longitude REAL,
            event_date TEXT,
            magnitude REAL,
            mag_unit TEXT,
            source_url TEXT,
            note TEXT DEFAULT '',
            alert_active INTEGER DEFAULT 0,
            saved_at TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            slug TEXT NOT NULL UNIQUE,
            label TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS search_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            query_text TEXT,
            searched_at TEXT DEFAULT (datetime('now'))
        );
    """)
    conn.commit()


    seed = [
        ("drought", "Drought"), ("dustHaze", "Dust and Haze"),
        ("earthquakes", "Earthquakes"), ("floods", "Floods"),
        ("landslides", "Landslides"), ("manmade", "Manmade"),
        ("seaLakeIce", "Sea and Lake Ice"), ("severeStorms", "Severe Storms"),
        ("snow", "Snow"), ("tempExtremes", "Temperature Extremes"),
        ("volcanoes", "Volcanoes"), ("waterColor", "Water Color"),
        ("wildfires", "Wildfires"),
    ]
    conn.executemany(
        "INSERT OR IGNORE INTO categories (slug, label) VALUES (?, ?)", seed
    )
    conn.commit()
    conn.close()




@app.route("/")
def index():

    return render_template("index.html")


@app.route("/browse")
def browse():

    category = request.args.get("category", "")
    status = request.args.get("status", "open")
    days = request.args.get("days", 30, type=int)

    error = None
    events = []
    try:
        events = fetcher.fetch_events(
            status=status if status != "all" else "all",
            category=category or None,
            days=days,
        )
    except Exception:

        error = "Could not reach the NASA EONET API right now. Please try again shortly."


    conn = get_db()
    categories = conn.execute("SELECT slug, label FROM categories ORDER BY label").fetchall()
    conn.close()

    return render_template(
        "browse.html", events=events, error=error, categories=categories,
        selected_category=category,
        selected_status=status, selected_days=days,
    )


@app.route("/event/<eonet_id>")
def event_detail(eonet_id):

    try:
        event = fetcher.fetch_event(eonet_id)
    except Exception:

        return render_template("event_detail.html", event=None,
                                error="Could not load this event from the NASA EONET API right now. Please go back and try again.")
    return render_template("event_detail.html", event=event, error=None)


if __name__ == "__main__":
    init_db()
    app.run(debug=True)