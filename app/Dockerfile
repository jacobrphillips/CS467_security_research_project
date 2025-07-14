# Citation for the following web service configuration:
# Date: 14th July 2025
# Adapted from: Copilot Chat suggestion
# Source URL: \docs\Copilot-Chat-1.pdf

FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV FLASK_APP=app.py
ENV FLASK_RUN_HOST=0.0.0.0

CMD ["flask", "run"]