FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install jinja2
VOLUME ["/app/storage"]
EXPOSE 3000
CMD ["python", "main.py"]
