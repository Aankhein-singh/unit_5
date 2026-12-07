import streamlit as st
import requests

# --- Simulated API Responses for Offline/Restricted Networks ---
SIMULATED_DB = {
    "machine learning": {
        "title": "Machine learning",
        "extract": "Machine learning (ML) is a field of study in artificial intelligence concerned with the development and study of statistical algorithms that can learn from data and generalize to unseen data.",
        "pageid": 233488,
        "content_urls": {"desktop": {"page": "https://wikipedia.org"}}
    },
    "python": {
        "title": "Python (programming language)",
        "extract": "Python is a high-level, general-purpose programming language. Its design philosophy emphasizes code readability with the use of significant indentation.",
        "pageid": 23862,
        "content_urls": {"desktop": {"page": "https://wikipedia.org"}}
    },
    "broken_missing_field": {
        "title": "Broken Topic",
        "pageid": 99999  # Missing 'extract' field to trigger KeyError validation
    },
    "broken_wrong_type": {
        "title": "Wrong Type Topic",
        "extract": "Valid text, but pageid is a string instead of int.",
        "pageid": "not_an_integer"  # Wrong type to trigger TypeError validation
    }
}

# --- TASK 2: API Response Validation & Exception Handling ---
def fetch_and_validate_topic(topic: str, use_simulation: bool = False) -> dict:
    clean_key = topic.strip().lower()
    clean_url_topic = topic.strip().replace(" ", "_")
    url = f"https://wikipedia.org{clean_url_topic}"
    headers = {"User-Agent": "StudentPracticeApp/1.0"}

    try:
        if use_simulation:
            if clean_key not in SIMULATED_DB:
                raise LookupError(f"Simulated API: Topic '{topic}' not found (404).")
            data = SIMULATED_DB[clean_key]
        else:
            response = requests.get(url, headers=headers, timeout=5)
            response.raise_for_status()
            try:
                data = response.json()
            except ValueError:
                raise ValueError("Invalid response format: Expected JSON data.")

        # Validate structure
        if not isinstance(data, dict):
            raise TypeError("Invalid response structure: Expected a JSON object.")

        # Validate required fields and data types
        required_schema = {
            "title": str,
            "extract": str,
            "pageid": int
        }

        for field, expected_type in required_schema.items():
            if field not in data or data[field] is None:
                raise KeyError(f"Missing required field: '{field}'")
            if not isinstance(data[field], expected_type):
                raise TypeError(
                    f"Invalid type for '{field}': expected {expected_type.__name__}, "
                    f"got {type(data[field]).__name__}"
                )

        return {
            "status": "success",
            "title": data["title"],
            "extract": data["extract"],
            "pageid": data["pageid"],
            "url": data.get("content_urls", {}).get("desktop", {}).get("page", "")
        }

    except requests.exceptions.HTTPError as http_err:
        if http_err.response is not None and http_err.response.status_code == 404:
            return {"status": "error", "message": f"Topic '{topic}' was not found (404)."}
        return {"status": "error", "message": f"HTTP error occurred: {http_err}"}
    except requests.exceptions.Timeout:
        return {"status": "error", "message": f"Request timed out while fetching '{topic}'."}
    except requests.exceptions.ConnectionError:
        return {"status": "error", "message": "Network error: Unable to reach the API (try enabling Simulated API Mode)."}
    except (KeyError, TypeError, ValueError, LookupError) as val_err:
        return {"status": "error", "message": f"Validation / API Error: {val_err}"}
    except Exception as err:
        return {"status": "error", "message": f"Unexpected error: {err}"}


# --- TASK 1: Multi-Topic Streamlit Browser Interface ---
st.set_page_config(page_title="Multi-Topic API Explorer", layout="wide")
st.title("Multi-Topic Information Retriever")
st.write("Enter multiple topics separated by commas to fetch and validate API summaries.")

# Toggle for Live vs Simulated API
use_sim = st.checkbox("Use Simulated API Mode (for offline/restricted networks)", value=True)

user_input = st.text_input(
    "Enter topics (comma-separated):",
    value="machine learning, python, broken_missing_field, broken_wrong_type, unknown_topic"
)

if st.button("Fetch Topics"):
    topics = [t.strip() for t in user_input.split(",") if t.strip()]

    if not topics:
        st.warning("Please enter at least one topic.")
    else:
        st.subheader(f"Results for {len(topics)} Topic(s)")
        for topic in topics:
            with st.spinner(f"Processing '{topic}'..."):
                result = fetch_and_validate_topic(topic, use_simulation=use_sim)

            if result["status"] == "success":
                with st.expander(f"✅ {result['title']} (Page ID: {result['pageid']})", expanded=True):
                    st.write(result["extract"])
                    if result["url"]:
                        st.markdown(f"[Read full article]({result['url']})")
            else:
                st.error(f"❌ **{topic}**: {result['message']}")

