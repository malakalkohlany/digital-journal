# MonoNote — Digital Journal

MonoNote is a small Flask and MongoDB web application for keeping a personal journal and reviewing mood and activity trends. It was built as a collaborative academic project and is currently a functional prototype, not a production-ready service.

The application has two kinds of accounts:

- **User** — writes journal entries, records a mood, and views personal journal statistics.
- **Employee / administrator** — views application users and usage statistics, and can create databases and collections from the management page.

## Current status

**Status:** academic team prototype

The main pages and database-backed workflows run, but several security and data-isolation issues remain. The project should be treated as a learning prototype until the limitations below are addressed.

## Features

### Authentication and roles

- Login and logout with a session cookie.
- Two roles: `user` and `employee`.
- Role-based navigation and page access checks.
- Registration is not implemented; accounts are created in the database.

### User overview

- Summary cards for total entries, average mood, and weekly activity.
- Mood-history and entry-type charts rendered with Chart.js.
- Sidebar navigation and a responsive card layout.

### My Journal

- Create, edit, and delete journal entries.
- Each entry stores a title, content, mood label, mood score (1–10), tags, and timestamps.
- Entries are displayed as cards with mood images.
- Pagination at six entries per page.
- Flash messages for successful actions.

### Management

- Paginated tables for:
  - `journal_entries`
  - `mood_logs`
  - `app_users`
  - `usage_stats`
- Employee-only database/collection creation form.
- Generic document edit and delete endpoints.
- Separate field lists for user and administrator tables.

### Dashboard queries

`dashboard_queries.py` contains MongoDB aggregation helpers for:

- total entries
- average mood
- weekly entries
- total users
- active users
- entries per user
- mood history
- entries by category

Indexes are created for `user_id`, `created_at`, and `status` when the application starts.

## Technology stack

| Layer | Technology |
|---|---|
| Language | Python 3 |
| Web framework | Flask |
| Database | MongoDB |
| Driver | PyMongo |
| Templates | Jinja2 / HTML |
| Styling | CSS |
| Charts | Chart.js |
| Icons and images | Local PNG assets |

## Project structure

```text
app.py                  Flask routes, authentication, journal and management logic
dashboard_queries.py    MongoDB queries and aggregation helpers
db.py                   Seed script for importing the JSON files in db/
db/                     Sample JSON collections
templates/              Jinja2 pages (login, overview, journal, management)
static/css/             Application stylesheet
static/js/              Chart.js bundle and UI helpers
static/images/          Backgrounds, mood images, logo, and logout icon
```

## Data model

The application reads from two MongoDB databases:

```text
journal_user_db
  journal_entries   user journal entries
  mood_logs         mood records

admin_analytics_db
  auth_users        login accounts and roles
  app_users         application user records
  usage_stats       per-user usage summaries
```

Example entry shape:

```json
{
  "user_id": "u1",
  "title": "A quiet day",
  "content": "Today I ...",
  "mood": "peaceful",
  "mood_score": 8,
  "tags": ["personal", "reflection"],
  "created_at": "2026-02-04T18:00:00",
  "last_updated": "2026-02-04T18:00:00"
}
```

## Setup

### Prerequisites

- Python 3.10 or newer
- MongoDB running locally on `mongodb://localhost:27017/`
- A modern browser

### Install and run

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
py -3 -m pip install flask pymongo
py -3 app.py
```

Open <http://127.0.0.1:5000>.

The application currently has no `requirements.txt`; the two packages above are the runtime dependencies.

### Sample data

The repository includes JSON files under `db/`. The intended seed command is:

```powershell
py -3 db.py
```

The current seed script is **not reliable**: it imports the administrator files into `admin_db` and keeps the `admin_analytics_db.` prefix in the collection names, while `app.py` reads `admin_analytics_db.app_users` and `admin_analytics_db.usage_stats`. The login collection is also named `auth-users` in the JSON file but `auth_users` in the application. Until `db.py` is corrected, import the JSON files manually with `mongoimport` or fix the database and collection mapping before running the application.

### Demo accounts

The sample `auth_users` collection contains demo accounts. Passwords are stored as plain text in the current prototype, so do not reuse a real password.

## Known limitations

This project is intentionally documented as an early prototype. The following issues are known:

### Security

- Passwords are stored in plain text and compared directly.
- The Flask `secret_key` is hard-coded in `app.py`.
- The app runs with `debug=True`.
- There is no CSRF protection on forms.
- `save_document` and `delete_document` do not require login or check the user's role.
- `create_db` is protected only by a role check and does not validate the database or collection name beyond the form pattern.

### Data isolation

- Every successful login sets `session["app_uid"] = "u1"`, so all accounts share the same journal data.
- The management page calculates a `query_filter` for user accounts but never applies it; users can see all journal entries and mood logs.
- The user overview cards and charts aggregate across the whole collection rather than the logged-in user.

### Data handling

- Journal entry IDs are converted to strings before rendering, but update and delete queries compare them with MongoDB `ObjectId` values. Editing or deleting an existing entry may therefore do nothing.
- `save_journal_entry` stores mood data inside the journal entry but does not write a separate document to `mood_logs`.
- The overview charts mix real aggregates with hard-coded sample series.
- The seed script has the database and collection naming mismatch described above.

### Engineering

- No automated tests.
- No migrations or schema validation.
- No `requirements.txt`.
- `__pycache__` is committed to the repository.
- Some page copy and comments mix English and Arabic.
- No deployment configuration or production server setup.

## Roadmap

1. Hash passwords with Werkzeug and add a proper user registration/administration flow.
2. Replace the shared `u1` demo identity with the authenticated user's real ID.
3. Apply the user filter to every journal, mood, and management query.
4. Convert form IDs to `ObjectId` before update and delete operations.
5. Add login and role checks, CSRF protection, and input validation to all write endpoints.
6. Move the secret key and MongoDB URI into environment variables and disable debug mode in production.
7. Replace hard-coded chart data with real per-user and per-day aggregates.
8. Fix the seed script, add `requirements.txt`, and remove committed caches.
9. Add route, query, and permission tests.
10. Add screenshots and a short demo video to the README.

## Team

This is a collaborative academic project. The repository history includes contributions from:

- [malakalkohlany](https://github.com/malakalkohlany)
- [Ah22lamo](https://github.com/Ah22lamo)
- [Noura9520](https://github.com/Noura9520)

## License

No license has been selected. The project is shared for academic and portfolio review only.
