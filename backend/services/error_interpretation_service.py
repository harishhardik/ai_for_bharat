"""
Error Interpretation Service for analyzing and explaining code errors.
"""
import re
from typing import List, Dict, Any, Optional
from backend.models.code_snippet import ProgrammingLanguage


class RootCause:
    """Represents a root cause of an error."""
    
    def __init__(self, cause: str, likelihood: float, explanation: str):
        self.cause = cause
        self.likelihood = likelihood  # 0.0 to 1.0
        self.explanation = explanation
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'cause': self.cause,
            'likelihood': self.likelihood,
            'explanation': self.explanation
        }


class FixStep:
    """Represents a step to fix an error."""
    
    def __init__(self, order: int, instruction: str, code_example: Optional[str] = None):
        self.order = order
        self.instruction = instruction
        self.code_example = code_example
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'order': self.order,
            'instruction': self.instruction,
            'code_example': self.code_example
        }


class ErrorAnalysis:
    """Represents the analysis of an error."""
    
    def __init__(
        self,
        error_type: str,
        error_message: str,
        line_number: Optional[int] = None,
        beginner_explanation: Optional[str] = None,
        root_causes: Optional[List[RootCause]] = None,
        fix_steps: Optional[List[FixStep]] = None
    ):
        self.error_type = error_type
        self.error_message = error_message
        self.line_number = line_number
        self.beginner_explanation = beginner_explanation
        self.root_causes = root_causes or []
        self.fix_steps = fix_steps or []
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'error_type': self.error_type,
            'error_message': self.error_message,
            'line_number': self.line_number,
            'beginner_explanation': self.beginner_explanation,
            'root_causes': [rc.to_dict() for rc in self.root_causes],
            'fix_steps': [fs.to_dict() for fs in self.fix_steps]
        }


class ErrorInterpretationService:
    """
    Service for interpreting and explaining code errors.
    """
    
    def __init__(self):
        self.error_patterns = self._load_error_patterns()
    
    def _load_error_patterns(self) -> Dict[str, Dict[str, Any]]:
        """Load common error patterns and their explanations."""
        return {
            'SyntaxError': {
                'beginner_explanation': 'A syntax error means you wrote code that Python doesn\'t understand. '
                                      'It\'s like a spelling or grammar mistake in your code.',
                'common_causes': [
                    'Missing or extra parentheses, brackets, or quotes',
                    'Incorrect indentation',
                    'Missing colons after if, for, while, def statements',
                    'Using reserved keywords as variable names'
                ]
            },
            'NameError': {
                'beginner_explanation': 'A name error means you\'re trying to use a variable or function that '
                                      'doesn\'t exist or hasn\'t been defined yet.',
                'common_causes': [
                    'Typo in variable or function name',
                    'Using a variable before defining it',
                    'Variable is out of scope',
                    'Forgot to import a module'
                ]
            },
            'TypeError': {
                'beginner_explanation': 'A type error means you\'re trying to do something with the wrong type of data. '
                                      'For example, trying to add a number to text.',
                'common_causes': [
                    'Mixing incompatible data types',
                    'Wrong number of arguments to a function',
                    'Trying to use a method that doesn\'t exist for that type',
                    'Attempting to modify an immutable object'
                ]
            },
            'IndexError': {
                'beginner_explanation': 'An index error means you\'re trying to access a position in a list that doesn\'t exist.',
                'common_causes': [
                    'Index is larger than the list length',
                    'Using negative index incorrectly',
                    'List is empty',
                    'Off-by-one error in loop'
                ]
            },
            'KeyError': {
                'beginner_explanation': 'A key error means you\'re trying to access a dictionary key that doesn\'t exist.',
                'common_causes': [
                    'Typo in key name',
                    'Key was never added to the dictionary',
                    'Case sensitivity issue',
                    'Using wrong data structure'
                ]
            },
            'AttributeError': {
                'beginner_explanation': 'An attribute error means you\'re trying to use a method or property that '
                                      'doesn\'t exist for that object.',
                'common_causes': [
                    'Typo in method or attribute name',
                    'Object is None',
                    'Wrong object type',
                    'Attribute doesn\'t exist for that class'
                ]
            },
            'IndentationError': {
                'beginner_explanation': 'An indentation error means your code isn\'t properly indented. '
                                      'Python uses indentation to understand code structure.',
                'common_causes': [
                    'Mixing tabs and spaces',
                    'Inconsistent indentation levels',
                    'Missing indentation after colon',
                    'Extra indentation'
                ]
            }
        }
    
    def interpret_error(
        self,
        error_message: str,
        code: str,
        language: ProgrammingLanguage
    ) -> ErrorAnalysis:
        """
        Interpret an error message and provide analysis.
        
        Args:
            error_message: The error message
            code: The code that produced the error
            language: Programming language
            
        Returns:
            Error analysis
        """
        # Extract error type and details
        error_type = self._extract_error_type(error_message)
        line_number = self._extract_line_number(error_message)
        
        # Get beginner-friendly explanation
        beginner_explanation = self.explain_for_beginners(error_type, error_message)
        
        # Identify root causes
        root_causes = self.identify_root_cause(error_type, error_message, code, language)
        
        # Generate fix steps
        fix_steps = self.generate_fix_steps(root_causes[0] if root_causes else None, code, language)
        
        return ErrorAnalysis(
            error_type=error_type,
            error_message=error_message,
            line_number=line_number,
            beginner_explanation=beginner_explanation,
            root_causes=root_causes,
            fix_steps=fix_steps
        )
    
    def identify_root_cause(
        self,
        error_type: str,
        error_message: str,
        code: str,
        language: ProgrammingLanguage
    ) -> List[RootCause]:
        """
        Identify possible root causes of an error.
        
        Args:
            error_type: Type of error
            error_message: Error message
            code: Source code
            language: Programming language
            
        Returns:
            List of root causes ranked by likelihood
        """
        root_causes = []
        
        # Get common causes for this error type
        pattern = self.error_patterns.get(error_type, {})
        common_causes = pattern.get('common_causes', [])
        
        # Analyze code to determine likelihood
        for cause in common_causes:
            likelihood = self._calculate_likelihood(cause, error_message, code)
            root_causes.append(RootCause(
                cause=cause,
                likelihood=likelihood,
                explanation=self._explain_cause(cause, error_message)
            ))
        
        # Sort by likelihood (highest first)
        root_causes.sort(key=lambda x: x.likelihood, reverse=True)
        
        return root_causes
    
    def generate_fix_steps(
        self,
        root_cause: Optional[RootCause],
        code: str,
        language: ProgrammingLanguage
    ) -> List[FixStep]:
        """
        Generate step-by-step fix instructions.
        
        Args:
            root_cause: The identified root cause
            code: Source code
            language: Programming language
            
        Returns:
            List of fix steps
        """
        if not root_cause:
            return [FixStep(
                order=1,
                instruction="Review the error message carefully and check the line number indicated."
            )]
        
        steps = []
        cause_lower = root_cause.cause.lower()
        
        if 'parentheses' in cause_lower or 'brackets' in cause_lower:
            steps.append(FixStep(
                order=1,
                instruction="Check that all opening parentheses ( have matching closing parentheses )"
            ))
            steps.append(FixStep(
                order=2,
                instruction="Count the parentheses in your code to ensure they're balanced"
            ))
        elif 'indentation' in cause_lower:
            steps.append(FixStep(
                order=1,
                instruction="Check the indentation of the line mentioned in the error"
            ))
            steps.append(FixStep(
                order=2,
                instruction="Make sure you're using consistent indentation (either all spaces or all tabs)"
            ))
            steps.append(FixStep(
                order=3,
                instruction="Verify that code blocks after colons (:) are indented"
            ))
        elif 'variable' in cause_lower or 'defined' in cause_lower:
            steps.append(FixStep(
                order=1,
                instruction="Check the spelling of the variable name"
            ))
            steps.append(FixStep(
                order=2,
                instruction="Make sure the variable is defined before you use it"
            ))
            steps.append(FixStep(
                order=3,
                instruction="Check if the variable is in the correct scope"
            ))
        else:
            steps.append(FixStep(
                order=1,
                instruction=f"Address the issue: {root_cause.cause}"
            ))
            steps.append(FixStep(
                order=2,
                instruction="Test your code after making the fix"
            ))
        
        return steps
    
    def explain_for_beginners(self, error_type: str, error_message: str) -> str:
        """
        Generate a beginner-friendly explanation of an error.
        
        Args:
            error_type: Type of error
            error_message: Error message
            
        Returns:
            Beginner-friendly explanation
        """
        pattern = self.error_patterns.get(error_type, {})
        base_explanation = pattern.get(
            'beginner_explanation',
            'An error occurred in your code. This means something isn\'t quite right and needs to be fixed.'
        )
        
        # Add specific details from error message
        if 'line' in error_message.lower():
            line_match = re.search(r'line (\d+)', error_message, re.IGNORECASE)
            if line_match:
                line_num = line_match.group(1)
                base_explanation += f"\n\nThe error is on line {line_num} of your code."
        
        return base_explanation
    
    def _extract_error_type(self, error_message: str) -> str:
        """Extract error type from error message."""
        # Common error types
        error_types = [
            'SyntaxError', 'NameError', 'TypeError', 'IndexError',
            'KeyError', 'AttributeError', 'ValueError', 'IndentationError',
            'ImportError', 'ZeroDivisionError', 'FileNotFoundError'
        ]
        
        for error_type in error_types:
            if error_type in error_message:
                return error_type
        
        return 'UnknownError'
    
    def _extract_line_number(self, error_message: str) -> Optional[int]:
        """Extract line number from error message."""
        match = re.search(r'line (\d+)', error_message, re.IGNORECASE)
        if match:
            return int(match.group(1))
        return None
    
    def _calculate_likelihood(self, cause: str, error_message: str, code: str) -> float:
        """Calculate likelihood of a cause being the root cause."""
        likelihood = 0.5  # Base likelihood
        
        cause_lower = cause.lower()
        error_lower = error_message.lower()
        code_lower = code.lower()
        
        # Increase likelihood based on keywords in error message
        if any(word in error_lower for word in cause_lower.split()):
            likelihood += 0.3
        
        # Analyze code for specific patterns
        if 'parentheses' in cause_lower:
            if code.count('(') != code.count(')'):
                likelihood += 0.4
        elif 'indentation' in cause_lower:
            lines = code.split('\n')
            if any(line.startswith('\t') for line in lines) and any(line.startswith(' ') for line in lines):
                likelihood += 0.4
        
        return min(1.0, likelihood)
    
    def _explain_cause(self, cause: str, error_message: str) -> str:
        """Generate explanation for a specific cause."""
        return f"This error might be caused by: {cause}. Check your code carefully for this issue."
