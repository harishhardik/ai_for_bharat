"""
Progress Tracking API endpoints.
"""
from flask import Blueprint, request, jsonify
from backend.services.progress_tracking_service import ProgressTrackingService
from backend.models import ActivityType, PerformanceMetrics
from backend.database import get_database
from backend.api.auth import jwt_required
from datetime import datetime
import time

progress_bp = Blueprint('progress', __name__)
db = get_database()
progress_service = ProgressTrackingService(db)


@progress_bp.route('/<user_id>', methods=['GET'])
@jwt_required
def get_progress(user_id):
    """
    Get progress summary for a user.
    
    Path parameters:
        user_id: User ID
    
    Returns:
        200: Progress summary retrieved successfully
        401: Unauthorized
        403: Forbidden
    """
    try:
        # Check authorization
        if request.user['user_id'] != user_id:
            return jsonify({
                'error': {
                    'code': 'FORBIDDEN',
                    'message': 'Cannot access another user\'s progress',
                    'timestamp': time.time()
                }
            }), 403
        
        # Get progress summary
        summary = progress_service.get_progress_summary(user_id)
        
        return jsonify({
            'message': 'Progress summary retrieved successfully',
            'data': summary
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'RETRIEVAL_FAILED',
                'message': f'Failed to retrieve progress: {str(e)}',
                'timestamp': time.time()
            }
        }), 500


@progress_bp.route('/record-activity', methods=['POST'])
@jwt_required
def record_activity():
    """
    Record a learning activity.
    
    Request body:
        {
            "activity_type": "concept_learned",
            "concept": "recursion",
            "technology": "python",
            "duration": 30,
            "performance": {
                "score": 85.5,
                "accuracy": 0.9,
                "attempts": 2
            }
        }
    
    Returns:
        201: Activity recorded successfully
        400: Invalid request
        401: Unauthorized
    """
    try:
        data = request.get_json()
        
        if not data or not data.get('activity_type'):
            return jsonify({
                'error': {
                    'code': 'MISSING_ACTIVITY_TYPE',
                    'message': 'Activity type is required',
                    'timestamp': time.time()
                }
            }), 400
        
        user_id = request.user['user_id']
        
        # Parse activity type
        try:
            activity_type = ActivityType(data['activity_type'])
        except ValueError:
            return jsonify({
                'error': {
                    'code': 'INVALID_ACTIVITY_TYPE',
                    'message': f'Invalid activity type: {data["activity_type"]}',
                    'timestamp': time.time()
                }
            }), 400
        
        # Parse performance metrics if provided
        performance = None
        if data.get('performance'):
            perf_data = data['performance']
            performance = PerformanceMetrics(
                accuracy=perf_data.get('accuracy'),
                completion_time=perf_data.get('completion_time'),
                attempts=perf_data.get('attempts', 1),
                hints_used=perf_data.get('hints_used', 0),
                score=perf_data.get('score')
            )
        
        # Record activity
        activity = progress_service.record_activity(
            user_id=user_id,
            activity_type=activity_type,
            concept=data.get('concept'),
            performance=performance,
            duration=data.get('duration'),
            technology=data.get('technology')
        )
        
        return jsonify({
            'message': 'Activity recorded successfully',
            'data': activity.to_dict()
        }), 201
        
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'RECORDING_FAILED',
                'message': f'Failed to record activity: {str(e)}',
                'timestamp': time.time()
            }
        }), 500


@progress_bp.route('/analytics/<user_id>', methods=['GET'])
@jwt_required
def get_analytics(user_id):
    """
    Get detailed analytics for a user.
    
    Path parameters:
        user_id: User ID
    
    Query parameters:
        start_date: Start date (ISO format)
        end_date: End date (ISO format)
    
    Returns:
        200: Analytics retrieved successfully
        401: Unauthorized
        403: Forbidden
    """
    try:
        # Check authorization
        if request.user['user_id'] != user_id:
            return jsonify({
                'error': {
                    'code': 'FORBIDDEN',
                    'message': 'Cannot access another user\'s analytics',
                    'timestamp': time.time()
                }
            }), 403
        
        # Parse time range if provided
        time_range = None
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        if start_date or end_date:
            time_range = {}
            if start_date:
                time_range['start'] = datetime.fromisoformat(start_date)
            if end_date:
                time_range['end'] = datetime.fromisoformat(end_date)
        
        # Get analytics
        analytics = progress_service.get_analytics(user_id, time_range)
        
        return jsonify({
            'message': 'Analytics retrieved successfully',
            'data': analytics
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'ANALYTICS_FAILED',
                'message': f'Failed to retrieve analytics: {str(e)}',
                'timestamp': time.time()
            }
        }), 500


@progress_bp.route('/skill-progression/<user_id>/<technology>', methods=['GET'])
@jwt_required
def get_skill_progression(user_id, technology):
    """
    Get skill progression for a specific technology.
    
    Path parameters:
        user_id: User ID
        technology: Technology name
    
    Returns:
        200: Skill progression retrieved successfully
        401: Unauthorized
        403: Forbidden
    """
    try:
        # Check authorization
        if request.user['user_id'] != user_id:
            return jsonify({
                'error': {
                    'code': 'FORBIDDEN',
                    'message': 'Cannot access another user\'s skill progression',
                    'timestamp': time.time()
                }
            }), 403
        
        # Get skill progression
        progression = progress_service.calculate_skill_progression(user_id, technology)
        
        return jsonify({
            'message': 'Skill progression retrieved successfully',
            'data': progression
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'PROGRESSION_FAILED',
                'message': f'Failed to retrieve skill progression: {str(e)}',
                'timestamp': time.time()
            }
        }), 500
