FROM python:3.11-slim

WORKDIR /app

# Install dependencies
RUN pip install --no-cache-dir flask requests

# Copy wakey application
COPY wakey.py .
COPY templates/ templates/

# Expose Flask port
EXPOSE 5000

# Run the application
CMD ["python", "-u", "wakey.py"]
