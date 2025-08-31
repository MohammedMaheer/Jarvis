import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from flask import Flask, request, jsonify
from flask_cors import CORS
from perplexity_ai import PerplexityAI
from face_recognition_module import recognize_user, face_recognition_system
from helpers import weather, joke, cpu
from personalization import UserPersonalization
from news import getNewsUrl, speak_news

app = Flask(__name__)
CORS(app)
perplexity = PerplexityAI()
personalization = UserPersonalization()

@app.route('/api/query', methods=['POST'])
def query():
    data = request.json
    query = data.get('query', '')
    user = personalization.get_profile().get('name', 'User')
    response = perplexity.query(query)
    return jsonify({
        'response': response,
        'user': user
    })

@app.route('/api/command', methods=['POST'])
def command():
    data = request.json
    cmd = data.get('command', '')
    user = personalization.get_profile().get('name', 'User')
    if cmd == 'weather':
        return jsonify({'response': weather(), 'user': user})
    elif cmd == 'news':
        return jsonify({'response': getNewsUrl(), 'user': user})
    elif cmd == 'youtube':
        return jsonify({'response': 'YouTube feature coming soon!', 'user': user})
    elif cmd == 'system':
        return jsonify({'response': cpu(), 'user': user})
    elif cmd == 'ai':
        return jsonify({'response': perplexity.query('Hello JARVIS!'), 'user': user})
    else:
        return jsonify({'response': 'Unknown command.', 'user': user})

@app.route('/api/unknown-faces', methods=['GET'])
def unknown_faces():
    # Return unknown faces for UI display
    return jsonify({'unknown_faces': face_recognition_system.unknown_faces})

@app.route('/api/face-auth', methods=['POST'])
def face_auth():
    result = recognize_user()
    # After authentication, return unknown faces as well
    unknowns = face_recognition_system.unknown_faces
    return jsonify({'user': result, 'unknown_faces': unknowns})

if __name__ == '__main__':
    app.run(port=5000, debug=True)
