# 1. Use Python as the base image (so ML libraries work perfectly)
FROM python:3.9-slim

# 2. Install Node.js and npm onto the Python image
RUN apt-get update && apt-get install -y nodejs npm

# 3. Set the working directory inside the server
WORKDIR /app

# 4. Copy all your files into the container
COPY . .

# 5. Install Python Dependencies
RUN pip install --no-cache-dir -r requirements.txt

# 6. Install Node Dependencies
RUN npm install

# 7. Expose the port the app runs on
EXPOSE 3000

# 8. Command to start the server
CMD ["node", "server.js"]