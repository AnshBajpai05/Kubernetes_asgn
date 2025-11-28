FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
# Copy both app_v1 and app_v2 into image; we'll set workdir at runtime by choosing which app to run
COPY . .
# default command: run app.py in current working dir (we will set image entrypoint per build context)
CMD ["python", "app.py"]
