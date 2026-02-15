"""
Learning Path Generator for creating personalized learning paths.
"""
import uuid
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from backend.models import LearningPath, PathConcept, ConceptStatus, SkillLevel, SkillProfile
from backend.database import get_database


class LearningPathGenerator:
    """
    Service for generating and managing personalized learning paths.
    """
    
    def __init__(self, db):
        """
        Initialize the learning path generator.
        
        Args:
            db: Database connection
        """
        self.db = db
    
    def assess_skill_level(
        self,
        user_id: str,
        assessment_responses: Dict[str, Any]
    ) -> SkillProfile:
        """
        Assess user's skill level based on questionnaire responses.
        
        Args:
            user_id: User ID
            assessment_responses: Dictionary of assessment responses
            
        Returns:
            Skill profile
        """
        technology = assessment_responses.get('technology', 'general')
        
        # Calculate skill level based on responses
        score = 0
        total_questions = len(assessment_responses.get('answers', []))
        
        for answer in assessment_responses.get('answers', []):
            if answer.get('correct'):
                score += 1
        
        # Determine skill level
        if total_questions > 0:
            percentage = (score / total_questions) * 100
            
            if percentage < 40:
                skill_level = SkillLevel.BEGINNER
            elif percentage < 70:
                skill_level = SkillLevel.INTERMEDIATE
            else:
                skill_level = SkillLevel.ADVANCED
        else:
            skill_level = SkillLevel.BEGINNER
        
        # Create skill profile
        skill_profile = SkillProfile(
            technology=technology,
            skill_level=skill_level,
            proficiency_score=score / max(total_questions, 1)
        )
        
        # Update user's skill profiles
        self._update_user_skill_profile(user_id, skill_profile)
        
        return skill_profile
    
    def generate_path(
        self,
        user_id: str,
        learning_goal: str,
        skill_profile: SkillProfile
    ) -> LearningPath:
        """
        Generate a personalized learning path.
        
        Args:
            user_id: User ID
            learning_goal: User's learning goal
            skill_profile: User's skill profile
            
        Returns:
            Generated learning path
        """
        # Get concepts for the technology
        concepts = self._get_concepts_for_technology(
            skill_profile.technology,
            skill_profile.skill_level
        )
        
        # Order concepts by prerequisites
        ordered_concepts = self._order_by_prerequisites(concepts)
        
        # Create path concepts
        path_concepts = []
        for i, concept in enumerate(ordered_concepts):
            path_concept = PathConcept(
                concept_id=concept['id'],
                order=i
            )
            path_concepts.append(path_concept)
        
        # Estimate duration (10 hours per concept on average)
        estimated_duration = timedelta(hours=len(path_concepts) * 10)
        
        # Create learning path
        learning_path = LearningPath(
            id=str(uuid.uuid4()),
            user_id=user_id,
            goal=learning_goal,
            concepts=path_concepts,
            estimated_duration=estimated_duration,
            technology=skill_profile.technology
        )
        
        # Save to database
        self.db.learning_paths.insert_one(learning_path.to_dict())
        
        return learning_path
    
    def adapt_path(
        self,
        path_id: str,
        performance_data: Dict[str, Any]
    ) -> LearningPath:
        """
        Adapt learning path based on user performance.
        
        Args:
            path_id: Learning path ID
            performance_data: Performance metrics
            
        Returns:
            Updated learning path
        """
        # Get learning path
        path_data = self.db.learning_paths.find_one({'id': path_id})
        
        if not path_data:
            raise ValueError(f"Learning path {path_id} not found")
        
        learning_path = LearningPath.from_dict(path_data)
        
        # Analyze performance
        poor_performance_concepts = []
        for concept in learning_path.concepts:
            if concept.performance_score and concept.performance_score < 60:
                poor_performance_concepts.append(concept.concept_id)
        
        # Add review concepts for poor performance areas
        if poor_performance_concepts:
            # Find related concepts for review
            for concept_id in poor_performance_concepts:
                concept_data = self.db.concepts.find_one({'id': concept_id})
                if concept_data and concept_data.get('prerequisites'):
                    # Add prerequisite review
                    for prereq_id in concept_data['prerequisites']:
                        # Check if already in path
                        if not any(pc.concept_id == prereq_id for pc in learning_path.concepts):
                            review_concept = PathConcept(
                                concept_id=prereq_id,
                                order=learning_path.current_position + 1
                            )
                            learning_path.concepts.insert(
                                learning_path.current_position + 1,
                                review_concept
                            )
        
        # Update in database
        self.db.learning_paths.update_one(
            {'id': path_id},
            {'$set': learning_path.to_dict()}
        )
        
        return learning_path
    
    def get_next_concept(self, path_id: str) -> Optional[Dict[str, Any]]:
        """
        Get the next concept in the learning path.
        
        Args:
            path_id: Learning path ID
            
        Returns:
            Next concept dictionary or None
        """
        # Get learning path
        path_data = self.db.learning_paths.find_one({'id': path_id})
        
        if not path_data:
            return None
        
        learning_path = LearningPath.from_dict(path_data)
        next_concept = learning_path.get_next_concept()
        
        if not next_concept:
            return None
        
        # Get concept details
        concept_data = self.db.concepts.find_one({'id': next_concept.concept_id})
        
        if not concept_data:
            return None
        
        concept_data.pop('_id', None)
        
        return {
            'concept': concept_data,
            'path_concept': next_concept.to_dict(),
            'position': learning_path.current_position + 1,
            'total_concepts': len(learning_path.concepts)
        }
    
    def _get_concepts_for_technology(
        self,
        technology: str,
        skill_level: SkillLevel
    ) -> List[Dict[str, Any]]:
        """Get concepts appropriate for technology and skill level."""
        # Query concepts
        query = {'technology': technology}
        
        # Filter by difficulty based on skill level
        if skill_level == SkillLevel.BEGINNER:
            query['difficulty'] = {'$in': ['beginner', 'intermediate']}
        elif skill_level == SkillLevel.INTERMEDIATE:
            query['difficulty'] = {'$in': ['intermediate', 'advanced']}
        else:
            query['difficulty'] = {'$in': ['advanced', 'expert']}
        
        concepts = list(self.db.concepts.find(query))
        
        # Remove MongoDB _id
        for concept in concepts:
            concept.pop('_id', None)
        
        return concepts
    
    def _order_by_prerequisites(self, concepts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Order concepts so prerequisites come first.
        Uses topological sort.
        """
        # Build dependency graph
        concept_map = {c['id']: c for c in concepts}
        in_degree = {c['id']: 0 for c in concepts}
        
        # Calculate in-degrees
        for concept in concepts:
            for prereq_id in concept.get('prerequisites', []):
                if prereq_id in in_degree:
                    in_degree[concept['id']] += 1
        
        # Topological sort
        ordered = []
        queue = [cid for cid, degree in in_degree.items() if degree == 0]
        
        while queue:
            current_id = queue.pop(0)
            ordered.append(concept_map[current_id])
            
            # Reduce in-degree for dependent concepts
            for concept in concepts:
                if current_id in concept.get('prerequisites', []):
                    in_degree[concept['id']] -= 1
                    if in_degree[concept['id']] == 0:
                        queue.append(concept['id'])
        
        # Add any remaining concepts (cycles or disconnected)
        for concept in concepts:
            if concept not in ordered:
                ordered.append(concept)
        
        return ordered
    
    def _update_user_skill_profile(self, user_id: str, skill_profile: SkillProfile) -> None:
        """Update user's skill profile in database."""
        user = self.db.users.find_one({'id': user_id})
        
        if not user:
            return
        
        # Update or add skill profile
        skill_profiles = user.get('skill_profiles', [])
        
        # Check if profile for this technology exists
        found = False
        for i, profile in enumerate(skill_profiles):
            if profile.get('technology') == skill_profile.technology:
                skill_profiles[i] = skill_profile.to_dict()
                found = True
                break
        
        if not found:
            skill_profiles.append(skill_profile.to_dict())
        
        # Update user
        self.db.users.update_one(
            {'id': user_id},
            {'$set': {'skill_profiles': skill_profiles}}
        )
