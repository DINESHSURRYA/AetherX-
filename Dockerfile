# Use the official Python 3.11 image
FROM python:3.11

# Set the working directory
WORKDIR /code

# Copy the requirements file into the container
COPY ./requirements.txt /code/requirements.txt

# Install the dependencies
RUN pip install --no-cache-dir --upgrade -r /code/requirements.txt

# Hugging Face Spaces require running as a non-root user
RUN useradd -m -u 1000 user
USER user

# Set environment variables for the user
ENV HOME=/home/user \
    PATH=/home/user/.local/bin:$PATH

# Change the working directory to the user's home
WORKDIR $HOME/app

# Copy the rest of the application code
COPY --chown=user . $HOME/app

# Hugging Face exposes port 7860 by default!
CMD ["uvicorn", "api_gateway:app", "--host", "0.0.0.0", "--port", "7860"]
