"""
Mentor Mode API endpoints
"""
from flask import Blueprint, request, jsonify
from backend.services.mentor_service import MentorService
from backend.database import get_db
from functools import wraps

mentor_bp = Blueprint('mentor', __name__)
mentor_service = MentorService(get_db())


def require_auth(f):
    """Authentication decorator"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({'error': 'Missing or invalid authorization header'}), 401
        
        # Extract user_id from token (simplified - in production, validate JWT)
        token = auth_header.split(' ')[1]
        # For now, we'll get user_id from request body or query params
        # In production, decode JWT to get user_id
        return f(*args, **kwargs)
    return decorated_function


@mentor_bp.route('/start-session', methods=['POST'])
@require_auth
def start_session():
    """
    Start a new mentor session
    
    Request body:
    {
        "user_id": "string",
        "problem": "string",
        "context": "string (optional)"
    }
    
    Response:
    {
        "session_id": "string",
        "first_step": {
            "order": 0,
            "instruction": "string",
            "hint": "string"
        }
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'user_id' not in data or 'problem' not in data:
            return jsonify({'error': 'user_id and problem are required'}), 400
        
        user_id = data['user_id']
        problem = data['problem']
        context = data.get('context', '')
        
        session = mentor_service.start_session(user_id, problem, context)
        
        if not session:
            return jsonify({'error': 'Failed to create mentor session'}), 500
        
        # Get the first step
        first_step = None
        if session.get('steps') and len(session['steps']) > 0:
            step = session['steps'][0]
            first_step = {
                'order': step.get('order', 0),
                'instruction': step.get('instruction', ''),
                'hint': step.get('hint', '')
            }
        
        return jsonify({
            'session_id': session['id'],
            'first_step': first_step
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@mentor_bp.route('/next-step', methods=['POST'])
@require_auth
def next_step():
    """
    Get the next step in a mentor session
    
    Request body:
    {
        "session_id": "string",
        "user_response": "string"
    }
    
    Response:
    {
        "step": {
            "order": int,
            "instruction": "string",
            "hint": "string"
        },
        "completed": boolean
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'session_id' not in data or 'user_response' not in data:
            return jsonify({'error': 'session_id and user_response are required'}), 400
        
        session_id = data['session_id']
        user_response = data['user_response']
        
        result = mentor_service.next_step(session_id, user_response)
        
        if not result:
            return jsonify({'error': 'Session not found or invalid'}), 404
        
        response_data = {
            'completed': result.get('completed', False)
        }
        
        if result.get('step'):
            step = result['step']
            response_data['step'] = {
                'order': step.get('order', 0),
                'instruction': step.get('instruction', ''),
                'hint': step.get('hint', '')
            }
        
        if result.get('summary'):
            response_data['summary'] = result['summary']
        
        return jsonify(response_data), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@mentor_bp.route('/validate-answer', methods=['POST'])
@require_auth
def validate_answer():
    """
    Validate a user's answer for the current step
    
    Request body:
    {
        "session_id": "string",
        "answer": "string"
    }
    
    Response:
    {
        "is_correct": boolean,
        "feedback": "string",
        "hint": "string (if incorrect)"
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'session_id' not in data or 'answer' not in data:
            return jsonify({'error': 'session_id and answer are required'}), 400
        
        session_id = data['session_id']
        answer = data['answer']
        
        result = mentor_service.validate_answer(session_id, answer)
        
        if not result:
            return jsonify({'error': 'Session not found or no active step'}), 404
        
        response_data = {
            'is_correct': result.get('is_correct', False),
            'feedback': result.get('feedback', '')
        }
        
        if result.get('hint'):
            response_data['hint'] = result['hint']
        
        return jsonify(response_data), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@mentor_bp.route('/session/<session_id>', methods=['GET'])
@require_auth
def get_session(session_id):
    """
    Get mentor session details
    
    Response:
    {
        "id": "string",
        "user_id": "string",
        "problem": "string",
        "current_step": int,
        "completed": boolean,
        "steps": [...]
    }
    """
    try:
        session = mentor_service.get_session(session_id)
        
        if not session:
            return jsonify({'error': 'Session not found'}), 404
        
        return jsonify(session), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
