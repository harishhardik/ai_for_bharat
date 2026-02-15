"""
NLP Model Service for generating explanations and analyzing text.
"""
import re
from typing import Dict, Any, Optional
from backend.models.skill_profile import SkillLevel


class NLPModelService:
    """
    Service for natural language processing and text generation.
    Initially uses template-based responses, can be upgraded to use external AI APIs.
    """
    
    def __init__(self):
        self.templates = self._load_templates()
    
    def _load_templates(self) -> Dict[str, Any]:
        """Load explanation templates for different skill levels."""
        return {
            'beginner': {
                'prefix': 'Let me explain this in simple terms: ',
                'complexity': 'low',
                'examples': True
            },
            'intermediate': {
                'prefix': 'Here\'s an explanation: ',
                'complexity': 'medium',
                'examples': True
            },
            'advanced': {
                'prefix': 'Technical explanation: ',
                'complexity': 'high',
                'examples': False
            }
        }
    
    def generate_explanation(
        self,
        concept: str,
        skill_level: SkillLevel,
        context: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Generate an explanation for a concept based on skill level.
        
        Args:
            concept: The concept to explain
            skill_level: User's skill level
            context: Additional context for the explanation
            
        Returns:
            Generated explanation text
        """
        template = self.templates.get(skill_level.value, self.templates['beginner'])
        
        # Template-based explanation (will be replaced with AI in task 5.2)
        explanation = f"{template['prefix']}{concept} is a fundamental concept in programming. "
        
        if skill_level == SkillLevel.BEGINNER:
            explanation += f"Think of {concept} as a building block that helps you create programs. "
            explanation += "It's like learning the alphabet before writing sentences."
        elif skill_level == SkillLevel.INTERMEDIATE:
            explanation += f"{concept} allows you to structure your code more effectively. "
            explanation += "Understanding this concept will help you write better, more maintainable code."
        else:  # ADVANCED
            explanation += f"{concept} is an advanced programming paradigm. "
            explanation += "It provides powerful abstractions for complex problem-solving."
        
        if template['examples'] and context and context.get('technology'):
            explanation += f"\n\nIn {context['technology']}, this is commonly used for various applications."
        
        return explanation
    
    def simplify_text(
        self,
        technical_text: str,
        target_level: SkillLevel
    ) -> str:
        """
        Simplify technical text for a target skill level.
        
        Args:
            technical_text: The text to simplify
            target_level: Target skill level
            
        Returns:
            Simplified text
        """
        if target_level == SkillLevel.BEGINNER:
            # Replace technical jargon with simpler terms
            simplified = technical_text
            jargon_map = {
                'instantiate': 'create',
                'invoke': 'call',
                'implement': 'build',
                'encapsulation': 'bundling data and methods',
                'polymorphism': 'using one interface for different types',
                'abstraction': 'hiding complex details'
            }
            
            for technical, simple in jargon_map.items():
                simplified = re.sub(
                    r'\b' + technical + r'\b',
                    simple,
                    simplified,
                    flags=re.IGNORECASE
                )
            
            return simplified
        
        return technical_text
    
    def generate_analogy(
        self,
        concept: str,
        domain: str = 'everyday life'
    ) -> str:
        """
        Generate an analogy to explain a concept.
        
        Args:
            concept: The concept to explain
            domain: The domain for the analogy
            
        Returns:
            Analogy text
        """
        # Template-based analogies (will be enhanced with AI)
        analogies = {
            'variable': f"A variable is like a labeled box where you can store things. "
                       f"You can put something in the box, look at what's inside, or replace it with something else.",
            'function': f"A function is like a recipe. You give it ingredients (inputs), "
                       f"it follows steps, and gives you a finished dish (output).",
            'class': f"A class is like a blueprint for a house. The blueprint defines what the house will look like, "
                    f"but you can build many houses from the same blueprint.",
            'loop': f"A loop is like doing laps around a track. You keep going around until you've completed "
                   f"the number of laps you planned.",
            'array': f"An array is like a row of mailboxes. Each mailbox has a number and can hold one item.",
        }
        
        concept_lower = concept.lower()
        for key, analogy in analogies.items():
            if key in concept_lower:
                return analogy
        
        return f"Think of {concept} as a tool that helps you organize and manage your code more effectively."
    
    def calculate_readability_score(self, text: str) -> float:
        """
        Calculate Flesch-Kincaid readability score.
        
        Args:
            text: Text to analyze
            
        Returns:
            Readability score (0-100, higher is easier to read)
        """
        # Simple readability calculation
        sentences = len(re.split(r'[.!?]+', text))
        words = len(text.split())
        syllables = self._count_syllables(text)
        
        if sentences == 0 or words == 0:
            return 0.0
        
        # Flesch Reading Ease formula
        score = 206.835 - 1.015 * (words / sentences) - 84.6 * (syllables / words)
        
        # Clamp between 0 and 100
        return max(0.0, min(100.0, score))
    
    def _count_syllables(self, text: str) -> int:
        """
        Estimate syllable count in text.
        
        Args:
            text: Text to analyze
            
        Returns:
            Estimated syllable count
        """
        # Simple syllable counting (vowel groups)
        text = text.lower()
        vowels = 'aeiouy'
        syllable_count = 0
        previous_was_vowel = False
        
        for char in text:
            is_vowel = char in vowels
            if is_vowel and not previous_was_vowel:
                syllable_count += 1
            previous_was_vowel = is_vowel
        
        # Adjust for silent e
        if text.endswith('e'):
            syllable_count -= 1
        
        # Ensure at least one syllable per word
        words = len(text.split())
        if syllable_count < words:
            syllable_count = words
        
        return syllable_count
    
    def validate_response_quality(self, response: str) -> Dict[str, Any]:
        """
        Validate the quality of a generated response.
        
        Args:
            response: The response to validate
            
        Returns:
            Quality metrics dictionary
        """
        word_count = len(response.split())
        readability = self.calculate_readability_score(response)
        
        # Quality checks
        has_minimum_length = word_count >= 20
        is_readable = readability >= 30  # Reasonable readability threshold
        has_no_placeholders = '[' not in response and '{' not in response
        
        quality_score = 0.0
        if has_minimum_length:
            quality_score += 0.4
        if is_readable:
            quality_score += 0.4
        if has_no_placeholders:
            quality_score += 0.2
        
        return {
            'quality_score': quality_score,
            'word_count': word_count,
            'readability_score': readability,
            'is_valid': quality_score >= 0.6,
            'issues': []
        }
