import os
from datetime import datetime, timezone

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, OperationFailure, PyMongoError

load_dotenv()

app = Flask(__name__)

MONGO_URI = os.environ.get("MONGO_URI")
DB_NAME = os.environ.get("DB_NAME", "flask_mongo_app")
COLLECTION_NAME = os.environ.get("COLLECTION_NAME", "submissions")

client = None
collection = None
mongo_error = None

if not MONGO_URI:
    mongo_error = "MONGO_URI is not set. Create a .env file (see .env.example)."
else:
    try:
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        client.admin.command("ping")
        collection = client[DB_NAME][COLLECTION_NAME]
    except ConnectionFailure as exc:
        mongo_error = f"Could not connect to MongoDB Atlas: {exc}"
    except PyMongoError as exc:
        mongo_error = f"MongoDB error during startup: {exc}"


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/submit", methods=["POST"])
def submit():
    if collection is None:
        return jsonify(success=False, error=mongo_error or "Database not available"), 503

    data = request.get_json(silent=True)
    if not data:
        return jsonify(success=False, error="Request body must be JSON"), 400

    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip()
    message = (data.get("message") or "").strip()

    if not name or not email or not message:
        return jsonify(success=False, error="name, email and message are all required"), 400

    document = {
        "name": name,
        "email": email,
        "message": message,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    try:
        result = collection.insert_one(document)
    except OperationFailure as exc:
        return jsonify(success=False, error=f"MongoDB operation failed: {exc}"), 500
    except PyMongoError as exc:
        return jsonify(success=False, error=f"Database error: {exc}"), 500

    return jsonify(success=True, message="Submission saved successfully", id=str(result.inserted_id)), 201


@app.route("/api/entries", methods=["GET"])
def entries():
    if collection is None:
        return jsonify(success=False, error=mongo_error or "Database not available"), 503

    try:
        docs = list(collection.find().sort("created_at", -1).limit(50))
    except PyMongoError as exc:
        return jsonify(success=False, error=f"Database error: {exc}"), 500

    for doc in docs:
        doc["_id"] = str(doc["_id"])

    return jsonify(success=True, count=len(docs), entries=docs), 200


@app.route("/api/health", methods=["GET"])
def health():
    if collection is None:
        return jsonify(success=False, error=mongo_error or "Database not available"), 503
    return jsonify(success=True, message="API and MongoDB connection are healthy"), 200


if __name__ == "__main__":
    app.run(debug=True)
