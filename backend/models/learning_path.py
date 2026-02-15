"""
Learning Path data models for AI Learning Assistant.
"""
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
from enum import Enum


class ConceptStatus(Enum):
    """Status of a concept in a learning path."""
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    SKIPPED = "skipped"


class PathConcept:
    """
    Represents a concept within a learning path.
    """
    
    def __init__(
        self,
        concept_id: str,
        order: int,
        status: ConceptStatus = ConceptStatus.NOT_STARTED,
        started_at: Optional[datetime] = None,
        completed_at: Optional[datetime] = None,
        performance_score: Optional[float] = None,
        time_spent: int = 0  # in minutes
    ):
        self.concept_id = concept_id
        self.order = order
        self.status = status if isinstance(status, ConceptStatus) else ConceptStatus(status)
        self.started_at = started_at
        self.completed_at = completed_at
        self.performance_score = performance_score
        self.time_spent = time_spent
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert path concept to dictionary."""
        return {
            'concept_id': self.concept_id,
            'order': self.order,
            'status': self.status.value,
            'started_at': self.started_at.isoformat() if self.started_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'performance_score': self.performance_score,
            'time_spent': self.time_spent
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'PathConcept':
        """Create path concept from dictionary."""
        started_at = data.get('started_at')
        if isinstance(started_at, str):
            started_at = datetime.fromisoformat(started_at)
        
        completed_at = data.get('completed_at')
        if isinstance(completed_at, str):
            completed_at = datetime.fromisoformat(completed_at)
        
        return cls(
            concept_id=data['concept_id'],
            order=data['order'],
            status=data.get('status', 'not_started'),
            started_at=started_at,
            completed_at=completed_at,
            performance_score=data.get('performance_score'),
            time_spent=data.get('time_spent', 0)
        )
    
    def start(self) -> None:
        """Mark concept as started."""
        if self.status == ConceptStatus.NOT_STARTED:
            self.status = ConceptStatus.IN_PROGRESS
            self.started_at = datetime.utcnow()
    
    def complete(self, performance_score: Optional[float] = None) -> None:
        """Mark concept as completed."""
        self.status = ConceptStatus.COMPLETED
        self.completed_at = datetime.utcnow()
        if performance_score is not None:
            self.performance_score = max(0.0, min(100.0, performance_score))
    
    def skip(self) -> None:
        """Mark concept as skipped."""
        self.status = ConceptStatus.SKIPPED
    
    def add_time(self, minutes: int) -> None:
        """Add time spent on this concept."""
        self.time_spent += minutes


class LearningPath:
    """
    Represents a personalized learning path for a user.
    """
    
    def __init__(
        self,
        id: str,
        user_id: str,
        goal: str,
        concepts: List[PathConcept],
        current_position: int = 0,
        created_at: Optional[datetime] = None,
        last_updated: Optional[datetime] = None,
        estimated_duration: Optional[timedelta] = None,
        technology: Optional[str] = None
    ):
        self.id = id
        self.user_id = user_id
        self.goal = goal
        self.concepts = concepts
        self.current_position = current_position
        self.created_at = created_at or datetime.utcnow()
        self.last_updated = last_updated or datetime.utcnow()
        self.estimated_duration = estimated_duration
        self.technology = technology
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert learning path to dictionary."""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'goal': self.goal,
            'concepts': [c.to_dict() for c in self.concepts],
            'current_position': self.current_position,
            'completion_percentage': self.completion_percentage(),
            'created_at': self.created_at.isoformat() if isinstance(self.created_at, datetime) else self.created_at,
            'last_updated': self.last_updated.isoformat() if isinstance(self.last_updated, datetime) else self.last_updated,
            'estimated_duration': self.estimated_duration.total_seconds() / 60 if self.estimated_duration else None,  # in minutes
            'technology': self.technology
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'LearningPath':
        """Create learning path from dictionary."""
        created_at = data.get('created_at')
        if isinstance(created_at, str):
            created_at = datetime.fromisoformat(created_at)
        
        last_updated = data.get('last_updated')
        if isinstance(last_updated, str):
            last_updated = datetime.fromisoformat(last_updated)
        
        estimated_duration = data.get('estimated_duration')
        if estimated_duration is not None:
            estimated_duration = timedelta(minutes=estimated_duration)
        
        concepts = [PathConcept.from_dict(c) for c in data.get('concepts', [])]
        
        return cls(
            id=data['id'],
            user_id=data['user_id'],
            goal=data['goal'],
            concepts=concepts,
            current_position=data.get('current_position', 0),
            created_at=created_at,
            last_updated=last_updated,
            estimated_duration=estimated_duration,
            technology=data.get('technology')
        )
    
    def completion_percentage(self) -> float:
        """Calculate completion percentage."""
        if not self.concepts:
            return 0.0
        
        completed = sum(1 for c in self.concepts if c.status == ConceptStatus.COMPLETED)
        return (completed / len(self.concepts)) * 100.0
    
    def get_current_concept(self) -> Optional[PathConcept]:
        """Get the current concept in the path."""
        if 0 <= self.current_position < len(self.concepts):
            return self.concepts[self.current_position]
        return None
    
    def get_next_concept(self) -> Optional[PathConcept]:
        """Get the next concept in the path."""
        next_pos = self.current_position + 1
        if next_pos < len(self.concepts):
            return self.concepts[next_pos]
        return None
    
    def advance(self) -> bool:
        """Move to the next concept."""
        if self.current_position < len(self.concepts) - 1:
            self.current_position += 1
            self.last_updated = datetime.utcnow()
            return True
        return False
    
    def get_concept_by_id(self, concept_id: str) -> Optional[PathConcept]:
        """Get a concept by its ID."""
        for concept in self.concepts:
            if concept.concept_id == concept_id:
                return concept
        return None
    
    def total_time_spent(self) -> int:
        """Get total time spent on this path (in minutes)."""
        return sum(c.time_spent for c in self.concepts)
    
    def concepts_completed(self) -> int:
        """Get number of completed concepts."""
        return sum(1 for c in self.concepts if c.status == ConceptStatus.COMPLETED)
    
    def concepts_in_progress(self) -> int:
        """Get number of concepts in progress."""
        return sum(1 for c in self.concepts if c.status == ConceptStatus.IN_PROGRESS)
    
    def is_complete(self) -> bool:
        """Check if the learning path is complete."""
        return all(c.status == ConceptStatus.COMPLETED for c in self.concepts)
