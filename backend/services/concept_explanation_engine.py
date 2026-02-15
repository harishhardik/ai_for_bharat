"""
Concept Explanation Engine for AI Learning Assistant.
"""
from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid
from backend.services.nlp_service import NLPModelService
from backend.services.ai_client import EnhancedNLPService
from backend.models import Concept, Explanation, SkillLevel
from backend.database import get_database


class ConceptExplanationEngine:
    """
    Engine for generating and managing concept explanations.
    """
    
    def __init__(self, db, use_ai: bool = False):
        """
        Initialize the concept explanation engine.
        
        Args:
            db: Database connection
            use_ai: Whether to use AI-powered explanations
        """
        self.db = db
        self.nlp_service = EnhancedNLPService() if use_ai else NLPModelService()
        self.use_ai = use_ai
    
    def explain_concept(
        self,
        concept_name: str,
        user_id: str,
        technology: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate an explanation for a concept based on user's skill level.
        
        Args:
            concept_name: Name of the concept to explain
            user_id: User ID
            technology: Technology context
            
        Returns:
            Explanation dictionary
        """
        # Get user's skill level
        skill_level = self._get_user_skill_level(user_id, technology)
        
        # Check if concept exists in database
        concept = self._get_or_create_concept(concept_name, technology)
        
        # Generate explanation
        context = {'technology': technology} if technology else {}
        
        if self.use_ai:
            explanation_text = self.nlp_service.generate_explanation(
                concept_name,
                skill_level.value,
                context
            )
        else:
            explanation_text = self.nlp_service.generate_explanation(
                concept_name,
                skill_level,
                context
            )
        
        # Calculate readability score
        readability = self.nlp_service.calculate_readability_score(explanation_text)
        
        # Create explanation record
        explanation = Explanation(
            id=str(uuid.uuid4()),
            concept_id=concept['id'],
            user_id=user_id,
            content=explanation_text,
            skill_level=skill_level,
            readability_score=readability
        )
        
        # Save to database
        self._save_explanation(explanation)
        
        return {
            'explanation': explanation.to_dict(),
            'concept': concept,
            'prerequisites': self.get_prerequisites(concept['id'])
        }
    
    def get_prerequisites(self, concept_id: str) -> List[Dict[str, Any]]:
        """
        Get prerequisite concepts for a given concept.
        
        Args:
            concept_id: Concept ID
            
        Returns:
            List of prerequisite concepts
        """
        # Get concept from database
        concept_data = self.db.concepts.find_one({'id': concept_id})
        
        if not concept_data:
            return []
        
        concept = Concept.from_dict(concept_data)
        prerequisites = []
        
        for prereq_id in concept.prerequisites:
            prereq_data = self.db.concepts.find_one({'id': prereq_id})
            if prereq_data:
                prerequisites.append({
                    'id': prereq_data['id'],
                    'name': prereq_data['name'],
                    'description': prereq_data['description'],
                    'difficulty': prereq_data['difficulty']
                })
        
        return prerequisites
    
    def generate_alternative_explanation(
        self,
        concept_name: str,
        user_id: str,
        previous_explanation_id: str,
        technology: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate an alternative explanation using different approach.
        
        Args:
            concept_name: Name of the concept
            user_id: User ID
            previous_explanation_id: ID of previous explanation
            technology: Technology context
            
        Returns:
            Alternative explanation dictionary
        """
        # Get user's skill level
        skill_level = self._get_user_skill_level(user_id, technology)
        
        # Get concept
        concept = self._get_or_create_concept(concept_name, technology)
        
        # Generate analogy-based explanation
        analogy = self.nlp_service.generate_analogy(concept_name)
        
        # Combine with regular explanation
        context = {'technology': technology} if technology else {}
        
        if self.use_ai:
            base_explanation = self.nlp_service.generate_explanation(
                concept_name,
                skill_level.value,
                context
            )
        else:
            base_explanation = self.nlp_service.generate_explanation(
                concept_name,
                skill_level,
                context
            )
        
        alternative_text = f"{analogy}\n\n{base_explanation}"
        
        # Create explanation record
        explanation = Explanation(
            id=str(uuid.uuid4()),
            concept_id=concept['id'],
            user_id=user_id,
            content=alternative_text,
            skill_level=skill_level,
            alternative_of=previous_explanation_id,
            readability_score=self.nlp_service.calculate_readability_score(alternative_text)
        )
        
        # Save to database
        self._save_explanation(explanation)
        
        return {
            'explanation': explanation.to_dict(),
            'concept': concept
        }
    
    def _get_user_skill_level(self, user_id: str, technology: Optional[str]) -> SkillLevel:
        """Get user's skill level for a technology."""
        user = self.db.users.find_one({'id': user_id})
        
        if not user:
            return SkillLevel.BEGINNER
        
        if technology and 'skill_profiles' in user:
            for profile in user['skill_profiles']:
                if profile.get('technology') == technology:
                    return SkillLevel(profile.get('skill_level', 'beginner'))
        
        return SkillLevel.BEGINNER
    
    def _get_or_create_concept(self, concept_name: str, technology: Optional[str]) -> Dict[str, Any]:
        """Get existing concept or create a new one."""
        # Try to find existing concept
        query = {'name': concept_name}
        if technology:
            query['technology'] = technology
        
        concept_data = self.db.concepts.find_one(query)
        
        if concept_data:
            return concept_data
        
        # Create new concept
        from backend.models import DifficultyLevel
        concept = Concept(
            id=str(uuid.uuid4()),
            name=concept_name,
            description=f"Concept: {concept_name}",
            technology=technology or 'general',
            difficulty=DifficultyLevel.INTERMEDIATE
        )
        
        concept_dict = concept.to_dict()
        self.db.concepts.insert_one(concept_dict)
        
        return concept_dict
    
    def _save_explanation(self, explanation: Explanation) -> None:
        """Save explanation to database."""
        self.db.explanations.insert_one(explanation.to_dict())
