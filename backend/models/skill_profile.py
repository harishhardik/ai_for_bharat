"""
Skill Profile data model for AI Learning Assistant.
"""
from datetime import datetime
from typing import List, Optional, Dict, Any
from enum import Enum


class SkillLevel(Enum):
    """Skill levels for users."""
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


class SkillProfile:
    """
    Represents a user's skill level and progress in a specific technology.
    """
    
    def __init__(
        self,
        technology: str,
        skill_level: SkillLevel,
        concepts_mastered: Optional[List[str]] = None,
        proficiency_score: float = 0.0,
        last_assessed: Optional[datetime] = None,
        total_time_spent: int = 0  # in minutes
    ):
        self.technology = technology
        self.skill_level = skill_level if isinstance(skill_level, SkillLevel) else SkillLevel(skill_level)
        self.concepts_mastered = concepts_mastered or []
        self.proficiency_score = max(0.0, min(1.0, proficiency_score))  # Clamp between 0 and 1
        self.last_assessed = last_assessed or datetime.utcnow()
        self.total_time_spent = total_time_spent
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert skill profile to dictionary."""
        return {
            'technology': self.technology,
            'skill_level': self.skill_level.value,
            'concepts_mastered': self.concepts_mastered,
            'proficiency_score': self.proficiency_score,
            'last_assessed': self.last_assessed.isoformat() if isinstance(self.last_assessed, datetime) else self.last_assessed,
            'total_time_spent': self.total_time_spent
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'SkillProfile':
        """Create skill profile from dictionary."""
        last_assessed = data.get('last_assessed')
        if isinstance(last_assessed, str):
            last_assessed = datetime.fromisoformat(last_assessed)
        
        return cls(
            technology=data['technology'],
            skill_level=data['skill_level'],
            concepts_mastered=data.get('concepts_mastered', []),
            proficiency_score=data.get('proficiency_score', 0.0),
            last_assessed=last_assessed,
            total_time_spent=data.get('total_time_spent', 0)
        )
    
    def add_concept(self, concept_id: str) -> None:
        """Add a mastered concept."""
        if concept_id not in self.concepts_mastered:
            self.concepts_mastered.append(concept_id)
            self._update_proficiency()
    
    def remove_concept(self, concept_id: str) -> None:
        """Remove a concept from mastered list."""
        if concept_id in self.concepts_mastered:
            self.concepts_mastered.remove(concept_id)
            self._update_proficiency()
    
    def has_mastered(self, concept_id: str) -> bool:
        """Check if a concept has been mastered."""
        return concept_id in self.concepts_mastered
    
    def update_skill_level(self, new_level: SkillLevel) -> None:
        """Update the skill level."""
        self.skill_level = new_level if isinstance(new_level, SkillLevel) else SkillLevel(new_level)
        self.last_assessed = datetime.utcnow()
    
    def add_time_spent(self, minutes: int) -> None:
        """Add time spent learning this technology."""
        self.total_time_spent += minutes
    
    def _update_proficiency(self) -> None:
        """Update proficiency score based on concepts mastered."""
        # Simple calculation: more concepts = higher proficiency
        # In a real system, this would be more sophisticated
        base_score = len(self.concepts_mastered) * 0.05
        self.proficiency_score = max(0.0, min(1.0, base_score))
