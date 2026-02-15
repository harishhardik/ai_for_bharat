"""
AI Client for integrating with external NLP APIs (OpenAI, Anthropic, etc.).
"""
import os
import time
import json
from typing import Dict, Any, Optional
from functools import lru_cache


class AIClient:
    """
    Client for interacting with external AI APIs.
    Supports OpenAI, Anthropic, and can be extended for other providers.
    """
    
    def __init__(self, provider: str = 'openai', api_key: Optional[str] = None):
        """
        Initialize AI client.
        
        Args:
            provider: AI provider ('openai', 'anthropic', 'local')
            api_key: API key for the provider
        """
        self.provider = provider.lower()
        self.api_key = api_key or os.getenv(f'{provider.upper()}_API_KEY')
        self.base_url = self._get_base_url()
        self.max_retries = 3
        self.retry_delay = 1  # seconds
        self.cache = {}
    
    def _get_base_url(self) -> str:
        """Get base URL for the provider."""
        urls = {
            'openai': 'https://api.openai.com/v1',
            'anthropic': 'https://api.anthropic.com/v1',
            'local': 'http://localhost:8000'
        }
        return urls.get(self.provider, urls['openai'])
    
    def generate_completion(
        self,
        prompt: str,
        max_tokens: int = 500,
        temperature: float = 0.7,
        system_message: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate a completion from the AI model.
        
        Args:
            prompt: The prompt to send to the model
            max_tokens: Maximum tokens in response
            temperature: Sampling temperature (0-1)
            system_message: System message for context
            
        Returns:
            Response dictionary with 'text' and metadata
        """
        # Check cache first
        cache_key = f"{prompt}:{max_tokens}:{temperature}"
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        # Simulate API call (in production, use actual API)
        # This is a placeholder that would be replaced with real API calls
        try:
            if self.provider == 'openai':
                response = self._call_openai(prompt, max_tokens, temperature, system_message)
            elif self.provider == 'anthropic':
                response = self._call_anthropic(prompt, max_tokens, temperature, system_message)
            else:
                response = self._call_local(prompt, max_tokens, temperature, system_message)
            
            # Cache the response
            self.cache[cache_key] = response
            
            return response
            
        except Exception as e:
            # Return fallback response on error
            return {
                'text': f"I apologize, but I'm having trouble generating a response right now. "
                       f"Please try again later. Error: {str(e)}",
                'error': str(e),
                'provider': self.provider
            }
    
    def _call_openai(
        self,
        prompt: str,
        max_tokens: int,
        temperature: float,
        system_message: Optional[str]
    ) -> Dict[str, Any]:
        """
        Call OpenAI API (placeholder implementation).
        
        In production, this would use the openai library:
        ```python
        import openai
        openai.api_key = self.api_key
        response = openai.ChatCompletion.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": system_message or "You are a helpful programming tutor."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=max_tokens,
            temperature=temperature
        )
        return {
            'text': response.choices[0].message.content,
            'provider': 'openai',
            'model': 'gpt-4',
            'tokens_used': response.usage.total_tokens
        }
        ```
        """
        # Placeholder response
        return {
            'text': f"[OpenAI Response] {prompt[:100]}... (API integration pending)",
            'provider': 'openai',
            'model': 'gpt-4',
            'tokens_used': max_tokens
        }
    
    def _call_anthropic(
        self,
        prompt: str,
        max_tokens: int,
        temperature: float,
        system_message: Optional[str]
    ) -> Dict[str, Any]:
        """
        Call Anthropic API (placeholder implementation).
        
        In production, this would use the anthropic library:
        ```python
        import anthropic
        client = anthropic.Anthropic(api_key=self.api_key)
        message = client.messages.create(
            model="claude-3-opus-20240229",
            max_tokens=max_tokens,
            temperature=temperature,
            system=system_message or "You are a helpful programming tutor.",
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        return {
            'text': message.content[0].text,
            'provider': 'anthropic',
            'model': 'claude-3-opus',
            'tokens_used': message.usage.input_tokens + message.usage.output_tokens
        }
        ```
        """
        # Placeholder response
        return {
            'text': f"[Anthropic Response] {prompt[:100]}... (API integration pending)",
            'provider': 'anthropic',
            'model': 'claude-3-opus',
            'tokens_used': max_tokens
        }
    
    def _call_local(
        self,
        prompt: str,
        max_tokens: int,
        temperature: float,
        system_message: Optional[str]
    ) -> Dict[str, Any]:
        """
        Call local model API (placeholder implementation).
        """
        # Placeholder response
        return {
            'text': f"[Local Model Response] {prompt[:100]}... (Local model integration pending)",
            'provider': 'local',
            'model': 'local-llm',
            'tokens_used': max_tokens
        }
    
    def retry_with_backoff(self, func, *args, **kwargs):
        """
        Retry a function with exponential backoff.
        
        Args:
            func: Function to retry
            *args: Function arguments
            **kwargs: Function keyword arguments
            
        Returns:
            Function result
        """
        for attempt in range(self.max_retries):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                if attempt == self.max_retries - 1:
                    raise e
                time.sleep(self.retry_delay * (2 ** attempt))
        
        return None
    
    def clear_cache(self):
        """Clear the response cache."""
        self.cache.clear()
    
    def get_cache_size(self) -> int:
        """Get number of cached responses."""
        return len(self.cache)


# Enhanced NLP Service with AI integration
class EnhancedNLPService:
    """
    Enhanced NLP service that uses external AI APIs.
    """
    
    def __init__(self, provider: str = 'openai', api_key: Optional[str] = None):
        """
        Initialize enhanced NLP service.
        
        Args:
            provider: AI provider to use
            api_key: API key for the provider
        """
        self.ai_client = AIClient(provider, api_key)
        self.use_ai = bool(api_key or os.getenv(f'{provider.upper()}_API_KEY'))
    
    def generate_explanation(
        self,
        concept: str,
        skill_level: str,
        context: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Generate an AI-powered explanation.
        
        Args:
            concept: Concept to explain
            skill_level: User's skill level
            context: Additional context
            
        Returns:
            Generated explanation
        """
        if not self.use_ai:
            # Fallback to template-based
            from backend.services.nlp_service import NLPModelService
            basic_service = NLPModelService()
            from backend.models.skill_profile import SkillLevel
            return basic_service.generate_explanation(
                concept,
                SkillLevel(skill_level),
                context
            )
        
        # Build prompt for AI
        system_message = (
            f"You are a helpful programming tutor. Explain concepts clearly "
            f"for {skill_level} level learners. Use simple language and examples."
        )
        
        prompt = f"Explain the concept of '{concept}' to a {skill_level} level programmer."
        
        if context and context.get('technology'):
            prompt += f" Focus on how it's used in {context['technology']}."
        
        response = self.ai_client.generate_completion(
            prompt=prompt,
            max_tokens=500,
            temperature=0.7,
            system_message=system_message
        )
        
        return response.get('text', 'Unable to generate explanation.')
    
    def generate_code_analysis(
        self,
        code: str,
        language: str
    ) -> Dict[str, Any]:
        """
        Generate AI-powered code analysis.
        
        Args:
            code: Code to analyze
            language: Programming language
            
        Returns:
            Analysis results
        """
        if not self.use_ai:
            return {
                'errors': [],
                'improvements': [],
                'quality_score': 75.0
            }
        
        prompt = f"""Analyze this {language} code and provide:
1. Syntax errors (if any)
2. Logical issues
3. Improvement suggestions
4. Overall quality score (0-100)

Code:
```{language}
{code}
```

Respond in JSON format."""
        
        response = self.ai_client.generate_completion(
            prompt=prompt,
            max_tokens=800,
            temperature=0.3
        )
        
        try:
            # Parse JSON response
            result = json.loads(response.get('text', '{}'))
            return result
        except:
            return {
                'errors': [],
                'improvements': ['Unable to analyze code at this time'],
                'quality_score': 50.0
            }
