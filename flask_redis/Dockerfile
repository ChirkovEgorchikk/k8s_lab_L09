FROM flask_app-web:latest

WORKDIR /code

COPY app.py .

EXPOSE 5000

CMD ["flask", "run", "--host=0.0.0.0", "--port=5000"]
