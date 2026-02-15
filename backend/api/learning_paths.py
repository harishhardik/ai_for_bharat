"""
Learning Path API endpoints.
"""
from flask import Blueprint, request, jsonify
from backend.services.learning_path_generator import LearningPathGenerator
from backend.models import SkillProfile, SkillLevel
from backend.database import get_database
from backend.api.auth import jwt_required
import time

learning_paths_bp = Blueprint('learning_paths', __name__)
db = get_database()
path_generator = LearningPathGenerator(db)


@learning_paths_bp.route('/generate', methods=['POST'])
@jwt_required
def generate_path():
    """
    Generate a new learning path.
    
    Request body:
        {
            "goal": "Learn Python for Data Science",
            "technology": "python",
            "assessment_responses": {
                "technology": "python",
                "answers": [
                    {"question_id": 1, "correct": true},
                    {"question_id": 2, "correct": false}
                ]
            }
        }
    
    Returns:
        201: Learning path generated successfully
        400: Invalid request
        401: Unauthorized
    """
    try:
        data = request.get_json()
        
        if not data or not data.get('goal'):
            return jsonify({
                'error': {
                    'code': 'MISSING_GOAL',
                    'message': 'Learning goal is required',
                    'timestamp': time.time()
                }
            }), 400
        
        user_id = request.user['user_id']
        goal = data['goal']
        technology = data.get('technology', 'general')
        
        # Assess skill level if assessment provided
        if data.get('assessment_responses'):
            skill_profile = path_generator.assess_skill_level(
                user_id,
                data['assessment_responses']
            )
        else:
            # Default to beginner
            skill_profile = SkillProfile(
                technology=technology,
                skill_level=SkillLevel.BEGINNER
            )
        
        # Generate learning path
        learning_path = path_generator.generate_path(
            user_id=user_id,
            learning_goal=goal,
            skill_profile=skill_profile
        )
        
        return jsonify({
            'message': 'Learning path generated successfully',
            'data': learning_path.to_dict()
        }), 201
        
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'GENERATION_FAILED',
                'message': f'Failed to generate learning path: {str(e)}',
                'timestamp': time.time()
            }
        }), 500


@learning_paths_bp.route('/<user_id>', methods=['GET'])
@jwt_required
def get_user_paths(user_id):
    """
    Get all learning paths for a user.
    
    Path parameters:
        user_id: User ID
    
    Returns:
        200: Learning paths retrieved successfully
        401: Unauthorized
        403: Forbidden (accessing another user's paths)
    """
    try:
        # Check authorization
        if request.user['user_id'] != user_id:
            return jsonify({
                'error': {
                    'code': 'FORBIDDEN',
                    'message': 'Cannot access another user\'s learning paths',
                    'timestamp': time.time()
                }
            }), 403
        
        # Get learning paths
        paths = list(db.learning_paths.find({'user_id': user_id}).sort('created_at', -1))
        
        # Remove MongoDB _id
        for path in paths:
            path.pop('_id', None)
        
        return jsonify({
            'message': 'Learning paths retrieved successfully',
            'data': {
                'paths': paths,
                'count': len(paths)
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'RETRIEVAL_FAILED',
                'message': f'Failed to retrieve learning paths: {str(e)}',
                'timestamp': time.time()
            }
        }), 500


@learning_paths_bp.route('/<path_id>/progress', methods=['PUT'])
@jwt_required
def update_progress(path_id):
    """
    Update progress on a learning path.
    
    Path parameters:
        path_id: Learning path ID
    
    Request body:
        {
            "concept_id": "uuid",
            "status": "completed",
            "performance_score": 85.5,
            "time_spent": 120  // minutes
        }
    
    Returns:
        200: Progress updated successfully
        400: Invalid request
        401: Unauthorized
        404: Path not found
    """
    try:
        data = request.get_json()
        
        if not data or not data.get('concept_id'):
            return jsonify({
                'error': {
                    'code': 'MISSING_CONCEPT_ID',
                    'message': 'Concept ID is required',
                    'timestamp': time.time()
                }
            }), 400
        
        user_id = request.user['user_id']
        concept_id = data['concept_id']
        status = data.get('status', 'in_progress')
        performance_score = data.get('performance_score')
        time_spent = data.get('time_spent', 0)
        
        # Get learning path
        path_data = db.learning_paths.find_one({'id': path_id, 'user_id': user_id})
        
        if not path_data:
            return jsonify({
                'error': {
                    'code': 'PATH_NOT_FOUND',
                    'message': 'Learning path not found',
                    'timestamp': time.time()
                }
            }), 404
        
        # Update concept status
        from backend.models import LearningPath, ConceptStatus
        learning_path = LearningPath.from_dict(path_data)
        
        concept = learning_path.get_concept_by_id(concept_id)
        if concept:
            if status == 'completed':
                concept.complete(performance_score)
            elif status == 'in_progress':
                concept.start()
            elif status == 'skipped':
                concept.skip()
            
            concept.add_time(time_spent)
            
            # Advance if completed
            if status == 'completed':
                learning_path.advance()
        
        # Update in database
        db.learning_paths.update_one(
            {'id': path_id},
            {'$set': learning_path.to_dict()}
        )
        
        return jsonify({
            'message': 'Progress updated successfully',
            'data': learning_path.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'UPDATE_FAILED',
                'message': f'Failed to update progress: {str(e)}',
                'timestamp': time.time()
            }
        }), 500


@learning_paths_bp.route('/<path_id>/next-concept', methods=['GET'])
@jwt_required
def get_next_concept(path_id):
    """
    Get the next concept in the learning path.
    
    Path parameters:
        path_id: Learning path ID
    
    Returns:
        200: Next concept retrieved successfully
        401: Unauthorized
        404: Path not found or no more concepts
    """
    try:
        user_id = request.user['user_id']
        
        # Verify ownership
        path_data = db.learning_paths.find_one({'id': path_id, 'user_id': user_id})
        
        if not path_data:
            return jsonify({
                'error': {
                    'code': 'PATH_NOT_FOUND',
                    'message': 'Learning path not found',
                    'timestamp': time.time()
                }
            }), 404
        
        # Get next concept
        next_concept = path_generator.get_next_concept(path_id)
        
        if not next_concept:
            return jsonify({
                'message': 'No more concepts in path',
                'data': {
                    'completed': True
                }
            }), 200
        
        return jsonify({
            'message': 'Next concept retrieved successfully',
            'data': next_concept
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'RETRIEVAL_FAILED',
                'message': f'Failed to retrieve next concept: {str(e)}',
                'timestamp': time.time()
            }
        }), 500
