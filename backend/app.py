from flask import Flask, jsonify, request
from flask_cors import CORS
from extensions import db
from models import User, Project
from pipeline import run_pipeline
from config import Config
import bcrypt
import os

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
CORS(app)

# Valider la configuration au démarrage
Config.validate()


@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'ok', 'message': 'Deployment Platformer API is running'})


@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    if User.query.filter_by(username=data['email']).first():
        return jsonify({'error': 'User already exists'}), 400
    
    hashed_pw = bcrypt.hashpw(data['password'].encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    new_user = User(username=data['email'], password_hash=hashed_pw)
    db.session.add(new_user)
    db.session.commit()
    return jsonify({'message': 'User created successfully'}), 201


@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    user = User.query.filter_by(username=data['email']).first()
    if user and bcrypt.checkpw(data['password'].encode('utf-8'), user.password_hash.encode('utf-8')):
        return jsonify({'message': 'Login successful', 'user_id': user.id})
    return jsonify({'error': 'Invalid credentials'}), 401


@app.route('/api/projects', methods=['GET'])
def get_projects():
    user_id = request.args.get('user_id', 1)
    projects = Project.query.filter_by(user_id=user_id).all()
    return jsonify([{
        'id': p.id,
        'name': p.name,
        'github_url': p.github_url,
        'status': p.deploy_status,
        'url': p.deploy_url
    } for p in projects])


@app.route('/api/projects', methods=['POST'])
def add_project():
    data = request.json
    user_id = data.get('user_id', 1)
    
    new_project = Project(name=data['name'], github_url=data['github_url'], user_id=user_id)
    db.session.add(new_project)
    db.session.commit()
    
    success, msg, deploy_url = run_pipeline(new_project.github_url, new_project.id, new_project.name)
    
    new_project.deploy_status = 'Deployed' if success else 'Failed'
    new_project.deploy_url = deploy_url
    db.session.commit()
    
    return jsonify({
        'message': msg, 
        'project': {'id': new_project.id, 'status': new_project.deploy_status, 'url': new_project.deploy_url}
    }), 201 if success else 400


@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.json
    user_input = data.get('message', '')
    from chatbot import get_bot_response
    response = get_bot_response(user_input)
    return jsonify({'response': response})


@app.route('/')
def home():
    return jsonify({'message': 'Welcome to the Python Deployment Platform API'})


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    # Hugging Face Spaces requires host=0.0.0.0 and port=7860
    app.run(host="0.0.0.0", port=7860)