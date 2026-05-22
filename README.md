# 🔧 Jenkins Pipeline Dashboard

A lightweight **Jenkins Pipeline Explorer Dashboard** built with Flask, React, and the Jenkins REST API. Browse pipelines, detect SCM configurations, and explore folder structures — all from a clean web UI.

---

## ✨ Features

### 📁 Pipeline Explorer
Recursively navigate Jenkins folders just like the Jenkins UI:

```
📁 dev
    📄 lalal

📄 first-pipeline
📄 mren-app-pipeline
```

Supports unlimited nesting:
```
folder → folder → folder → pipeline
```

### 📊 Summary Dashboard
View all pipelines in a single table:

| Pipeline Name | Pipeline Type | Repository | Branch |
|---------------|---------------|------------|--------|
| my-app        | SCM           | https://github.com/example/repo.git | `*/main` |
| build-job     | Embedded      | —          | —      |

### 🔍 SCM Pipeline Detection
Automatically detects and distinguishes:
- **Embedded Pipelines** — Jenkinsfile stored directly in Jenkins
- **SCM Pipelines** — Jenkinsfile pulled from a source control repository

---

## 🗂 Project Structure

```
jenkins-dashboard/
│
├── backend/
│   ├── app.py              # Flask API server + Jenkins credentials
│   └── jenkins_service.py  # Jenkins REST API integration
│
├── frontend/               # React UI
│
└── README.md
```

---

## ⚙️ Backend Setup

### 1. Navigate to the backend folder

```bash
cd backend
```

### 2. Install Python dependencies

```bash
sudo apt install python3-flask-cors python3-requests python3-urllib3
```

### 3. Configure Jenkins credentials

Open `backend/app.py` and update the following:

```python
JENKINS_URL      = "http://localhost:8080"
JENKINS_USERNAME = "your_username"
JENKINS_API_TOKEN = "your_api_token"
```

> ⚠️ **Important:** Use your own Jenkins URL, username, and API token. Never commit credentials to version control.

### 4. How to get your Jenkins API Token

```
Jenkins → Manage Jenkins → Users → Your User → Security → API Token → Generate
```

### 5. Run the backend

```bash
python3 app.py
```

Backend runs at: `http://127.0.0.1:5000`

---

## 🖥 Frontend Setup

### 1. Navigate to the frontend folder

```bash
cd frontend
```

### 2. Install dependencies

```bash
npm install
npm install react-icons
```

### 3. Run the frontend

```bash
npm start
```

Frontend runs at: `http://localhost:3000`

---

## 🧩 Supported Jenkins Structures

```
pipeline
folder/pipeline
folder/folder/pipeline
folder/folder/folder/pipeline
```

Unlimited folder nesting is supported.

---

## 🔐 Security Notes

- This project does **not** require GitHub tokens
- Pipeline data is fetched directly from Jenkins — Jenkins must already have repository access configured
- **Never** push your `JENKINS_API_TOKEN` to GitHub

---

## 🛠 Technologies Used

| Layer    | Technology       |
|----------|------------------|
| Backend  | Python, Flask, Requests |
| Frontend | React, React Icons |

---

## 🚀 Future Improvements

- [ ] Dark mode
- [ ] Pipeline search
- [ ] Build history view
- [ ] Stage visualization
- [ ] Jenkinsfile viewer
- [ ] Pipeline status color indicators
- [ ] Authentication support
- [ ] Docker support

---

## 📄 License

MIT License
