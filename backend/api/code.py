"""
Code Analysis API endpoints.
"""
from flask import Blueprint, request, jsonify
from backend.services.code_analysis_engine import CodeAnalysisEngine
from backend.models.code_snippet import CodeSnippet, ProgrammingLanguage
from backend.database import get_database
from backend.api.auth import jwt_required
import time
import uuid

code_bp = Blueprint('code', __name__)
db = get_database()
code_engine = CodeAnalysisEngine(db)


@code_bp.route('/analyze', methods=['POST'])
@jwt_required
def analyze_code():
    """
    Analyze code for errors and improvements.
    
    Request body:
        {
            "code": "def hello():\n    print('Hello')",
            "language": "python"
        }
    
    Returns:
        200: Analysis completed successfully
        400: Invalid request
        401: Unauthorized
    """
    try:
        data = request.get_json()
        
        if not data or not data.get('code') or not data.get('language'):
            return jsonify({
                'error': {
                    'code': 'MISSING_FIELDS',
                    'message': 'Code and language are required',
                    'timestamp': time.time()
                }
            }), 400
        
        code = data['code']
        language_str = data['language'].lower()
        user_id = request.user['user_id']
        
        # Validate language
        try:
            language = ProgrammingLanguage(language_str)
        except ValueError:
            return jsonify({
                'error': {
                    'code': 'INVALID_LANGUAGE',
                    'message': f'Unsupported language: {language_str}',
                    'timestamp': time.time()
                }
            }), 400
        
        # Analyze code
        analysis_result = code_engine.analyze_code(code, language, user_id)
        
        return jsonify({
            'message': 'Code analyzed successfully',
            'data': analysis_result
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'ANALYSIS_FAILED',
                'message': f'Failed to analyze code: {str(e)}',
                'timestamp': time.time()
            }
        }), 500


@code_bp.route('/debug', methods=['POST'])
@jwt_required
def debug_code():
    """
    Debug code with an error message.
    
    Request body:
        {
            "code": "def hello():\nprint('Hello')",
            "error_message": "IndentationError: expected an indented block",
            "language": "python"
        }
    
    Returns:
        200: Debug analysis completed
        400: Invalid request
        401: Unauthorized
    """
    try:
        data = request.get_json()
        
        if not data or not data.get('code') or not data.get('error_message') or not data.get('language'):
            return jsonify({
                'error': {
                    'code': 'MISSING_FIELDS',
                    'message': 'Code, error_message, and language are required',
                    'timestamp': time.time()
                }
            }), 400
        
        code = data['code']
        error_message = data['error_message']
        language_str = data['language'].lower()
        user_id = request.user['user_id']
        
        # Validate language
        try:
            language = ProgrammingLanguage(language_str)
        except ValueError:
            return jsonify({
                'error': {
                    'code': 'INVALID_LANGUAGE',
                    'message': f'Unsupported language: {language_str}',
                    'timestamp': time.time()
                }
            }), 400
        
        # Debug code
        debug_result = code_engine.debug_code(code, error_message, language, user_id)
        
        return jsonify({
            'message': 'Debug analysis completed',
            'data': debug_result
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'DEBUG_FAILED',
                'message': f'Failed to debug code: {str(e)}',
                'timestamp': time.time()
            }
        }), 500


@code_bp.route('/save-snippet', methods=['POST'])
@jwt_required
def save_snippet():
    """
    Save a code snippet.
    
    Request body:
        {
            "code": "def hello():\n    print('Hello')",
            "language": "python",
            "title": "Hello World Function",
            "description": "A simple hello world function",
            "tags": ["python", "beginner"],
            "notes": "My first function"
        }
    
    Returns:
        201: Snippet saved successfully
        400: Invalid request
        401: Unauthorized
    """
    try:
        data = request.get_json()
        
        if not data or not data.get('code') or not data.get('language') or not data.get('title'):
            return jsonify({
                'error': {
                    'code': 'MISSING_FIELDS',
                    'message': 'Code, language, and title are required',
                    'timestamp': time.time()
                }
            }), 400
        
        user_id = request.user['user_id']
        language_str = data['language'].lower()
        
        # Validate language
        try:
            language = ProgrammingLanguage(language_str)
        except ValueError:
            return jsonify({
                'error': {
                    'code': 'INVALID_LANGUAGE',
                    'message': f'Unsupported language: {language_str}',
                    'timestamp': time.time()
                }
            }), 400
        
        # Create snippet
        snippet = CodeSnippet(
            id=str(uuid.uuid4()),
            user_id=user_id,
            code=data['code'],
            language=language,
            title=data['title'],
            description=data.get('description'),
            tags=data.get('tags', []),
            associated_concept=data.get('associated_concept'),
            notes=data.get('notes')
        )
        
        # Save to database
        db.code_snippets.insert_one(snippet.to_dict())
        
        return jsonify({
            'message': 'Snippet saved successfully',
            'data': snippet.to_dict()
        }), 201
        
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'SAVE_FAILED',
                'message': f'Failed to save snippet: {str(e)}',
                'timestamp': time.time()
            }
        }), 500


@code_bp.route('/snippets', methods=['GET'])
@jwt_required
def get_snippets():
    """
    Get user's code snippets.
    
    Query parameters:
        language: Filter by language
        tag: Filter by tag
        search: Search in title/description
        limit: Maximum results (default: 20)
    
    Returns:
        200: Snippets retrieved successfully
        401: Unauthorized
    """
    try:
        user_id = request.user['user_id']
        language = request.args.get('language')
        tag = request.args.get('tag')
        search = request.args.get('search')
        limit = int(request.args.get('limit', 20))
        
        # Build query
        query = {'user_id': user_id}
        
        if language:
            query['language'] = language.lower()
        
        if tag:
            query['tags'] = tag
        
        if search:
            query['$or'] = [
                {'title': {'$regex': search, '$options': 'i'}},
                {'description': {'$regex': search, '$options': 'i'}}
            ]
        
        # Get snippets
        snippets = list(db.code_snippets.find(query).limit(limit).sort('created_at', -1))
        
        # Remove MongoDB _id
        for snippet in snippets:
            snippet.pop('_id', None)
        
        return jsonify({
            'message': 'Snippets retrieved successfully',
            'data': {
                'snippets': snippets,
                'count': len(snippets)
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'RETRIEVAL_FAILED',
                'message': f'Failed to retrieve snippets: {str(e)}',
                'timestamp': time.time()
            }
        }), 500


@code_bp.route('/snippets/<snippet_id>', methods=['GET'])
@jwt_required
def get_snippet(snippet_id):
    """
    Get a specific code snippet.
    
    Path parameters:
        snippet_id: Snippet ID
    
    Returns:
        200: Snippet retrieved successfully
        404: Snippet not found
        401: Unauthorized
    """
    try:
        user_id = request.user['user_id']
        
        # Get snippet
        snippet = db.code_snippets.find_one({'id': snippet_id, 'user_id': user_id})
        
        if not snippet:
            return jsonify({
                'error': {
                    'code': 'SNIPPET_NOT_FOUND',
                    'message': 'Snippet not found',
                    'timestamp': time.time()
                }
            }), 404
        
        snippet.pop('_id', None)
        
        return jsonify({
            'message': 'Snippet retrieved successfully',
            'data': snippet
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'RETRIEVAL_FAILED',
                'message': f'Failed to retrieve snippet: {str(e)}',
                'timestamp': time.time()
            }
        }), 500


@code_bp.route('/snippets/<snippet_id>', methods=['PUT'])
@jwt_required
def update_snippet(snippet_id):
    """
    Update a code snippet.
    
    Path parameters:
        snippet_id: Snippet ID
    
    Request body:
        {
            "code": "updated code",
            "title": "updated title",
            "tags": ["tag1", "tag2"],
            "notes": "updated notes"
        }
    
    Returns:
        200: Snippet updated successfully
        404: Snippet not found
        401: Unauthorized
    """
    try:
        user_id = request.user['user_id']
        data = request.get_json()
        
        if not data:
            return jsonify({
                'error': {
                    'code': 'INVALID_REQUEST',
                    'message': 'Request body is required',
                    'timestamp': time.time()
                }
            }), 400
        
        # Check if snippet exists
        snippet = db.code_snippets.find_one({'id': snippet_id, 'user_id': user_id})
        
        if not snippet:
            return jsonify({
                'error': {
                    'code': 'SNIPPET_NOT_FOUND',
                    'message': 'Snippet not found',
                    'timestamp': time.time()
                }
            }), 404
        
        # Update fields
        update_data = {}
        if 'code' in data:
            update_data['code'] = data['code']
        if 'title' in data:
            update_data['title'] = data['title']
        if 'description' in data:
            update_data['description'] = data['description']
        if 'tags' in data:
            update_data['tags'] = data['tags']
        if 'notes' in data:
            update_data['notes'] = data['notes']
        
        update_data['last_modified'] = time.time()
        
        # Update in database
        db.code_snippets.update_one(
            {'id': snippet_id, 'user_id': user_id},
            {'$set': update_data}
        )
        
        return jsonify({
            'message': 'Snippet updated successfully'
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'UPDATE_FAILED',
                'message': f'Failed to update snippet: {str(e)}',
                'timestamp': time.time()
            }
        }), 500


@code_bp.route('/snippets/<snippet_id>', methods=['DELETE'])
@jwt_required
def delete_snippet(snippet_id):
    """
    Delete a code snippet.
    
    Path parameters:
        snippet_id: Snippet ID
    
    Returns:
        200: Snippet deleted successfully
        404: Snippet not found
        401: Unauthorized
    """
    try:
        user_id = request.user['user_id']
        
        # Delete snippet
        result = db.code_snippets.delete_one({'id': snippet_id, 'user_id': user_id})
        
        if result.deleted_count == 0:
            return jsonify({
                'error': {
                    'code': 'SNIPPET_NOT_FOUND',
                    'message': 'Snippet not found',
                    'timestamp': time.time()
                }
            }), 404
        
        return jsonify({
            'message': 'Snippet deleted successfully'
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'DELETE_FAILED',
                'message': f'Failed to delete snippet: {str(e)}',
                'timestamp': time.time()
            }
        }), 500
