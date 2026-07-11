# Modern Application Development II
## Project Statement

# Job Portal App - V2

It is a multi-user app (recruiters and applicants) that manages job listings, applications, and hiring workflows. Recruiters post job openings and review applications, while applicants browse jobs, apply with their profiles, and track application status.

---

## Frameworks to be used

These are the mandatory frameworks on which the project has to be built.

- **Flask** for API
- **VueJS** for UI
- **VueJS Advanced with CLI** (only if required, not necessary)
- **Jinja2 templates** if using CDN only for entry point (Not to be used for UI)
- **Bootstrap** for HTML generation and styling (No other CSS framework is allowed)
- **SQLite** for database (No other database is permitted)
- **Redis** for caching
- **Redis and Celery** for batch jobs

> **Note:** All demos should be possible on your local machine.

---

## Roles

The platform will have two roles:

### Recruiter - Can post jobs and manage applications

- Register/Login with role selection
- Post new job listings with details like title, description, company, location, salary, required skills, and deadline
- Edit/delete job listings
- View all applications received for their jobs
- Shortlist or reject applicants
- View applicant profiles (skills, resume, bio)
- View summary charts (applications per job, hiring funnel, jobs posted over time)

### Applicant - Can browse and apply for jobs

- Register/Login with role selection
- Browse all available job listings
- Search and filter jobs by location, salary, skills
- Apply for a job with a cover letter
- View application status (pending/shortlisted/rejected)
- View application history

---

## Terminologies

**Applicant:** The user will register/login with profile details (skills, resume link, bio) and apply for jobs.

**Recruiter:** A registered user who posts job openings and manages the hiring process. Recruiters register through the signup form by selecting the "Recruiter" role.

**Job Listing:** A job opening posted by a recruiter. The job listing may contain the following attributes:

- `id` - primary key
- `recruiter_id` (foreign key - users)
- `title`
- `description`
- `company`
- `location`
- `salary_min`
- `salary_max`
- `skills_required`
- `deadline`
- `status` (open/closed)
- `created_at`
- etc: Additional fields (if any)

**Application:** An applicant's submission for a job listing. The application may contain the following attributes:

- `id` - primary key
- `job_id` (foreign key - job listing)
- `applicant_id` (foreign key - users)
- `cover_letter`
- `status` (pending/shortlisted/rejected)
- `applied_at`
- etc: Additional fields (if any)

> **Note:** The above tables and fields are not exhaustive, students can add more tables and fields as per their requirements.

---

## Similar apps
- https://www.naukri.com/
- https://www.linkedin.com/jobs/

---

## Application Wireframe

Job Portal

*(See wireframe image: `Job Portal.png`)*

> **Note:**
> The provided wireframe is intended only to illustrate the application's flow and demonstrate what should appear when a user navigates between pages.
> Replication of the exact views is NOT mandatory.
> Students are encouraged to work on their front-end ideas and designs while maintaining the application's intended functionality and flow.

---

## Core Functionalities

### 1. Recruiter login and Applicant login

- A login/register form with fields like name, email, password, role selection (Recruiter/Applicant), and optional fields like resume_link, skills, bio for applicants
- The application should differentiate between recruiters and applicants based on their role
- You can either use Flask security (session or token) or JWT based Token based authentication to implement role-based access control
- The app must have a suitable model to store and differentiate all types of users

### 2. Recruiter Dashboard - for the Recruiter

- The recruiter can create/edit/delete job listings. **Note:** Delete only if no applications have been received for the job.
- Each job listing includes title, description, company name, location, salary range, required skills, and application deadline.
- The recruiter can close a job listing (no new applications accepted).
- The recruiter can view all applications received for each job with applicant details.
- The recruiter can view an applicant's full profile (name, email, skills, resume link, bio).
- The recruiter can shortlist or reject applicants, updating the application status.
- The recruiter can view summary charts showing applications per job, hiring funnel (pending → shortlisted → rejected breakdown), and jobs posted over time.

### 3. Applicant Dashboard - for the Applicant

- The applicant can browse all open job listings.
- The applicant can search jobs by title, location, skills, or salary range.
- The applicant can apply for a job by submitting a cover letter. **Note:** An applicant can apply to a job only once.
- The applicant can view all their applications with current status (pending/shortlisted/rejected).
- The applicant can update their profile (skills, resume link, bio).
- Shows summary charts on application status breakdown.

> **Note:** The database must be created programmatically (via table creation or model code) or through shell. Manual database creation, such as using DB Browser for SQLite, is NOT allowed.

---

### 4. Backend Jobs

#### a. Scheduled Job - Daily reminders
The application should send daily reminders to users on g-chat using Google Chat Webhooks or SMS or mail.

- Check if a recruiter has jobs with no recent applications or if an applicant hasn't applied to any jobs recently
- If yes, then send the alert asking recruiters to update their listings or applicants to explore new opportunities
- The reminder can be sent in the evening, every day (students can choose the time)

#### b. Scheduled Job - Monthly Activity Report
Devise a monthly report for the user created using HTML and sent via mail.

- For applicants: applications submitted per month, shortlisted count, rejection count, most applied category, or any relevant information
- For recruiters: jobs posted per month, total applications received, shortlisted/rejected ratio, or any relevant information
- For the monthly report to be sent, start a job on the first day of every month → create a report using the above parameters → send it as an email

#### c. User Triggered Async Job - Export as CSV
Devise a CSV format details for the user's activity till date.

- For applicants: application history (application_id, job_title, company, applied_date, status, cover_letter etc.)
- For recruiters: job listings and applications (job_id, title, total_applications, shortlisted_count, status etc.)
- Have a dashboard from where the user can trigger the export
- This should trigger a batch job, and send an alert once done

---

### 5. Performance and Caching

- Add caching where required to increase the performance (e.g., cache job listings)
- Add cache expiry
- API Performance

---

## Recommended and/or Optional functionalities

- Well-designed PDF reports for Monthly activity reports (Students can choose between HTML and PDF reports)
- External APIs/libraries for creating charts, e.g. ChartJS
- Single Responsive UI for both Mobile and Desktop
- Unified UI that works across devices
- Add to desktop feature
- Implementing frontend validation on all the form fields using HTML5 form validation or JavaScript
- Implementing backend validation within your APIs
- Provide styling and aesthetics to your application by creating a beautiful and responsive front end using simple CSS or Bootstrap
- Incorporate a proper login system to prevent unauthorized access to the app using Flask extensions like flask_login, flask_security etc.
- Skill matching algorithm to recommend jobs to applicants
- Any additional feature you feel is appropriate for the application.

---

## Evaluation

Students have to create and submit a project report (not more than 5 pages) on the portal, along with the actual project submission.

The report must include the following things:
- Student details
- Project details, including the question statement and how you approached the problem statement
- Frameworks and libraries used
- ER diagram of your database, including all the tables and their relations
- API resource endpoints (if any)
- Drive link of the presentation video
- If a student has used any form of AI/LLM for the project, you will need to mention the extent of use in your report

---

## Possible folder structure:

```
job-portal/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── models.py
│   │   └── resources/
│   │       ├── __init__.py
│   │       ├── auth.py
│   │       ├── job.py
│   │       ├── application.py
│   │       └── summary.py
│   ├── celery_tasks.py
│   ├── config.py
│   ├── requirements.txt
│   └── run.py
├── frontend/
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   └── src/
│       ├── App.vue
│       ├── main.js
│       ├── router.js
│       ├── style.css
│       ├── api/
│       │   ├── auth.js
│       │   └── client.js
│       ├── components/
│       │   ├── RecruiterJobs.vue
│       │   ├── RecruiterApplications.vue
│       │   ├── RecruiterSummary.vue
│       │   ├── ApplicantBrowse.vue
│       │   ├── ApplicantMyApps.vue
│       │   └── ApplicantProfile.vue
│       └── views/
│           ├── RecruiterDashboard.vue
│           ├── ApplicantDashboard.vue
│           ├── Login.vue
│           └── Signup.vue
```

---

## Video Presentation Guidelines (Advised):

1. A short Intro (not more than 30 sec)
2. How did you approach the problem statement? (30 sec)
3. Highlight key features of the application (90 sec)
4. Any Additional feature(s) implemented other than core requirements (30 sec)

> **Note:**
> 1. The final video must not exceed 5-10 minutes.
> 2. Keeping your video feed on during recording (like in a screencast) is optional but recommended.
