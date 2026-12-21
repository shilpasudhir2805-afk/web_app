import os

import psycopg
from flask import Flask, render_template

app = Flask(__name__)

# Set this as an environment variable in Render (Environment tab).
# Use the internal URL on Render, the external URL when running locally.
DATABASE_URL = os.environ["DATABASE_URL"]


def get_weather():
    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT obs_date, temp_avg_c, temp_max_c, temp_min_c,
                       humidity_pct, precipitation_mm, wind_speed_ms
                FROM weather_data
                ORDER BY obs_date DESC
            """)
            return cur.fetchall()


@app.route("/")
def home():
    try:
        rows = get_weather()
        error = None
    except Exception as e:
        rows = []
        error = f"{type(e).__name__}: {e}"
    return render_template("index.html", rows=rows, error=error)


if __name__ == "__main__":
    app.run(debug=True)