import os

import psycopg
from flask import (Flask, flash, redirect, render_template, request,
                   session, url_for)

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-me-in-render")

DATABASE_URL = os.environ["DATABASE_URL"]


def get_summary():
    """Aggregate values for the home page."""
    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    COUNT(*),
                    ROUND(AVG(temp_avg_c)::numeric, 1),
                    MAX(temp_max_c),
                    MIN(temp_min_c),
                    ROUND(SUM(precipitation_mm)::numeric, 1),
                    ROUND(AVG(humidity_pct)::numeric, 1),
                    ROUND(AVG(wind_speed_ms)::numeric, 1),
                    MIN(obs_date),
                    MAX(obs_date)
                FROM weather_data
            """)
            (days, avg_temp, hottest, coldest, total_rain,
             avg_humidity, avg_wind, first_day, last_day) = cur.fetchone()

            cur.execute("""
                SELECT obs_date, temp_avg_c, humidity_pct, precipitation_mm
                FROM weather_data
                ORDER BY obs_date DESC
                LIMIT 5
            """)
            latest = cur.fetchall()

    summary = {
        "days": days,
        "avg_temp": avg_temp,
        "hottest": hottest,
        "coldest": coldest,
        "total_rain": total_rain,
        "avg_humidity": avg_humidity,
        "avg_wind": avg_wind,
        "first_day": first_day,
        "last_day": last_day,
    }
    return summary, latest


@app.route("/")
def home():
    try:
        summary, latest = get_summary()
        error = None
    except Exception as e:
        summary, latest = None, []
        error = f"{type(e).__name__}: {e}"
    return render_template("index.html", s=summary, latest=latest, error=error)


@app.route("/login", methods=["POST"])
def login():
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")

    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, username FROM users WHERE username = %s AND password = %s",
                (username, password),
            )
            user = cur.fetchone()

    if user:
        session["user"] = user[1]
        return redirect(url_for("dashboard"))

    flash("Invalid username or password.")
    return redirect(url_for("home"))


@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect(url_for("home"))
    return render_template("dashboard.html", user=session["user"])


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(debug=True)