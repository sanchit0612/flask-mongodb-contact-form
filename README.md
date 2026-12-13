# Flask + MongoDB Atlas Demo

A Flask application with a JSON API route and a frontend form that stores submitted
data in MongoDB Atlas, with success and error handling on both the backend and frontend.

## Features

- `GET /` — renders an HTML contact form (name, email, message).
- `POST /api/submit` — JSON API that validates input and inserts a document into MongoDB Atlas.
- `GET /api/entries` — JSON API that returns the most recent submissions.
- `GET /api/health` — reports whether the MongoDB connection is healthy.
- Frontend form uses `fetch` to call the API and displays success/error messages without a page reload.
- Backend handles missing fields, missing JSON body, and MongoDB connection/operation failures, returning
  appropriate HTTP status codes (`400`, `503`, `500`) and JSON error messages.

## Project Structure

```
Flask_and_MongoDB_GautamSinha/
├── app.py                 # Flask app + API routes + MongoDB logic
├── requirements.txt
├── .env.example            # Template for environment variables
├── .gitignore
├── templates/
│   └── index.html          # Frontend form
├── static/
│   ├── style.css
│   └── script.js            # Fetch-based form submission + success/error handling
└── README.md
```

## Setup

1. Create and activate a virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Copy `.env.example` to `.env` and fill in your MongoDB Atlas connection string:
   ```bash
   cp .env.example .env
   ```
   Get the connection string from MongoDB Atlas → Database → Connect → Drivers → Python,
   and make sure your current IP is allow-listed under Network Access.

4. Run the app:
   ```bash
   python app.py
   ```

5. Open `http://127.0.0.1:5000/` in a browser, fill out the form, and submit.

## Testing the API directly

```bash
# Health check
curl http://127.0.0.1:5000/api/health

# Successful submission
curl -X POST http://127.0.0.1:5000/api/submit \
  -H "Content-Type: application/json" \
  -d '{"name": "Gautam Sinha", "email": "gautamsinha0612@gmail.com", "message": "Hello from curl"}'

# Error case: missing fields
curl -X POST http://127.0.0.1:5000/api/submit \
  -H "Content-Type: application/json" \
  -d '{"name": "Gautam"}'

# List recent entries
curl http://127.0.0.1:5000/api/entries
```

## Repository

https://github.com/sanchit0612/flask-mongodb-contact-form

## Error Handling Summary

| Scenario                          | Response                                    |
|------------------------------------|----------------------------------------------|
| MongoDB URI missing/unreachable    | `503` with a descriptive error message       |
| Request body not JSON              | `400 Bad Request`                             |
| Missing required fields            | `400 Bad Request` listing the requirement     |
| MongoDB operation/connection error | `500`/`503` with the underlying error message |
| Successful insert                  | `201 Created` with the new document's `id`    |
