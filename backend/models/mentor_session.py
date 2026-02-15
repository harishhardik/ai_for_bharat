"""
Mentor Session data models for AI Learning Assistant.
"""
from datetime import datetime
from typing import List, Optional, Dict, Any


class MentorStep:
    """
    Represents a single step in a mentor session.
    """
    
    def __init__(
        self,
        order: int,
        instruction: str,
        hint: Optional[str] = None,
        user_response: Optional[str] = None,
        is_correct: Optional[bool] = None,
        feedback: Optional[str] = None,
        completed_at: Optional[datetime] = None
    ):
        self.order = order
        self.instruction = instruction
        self.hint = hint
        self.user_response = user_response
        self.is_correct = is_correct
        self.feedback = feedback
        self.completed_at = completed_at
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert mentor step to dictionary."""
        return {
            'order': self.order,
            'instruction': self.instruction,
            'hint': self.hint,
            'user_response': self.user_response,
            'is_correct': self.is_correct,
            'feedback': self.feedback,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'MentorStep':
        """Create mentor step from dictionary."""
        completed_at = data.get('completed_at')
        if isinstance(completed_at, str):
            completed_at = datetime.fromisoformat(completed_at)
        
        return cls(
            order=data['order'],
            instruction=data['instruction'],
            hint=data.get('hint'),
            user_response=data.get('user_response'),
            is_correct=data.get('is_correct'),
            feedback=data.get('feedback'),
            completed_at=completed_at
        )
    
    def submit_response(self, response: str, is_correct: bool, feedback: Optional[str] = None) -> None:
        """Submit user response for this step."""
        self.user_response = response
        self.is_correct = is_correct
        self.feedback = feedback
        self.completed_at = datetime.utcnow()
    
    def is_completed(self) -> bool:
        """Check if step is completed."""
        return self.completed_at is not None


class MentorSession:
    """
    Represents an interactive mentor mode session.
    """
    
    def __init__(
        self,
        id: str,
        user_id: str,
        problem_description: str,
        steps: List[MentorStep],
        current_step: int = 0,
        started_at: Optional[datetime] = None,
        completed_at: Optional[datetime] = None,
        learning_outcomes: Optional[List[str]] = None,
        concept: Optional[str] = None,
        technology: Optional[str] = None
    ):
        self.id = id
        self.user_id = user_id
        self.problem_description = problem_description
        self.steps = steps
        self.current_step = current_step
        self.started_at = started_at or datetime.utcnow()
        self.completed_at = completed_at
        self.learning_outcomes = learning_outcomes or []
        self.concept = concept
        self.technology = technology
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert mentor session to dictionary."""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'problem_description': self.problem_description,
            'steps': [s.to_dict() for s in self.steps],
            'current_step': self.current_step,
            'started_at': self.started_at.isoformat() if isinstance(self.started_at, datetime) else self.started_at,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'learning_outcomes': self.learning_outcomes,
            'concept': self.concept,
            'technology': self.technology,
            'progress_percentage': self.progress_percentage()
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'MentorSession':
        """Create mentor session from dictionary."""
        started_at = data.get('started_at')
        if isinstance(started_at, str):
            started_at = datetime.fromisoformat(started_at)
        
        completed_at = data.get('completed_at')
        if isinstance(completed_at, str):
            completed_at = datetime.fromisoformat(completed_at)
        
        steps = [MentorStep.from_dict(s) for s in data.get('steps', [])]
        
        return cls(
            id=data['id'],
            user_id=data['user_id'],
            problem_description=data['problem_description'],
            steps=steps,
            current_step=data.get('current_step', 0),
            started_at=started_at,
            completed_at=completed_at,
            learning_outcomes=data.get('learning_outcomes', []),
            concept=data.get('concept'),
            technology=data.get('technology')
        )
    
    def get_current_step(self) -> Optional[MentorStep]:
        """Get the current step."""
        if 0 <= self.current_step < len(self.steps):
            return self.steps[self.current_step]
        return None
    
    def advance_step(self) -> bool:
        """Move to the next step."""
        if self.current_step < len(self.steps) - 1:
            self.current_step += 1
            return True
        return False
    
    def complete_session(self, learning_outcomes: Optional[List[str]] = None) -> None:
        """Mark session as completed."""
        self.completed_at = datetime.utcnow()
        if learning_outcomes:
            self.learning_outcomes = learning_outcomes
    
    def is_completed(self) -> bool:
        """Check if session is completed."""
        return self.completed_at is not None
    
    def progress_percentage(self) -> float:
        """Calculate progress percentage."""
        if not self.steps:
            return 0.0
        
        completed_steps = sum(1 for s in self.steps if s.is_completed())
        return (completed_steps / len(self.steps)) * 100.0
    
    def total_steps(self) -> int:
        """Get total number of steps."""
        return len(self.steps)
    
    def completed_steps_count(self) -> int:
        """Get number of completed steps."""
        return sum(1 for s in self.steps if s.is_completed())
    
    def add_learning_outcome(self, outcome: str) -> None:
        """Add a learning outcome."""
        if outcome not in self.learning_outcomes:
            self.learning_outcomes.append(outcome)
    
    def get_step_by_order(self, order: int) -> Optional[MentorStep]:
        """Get a step by its order number."""
        for step in self.steps:
            if step.order == order:
                return step
        return None
