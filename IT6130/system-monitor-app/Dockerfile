FROM python:3.11-slim
WORKDIR /system_monitor_app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY system_monitor_app.py .
CMD ["python", "system_monitor_app.py"]
