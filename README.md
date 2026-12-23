# Online Tutoring Platform — Milestone 3

A Flask web application connected to the SQL Server database from Milestone 2.

## Project contents

- `app.py` — Flask routes, authentication, role checks, SQL Server calls, and page configuration.
- `templates/` — server-rendered pages for the start page, login, registration, and workspaces.
- `static/style.css` — responsive styling.
- `Team_00_Milestone3_Helpers.sql` — helper views referenced by Milestone 3 (`h_*`).
- `requirements.txt` — Python dependencies.
- `.env.example` — database configuration template.
- `uploads/` — uploaded documents and evidence (created automatically).

## Setup

1. Install Python 3.10+ and Microsoft ODBC Driver 18 for SQL Server.
2. Run your official Milestone 2 SQL script in SQL Server Management Studio. It creates the database and the Milestone 2 procedures, functions and views.
3. Open `Team_00_Milestone3_Helpers.sql` and change `OnlineTutoringPlatform_Team_00` if your team's database name is different. Run it in the same database, after Milestone 2.
4. Copy `.env.example` to `.env` and set your SQL Server connection values. The app reads environment variables; if you do not use a `.env` loader, set them in the terminal before starting Flask.
5. Create a virtual environment and install dependencies:

   ```bash
   python -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # macOS/Linux:
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

6. Start the website:

   ```bash
   python app.py
   ```

7. Open `http://127.0.0.1:5000`.

## Database configuration

For Windows Authentication, set:

```text
DB_DRIVER=ODBC Driver 18 for SQL Server
DB_SERVER=localhost
DB_DATABASE=OnlineTutoringPlatform_Team_00
DB_TRUSTED_CONNECTION=yes
```

For SQL Server username/password authentication, set `DB_TRUSTED_CONNECTION=no`, `DB_USERNAME`, and `DB_PASSWORD`.

You may instead set a complete `DB_CONNECTION_STRING`.

## Important notes about the uploaded Milestone 2 SQL solution

I inspected the uploaded SQL implementation, not just the Milestone 2 specification. Two differences matter:

1. The Milestone 3 brief says to use procedure return codes (0, -1, …, -9), but the uploaded Milestone 2 procedures generally use `PRINT` messages and `RETURN` without those specified numeric return codes. This app displays captured SQL messages when available and uses a safe generic message otherwise. If the official CMS database has the return-code version, use that version and update the action-result handler to map the codes to the Milestone 3 messages.
2. `Create_Staff` accepts `@team_lead_id` but the uploaded schema has no column or relationship table that stores which Team Lead a Support Agent reports to. Therefore `h_StaffProfile.team_lead_name` is `NULL` in this version. The app can show the Team Lead list when creating accounts, but the uploaded database cannot persist or later display that reporting relationship without a schema/procedure change.

## Scope and testing

The app includes role-specific navigation and forms for the main Student, Tutor, Support Agent and Team Lead workflows. It is a first implementation built against the exact object names in the uploaded Milestone 2 SQL file. The database connection and SQL Server runtime could not be exercised in this workspace because no SQL Server instance or sample data was supplied.

Before treating it as submission-ready, complete these checks and refinements on your team's database:

- Verify that the helper SQL script runs after the official Milestone 2 script.
- Test every action with valid and invalid data, including all role permissions and peer-tutor sign-in choices.
- Expand the confirmation previews so they show the exact affected bookings, refund/release amounts, and maximum allowed refund before irreversible actions. The current app asks for confirmation but does not calculate every required financial preview.
- Verify that the website can open uploaded evidence securely and that uploaded files are included in your deployment.
- Confirm the CMS version of Milestone 2 has the same procedure names and parameters as the uploaded SQL solution.

The UI is intentionally server-rendered and kept simple so it is straightforward to inspect and extend for the course submission.

Do not deploy with Flask debug mode enabled or the default secret key.
