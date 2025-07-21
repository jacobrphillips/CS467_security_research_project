<p align="center">
  <img src="./app/static/img/fauxbank-logo-2.png" alt="logo" width="400" />
</p>

# CS467 Web Security Research Project

This project explores common web application vulnerabilities using a deliberately insecure Flask-based web app known as FauxBank. Each team member will research, implement, exploit, and patch specific OWASP Top 10 vulnerabilities in both insecure and secured versions of the application.

# Disclaimer

This project is for research purposes only and contains vulnerable code - Oregon State University CS 467

## Objectives

- Simulate real-world attack vectors
- Practice secure coding and patching
- Apply security testing and automation
- Document findings and mitigations

## Technologies

### Web App
- ![Flask Badge](https://img.shields.io/badge/Flask-3BABC3?logo=flask&logoColor=fff&style=for-the-badge)
- ![Python Badge](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=fff&style=for-the-badge)
- ![JavaScript Badge](https://img.shields.io/badge/JavaScript-F7DF1E?logo=javascript&logoColor=000&style=for-the-badge)
- ![HTML5 Badge](https://img.shields.io/badge/HTML5-E34F26?logo=html5&logoColor=fff&style=for-the-badge)
- ![CSS Badge](https://img.shields.io/badge/CSS-639?logo=css&logoColor=fff&style=for-the-badge)
- ![PostgreSQL Badge](https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=fff&style=for-the-badge)
- ![Docker Badge](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=fff&style=for-the-badge)

### Pentesting Tools
- ![Kali Linux Badge](https://img.shields.io/badge/Kali%20Linux-557C94?logo=kalilinux&logoColor=fff&style=for-the-badge)

### Project Management
- ![GitHub Actions Badge](https://img.shields.io/badge/GitHub%20Actions-2088FF?logo=githubactions&logoColor=fff&style=for-the-badge)
- Microsoft Teams (team communication)

## Folder Structure

- `/app` – Flask app including routes, templates, static files, and helper scripts
- `/database` – PostgreSQL schema, ER diagrams, and seed data  
- `/tests` – Unit tests and security test scripts  
- `/docs` – Planning notes, research writeups, screenshots  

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

## Workflow

- All changes must be submitted via Pull Request
- Each PR requires review by at least one team member
- Weekly scrum meetings: Mondays @ 5 PM PST via Microsoft Teams

## Team

- Rufty, Adams, Phillips, Le  
