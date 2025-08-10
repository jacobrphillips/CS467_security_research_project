# CS467_security_research_project
Capstone project exploring OWASP Top 10 web vulnerabilities via Flask + PostgreSQL

# Website Security Research Project

This project explores common web application vulnerabilities using a deliberately insecure Flask-based web app. Each team member will research, implement, exploit, and patch specific OWASP Top 10 vulnerabilities in both insecure and secured versions of the application.

## Objectives

- Simulate real-world attack vectors
- Practice secure coding and patching
- Apply security testing and automation
- Document findings and mitigations

## Technologies

- Python (Flask)
- PostgreSQL
- GitHub Projects & GitHub Actions
- Microsoft Teams (team communication)

## Folder Structure

- `/frontend` – HTML templates and CSS for the Flask app  
- `/backend` – Flask application routes, logic, and helper scripts  
- `/database` – PostgreSQL schema, ER diagrams, and seed data  
- `/tests` – Unit tests and security test scripts  
- `/docs` – Planning notes, research writeups, screenshots  

<<<<<<< Updated upstream
=======
## Prerequisites 
- Ensure that you have Docker Desktop installed on your local device

## How to Run
- After cloning the repository onto your device, ensure that Docker Desktop is turned on
- Open the project in your IDE of choice
- From the terminal, run the following command:
```bash
docker-compose up --build --watch
```
- Once the containers are running, open your browser of choice and navigate to:
```
http://localhost:5000
```
- To stop the application, press Ctrl+C in the terminal and then run:
```bash
docker-compose down -v
```

## Local HTTPS via NGINX (Docker)

This app terminates TLS at NGINX and proxies to Flask on port 5000 inside the Docker network.

**One-time setup (local dev):**
1. Create certs:
```bash
  mkdir -p certs
  openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
    -keyout certs/server.key -out certs/server.crt
```

2. Ensure certs aren’t committed:
```bash
certs/
certs/*.key
certs/*.crt
```
(These entries are already in .gitignore.)

Run: 
```bash
docker compose up --build
```

Visit https://127.0.0.1 and accept the self-signed cert warning. HTTP is intentionally refused.

How it works:
- nginx listens on 443, serves server.crt/server.key, and proxy_passes to http://web:5000.
- web (Flask) is only expose: 5000—no host port.
- Forwarded headers: X-Forwarded-For, X-Forwarded-Proto, etc.

Troubleshooting:
- Check containers: docker compose ps
- NGINX logs: docker compose logs -f nginx
- Validate config: docker exec -it cs467-nginx nginx -t

>>>>>>> Stashed changes
## Workflow

- All changes must be submitted via Pull Request
- Each PR requires review by at least one team member
- Weekly scrum meetings: Mondays @ 5 PM PST via Microsoft Teams

## Team

- Rufty, Adams, Phillips, Le  
