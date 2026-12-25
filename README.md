# Bus Ticket Booking System

![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0-000000?logo=flask&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-8.0%2B-4479A1?logo=mysql&logoColor=white)
![License: MIT](https://img.shields.io/badge/License-MIT-22C55E)

A full-stack intercity bus ticketing and fleet operations platform built with **Flask** and **MySQL 8**, designed around relational database engineering—using raw parameterized SQL, connection pooling, row-level locking (`SELECT ... FOR UPDATE`), triggers, stored procedures, stored functions, and analytical views instead of an ORM.

---

## Key Features

### Passenger Portal
- **Route & Schedule Search**: Filter active schedules by origin city, destination city, and travel date, with client-side sorting by departure time, fare, and remaining seats.
- **Visual Seat Selection & Concurrency Control**: Interactive seat map backed by per-seat inventory tracking (`seat_availability`) and atomic `FOR UPDATE` transactions to prevent double-booking race conditions.
- **bKash Payment Confirmation Flow**: Passengers receive a 20-minute reservation hold, submit their bKash Transaction ID (`TrxID`) with duplicate-ID prevention, and track approval status in real time.
- **Automated Hold Expiration**: A background `APScheduler` job runs every 5 minutes to cancel unpaid bookings older than 20 minutes while preserving bookings awaiting admin review (`Pending_Approval`).
- **Account & Ticket Management**: Self-service registration, `scrypt`-hashed authentication, profile editing, password updates, booking history, and printable ticket details.

### Admin Dashboard
- **Fleet, Route & Schedule Management**: Full CRUD workflows with referential-integrity guards before deleting routes or buses that have active schedules.
- **Payment Verification Queue**: Dedicated pending-payments console with live badge counts allowing admins to atomically approve transactions (recording a `payments` entry) or reject them (triggering automatic seat release).
- **Operational Analytics**: Real-time KPI dashboard, daily revenue reports, route occupancy/performance metrics, 6-month revenue trends, and top-passenger leaderboards powered by MySQL views and stored procedures.

---

## Tech Stack

| Layer | Technology |
| --- | --- |
| **Backend** | Python 3.8+, Flask 3.0 (Blueprints), Werkzeug 3.0 (`scrypt` password hashing) |
| **Database** | MySQL 8.0+, `mysql-connector-python` (Connection Pooling, Raw Parameterized SQL) |
| **Background Jobs** | APScheduler 3.11 (`BackgroundScheduler`) |
| **Frontend** | Jinja2 Templates, HTML5, CSS3, Vanilla JavaScript, Font Awesome |
| **Configuration** | `python-dotenv` |

---

## System Architecture & Workflows

### Booking & Payment Lifecycle

```mermaid
flowchart LR
    A[Select Seats] -->|"Atomic Tx + FOR UPDATE"| B["Pending Booking<br/>(Seats Locked)"]
    B -->|"No payment in 20 min<br/>(APScheduler)"| C["Cancelled / Failed<br/>(Trigger Releases Seats)"]
    B -->|"Passenger Submits<br/>bKash TrxID"| D["Pending Approval"]
    D -->|"Admin Approves<br/>(Atomic Tx)"| E["Confirmed / Paid<br/>(Payment Recorded)"]
    D -->|"Admin Rejects"| C
    E -->|"cancel_booking()<br/>Stored Procedure"| F["Cancelled / Refunded<br/>(Trigger Releases Seats)"]
```

### Entity-Relationship Diagram

```mermaid
erDiagram
    ADMINS {
        int admin_id PK
        varchar username UK
        varchar password_hash
        varchar email
    }
    PASSENGERS {
        int passenger_id PK
        varchar first_name
        varchar last_name
        varchar email UK
        varchar phone
        varchar password_hash
        int age
        enum gender
    }
    ROUTES {
        int route_id PK
        varchar route_name
        varchar source_city
        varchar destination_city
        decimal distance_km
        decimal duration_hours
        decimal base_fare
    }
    BUSES {
        int bus_id PK
        varchar bus_number UK
        enum bus_type
        int total_seats
        varchar operator_name
        varchar registration_number UK
    }
    SCHEDULES {
        int schedule_id PK
        int route_id FK
        int bus_id FK
        date departure_date
        time departure_time
        time arrival_time
        int available_seats
        decimal fare_amount
        enum status
    }
    BOOKINGS {
        varchar booking_id PK
        int passenger_id FK
        int schedule_id FK
        varchar seat_numbers
        int num_seats
        decimal total_amount
        enum booking_status
        enum payment_status
        varchar transaction_id UK
    }
    PAYMENTS {
        int payment_id PK
        varchar booking_id FK
        enum payment_method
        decimal payment_amount
        varchar transaction_id UK
        enum payment_status
    }
    SEAT_AVAILABILITY {
        int availability_id PK
        int schedule_id FK
        int seat_number
        boolean is_available
        varchar booking_id FK
    }
    BOOKING_AUDIT_LOG {
        int log_id PK
        varchar booking_id
        varchar action
        varchar old_status
        varchar new_status
        varchar changed_by
    }

    ROUTES ||--o{ SCHEDULES : "has"
    BUSES ||--o{ SCHEDULES : "assigned to"
    PASSENGERS ||--o{ BOOKINGS : "places"
    SCHEDULES ||--o{ BOOKINGS : "booked via"
    SCHEDULES ||--o{ SEAT_AVAILABILITY : "tracks"
    BOOKINGS ||--o| PAYMENTS : "settled by"
    BOOKINGS ||--o{ SEAT_AVAILABILITY : "reserves"
    BOOKINGS ||--o{ BOOKING_AUDIT_LOG : "audited in"
```

---

## Database Engineering Highlights

All database logic lives in [`database/schema.sql`](database/schema.sql) and is executed through a pooled, transactional connection layer in [`database/connection.py`](database/connection.py):

- **Normalized Schema (3NF)**: 9 relational tables with primary/foreign keys, `ON DELETE CASCADE` / `ON DELETE SET NULL` referential rules, `CHECK` constraints, `UNIQUE` composite keys (`(schedule_id, seat_number)`), and composite indexes on high-frequency lookup paths.
- **Database Views (5)**:
  - `booking_summary` — joins bookings, passengers, schedules, routes, and buses for ticket and admin views.
  - `daily_revenue_report` — aggregates daily gross, confirmed, and cancelled revenue per route.
  - `route_performance` — computes route-level bookings, confirmed seats sold, revenue, average fare, and occupancy rate.
  - `passenger_statistics` — summarizes per-passenger booking history and lifetime spend.
  - `available_schedules` — filters active upcoming schedules with remaining seats.
- **Triggers (4)**:
  - `initialize_seat_availability` (`AFTER INSERT` on `schedules`) — auto-generates seat rows `1..total_seats` when a schedule is created.
  - `update_available_seats_after_booking` (`AFTER INSERT` on `bookings`) — decrements schedule seat counts for directly confirmed bookings.
  - `restore_seats_after_cancellation` (`AFTER UPDATE` on `bookings`) — atomically frees `seat_availability` and restores `schedules.available_seats` whenever a `Pending` or `Confirmed` booking transitions to `Cancelled`.
  - `log_booking_changes` (`AFTER UPDATE` on `bookings`) — writes status transitions into `booking_audit_log`.
- **Stored Procedures (4)**:
  - `cancel_booking(booking_id)` — transactional cancellation with `FOR UPDATE` row lock and 80% refund calculation.
  - `update_seat_availability()` — cursor-driven reconciliation of confirmed bookings into `seat_availability`.
  - `generate_daily_report(report_date)` — route-wise daily revenue report.
  - `get_top_passengers(limit_count)` — ranks top passengers by confirmed spend.
- **Stored Functions (4)**:
  - `calculate_total_fare(base_fare, seat_count)` — computes total fare including 18% tax and ৳50 service fee.
  - `calculate_refund_amount(booking_amount)` — computes 80% refund amount.
  - `get_available_seats(schedule_id)` — returns remaining seats for a schedule.
  - `generate_booking_id()` — generates timestamped booking identifiers.

---

## Project Structure

```text
Bus-Ticket-Booking-System/
├── app.py                      # Flask entrypoint, filters, error handlers, scheduler setup
├── database/
│   ├── connection.py           # MySQL connection pool and transactional cursor helpers
│   ├── schema.sql              # Tables, indexes, views, functions, procedures, triggers
│   └── seed.sql                # Optional sample routes, fleet, dynamic upcoming schedules
├── routes/
│   ├── passenger_routes.py     # Registration, login, profile, ticket confirmation
│   ├── booking_routes.py       # Seat map, atomic seat booking, cancellation
│   ├── admin_routes.py         # Fleet/route/schedule CRUD, payment approvals, analytics
│   └── api_routes.py           # JSON REST endpoints with role-based access control
├── utils/
│   └── scheduler.py            # Background job expiring unpaid bookings after 20 minutes
├── templates/
│   ├── base.html               # Shared passenger layout
│   ├── index.html              # Home page with search & featured routes
│   ├── routes.html             # Route directory
│   ├── route_details.html      # Route schedule listing
│   ├── search_results.html     # Filtered schedule search results
│   ├── 404.html / 500.html     # Custom error pages
│   ├── booking/                # Interactive seat selection template
│   ├── passenger/              # Auth, profile, bookings, bKash confirmation templates
│   └── admin/                  # Admin layout, dashboard, CRUD, payments, reports
├── static/
│   ├── css/style.css           # Application stylesheet
│   └── js/main.js              # Client-side helpers and validation
├── .env.example                # Environment variable template
├── requirements.txt            # Pinned Python dependencies
├── CONTRIBUTING.md             # Contribution guidelines
└── LICENSE                     # MIT License
```

---

## REST API Endpoints

| Method | Endpoint | Access | Description |
| --- | --- | --- | --- |
| `GET` | `/api/routes` | Public | List all bus routes |
| `GET` | `/api/cities` | Public | List distinct source and destination cities (`UNION`) |
| `GET` | `/api/schedules` | Public | Search active schedules (`?source=&destination=&date=`) |
| `GET` | `/api/available-seats/<schedule_id>` | Public | List available and booked seat numbers |
| `POST` | `/api/fare-calculator` | Public | Calculate fare via `calculate_total_fare()` (`base_fare`, `num_seats`) |
| `GET` | `/api/booking-status/<booking_id>` | Owner / Admin | Fetch booking and payment status |
| `GET` | `/api/passenger-statistics/<passenger_id>` | Owner / Admin | Fetch passenger booking summary view |
| `GET` | `/api/route-performance` | Admin | Route occupancy and revenue metrics |
| `GET` | `/api/daily-revenue` | Admin | Daily revenue breakdown (`?date=YYYY-MM-DD`) |
| `GET` | `/api/dashboard-stats` | Admin | Aggregated totals, revenue, and booking KPIs |

---

## Local Setup & Installation

### Prerequisites
- Python 3.8+
- MySQL 8.0+

### 1. Clone the Repository
```bash
git clone https://github.com/dipraru/Bus-Ticket-Booking-System.git
cd Bus-Ticket-Booking-System
```

### 2. Create a Virtual Environment & Install Dependencies
```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows PowerShell: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 3. Configure Environment Variables
```bash
cp .env.example .env             # Windows PowerShell: Copy-Item .env.example .env
```

Update `.env` with your local MySQL credentials and a strong secret key:
```dotenv
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=bus_booking_system

SECRET_KEY=replace_with_a_strong_random_key
FLASK_ENV=development
FLASK_DEBUG=False
FLASK_PORT=5000
```

### 4. Initialize the MySQL Database
```bash
mysql -u root -p < database/schema.sql
```

*(Optional)* Load sample Bangladesh routes, buses, upcoming schedules, and demo bookings so you can explore the app immediately:
```bash
mysql -u root -p bus_booking_system < database/seed.sql
```

### 5. Run the Application
```bash
python app.py
```

Open `http://127.0.0.1:5000` in your browser.

### Default Local Demo Accounts

| Role | Login URL | Credentials |
| --- | --- | --- |
| **Admin** | `/admin/login` | Username: `admin` / Password: `admin123` |
| **Demo Passenger** *(with `seed.sql`)* | `/passenger/login` | Email: `rahim.ahmed@example.com` / Password: `password123` |

> **Security Note:** Default credentials are intended strictly for local evaluation. Change the admin password via `/admin/change-password` and generate a cryptographically random `SECRET_KEY` before deploying to any shared environment.

---

## Security & Reliability Practices

- **Parameterized Queries Only**: Every SQL query uses `%s` parameter binding via `mysql-connector-python`, preventing SQL injection.
- **Password Security**: All passenger and admin passwords are salted and hashed using Werkzeug's `scrypt` implementation (`generate_password_hash` / `check_password_hash`).
- **Concurrency Safety**: Seat reservations and payment approvals wrap reads and writes inside explicit database transactions with `SELECT ... FOR UPDATE` row locks.
- **Role & Session Isolation**: Separate session guards (`passenger_required`, `admin_required`, `api_admin_required`) enforce strict access control across HTML routes and JSON APIs, with `HttpOnly` and `SameSite=Lax` session cookies.
- **Duplicate Payment Prevention**: A `UNIQUE` database constraint on `bookings.transaction_id` and `payments.transaction_id` blocks transaction ID reuse.

---

## Contributing

Contributions are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.
