"""
Task Management API endpoints.
"""
from flask import Blueprint, request, jsonify
from backend.services.task_management_service import TaskManagementService
from backend.models import Priority
from backend.database import get_database
from backend.api.auth import jwt_required
from datetime import datetime
import time

tasks_bp = Blueprint('tasks', __name__)
db = get_database()
task_service = TaskManagementService(db)


@tasks_bp.route('', methods=['POST'])
@jwt_required
def create_task():
    """
    Create a new task.
    
    Request body:
        {
            "description": "Complete Python tutorial",
            "due_date": "2024-12-31T23:59:59",
            "priority": "high",
            "associated_concept": "uuid",
            "learning_path_id": "uuid",
            "notes": "Focus on loops",
            "estimated_duration": 120
        }
    
    Returns:
        201: Task created successfully
        400: Invalid request
        401: Unauthorized
    """
    try:
        data = request.get_json()
        
        if not data or not data.get('description') or not data.get('due_date') or not data.get('priority'):
            return jsonify({
                'error': {
                    'code': 'MISSING_FIELDS',
                    'message': 'Description, due_date, and priority are required',
                    'timestamp': time.time()
                }
            }), 400
        
        user_id = request.user['user_id']
        
        # Parse due date
        try:
            due_date = datetime.fromisoformat(data['due_date'])
        except ValueError:
            return jsonify({
                'error': {
                    'code': 'INVALID_DATE',
                    'message': 'Invalid due_date format. Use ISO format',
                    'timestamp': time.time()
                }
            }), 400
        
        # Parse priority
        try:
            priority = Priority(data['priority'])
        except ValueError:
            return jsonify({
                'error': {
                    'code': 'INVALID_PRIORITY',
                    'message': f'Invalid priority: {data["priority"]}',
                    'timestamp': time.time()
                }
            }), 400
        
        # Create task
        task = task_service.create_task(
            user_id=user_id,
            description=data['description'],
            due_date=due_date,
            priority=priority,
            associated_concept=data.get('associated_concept'),
            learning_path_id=data.get('learning_path_id'),
            notes=data.get('notes'),
            estimated_duration=data.get('estimated_duration')
        )
        
        return jsonify({
            'message': 'Task created successfully',
            'data': task.to_dict()
        }), 201
        
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'CREATION_FAILED',
                'message': f'Failed to create task: {str(e)}',
                'timestamp': time.time()
            }
        }), 500


@tasks_bp.route('/<user_id>', methods=['GET'])
@jwt_required
def get_tasks(user_id):
    """
    Get tasks for a user.
    
    Path parameters:
        user_id: User ID
    
    Query parameters:
        status: Filter by status
        priority: Filter by priority
        learning_path_id: Filter by learning path
        overdue: Filter overdue tasks (true/false)
        sort_by: Sort by (priority, due_date, created_at)
    
    Returns:
        200: Tasks retrieved successfully
        401: Unauthorized
        403: Forbidden
    """
    try:
        # Check authorization
        if request.user['user_id'] != user_id:
            return jsonify({
                'error': {
                    'code': 'FORBIDDEN',
                    'message': 'Cannot access another user\'s tasks',
                    'timestamp': time.time()
                }
            }), 403
        
        # Build filter criteria
        filter_criteria = {}
        
        if request.args.get('status'):
            filter_criteria['status'] = request.args.get('status')
        
        if request.args.get('priority'):
            filter_criteria['priority'] = request.args.get('priority')
        
        if request.args.get('learning_path_id'):
            filter_criteria['learning_path_id'] = request.args.get('learning_path_id')
        
        if request.args.get('overdue'):
            filter_criteria['overdue'] = request.args.get('overdue').lower() == 'true'
        
        if request.args.get('sort_by'):
            filter_criteria['sort_by'] = request.args.get('sort_by')
        
        # Get tasks
        tasks = task_service.get_user_tasks(user_id, filter_criteria)
        
        return jsonify({
            'message': 'Tasks retrieved successfully',
            'data': {
                'tasks': tasks,
                'count': len(tasks)
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'RETRIEVAL_FAILED',
                'message': f'Failed to retrieve tasks: {str(e)}',
                'timestamp': time.time()
            }
        }), 500


@tasks_bp.route('/<task_id>', methods=['PUT'])
@jwt_required
def update_task(task_id):
    """
    Update a task.
    
    Path parameters:
        task_id: Task ID
    
    Request body:
        {
            "description": "Updated description",
            "status": "completed",
            "priority": "low",
            "notes": "Updated notes"
        }
    
    Returns:
        200: Task updated successfully
        400: Invalid request
        401: Unauthorized
        404: Task not found
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'error': {
                    'code': 'INVALID_REQUEST',
                    'message': 'Request body is required',
                    'timestamp': time.time()
                }
            }), 400
        
        user_id = request.user['user_id']
        
        # Verify task ownership
        task_data = db.tasks.find_one({'id': task_id, 'user_id': user_id})
        
        if not task_data:
            return jsonify({
                'error': {
                    'code': 'TASK_NOT_FOUND',
                    'message': 'Task not found',
                    'timestamp': time.time()
                }
            }), 404
        
        # Update task
        updated_task = task_service.update_task(task_id, data)
        
        if not updated_task:
            return jsonify({
                'error': {
                    'code': 'UPDATE_FAILED',
                    'message': 'Failed to update task',
                    'timestamp': time.time()
                }
            }), 500
        
        return jsonify({
            'message': 'Task updated successfully',
            'data': updated_task.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'UPDATE_FAILED',
                'message': f'Failed to update task: {str(e)}',
                'timestamp': time.time()
            }
        }), 500


@tasks_bp.route('/<task_id>', methods=['DELETE'])
@jwt_required
def delete_task(task_id):
    """
    Delete a task.
    
    Path parameters:
        task_id: Task ID
    
    Returns:
        200: Task deleted successfully
        401: Unauthorized
        404: Task not found
    """
    try:
        user_id = request.user['user_id']
        
        # Verify task ownership
        task_data = db.tasks.find_one({'id': task_id, 'user_id': user_id})
        
        if not task_data:
            return jsonify({
                'error': {
                    'code': 'TASK_NOT_FOUND',
                    'message': 'Task not found',
                    'timestamp': time.time()
                }
            }), 404
        
        # Delete task
        success = task_service.delete_task(task_id)
        
        if not success:
            return jsonify({
                'error': {
                    'code': 'DELETE_FAILED',
                    'message': 'Failed to delete task',
                    'timestamp': time.time()
                }
            }), 500
        
        return jsonify({
            'message': 'Task deleted successfully'
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'DELETE_FAILED',
                'message': f'Failed to delete task: {str(e)}',
                'timestamp': time.time()
            }
        }), 500


@tasks_bp.route('/suggestions/<user_id>', methods=['GET'])
@jwt_required
def get_task_suggestions(user_id):
    """
    Get task suggestions for a user.
    
    Path parameters:
        user_id: User ID
    
    Query parameters:
        learning_path_id: Optional learning path ID
    
    Returns:
        200: Suggestions retrieved successfully
        401: Unauthorized
        403: Forbidden
    """
    try:
        # Check authorization
        if request.user['user_id'] != user_id:
            return jsonify({
                'error': {
                    'code': 'FORBIDDEN',
                    'message': 'Cannot access another user\'s task suggestions',
                    'timestamp': time.time()
                }
            }), 403
        
        learning_path_id = request.args.get('learning_path_id')
        
        # Get suggestions
        suggestions = task_service.suggest_tasks(user_id, learning_path_id)
        
        return jsonify({
            'message': 'Task suggestions retrieved successfully',
            'data': {
                'suggestions': suggestions,
                'count': len(suggestions)
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'SUGGESTIONS_FAILED',
                'message': f'Failed to get task suggestions: {str(e)}',
                'timestamp': time.time()
            }
        }), 500


@tasks_bp.route('/reminders/<user_id>', methods=['GET'])
@jwt_required
def get_task_reminders(user_id):
    """
    Get task reminders for a user.
    
    Path parameters:
        user_id: User ID
    
    Returns:
        200: Reminders retrieved successfully
        401: Unauthorized
        403: Forbidden
    """
    try:
        # Check authorization
        if request.user['user_id'] != user_id:
            return jsonify({
                'error': {
                    'code': 'FORBIDDEN',
                    'message': 'Cannot access another user\'s task reminders',
                    'timestamp': time.time()
                }
            }), 403
        
        # Get reminders
        reminders = task_service.get_task_reminders(user_id)
        
        return jsonify({
            'message': 'Task reminders retrieved successfully',
            'data': {
                'reminders': reminders,
                'count': len(reminders)
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'REMINDERS_FAILED',
                'message': f'Failed to get task reminders: {str(e)}',
                'timestamp': time.time()
            }
        }), 500
