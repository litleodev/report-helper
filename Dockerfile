# Use the lightweight python:3.11-alpine base image
FROM python:3.11-alpine

# Update the repository and install LibreOffice along with basic fonts.
RUN apk update && \
    apk add --no-cache \
    libreoffice \
    fontconfig

# Set the working directory in the container
WORKDIR /app

# Install the Redis Python client
RUN pip install --no-cache-dir redis

# Copy ALL files and folders from the current directory to the container
# This will include app.py AND the handlers/ folder
COPY . .

# Run the application
CMD ["python", "-u", "app.py"]