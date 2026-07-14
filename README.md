# Campus Placement Portal

A comprehensive, scalable web-based application designed to streamline the university recruitment process. It connects students, companies, and administrators, facilitating job postings, application tracking, automated interview scheduling, and background data exports.

## 🚀 Tech Stack
* **Frontend:** Vue.js (Vite), Axios, Bootstrap
* **Backend:** Flask (Python), Flask-SQLAlchemy, Flask-JWT-Extended
* **Database:** SQLite
* **Background Jobs & Caching:** Celery, Redis
* **Email Server:** MailHog / SMTP

---

## 📋 Prerequisites
Before running this application, ensure you have the following installed on your system (preferably within a WSL/Linux environment):
1. **Python 3.10+**
2. **Node.js & npm** (v18+)
3. **Redis Server** (Running on `localhost:6379`)
4. **Mailpit** (Running on `localhost:1025` for SMTP and `8025` for UI)

---

## 🛠️ Installation & Setup

### 1. Backend Setup (Flask)
Navigate to the `backend` directory and set up your Python environment:
```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
python3 install -r requirements.txt
```

*(Note: The SQLite database is already initialized and will be created automatically upon first run if missing).*
### 2. Frontend Setup (Vue.js)
Open a new terminal, navigate to the frontend directory, and install the Node dependencies:
```bash
    cd frontend
    npm install
```
---
## ▶️ Running the Application
Because this application uses asynchronous background jobs and caching, you must run multiple services simultaneously in different terminal windows.
### Terminal 1: Redis Server
Starts the message broker and caching layer.
```bash
    redis-server
```

### Terminal 2: MailHog Server
Starts the local email testing server to catch Celery background emails.
```bash
    ./MailHog_linux_amd64 
```
    
*(View the email inbox in your browser at: http://localhost:8025)*
### Terminal 3: Flask API Server
Starts the main backend REST API.
```bash
    cd backend
    source .venv/bin/activate
    python3 app.py
```
### Terminal 4: Celery Worker & Beat
Starts the background task processor and the scheduled cron jobs.
```bash
    cd backend
    source .venv/bin/activate
    celery -A tasks.celery worker --beat --loglevel=info 
    #you can run worker and beat on 2 different terminals
```
### Terminal 5: Vue Frontend Server
Starts the user interface.
```bash
    cd frontend
    npm run dev
```
    
*(The website will be available at http://localhost:5173)*
---
## 🔑 Default Administrator Account
To access the Admin Dashboard to approve companies and monitor platform analytics, use the following credentials:
* **Username:** admin
* **Password:** admin