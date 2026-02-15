"""
Task data model for AI Learning Assistant.
"""
from datetime import datetime
from typing import Optional, Dict, Any
from enum import Enum


class Priority(Enum):
    """Task priority levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class TaskStatus(Enum):
    """Task status values."""
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    BLOCKED = "blocked"
    COMPLETED = "completed"


class Task:
    """
    Represents a learning task or exercise.
    """
    
    def __init__(
        self,
        id: str,
        user_id: str,
        description: str,
        due_date: datetime,
        priority: Priority,
        status: TaskStatus = TaskStatus.TODO,
        associated_concept: Optional[str] = None,
        learning_path_id: Optional[str] = None,
        created_at: Optional[datetime] = None,
        completed_at: Optional[datetime] = None,
        notes: Optional[str] = None,
        estimated_duration: Optional[int] = None  # in minutes
    ):
        self.id = id
        self.user_id = user_id
        self.description = description
        self.due_date = due_date
        self.priority = priority if isinstance(priority, Priority) else Priority(priority)
        self.status = status if isinstance(status, TaskStatus) else TaskStatus(status)
        self.associated_concept = associated_concept
        self.learning_path_id = learning_path_id
        self.created_at = created_at or datetime.utcnow()
        self.completed_at = completed_at
        self.notes = notes
        self.estimated_duration = estimated_duration
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert task to dictionary."""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'description': self.description,
            'due_date': self.due_date.isoformat() if isinstance(self.due_date, datetime) else self.due_date,
            'priority': self.priority.value,
            'status': self.status.value,
            'associated_concept': self.associated_concept,
            'learning_path_id': self.learning_path_id,
            'created_at': self.created_at.isoformat() if isinstance(self.created_at, datetime) else self.created_at,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'notes': self.notes,
            'estimated_duration': self.estimated_duration
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Task':
        """Create task from dictionary."""
        due_date = data.get('due_date')
        if isinstance(due_date, str):
            due_date = datetime.fromisoformat(due_date)
        
        created_at = data.get('created_at')
        if isinstance(created_at, str):
            created_at = datetime.fromisoformat(created_at)
        
        completed_at = data.get('completed_at')
        if isinstance(completed_at, str):
            completed_at = datetime.fromisoformat(completed_at)
        
        return cls(
            id=data['id'],
            user_id=data['user_id'],
            description=data['description'],
            due_date=due_date,
            priority=data['priority'],
            status=data.get('status', 'todo'),
            associated_concept=data.get('associated_concept'),
            learning_path_id=data.get('learning_path_id'),
            created_at=created_at,
            completed_at=completed_at,
            notes=data.get('notes'),
            estimated_duration=data.get('estimated_duration')
        )
    
    def mark_in_progress(self) -> None:
        """Mark task as in progress."""
        self.status = TaskStatus.IN_PROGRESS
    
    def mark_completed(self) -> None:
        """Mark task as completed."""
        self.status = TaskStatus.COMPLETED
        self.completed_at = datetime.utcnow()
    
    def mark_blocked(self) -> None:
        """Mark task as blocked."""
        self.status = TaskStatus.BLOCKED
    
    def mark_todo(self) -> None:
        """Mark task as todo."""
        self.status = TaskStatus.TODO
    
    def is_overdue(self) -> bool:
        """Check if task is overdue."""
        if self.status == TaskStatus.COMPLETED:
            return False
        return datetime.utcnow() > self.due_date
    
    def days_until_due(self) -> int:
        """Get number of days until due date."""
        delta = self.due_date - datetime.utcnow()
        return delta.days
    
    def add_note(self, note: str) -> None:
        """Add or update notes."""
        if self.notes:
            self.notes += f"\n{note}"
        else:
            self.notes = note
    
    def update_priority(self, new_priority: Priority) -> None:
        """Update task priority."""
        self.priority = new_priority if isinstance(new_priority, Priority) else Priority(new_priority)
