# Flask + MongoDB Atlas — Project Documentation

**Author:** Gautam Sinha
**Date:** 13 December 2026

> Copy this content into a Google Doc or Microsoft Word document. Screenshots below are
> already embedded from `screenshots/` (captured via an automated browser run against
> the live app and MongoDB Atlas). The 3 items marked **[TODO: your screenshot]** need
> to be added by you from your own Atlas web login, since that requires your credentials.

## 1. Objective

Build a Flask application with a JSON API route and a frontend form that stores
submitted data in MongoDB Atlas, with proper success and error handling.

## 2. Project Structure

```
Flask_and_MongoDB_GautamSinha/
├── app.py                  # Flask app, API routes, MongoDB logic
├── requirements.txt         # Flask, pymongo, python-dotenv, dnspython
├── .env.example              # Template for MONGO_URI (real .env is not committed)
├── .gitignore
├── templates/
│   └── index.html            # Frontend form
├── static/
│   ├── style.css
│   └── script.js              # fetch() call to the API + success/error UI
├── README.md
└── DOCUMENTATION.md           # This file
```

## 3. Architecture

- **Backend:** Flask app (`app.py`) connects to MongoDB Atlas on startup using
  `pymongo.MongoClient` with the connection string read from the `MONGO_URI`
  environment variable (loaded via `python-dotenv`).
- **API route:** `POST /api/submit` accepts JSON `{name, email, message}`, validates
  it, and inserts a document into the `submissions` collection of the `flask_mongo_app`
  database.
- **Frontend:** `templates/index.html` renders a form; `static/script.js` intercepts
  the submit event, sends a `fetch()` POST request as JSON, and displays a success or
  error banner based on the response — no page reload.
- **Additional routes:**
  - `GET /api/entries` — returns the most recent stored submissions (used to populate
    the "Recent Submissions" list on the page).
  - `GET /api/health` — reports whether the MongoDB connection is alive.

## 4. Error Handling

| Layer    | Scenario                              | Handling                                                        |
|----------|----------------------------------------|-------------------------------------------------------------------|
| Startup  | `MONGO_URI` missing or unreachable     | App still starts; routes that need the DB return `503` with a clear message |
| Backend  | Request body is not JSON               | `400 Bad Request`, `{"success": false, "error": "Request body must be JSON"}` |
| Backend  | Missing `name`/`email`/`message`        | `400 Bad Request`, `{"success": false, "error": "name, email and message are all required"}` |
| Backend  | MongoDB connection/operation failure    | `503`/`500` with the underlying PyMongo error message             |
| Backend  | Successful insert                       | `201 Created`, `{"success": true, "message": ..., "id": ...}`     |
| Frontend | Any error response                      | Red banner showing `data.error`                                   |
| Frontend | Network failure (server down)           | Red banner showing the network error message                     |
| Frontend | Successful submission                   | Green banner with the new document's id; form resets; list refreshes |

## 5. Setup Steps Performed

1. Created project folder `Flask_and_MongoDB_GautamSinha` with `templates/` and `static/` subfolders.
2. Wrote `app.py`, `templates/index.html`, `static/style.css`, `static/script.js`.
3. Created a Python virtual environment and installed dependencies:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```
4. Created a MongoDB Atlas cluster, a database user, and allow-listed the development
   IP address under Network Access.
5. Copied `.env.example` to `.env` and filled in the real Atlas connection string
   (this file is listed in `.gitignore` and is **not** committed to GitHub).

**[TODO: your screenshot]** — MongoDB Atlas dashboard showing the cluster (Database → your cluster).

**[TODO: your screenshot]** — Atlas "Database Access" page showing the database user created.

**[TODO: your screenshot]** — Atlas "Network Access" page showing the allow-listed IP.

## 6. Running the Application

```bash
source venv/bin/activate
python app.py
```

Expected terminal output:

```
 * Serving Flask app 'app'
 * Debug mode: on
 * Running on http://127.0.0.1:5000
```

**[TODO: your screenshot]** — Terminal showing `python app.py` running on your machine.

## 7. Testing the API with curl

### 7.1 Health check

```bash
curl -s http://127.0.0.1:5000/api/health
```

```json
{
  "message": "API and MongoDB connection are healthy",
  "success": true
}
```

### 7.2 Successful submission

```bash
curl -s -X POST http://127.0.0.1:5000/api/submit \
  -H "Content-Type: application/json" \
  -d '{"name": "Gautam Sinha", "email": "gautamsinha0612@gmail.com", "message": "Hello from curl test"}'
```

```json
{
  "id": "6b1e240e9f587a04310fcc4f",
  "message": "Submission saved successfully",
  "success": true
}
```

### 7.3 Error case — missing required fields

```bash
curl -s -X POST http://127.0.0.1:5000/api/submit \
  -H "Content-Type: application/json" \
  -d '{"name": "Gautam"}'
```

```json
{
  "error": "name, email and message are all required",
  "success": false
}
```

### 7.4 Error case — invalid JSON body

```bash
curl -s -X POST http://127.0.0.1:5000/api/submit \
  -H "Content-Type: application/json" \
  -d 'not json'
```

```json
{
  "error": "Request body must be JSON",
  "success": false
}
```

### 7.5 Listing recent entries

```bash
curl -s http://127.0.0.1:5000/api/entries
```

```json
{
  "count": 1,
  "entries": [
    {
      "_id": "6b1e240e9f587a04310fcc4f",
      "created_at": "2026-12-13T04:50:22.771576+00:00",
      "email": "gautamsinha0612@gmail.com",
      "message": "Hello from curl test",
      "name": "Gautam Sinha"
    }
  ],
  "success": true
}
```

![curl commands and JSON responses](screenshots/5_curl_commands_output.png)

## 8. Testing the Frontend Form in the Browser

1. Open `http://127.0.0.1:5000/` in a browser.
2. Fill in Name, Email, and Message, then click **Submit**.
3. Observe the green success banner with the inserted document's id, and the new
   entry appearing under "Recent Submissions".
4. Try submitting with a field left empty (the browser's `required` validation should
   block it); to see the backend error path instead, resubmit a request with curl
   missing a field (shown in §7.3), or temporarily remove the `required` attribute.

![Empty form](screenshots/1_empty_form.png)

![Filled form before submission](screenshots/2_filled_form.png)

![Success message and updated Recent Submissions list](screenshots/3_success_result.png)

![Error message shown in the browser](screenshots/4_error_result.png)

## 9. Verifying Data in MongoDB Atlas

1. In Atlas, go to **Database → Browse Collections**.
2. Open the `flask_mongo_app` database → `submissions` collection.
3. Confirm the documents inserted via the form/curl are present, each with `name`,
   `email`, `message`, and `created_at` fields.

**[TODO: your screenshot]** — Atlas "Browse Collections" view showing the `submissions` collection with the inserted documents (you should see entries from "Gautam Sinha" / "Incomplete Entry" matching the browser screenshots above).

## 10. Conclusion

The Flask application successfully:
- Serves an HTML form and a set of JSON API routes.
- Validates incoming data and returns structured JSON success/error responses with
  correct HTTP status codes.
- Persists form submissions to a MongoDB Atlas cluster.
- Surfaces success and error states to the user in the browser without a page reload.

## 11. GitHub Repository

Repository link: **https://github.com/sanchit0612/flask-mongodb-contact-form**
