from flask import Flask, request, jsonify, abort
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from datetime import datetime

# Initialize app and db
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///app.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)
migrate = Migrate(app, db)

# Define Message model
class Message(db.Model):
    __tablename__ = 'messages'

    id = db.Column(db.Integer, primary_key=True)
    body = db.Column(db.String, nullable=False)
    username = db.Column(db.String, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

# Create a message
@app.route('/messages', methods=['POST'])
def create_message():
    data = request.get_json()

    if not data or 'body' not in data or 'username' not in data:
        abort(400, description="Bad Request: 'body' and 'username' are required.")

    message = Message(
        body=data['body'],
        username=data['username']
    )

    db.session.add(message)
    db.session.commit()

    return jsonify({
        'id': message.id,
        'body': message.body,
        'username': message.username,
        'created_at': message.created_at,
        'updated_at': message.updated_at
    }), 201

# Read a message
@app.route('/messages/<int:id>', methods=['GET'])
def get_message(id):
    message = db.session.get(Message, id)

    if message is None:
        abort(404, description=f"Message with id {id} not found.")

    return jsonify({
        'id': message.id,
        'body': message.body,
        'username': message.username,
        'created_at': message.created_at,
        'updated_at': message.updated_at
    })

# Update a message
@app.route('/messages/<int:id>', methods=['PUT'])
def update_message(id):
    data = request.get_json()
    message = db.session.get(Message, id)

    if message is None:
        abort(404, description=f"Message with id {id} not found.")

    if 'body' in data:
        message.body = data['body']
    if 'username' in data:
        message.username = data['username']

    db.session.commit()

    return jsonify({
        'id': message.id,
        'body': message.body,
        'username': message.username,
        'created_at': message.created_at,
        'updated_at': message.updated_at
    })

# Delete a message
@app.route('/messages/<int:id>', methods=['DELETE'])
def delete_message(id):
    message = db.session.get(Message, id)

    if message is None:
        abort(404, description=f"Message with id {id} not found.")

    db.session.delete(message)
    db.session.commit()

    return '', 204  # No content for successful deletion

# Error handling
@app.errorhandler(400)
def bad_request(error):
    return jsonify({'error': 'Bad Request', 'message': error.description}), 400

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not Found', 'message': error.description}), 404

if __name__ == '__main__':
    app.run(debug=True)
