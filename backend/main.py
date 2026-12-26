import datetime
import os
from pathlib import Path

import requests
from dotenv import load_dotenv
from flask import Flask, jsonify
from flask_cors import CORS
from zoneinfo import ZoneInfo

from calendar_module import get_calendar_service

load_dotenv(Path(__file__).with_name(".env"))

app = Flask(__name__)
CORS(app)

REQUEST_TIMEOUT = float(os.getenv("REQUEST_TIMEOUT_SECONDS", "10"))
LATITUDE = float(os.getenv("WEATHER_LATITUDE", "35.77"))
LONGITUDE = float(os.getenv("WEATHER_LONGITUDE", "-78.63"))
WEATHER_USER_AGENT = os.getenv(
    "WEATHER_USER_AGENT", "MagicMirror/1.0 (configure WEATHER_USER_AGENT with contact info)"
)


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


# Gets the NYT API Key
def get_nyt_api_key():
    api_key = os.getenv("NYT_API")
    if not api_key:
        raise RuntimeError("NYT_API is not configured")
    return api_key


# Function returns the top NYT stories for a specific category,
# if an improper call is set, the category is defaulted to world.
# Possible strings to pass through:
# arts
# automobiles
# books/review
# buisness
# fashion
# food
# health
# home
# insider
# magazine
# movies
# nyregion
# obituaries
# opinion
# politics
# realestate
# science
# sports
# sundayreview
# technology
# theater
# t-magazine
# travel
# upshot
# us
# world
@app.route("/newStories/<path:story_type>", methods=["GET"])
def new_stories(story_type):
    try:
        nyt_key = get_nyt_api_key()
        url = f"https://api.nytimes.com/svc/topstories/v2/{story_type}.json"
        response = requests.get(
            url, params={"api-key": nyt_key}, timeout=REQUEST_TIMEOUT
        )
        response.raise_for_status()
        data = response.json()
        articles = [
            {"title": article.get("title", "Untitled"), "url": article.get("url", "")}
            for article in data.get("results", [])[:3]
        ]
        return jsonify(articles)
    except RuntimeError as error:
        return jsonify({"error": str(error)}), 503
    except requests.RequestException as error:
        app.logger.warning("NYT request failed: %s", error)
        return jsonify({"error": "News service is temporarily unavailable"}), 502
    except (ValueError, KeyError) as error:
        app.logger.exception("Could not parse NYT response: %s", error)
        return jsonify({"error": "Unexpected response from news service"}), 502


# TODO: Add in lat long coordinates as input for setup eventually
# Returns the weather in raleigh
@app.route("/weather", methods=["GET"])
def get_weather():
    headers = {"User-Agent": WEATHER_USER_AGENT}
    try:
        coordinates_url = f"https://api.weather.gov/points/{LATITUDE},{LONGITUDE}"
        coordinates_response = requests.get(
            coordinates_url, headers=headers, timeout=REQUEST_TIMEOUT
        )
        coordinates_response.raise_for_status()

        forecast_url = coordinates_response.json()["properties"]["forecast"]
        forecast_response = requests.get(
            forecast_url, headers=headers, timeout=REQUEST_TIMEOUT
        )
        forecast_response.raise_for_status()

        periods = forecast_response.json()["properties"].get("periods", [])
        weather_forecast = [
            {
                "period": period.get("name", "Unknown"),
                "temp": f"{period.get('temperature', 'N/A')} {period.get('temperatureUnit', '')}".strip(),
                "wind": f"{period.get('windSpeed', 'Unknown')} from the {period.get('windDirection', 'unknown')}",
                "forecast": period.get("shortForecast", "Forecast unavailable"),
            }
            for period in periods
            if "Night" not in period.get("name", "")
            and "Tonight" not in period.get("name", "")
        ][:7]
        return jsonify(weather_forecast)
    except (requests.RequestException, KeyError, ValueError) as error:
        app.logger.warning("Weather request failed: %s", error)
        return jsonify({"error": "Weather service is temporarily unavailable"}), 502


# Returns the current time
@app.route("/time", methods=["GET"])
def get_current_time():
    current_time = datetime.datetime.now(ZoneInfo("America/New_York"))
    return jsonify(
        {
            "date": current_time.strftime("%Y-%m-%d"),
            "day_of_week": current_time.strftime("%A"),
            "time_24h": current_time.strftime("%H:%M:%S"),
            "time_12h": current_time.strftime("%I:%M:%S %p"),
            "timezone": current_time.strftime("%Z"),
            "iso_format": current_time.isoformat(),
        }
    )


# Returns the users calendar
# Currently gets the next 5 events of your personnel calendar
@app.route("/calendar", methods=["GET"])
def get_calendar():
    try:
        service = get_calendar_service()
        now = datetime.datetime.now(tz=datetime.timezone.utc).isoformat()

        # Primary Calendar events
        primary_calendar = service.events().list(
            calendarId="primary",
            timeMin=now,
            maxResults=5,
            singleEvents=True,
            orderBy="startTime",
        ).execute().get("items", [])

        # Holiday Calendar events
        holiday_calendar = service.events().list(
            calendarId="en.usa#holiday@group.v.calendar.google.com",
            timeMin=now,
            maxResults=5,
            singleEvents=True,
            orderBy="startTime",
        ).execute().get("items", [])

        
        # Sort all events by their start date
        calendars = primary_calendar + holiday_calendar

        def parse_event_date(event):
            start = event["start"]
            if "dateTime" in start:
                return datetime.datetime.fromisoformat(
                    start["dateTime"].replace("Z", "+00:00")
                )
            return datetime.datetime.fromisoformat(start["date"]).replace(
                tzinfo=datetime.timezone.utc
            )

        calendars.sort(key=parse_event_date)


        # Return the sorted events as a JSON response
        return jsonify(
            [
                {
                    "start": event["start"].get(
                        "dateTime", event["start"].get("date")
                    ),
                    "summary": event.get("summary", "No title"),
                }
                for event in calendars
            ]
        )
    except (FileNotFoundError, RuntimeError, ValueError) as error:
        app.logger.warning("Google Calendar is not configured: %s", error)
        return jsonify({"error": str(error)}), 503
    except Exception as error:
        # Keep a failed calendar integration from crashing the Flask process.
        app.logger.exception("Google Calendar request failed: %s", error)
        return jsonify({"error": "Google Calendar is temporarily unavailable"}), 502


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=False)
