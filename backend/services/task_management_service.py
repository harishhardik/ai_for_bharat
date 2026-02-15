"""
Task Management Service for managing learning tasks.
"""
import uuid
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from backend.models import Task, Priority, TaskStatus
from backend.database import get_database


class TaskManagementService:
    """
    Service for managing learning tasks and exercises.
    """
    
    def __init__(self, db):
        """
        Initialize the task management service.
        
        Args:
            db: Database connection
        """
        self.db = db
    
    def create_task(
        self,
        user_id: str,
        description: str,
        due_date: datetime,
        priority: Priority,
        associated_concept: Optional[str] = None,
        learning_path_id: Optional[str] = None,
        notes: Optional[str] = None,
        estimated_duration: Optional[int] = None
    ) -> Task:
        """
        Create a new task.
        
        Args:
            user_id: User ID
            description: Task description
            due_date: Due date
            priority: Task priority
            associated_concept: Associated concept
            learning_path_id: Associated learning path
            notes: Task notes
            estimated_duration: Estimated duration in minutes
            
        Returns:
            Created task
        """
        task = Task(
            id=str(uuid.uuid4()),
            user_id=user_id,
            description=description,
            due_date=due_date,
            priority=priority,
            associated_concept=associated_concept,
            learning_path_id=learning_path_id,
            notes=notes,
            estimated_duration=estimated_duration
        )
        
        # Save to database
        self.db.tasks.insert_one(task.to_dict())
        
        return task
    
    def update_task(
        self,
        task_id: str,
        updates: Dict[str, Any]
    ) -> Optional[Task]:
        """
        Update a task.
        
        Args:
            task_id: Task ID
            updates: Dictionary of fields to update
            
        Returns:
            Updated task or None if not found
        """
        # Get existing task
        task_data = self.db.tasks.find_one({'id': task_id})
        
        if not task_data:
            return None
        
        task = Task.from_dict(task_data)
        
        # Update fields
        if 'description' in updates:
            task.description = updates['description']
        
        if 'due_date' in updates:
            if isinstance(updates['due_date'], str):
                task.due_date = datetime.fromisoformat(updates['due_date'])
            else:
                task.due_date = updates['due_date']
        
        if 'priority' in updates:
            task.update_priority(Priority(updates['priority']))
        
        if 'status' in updates:
            status = TaskStatus(updates['status'])
            if status == TaskStatus.COMPLETED:
                task.mark_completed()
            elif status == TaskStatus.IN_PROGRESS:
                task.mark_in_progress()
            elif status == TaskStatus.BLOCKED:
                task.mark_blocked()
            elif status == TaskStatus.TODO:
                task.mark_todo()
        
        if 'notes' in updates:
            task.notes = updates['notes']
        
        if 'estimated_duration' in updates:
            task.estimated_duration = updates['estimated_duration']
        
        # Update in database
        self.db.tasks.update_one(
            {'id': task_id},
            {'$set': task.to_dict()}
        )
        
        return task
    
    def delete_task(self, task_id: str) -> bool:
        """
        Delete a task.
        
        Args:
            task_id: Task ID
            
        Returns:
            True if deleted, False if not found
        """
        result = self.db.tasks.delete_one({'id': task_id})
        return result.deleted_count > 0
    
    def get_user_tasks(
        self,
        user_id: str,
        filter_criteria: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Get tasks for a user with optional filtering.
        
        Args:
            user_id: User ID
            filter_criteria: Optional filter criteria
            
        Returns:
            List of tasks
        """
        # Build query
        query = {'user_id': user_id}
        
        if filter_criteria:
            if 'status' in filter_criteria:
                query['status'] = filter_criteria['status']
            
            if 'priority' in filter_criteria:
                query['priority'] = filter_criteria['priority']
            
            if 'learning_path_id' in filter_criteria:
                query['learning_path_id'] = filter_criteria['learning_path_id']
            
            if 'overdue' in filter_criteria and filter_criteria['overdue']:
                query['due_date'] = {'$lt': datetime.utcnow().isoformat()}
                query['status'] = {'$ne': 'completed'}
        
        # Get tasks
        tasks = list(self.db.tasks.find(query))
        
        # Remove MongoDB _id
        for task in tasks:
            task.pop('_id', None)
        
        # Sort tasks
        sort_by = filter_criteria.get('sort_by', 'due_date') if filter_criteria else 'due_date'
        
        if sort_by == 'priority':
            priority_order = {'critical': 0, 'high': 1, 'medium': 2, 'low': 3}
            tasks.sort(key=lambda x: priority_order.get(x.get('priority', 'low'), 4))
        elif sort_by == 'due_date':
            tasks.sort(key=lambda x: x.get('due_date', ''))
        elif sort_by == 'created_at':
            tasks.sort(key=lambda x: x.get('created_at', ''), reverse=True)
        
        return tasks
    
    def suggest_tasks(
        self,
        user_id: str,
        learning_path_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Suggest tasks based on user's learning path.
        
        Args:
            user_id: User ID
            learning_path_id: Optional learning path ID
            
        Returns:
            List of suggested tasks
        """
        suggestions = []
        
        # Get user's learning paths
        if learning_path_id:
            paths = [self.db.learning_paths.find_one({'id': learning_path_id, 'user_id': user_id})]
        else:
            paths = list(self.db.learning_paths.find({'user_id': user_id}))
        
        for path in paths:
            if not path:
                continue
            
            # Get current concept
            current_position = path.get('current_position', 0)
            concepts = path.get('concepts', [])
            
            if current_position < len(concepts):
                current_concept = concepts[current_position]
                concept_id = current_concept.get('concept_id')
                
                # Get concept details
                concept_data = self.db.concepts.find_one({'id': concept_id})
                
                if concept_data:
                    # Suggest practice task
                    suggestions.append({
                        'description': f"Practice: {concept_data['name']}",
                        'priority': 'medium',
                        'associated_concept': concept_id,
                        'learning_path_id': path['id'],
                        'due_date': (datetime.utcnow() + timedelta(days=3)).isoformat(),
                        'estimated_duration': 60,
                        'reason': 'Current concept in your learning path'
                    })
                    
                    # Suggest review of prerequisites
                    for prereq_id in concept_data.get('prerequisites', []):
                        prereq_data = self.db.concepts.find_one({'id': prereq_id})
                        if prereq_data:
                            suggestions.append({
                                'description': f"Review: {prereq_data['name']}",
                                'priority': 'low',
                                'associated_concept': prereq_id,
                                'learning_path_id': path['id'],
                                'due_date': (datetime.utcnow() + timedelta(days=7)).isoformat(),
                                'estimated_duration': 30,
                                'reason': 'Prerequisite for current concept'
                            })
        
        # Limit to top 5 suggestions
        return suggestions[:5]
    
    def get_task_reminders(self, user_id: str) -> List[Dict[str, Any]]:
        """
        Get tasks that need reminders (due soon or overdue).
        
        Args:
            user_id: User ID
            
        Returns:
            List of tasks needing reminders
        """
        now = datetime.utcnow()
        reminder_threshold = now + timedelta(hours=24)
        
        # Get tasks due within 24 hours or overdue
        tasks = list(self.db.tasks.find({
            'user_id': user_id,
            'status': {'$ne': 'completed'},
            'due_date': {'$lte': reminder_threshold.isoformat()}
        }))
        
        # Remove MongoDB _id
        for task in tasks:
            task.pop('_id', None)
            
            # Add reminder type
            due_date = datetime.fromisoformat(task['due_date'])
            if due_date < now:
                task['reminder_type'] = 'overdue'
            else:
                task['reminder_type'] = 'due_soon'
        
        return tasks
