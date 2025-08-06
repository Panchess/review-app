from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///reviews.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class Reviews(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    text = db.Column(db.Text, nullable=False)
    sentiment = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.Text, nullable=False)

    def to_dict(self):
        return {
            'id': self.id,
            'text': self.text,
            'sentiment': self.sentiment,
            'created_at': self.created_at,
        }

def determine_sentiment(text):
    POSITIVE_WORDS = {'хорош', 'люблю'}
    NEGATIVE_WORDS = {'плохо', 'ненавиж'}

    text_lower = text.lower()

    if any(word in text_lower for word in POSITIVE_WORDS):
        return 'positive'
    if any(word in text_lower for word in NEGATIVE_WORDS):
        return 'negative'
    return 'neutral'

@app.route('/reviews', methods=['POST'])
def create_review():
    data = request.get_json()
    review_text = data.get('text')

    if not review_text:
        return jsonify({'error': 'Текст отзыва обязателен'}), 400

    sentiment = determine_sentiment(review_text)
    created_at = datetime.utcnow().isoformat()

    new_review = Reviews(
        text=review_text,
        sentiment=sentiment,
        created_at=created_at,
    )
    try:
        db.session.add(new_review)
        db.session.commit()
        db.session.refresh(new_review)
    except Exception as e:
        db.session.rollback()
        app.logger.error(f"Ошибка при сохранении данных: {str(e)}")
        return jsonify({'error': 'Не удалось сохранить отзыв'}), 500
    finally:
        db.session.close()

    return jsonify(new_review.to_dict()), 200

@app.route('/reviews', methods=['GET'])
def get_reviews():
    sentiment = request.args.get('sentiment')

    query = Reviews.query
    if sentiment:
        query = query.filter_by(sentiment=sentiment)
    reviews = query.all()

    return jsonify([review.to_dict() for review in reviews])


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run()
