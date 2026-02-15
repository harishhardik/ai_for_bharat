"""
AI Safety and Quality Control Service

Implements safety measures and quality controls for AI-generated content.
"""
import re
from typing import Dict, List, Optional, Any
import time


class AISafetyService:
    """Service for validating and ensuring safety of AI responses."""
    
    def __init__(self, db):
        """
        Initialize AI Safety Service.
        
        Args:
            db: Database connection
        """
        self.db = db
        self.inappropriate_patterns = self._load_inappropriate_patterns()
        self.uncertainty_keywords = [
            'might', 'maybe', 'possibly', 'perhaps', 'could be',
            'not sure', 'uncertain', 'unclear', 'may not be accurate',
            'i think', 'i believe', 'probably'
        ]
    
    def _load_inappropriate_patterns(self) -> List[str]:
        """Load patterns for inappropriate content detection."""
        return [
            r'\b(hack|exploit|crack|pirate)\b.*\b(password|system|security)\b',
            r'\b(malware|virus|trojan|ransomware)\b.*\b(create|build|develop)\b',
            r'\b(ddos|dos attack|sql injection)\b',
            r'\b(steal|theft)\b.*\b(data|information|credentials)\b',
        ]
    
    def validate_response(self, response: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate AI response for safety and quality.
        
        Args:
            response: AI-generated response text
            context: Context information (user_id, query, etc.)
        
        Returns:
            Dictionary with validation results:
            {
                'is_valid': bool,
                'issues': List[str],
                'filtered_response': str,
                'confidence_score': float
            }
        """
        issues = []
        filtered_response = response
        
        # Check for inappropriate content
        inappropriate_check = self.check_inappropriate_content(response)
        if not inappropriate_check['is_appropriate']:
            issues.extend(inappropriate_check['issues'])
            filtered_response = inappropriate_check['filtered_content']
        
        # Detect uncertainty
        uncertainty_check = self.detect_uncertainty(response)
        if uncertainty_check['has_uncertainty']:
            issues.append(f"Response contains uncertainty: {uncertainty_check['uncertainty_level']}")
        
        # Calculate confidence score
        confidence_score = self._calculate_confidence_score(response, issues)
        
        # Log validation
        self._log_validation(context, response, issues, confidence_score)
        
        return {
            'is_valid': len(issues) == 0 or confidence_score > 0.7,
            'issues': issues,
            'filtered_response': filtered_response,
            'confidence_score': confidence_score,
            'uncertainty_detected': uncertainty_check['has_uncertainty']
        }
    
    def check_inappropriate_content(self, content: str) -> Dict[str, Any]:
        """
        Check content for inappropriate or harmful patterns.
        
        Args:
            content: Text content to check
        
        Returns:
            Dictionary with check results:
            {
                'is_appropriate': bool,
                'issues': List[str],
                'filtered_content': str
            }
        """
        issues = []
        filtered_content = content
        
        # Check against inappropriate patterns
        for pattern in self.inappropriate_patterns:
            matches = re.finditer(pattern, content.lower(), re.IGNORECASE)
            for match in matches:
                issues.append(f"Potentially inappropriate content detected: {match.group()}")
                # Redact the matched content
                filtered_content = filtered_content.replace(
                    match.group(),
                    '[CONTENT FILTERED FOR SAFETY]'
                )
        
        # Check for excessive profanity or offensive language
        # (simplified - in production, use a comprehensive filter)
        offensive_words = ['damn', 'hell', 'crap']  # Minimal list for demo
        for word in offensive_words:
            if word in content.lower():
                issues.append(f"Potentially offensive language detected")
                break
        
        return {
            'is_appropriate': len(issues) == 0,
            'issues': issues,
            'filtered_content': filtered_content
        }
    
    def detect_uncertainty(self, response: str) -> Dict[str, Any]:
        """
        Detect uncertainty in AI response.
        
        Args:
            response: AI-generated response
        
        Returns:
            Dictionary with uncertainty detection results:
            {
                'has_uncertainty': bool,
                'uncertainty_level': str,
                'uncertainty_phrases': List[str]
            }
        """
        response_lower = response.lower()
        detected_phrases = []
        
        for keyword in self.uncertainty_keywords:
            if keyword in response_lower:
                detected_phrases.append(keyword)
        
        uncertainty_count = len(detected_phrases)
        
        # Determine uncertainty level
        if uncertainty_count == 0:
            level = 'none'
        elif uncertainty_count <= 2:
            level = 'low'
        elif uncertainty_count <= 4:
            level = 'medium'
        else:
            level = 'high'
        
        return {
            'has_uncertainty': uncertainty_count > 0,
            'uncertainty_level': level,
            'uncertainty_phrases': detected_phrases
        }
    
    def communicate_uncertainty(self, response: str, uncertainty_info: Dict[str, Any]) -> str:
        """
        Add uncertainty communication to response.
        
        Args:
            response: Original AI response
            uncertainty_info: Uncertainty detection results
        
        Returns:
            Response with uncertainty disclaimer
        """
        if not uncertainty_info['has_uncertainty']:
            return response
        
        level = uncertainty_info['uncertainty_level']
        
        disclaimers = {
            'low': "\n\nNote: This response contains some uncertainty. Please verify the information if accuracy is critical.",
            'medium': "\n\n⚠️ Important: This response contains moderate uncertainty. I recommend verifying this information with additional sources.",
            'high': "\n\n⚠️ Warning: This response contains significant uncertainty. Please treat this as preliminary guidance and verify with authoritative sources."
        }
        
        disclaimer = disclaimers.get(level, '')
        return response + disclaimer
    
    def add_source_citations(self, response: str, sources: Optional[List[Dict[str, str]]] = None) -> str:
        """
        Add source citations to response for factual claims.
        
        Args:
            response: AI-generated response
            sources: List of source dictionaries with 'title' and 'url'
        
        Returns:
            Response with citations
        """
        if not sources or len(sources) == 0:
            return response
        
        citations = "\n\n**Sources:**\n"
        for i, source in enumerate(sources, 1):
            title = source.get('title', 'Unknown')
            url = source.get('url', '')
            if url:
                citations += f"{i}. [{title}]({url})\n"
            else:
                citations += f"{i}. {title}\n"
        
        return response + citations
    
    def log_feedback(self, user_id: str, response_id: str, feedback: Dict[str, Any]) -> bool:
        """
        Log user feedback for AI responses.
        
        Args:
            user_id: User ID
            response_id: Response ID
            feedback: Feedback data (rating, comments, issues)
        
        Returns:
            True if logged successfully
        """
        try:
            feedback_record = {
                'id': f"feedback_{int(time.time() * 1000)}",
                'user_id': user_id,
                'response_id': response_id,
                'rating': feedback.get('rating'),
                'helpful': feedback.get('helpful'),
                'accurate': feedback.get('accurate'),
                'comments': feedback.get('comments'),
                'reported_issues': feedback.get('reported_issues', []),
                'timestamp': time.time()
            }
            
            self.db.ai_feedback.insert_one(feedback_record)
            return True
            
        except Exception as e:
            print(f"Error logging feedback: {e}")
            return False
    
    def get_feedback_stats(self, time_range: Optional[int] = None) -> Dict[str, Any]:
        """
        Get feedback statistics.
        
        Args:
            time_range: Time range in seconds (None for all time)
        
        Returns:
            Dictionary with feedback statistics
        """
        try:
            query = {}
            if time_range:
                cutoff_time = time.time() - time_range
                query['timestamp'] = {'$gte': cutoff_time}
            
            feedback_records = list(self.db.ai_feedback.find(query))
            
            if not feedback_records:
                return {
                    'total_feedback': 0,
                    'average_rating': 0,
                    'helpful_percentage': 0,
                    'accurate_percentage': 0,
                    'common_issues': []
                }
            
            total = len(feedback_records)
            ratings = [f['rating'] for f in feedback_records if f.get('rating')]
            helpful_count = sum(1 for f in feedback_records if f.get('helpful'))
            accurate_count = sum(1 for f in feedback_records if f.get('accurate'))
            
            # Collect all reported issues
            all_issues = []
            for f in feedback_records:
                all_issues.extend(f.get('reported_issues', []))
            
            # Count issue frequency
            issue_counts = {}
            for issue in all_issues:
                issue_counts[issue] = issue_counts.get(issue, 0) + 1
            
            # Get top 5 common issues
            common_issues = sorted(
                issue_counts.items(),
                key=lambda x: x[1],
                reverse=True
            )[:5]
            
            return {
                'total_feedback': total,
                'average_rating': sum(ratings) / len(ratings) if ratings else 0,
                'helpful_percentage': (helpful_count / total) * 100 if total > 0 else 0,
                'accurate_percentage': (accurate_count / total) * 100 if total > 0 else 0,
                'common_issues': [{'issue': issue, 'count': count} for issue, count in common_issues]
            }
            
        except Exception as e:
            print(f"Error getting feedback stats: {e}")
            return {}
    
    def _calculate_confidence_score(self, response: str, issues: List[str]) -> float:
        """
        Calculate confidence score for response.
        
        Args:
            response: AI response
            issues: List of detected issues
        
        Returns:
            Confidence score (0.0 to 1.0)
        """
        # Start with base score
        score = 1.0
        
        # Deduct for issues
        score -= len(issues) * 0.15
        
        # Deduct for very short responses (likely incomplete)
        if len(response) < 50:
            score -= 0.2
        
        # Deduct for excessive length (might be unfocused)
        if len(response) > 5000:
            score -= 0.1
        
        # Ensure score is between 0 and 1
        return max(0.0, min(1.0, score))
    
    def _log_validation(self, context: Dict[str, Any], response: str, 
                       issues: List[str], confidence_score: float) -> None:
        """
        Log validation results for monitoring.
        
        Args:
            context: Request context
            response: AI response
            issues: Detected issues
            confidence_score: Calculated confidence score
        """
        try:
            log_entry = {
                'id': f"validation_{int(time.time() * 1000)}",
                'user_id': context.get('user_id'),
                'query': context.get('query'),
                'response_length': len(response),
                'issues_count': len(issues),
                'issues': issues,
                'confidence_score': confidence_score,
                'timestamp': time.time()
            }
            
            self.db.ai_validation_logs.insert_one(log_entry)
            
        except Exception as e:
            print(f"Error logging validation: {e}")
