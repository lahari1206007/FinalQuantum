## Quantum + ML Fraud Detection Backend (Flask)

### Quickstart

1. Create venv and install deps:

```bash
python -m venv venv
venv\\Scripts\\activate
pip install -r requirements.txt
```

2. Start the system:

```bash
# Option 1: Use the startup script (recommended)
python start_system.py

# Option 2: Run directly
python app.py
```

3. Access the System:

- **Login Page**: `http://localhost:5000/login` (register/login)
- **2D Dashboard**: `http://localhost:5000/ui` (requires authentication)

3. Endpoints (base `/api`):

**Authentication:**
- POST `/api/register` (JSON `{ "username": "...", "email": "...", "password": "..." }`)
- POST `/api/login` (JSON `{ "username": "...", "password": "..." }`)
- GET `/api/profile` (requires Authorization header)
- GET `/api/activity` (requires Authorization header)

**Analysis:**
- POST `/api/upload-transactions` (multipart form-data with `file` CSV)
- POST `/api/upload-url-file` (multipart form-data with `file` CSV)
- POST `/api/check-url` (JSON `{ "url": "https://..." }`)
- POST `/api/chat` (JSON `{ "message": "..." }`)
- GET `/api/quantum-dashboard/<run_id>` (Get quantum optimization dashboard)
- GET `/api/quantum-animation/<run_id>` (Get quantum circuit animation)

Graph HTMLs are saved to `static/graphs/`.
Quantum visualizations are saved to `static/quantum_viz/`.

Optional env vars: `OPENAI_API_KEY`, `JWT_SECRET`.

### Quantum Visualization Features

The system includes dynamic quantum optimization visualization:

- **Circuit Diagrams**: Interactive quantum circuit representations
- **Optimization Progress**: Real-time cost function tracking with Plotly
- **Quantum State Visualization**: City plots and Pauli vector representations
- **Dynamic Dashboard**: Auto-refreshing dashboard with all visualizations
- **Circuit Animation**: Step-by-step circuit execution animation

### Authentication System

The system includes a complete user authentication system:

- **User Registration**: Create new accounts with username, email, and password
- **Secure Login**: JWT-based authentication with bcrypt password hashing
- **Session Management**: Automatic token validation and session tracking
- **User Profiles**: View and manage user information
- **Activity Logging**: Track user actions for audit purposes
- **Role-based Access**: Support for different user roles (user, admin)

### 2D Dashboard Interface

The system includes a modern 2D dashboard interface built with Chart.js, Plotly, and D3.js:

- **Interactive Charts**: Real-time fraud detection and network visualizations
- **Dashboard Grid**: Multiple chart cards for different data views
- **Drag & Drop**: Easy file upload with drag-and-drop support
- **Real-time Updates**: Chart updates based on analysis results
- **Responsive Design**: Works on desktop and mobile devices
- **Sample Data**: Built-in sample data for testing
- **Authentication Integration**: Secure access with login/logout functionality

### Testing the Connection

To verify that the frontend and backend are properly connected:

```bash
# Test all endpoints and functionality
python test_connection.py
```

This will test:
- Backend health check
- UI endpoint accessibility
- Transaction upload and processing
- URL upload and phishing detection
- Chat functionality
- Quantum dashboard access

### Tests

```bash
pytest -q
```


