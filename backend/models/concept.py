"""
Concept data model for AI Learning Assistant.
"""
from datetime import datetime
from typing import List, Optional, Dict, Any
from enum import Enum


class DifficultyLevel(Enum):
    """Difficulty levels for concepts."""
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    EXPERT = "expert"


class Concept:
    """
    Represents a technical concept or topic that users can learn.
    """
    
    def __init__(
        self,
        id: str,
        name: str,
        description: str,
        technology: str,
        difficulty: DifficultyLevel,
        prerequisites: Optional[List[str]] = None,
        related_concepts: Optional[List[str]] = None,
        tags: Optional[List[str]] = None,
        created_at: Optional[datetime] = None
    ):
        self.id = id
        self.name = name
        self.description = description
        self.technology = technology
        self.difficulty = difficulty if isinstance(difficulty, DifficultyLevel) else DifficultyLevel(difficulty)
        self.prerequisites = prerequisites or []
        self.related_concepts = related_concepts or []
        self.tags = tags or []
        self.created_at = created_at or datetime.utcnow()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert concept to dictionary."""
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'technology': self.technology,
            'difficulty': self.difficulty.value,
            'prerequisites': self.prerequisites,
            'related_concepts': self.related_concepts,
            'tags': self.tags,
            'created_at': self.created_at.isoformat() if isinstance(self.created_at, datetime) else self.created_at
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Concept':
        """Create concept from dictionary."""
        created_at = data.get('created_at')
        if isinstance(created_at, str):
            created_at = datetime.fromisoformat(created_at)
        
        return cls(
            id=data['id'],
            name=data['name'],
            description=data['description'],
            technology=data['technology'],
            difficulty=data['difficulty'],
            prerequisites=data.get('prerequisites', []),
            related_concepts=data.get('related_concepts', []),
            tags=data.get('tags', []),
            created_at=created_at
        )
    
    def has_prerequisite(self, concept_id: str) -> bool:
        """Check if a concept is a prerequisite."""
        return concept_id in self.prerequisites
    
    def add_prerequisite(self, concept_id: str) -> None:
        """Add a prerequisite concept."""
        if concept_id not in self.prerequisites:
            self.prerequisites.append(concept_id)
    
    def remove_prerequisite(self, concept_id: str) -> None:
        """Remove a prerequisite concept."""
        if concept_id in self.prerequisites:
            self.prerequisites.remove(concept_id)
