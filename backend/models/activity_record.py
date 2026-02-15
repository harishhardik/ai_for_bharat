"""
Activity Record data model for AI Learning Assistant.
"""
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from enum import Enum


class ActivityType(Enum):
    """Types of learning activities."""
    CONCEPT_LEARNED = "concept_learned"
    CODE_ANALYZED = "code_analyzed"
    CODE_DEBUGGED = "code_debugged"
    TASK_COMPLETED = "task_completed"
    MENTOR_SESSION = "mentor_session"
    QUIZ_COMPLETED = "quiz_completed"
    EXPLANATION_REQUESTED = "explanation_requested"


class PerformanceMetrics:
    """
    Performance metrics for an activity.
    """
    
    def __init__(
        self,
        accuracy: Optional[float] = None,
        completion_time: Optional[int] = None,  # in seconds
        attempts: int = 1,
        hints_used: int = 0,
        score: Optional[float] = None
    ):
        self.accuracy = accuracy
        self.completion_time = completion_time
        self.attempts = attempts
        self.hints_used = hints_used
        self.score = score
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert performance metrics to dictionary."""
        return {
            'accuracy': self.accuracy,
            'completion_time': self.completion_time,
            'attempts': self.attempts,
            'hints_used': self.hints_used,
            'score': self.score
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'PerformanceMetrics':
        """Create performance metrics from dictionary."""
        return cls(
            accuracy=data.get('accuracy'),
            completion_time=data.get('completion_time'),
            attempts=data.get('attempts', 1),
            hints_used=data.get('hints_used', 0),
            score=data.get('score')
        )


class ActivityRecord:
    """
    Represents a record of a learning activity.
    """
    
    def __init__(
        self,
        id: str,
        user_id: str,
        activity_type: ActivityType,
        concept: Optional[str] = None,
        timestamp: Optional[datetime] = None,
        duration: Optional[timedelta] = None,
        performance_metrics: Optional[PerformanceMetrics] = None,
        technology: Optional[str] = None,
        notes: Optional[str] = None
    ):
        self.id = id
        self.user_id = user_id
        self.activity_type = activity_type if isinstance(activity_type, ActivityType) else ActivityType(activity_type)
        self.concept = concept
        self.timestamp = timestamp or datetime.utcnow()
        self.duration = duration
        self.performance_metrics = performance_metrics or PerformanceMetrics()
        self.technology = technology
        self.notes = notes
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert activity record to dictionary."""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'activity_type': self.activity_type.value,
            'concept': self.concept,
            'timestamp': self.timestamp.isoformat() if isinstance(self.timestamp, datetime) else self.timestamp,
            'duration': self.duration.total_seconds() / 60 if self.duration else None,  # in minutes
            'performance_metrics': self.performance_metrics.to_dict(),
            'technology': self.technology,
            'notes': self.notes
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ActivityRecord':
        """Create activity record from dictionary."""
        timestamp = data.get('timestamp')
        if isinstance(timestamp, str):
            timestamp = datetime.fromisoformat(timestamp)
        
        duration = data.get('duration')
        if duration is not None:
            duration = timedelta(minutes=duration)
        
        performance_metrics = data.get('performance_metrics')
        if performance_metrics:
            performance_metrics = PerformanceMetrics.from_dict(performance_metrics)
        
        return cls(
            id=data['id'],
            user_id=data['user_id'],
            activity_type=data['activity_type'],
            concept=data.get('concept'),
            timestamp=timestamp,
            duration=duration,
            performance_metrics=performance_metrics,
            technology=data.get('technology'),
            notes=data.get('notes')
        )
    
    def set_duration(self, minutes: int) -> None:
        """Set the duration of the activity."""
        self.duration = timedelta(minutes=minutes)
    
    def add_note(self, note: str) -> None:
        """Add or update notes for this activity."""
        if self.notes:
            self.notes += f"\n{note}"
        else:
            self.notes = note
