Установка:
pip install flask, Flask-SQLAlchemy

Запуск:
python app.py

Примеры:

curl -X POST http://localhost:5000/reviews \
  -H "Content-Type: application/json" \
  -d '{"text": "Люблю, когда всё работает!"}'

curl http://localhost:5000/reviews?sentiment=positive
