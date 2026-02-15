"""
Explanation data model for AI Learning Assistant.
"""
from datetime import datetime
from typing import Optional, Dict, Any
from backend.models.skill_profile import SkillLevel


class Explanation:
    """
    Represents an AI-generated explanation for a concept.
    """
    
    def __init__(
        self,
        id: str,
        concept_id: str,
        user_id: str,
        content: str,
        skill_level: SkillLevel,
        timestamp: Optional[datetime] = None,
        feedback_score: Optional[float] = None,
        alternative_of: Optional[str] = None,
        readability_score: Optional[float] = None
    ):
        self.id = id
        self.concept_id = concept_id
        self.user_id = user_id
        self.content = content
        self.skill_level = skill_level if isinstance(skill_level, SkillLevel) else SkillLevel(skill_level)
        self.timestamp = timestamp or datetime.utcnow()
        self.feedback_score = feedback_score
        self.alternative_of = alternative_of
        self.readability_score = readability_score
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert explanation to dictionary."""
        return {
            'id': self.id,
            'concept_id': self.concept_id,
            'user_id': self.user_id,
            'content': self.content,
            'skill_level': self.skill_level.value,
            'timestamp': self.timestamp.isoformat() if isinstance(self.timestamp, datetime) else self.timestamp,
            'feedback_score': self.feedback_score,
            'alternative_of': self.alternative_of,
            'readability_score': self.readability_score
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Explanation':
        """Create explanation from dictionary."""
        timestamp = data.get('timestamp')
        if isinstance(timestamp, str):
            timestamp = datetime.fromisoformat(timestamp)
        
        return cls(
            id=data['id'],
            concept_id=data['concept_id'],
            user_id=data['user_id'],
            content=data['content'],
            skill_level=data['skill_level'],
            timestamp=timestamp,
            feedback_score=data.get('feedback_score'),
            alternative_of=data.get('alternative_of'),
            readability_score=data.get('readability_score')
        )
    
    def set_feedback(self, score: float) -> None:
        """Set user feedback score (0.0 to 5.0)."""
        self.feedback_score = max(0.0, min(5.0, score))
    
    def is_alternative(self) -> bool:
        """Check if this is an alternative explanation."""
        return self.alternative_of is not None
