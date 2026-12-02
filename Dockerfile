FROM python:3.12.16

# Whether debugging mode is enabled. Default is set to False
ENV DEBUG=False


# Installation of the app.
WORKDIR /app
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
COPY . /app


# Run the application when the container starts
# This command specifies the default command to execute when the container is launched
# It runs the Python script named "app.py", which is the main entry point for the application
CMD ["python", "src/app.py"]
HEALTHCHECK --interval=10s --timeout=3s \
    CMD curl -f http://localhost:8000/ping || exit 1
