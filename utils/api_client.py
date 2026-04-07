"""Centralized module for connecting to the Cricbuzz API via RapidAPI."""
import requests
import os
import streamlit as st
from dotenv import load_dotenv

# Load variables from the .env file securely
load_dotenv()

API_KEY = os.getenv("CRICBUZZ_API_KEY")
API_HOST = os.getenv("CRICBUZZ_API_HOST", "cricbuzz-cricket.p.rapidapi.com")

BASE_URL = f"https://{API_HOST}"

def get_headers():
    """Returns the required authentication headers for RapidAPI."""
    return {
        "x-rapidapi-key": API_KEY,
        "x-rapidapi-host": API_HOST,
        "Content-Type": "application/json"
    }

@st.cache_data(ttl=30, show_spinner=False)
def fetch_live_matches():
    """Fetches currently ongoing live matches to populate the selection screen."""
    url = f"{BASE_URL}/matches/v1/live"
    try:
        response = requests.get(url, headers=get_headers())
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"Error fetching live matches: {e}")
        return None

@st.cache_data(ttl=300, show_spinner=False)
def fetch_recent_matches():
    """Fetches recently concluded matches."""
    url = f"{BASE_URL}/matches/v1/recent"
    try:
        response = requests.get(url, headers=get_headers())
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"Error fetching recent matches: {e}")
        return None

@st.cache_data(ttl=300, show_spinner=False)
def fetch_upcoming_matches():
    """Fetches scheduled future matches."""
    url = f"{BASE_URL}/matches/v1/upcoming"
    try:
        response = requests.get(url, headers=get_headers())
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"Error fetching upcoming matches: {e}")
        return None

def fetch_match_scorecard(match_id):
    """Fetches the detailed scorecard array for a specific match."""
    # Reverting back to the correct structural endpoint for cricbuzz-cricket
    url = f"{BASE_URL}/mcenter/v1/{match_id}/hscard"
    
    try:
        response = requests.get(url, headers=get_headers())
        response.raise_for_status()
        return response.json()
    except requests.exceptions.HTTPError as error:
        print(f"CRITICAL HTTP ERROR: {error.response.status_code} - {error.response.text}")
        return None
    except Exception as e:
        print(f"Error fetching match scorecard: {e}")
        return None

@st.cache_data(ttl=3600, show_spinner=False)
def fetch_icc_rankings(category="batsmen", format_type="odi"):
    """Fetches global ICC statistical rankings (batsmen, bowlers, allrounders)."""
    # Category: batsmen, bowlers, allrounders. Format: test, odi, t20
    url = f"{BASE_URL}/stats/v1/rankings/{category}"
    querystring = {"formatType": format_type}
    try:
        response = requests.get(url, headers=get_headers(), params=querystring)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"Error fetching ICC rankings: {e}")
        return None
