
"""
SUMMORA - Main Flask Application

Connects the website with:
1. Abstractive summarisation
2. Extractive summarisation
"""

import os

from flask import Flask, jsonify, request, send_from_directory
from werkzeug.exceptions import RequestEntityTooLarge

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__, static_folder=None)

# Limit incoming requests to approximately 1 MB.
app.config["MAX_CONTENT_LENGTH"] = 1 * 1024 * 1024


# Import both summarisation engines.
try:
    from models.extractive import summarize_extractive
    from models.abstractive import summarize_abstractive

except ModuleNotFoundError:
    # Also supports the older arrangement where Python files
    # are kept in the project's root directory.
    from extractive import summarize_extractive
    from abstractive import summarize_abstractive


# --------------------------------
# 1. HOMEPAGE
# --------------------------------

@app.route("/")
def home():
    return send_from_directory(BASE_DIR, "index.html")


# --------------------------------
# 2. SUMMARISER WORKSPACE
# --------------------------------

@app.route("/summarizer.html")
def summarizer():
    return send_from_directory(BASE_DIR, "summarizer.html")


# --------------------------------
# 3. FRONTEND ASSETS
# --------------------------------

@app.route("/<path:filename>")
def frontend_files(filename):

    allowed_folders = ("css/", "js/", "images/")

    if filename.startswith(allowed_folders):
        return send_from_directory(BASE_DIR, filename)

    return jsonify({"error": "Page or file not found."}), 404


# --------------------------------
# 4. SUMMARISATION API
# --------------------------------

@app.route("/api/summarize", methods=["POST"])
def summarize():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Invalid request. Please send JSON data."
        }), 400

    text = data.get("text")
    length = data.get("length", "medium")

    # Validate input.
    if not isinstance(text, str) or not text.strip():
        return jsonify({
            "error": "Please enter some text to summarise."
        }), 400

    if len(text.split()) > 1000:
        return jsonify({
            "error": "Text cannot exceed 1,000 words."
        }), 400

    if length not in ("short", "medium", "detailed"):
        return jsonify({
            "error": "Please select a valid summary length."
        }), 400

    results = {}
    errors = {}

    # Generate extractive summary.
    try:
        results["extractive"] = summarize_extractive(
            text,
            length
        )
    except Exception as error:
        print("Extractive error:", error)
        errors["extractive"] = "Extractive summary could not be generated."

    # Generate abstractive summary.
    try:
        results["abstractive"] = summarize_abstractive(
            text,
            length
        )
    except Exception as error:
        print("Abstractive error:", error)
        errors["abstractive"] = "Abstractive summary could not be generated."

    # Handle complete or partial failure.
    if not results:
        return jsonify({
            "error": "Both summarisation engines failed.",
            "details": errors
        }), 500

    return jsonify({
        "success": True,
        "summaries": results,
        "errors": errors
    })


# --------------------------------
# 5. ERROR HANDLING
# --------------------------------

@app.errorhandler(RequestEntityTooLarge)
def handle_large_request(error):
    return jsonify({
        "error": "Request is too large. Please shorten your text."
    }), 413


@app.errorhandler(404)
def page_not_found(error):
    return jsonify({
        "error": "The requested page was not found."
    }), 404


# --------------------------------
# 6. START APPLICATION
# --------------------------------

if __name__ == "__main__":

    port = int(os.environ.get("PORT", 5000))

    app.run(
        host="0.0.0.0",
        port=port,
        debug=False
    )
