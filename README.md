# Operations Monthly Informatics MIS (OPR-MIS)

A premium Operation MIS Intranet Portal built for tracking, analyzing, and exporting operations performance data for **SAIL (Steel Authority of India Limited)**.

---

## 📋 System Requirements

Before setting up the project, make sure your system has the following installed:

*   **Operating System:** Windows 10/11, Ubuntu/Debian/Linux, or macOS.
*   **Python:** Python `3.8` to `3.12` (with `pip` and virtualenv).
*   **Node.js:** Node.js `18` or `20` (includes `npm`).
*   **SQLite:** Standard SQLite 3 (already built into Python).

---

## 🛠️ Step-by-Step Installation Guide

Follow these steps to set up the project on any computer:

### 1. Clone or Extract the Repository
Copy the project folder to the target computer. Open a terminal (Linux/macOS) or Command Prompt/PowerShell (Windows) inside the root folder `opr-mis`.

### 2. Backend Setup
1.  Navigate into the `backend` directory:
    ```bash
    cd backend
    ```
2.  Create a Python virtual environment:
    *   **Linux/macOS:**
        ```bash
        python3 -m venv venv
        ```
    *   **Windows:**
        ```cmd
        python -m venv venv
        ```
3.  Activate the virtual environment:
    *   **Linux/macOS:**
        ```bash
        source venv/bin/activate
        ```
    *   **Windows (PowerShell):**
        ```powershell
        .\venv\Scripts\Activate.ps1
        ```
    *   **Windows (Command Prompt):**
        ```cmd
        .\venv\Scripts\activate.bat
        ```
4.  Install required dependencies:
    ```bash
    pip install -r requirements.txt
    ```
5.  Return to the root directory:
    ```bash
    cd ..
    ```

### 3. Frontend Setup
1.  Navigate into the `frontend` directory:
    ```bash
    cd frontend
    ```
2.  Install the Node packages:
    ```bash
    npm install
    ```
3.  Return to the root directory:
    ```bash
    cd ..
    ```

---

## 🚀 Running the Whole Application with a Single Command

We provide a cross-platform Python runner script `run.py` in the root folder. It starts both the frontend and backend servers concurrently, handles port configurations, mapping of environment variables, and executes graceful shutdowns on Ctrl+C.

### Development Mode (Default)
To run both backend and frontend in local development mode (hot reloading enabled):
*   **Linux/macOS:**
    ```bash
    ./run.py
    ```
*   **Windows:**
    ```cmd
    python run.py
    ```

### Production Mode
To build frontend production assets and launch the servers in optimized production mode:
*   **Linux/macOS:**
    ```bash
    ./run.py --mode prod
    ```
*   **Windows:**
    ```cmd
    python run.py --mode prod
    ```

---

## 🔌 Running on Custom Ports

If port `3000` or `8000` is already in use by other applications, you can start OPR-MIS on any custom port using command arguments:

To run the frontend on port **`3002`** and the backend API on port **`8005`**:
*   **Linux/macOS:**
    ```bash
    ./run.py --fe-port 3002 --be-port 8005
    ```
*   **Windows:**
    ```cmd
    python run.py --fe-port 3002 --be-port 8005
    ```

*Note: The script automatically re-routes the frontend's API proxy to point to the newly assigned backend port!*

---

## ⚙️ Running Servers Individually (Fallback)

If you prefer to run the servers in separate terminals, follow these instructions:

### Terminal 1: Backend
```bash
cd backend
# Activate your venv first
source venv/bin/activate  # Or .\venv\Scripts\activate on Windows
uvicorn app.main:app --host 127.0.0.1 --port 8001 --reload
```

### Terminal 2: Frontend
```bash
cd frontend
# Pass the backend URL through env variables
export BACKEND_URL=http://127.0.0.1:8001  # Use set BACKEND_URL=... on Windows
npm run dev -- -p 3001
```

---

## 🛡️ Default Authentication Credentials
The database contains pre-seeded credentials for immediate login verification:
*   **Username:** `admin` | **Password:** `Password123` (Administrator)
*   **Username:** `editor` | **Password:** `Password123` (Editor - Upload/View reports)
*   **Username:** `viewer` | **Password:** `Password123` (Viewer - Read-only dashboards and PDF/Excel downloads)
