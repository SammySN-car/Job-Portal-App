# Job Portal

A premium full-stack web application designed for posting, searching, and managing job listings. Styled with a professional Slate Tech theme (featuring deep slate blue-gray backgrounds and electric cyan highlights), this system supports role-based features for recruiters and applicants.

---

## Features

### 1. User Roles & Authentication
*   **Recruiter**: Register via signup with the role "recruiter". Pre-seeded superuser is available (`RECRUITER@gmail.com` / password: `recruiter`). Posts jobs, manages applicants, and shortlists candidates.
*   **Applicant**: Register via signup with the role "applicant". Builds profiles with skills, bio, and resume link, searches for open listings, and tracks applications.
*   **JWT Security**: Secure endpoints using Flask-JWT-Extended token headers.

### 2. Job Listing Management (Recruiter)
*   **CRUD Operations**: Full create, edit, and delete support for job listings (title, description, company, location, salary range, skills required, deadline).
*   **Delete Restrictions**: Restricts deleting listings that have active applicant submissions.

### 3. Application Processing (Recruiter)
*   **Applicant Profiles**: Review details (name, email, skills, bio) and resume links for candidates.
*   **Application Review**: Progressive status update control (Shortlist / Reject candidate).

### 4. Job Search & Application (Applicant)
*   **Dynamic Search Feed**: Search jobs dynamically by title, location, or required skills.
*   **Job Application**: Select an open job, input a cover letter, and submit.
*   **Real-time Tracking**: The application page polls the server every 5 seconds to track review progress (Pending, Shortlisted, Rejected).

### 5. Analytics & Exports
*   **Analytics Reports**: Total, pending, shortlisted and rejected applications per job listing.
*   **CSV Exports**: Applicants export their application history to CSV and download it. The file is written during the request (there is no background worker).

---

## Tech Stack
*   **Backend**: Flask, Flask-SQLAlchemy, Flask-RESTful, Flask-JWT-Extended
*   **Frontend**: Vue 3 (Composition API), Axios, no CSS framework
*   **Database**: SQLite

---

## Installation & Setup

### 1. Backend Setup
1.  Navigate to the backend directory:
    ```bash
    cd backend
    ```
2.  Install Python dependencies:
    ```bash
    pip install -r requirements.txt
    ```
3.  Start the Flask server:
    ```bash
    python -m backend.run
    ```
    *The server runs at `http://localhost:5000` and automatically initializes the SQLite database with the default Recruiter account.*

### 2. Frontend Setup
1.  Navigate to the frontend directory:
    ```bash
    cd frontend
    ```
2.  Install Node dependencies:
    ```bash
    npm install
    ```
3.  Start the Vite dev server:
    ```bash
    npm run dev
    ```
    *The frontend will run at `http://localhost:5173`.*

---

## API Documentation

### Authentication
*   `POST /register` - Registers a new user (role: 'recruiter' or 'applicant').
*   `POST /login` - Log in and receive a JWT access token, user role, and ID.

### Recruiter Job & Applicant Controls
*   `GET /admin/home` - Retrieve recruiter's active listings.
*   `POST /admin/add_lot` - Create a new job listing.
*   `PUT /admin/edit_lot/<id>` - Modify listing details.
*   `DELETE /admin/delete_lot/<id>` - Remove job listing.
*   `PUT /user/release/<id>` - Review application (shortlist/reject candidate).

### Applicant Dashboard & Actions
*   `GET /books` - Retrieve all open listings.
*   `POST /user/book/<id>` - Apply to a job listing.
*   `GET /user/home` - Retrieve applicant's application history.
*   `GET /admin/summary` & `GET /user/summary` - Analytics summary reports.
*   `GET /user/export_csv` - Write the applicant's CSV export.
*   `GET /user/export_csv/<file_name>` - Download completed CSV export.

### Search, filters and other endpoints
*   `GET /books` accepts optional `q` (title/company/description), `location`, `skills` (comma separated; a job matches if any of its listed skills equals one of them, ignoring case and spaces, so `java` does not match `JavaScript`), `min_salary`, `max_salary`, `sort` (`deadline`, `newest`, `salary`) and `page`/`per_page` (max 100). Without `page`/`per_page` it returns every match, as before; with them the response also has `page`, `per_page` and `total`.
*   `GET /user/home` accepts optional `status` and `job_id` filters.
*   `DELETE /applications/<id>` - Applicant withdraws their own application while it is still pending (409 once a recruiter has decided).
*   `GET /health` - Returns `{"status": "ok"}` when the API can reach the database.

Applying twice to the same job is also blocked by a unique index, which is added to existing databases on startup. Registration checks the email format and treats emails case-insensitively, both when looking for duplicates and when logging in. Malformed bodies and fields of the wrong type get a 400 rather than a 500. After `LOGIN_MAX_FAILURES` (default 5) failed logins for one email from one address within `LOGIN_WINDOW_SECONDS` (default 300), `/login` returns 429 until the window passes.

---

## Configuration

| Variable | Default | Purpose |
| --- | --- | --- |
| `JWT_SECRET_KEY` | a public dev key (logged as a warning) | Signs login tokens. Set it for anything beyond local use. |
| `CORS_ORIGINS` | `http://localhost:5173` | Comma-separated origins allowed to call the API. |
| `FLASK_DEBUG` | off | `1` turns on the Flask debugger and reloader for `python -m backend.run`. |
| `JOB_DB_PATH` | `backend/data/job.db` | SQLite file. |
| `LOGIN_MAX_FAILURES` / `LOGIN_WINDOW_SECONDS` | `5` / `300` | Failed-login throttle. |

## Tests

```bash
pip install -r backend/requirements-dev.txt
python -m pytest        # from the repository root
ruff check backend
```

GitHub Actions (`.github/workflows/ci.yml`) runs ruff and the backend tests on Python 3.13 and builds the frontend on every push and pull request. It needs no secrets.

The tests use a throwaway SQLite file (`JOB_DB_PATH`). They cover applying (which used to fail with a 500 on every request), recruiters managing only their own jobs and applications, deadlines, field validation, the new profile endpoint and the CSV export.

## Interface

Every job card shows the skills it asks for, with the ones you have filled in mint and a short meter (3/5), and the list is sorted by that match. Recruiters see the same match for each candidate against the job they applied to, sorted best first, and move people between In review, Shortlisted and Not selected. Applicants can edit their skills, bio and résumé link from Profile (`GET/PUT /me`). Type is Sora for headings, Schibsted Grotesk for text and Fragment Mono for data. Set `VITE_API_URL` if the API is not on `http://localhost:5000`, and `JWT_SECRET_KEY` for anything beyond local use.
