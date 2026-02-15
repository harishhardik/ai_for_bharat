"""
Code Analysis Engine for analyzing and debugging code.
"""
import uuid
from typing import Dict, Any, List, Optional
from datetime import datetime
from backend.services.code_parser import CodeParser
from backend.services.error_interpretation_service import ErrorInterpretationService
from backend.models.code_snippet import CodeSnippet, AnalysisResult, ProgrammingLanguage
from backend.database import get_database


class Improvement:
    """Represents a code improvement suggestion."""
    
    def __init__(
        self,
        type: str,
        priority: str,
        line_number: int,
        description: str,
        explanation: str,
        suggested_code: Optional[str] = None
    ):
        self.type = type
        self.priority = priority
        self.line_number = line_number
        self.description = description
        self.explanation = explanation
        self.suggested_code = suggested_code
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'type': self.type,
            'priority': self.priority,
            'line_number': self.line_number,
            'description': self.description,
            'explanation': self.explanation,
            'suggested_code': self.suggested_code
        }


class CodeAnalysisEngine:
    """
    Engine for analyzing code, detecting issues, and suggesting improvements.
    """
    
    def __init__(self, db):
        """
        Initialize the code analysis engine.
        
        Args:
            db: Database connection
        """
        self.db = db
        self.code_parser = CodeParser()
        self.error_interpreter = ErrorInterpretationService()
    
    def analyze_code(
        self,
        code: str,
        language: ProgrammingLanguage,
        user_id: str
    ) -> Dict[str, Any]:
        """
        Analyze code for errors, issues, and improvements.
        
        Args:
            code: Source code to analyze
            language: Programming language
            user_id: User ID
            
        Returns:
            Analysis results dictionary
        """
        # Parse code
        ast_tree = self.code_parser.parse(code, language)
        
        # Detect syntax errors
        syntax_errors = self.code_parser.detect_syntax_errors(code, language)
        
        # Identify patterns
        patterns = []
        if ast_tree:
            patterns = self.code_parser.identify_patterns(ast_tree, language)
        
        # Extract structure
        structure = None
        if ast_tree:
            structure = self.code_parser.extract_structure(ast_tree, language)
        
        # Generate improvements
        improvements = self.suggest_improvements(code, language, patterns)
        
        # Calculate quality score
        quality_score = self._calculate_quality_score(
            syntax_errors,
            patterns,
            improvements,
            structure
        )
        
        # Create analysis result
        analysis_result = {
            'syntax_errors': [e.to_dict() for e in syntax_errors],
            'logical_issues': [p.to_dict() for p in patterns],
            'improvements': [i.to_dict() for i in improvements],
            'overall_quality_score': quality_score,
            'structure': structure.to_dict() if structure else None,
            'analyzed_at': datetime.utcnow().isoformat()
        }
        
        return analysis_result
    
    def debug_code(
        self,
        code: str,
        error_message: str,
        language: ProgrammingLanguage,
        user_id: str
    ) -> Dict[str, Any]:
        """
        Debug code with an error message.
        
        Args:
            code: Source code
            error_message: Error message
            language: Programming language
            user_id: User ID
            
        Returns:
            Debug results dictionary
        """
        # Interpret the error
        error_analysis = self.error_interpreter.interpret_error(
            error_message,
            code,
            language
        )
        
        # Get context around error line
        context = self.get_context_help(code, error_analysis.line_number or 1, language)
        
        return {
            'error_analysis': error_analysis.to_dict(),
            'context': context,
            'debugged_at': datetime.utcnow().isoformat()
        }
    
    def suggest_improvements(
        self,
        code: str,
        language: ProgrammingLanguage,
        patterns: Optional[List] = None
    ) -> List[Improvement]:
        """
        Suggest code improvements.
        
        Args:
            code: Source code
            language: Programming language
            patterns: Identified code patterns
            
        Returns:
            List of improvements
        """
        improvements = []
        
        # Convert patterns to improvements
        if patterns:
            for pattern in patterns:
                improvements.append(Improvement(
                    type='BEST_PRACTICE',
                    priority='MEDIUM',
                    line_number=pattern.line,
                    description=pattern.description,
                    explanation=pattern.suggestion
                ))
        
        # Language-specific improvements
        if language == ProgrammingLanguage.PYTHON:
            improvements.extend(self._python_improvements(code))
        elif language == ProgrammingLanguage.JAVASCRIPT:
            improvements.extend(self._javascript_improvements(code))
        
        # Sort by priority
        priority_order = {'CRITICAL': 0, 'HIGH': 1, 'MEDIUM': 2, 'LOW': 3}
        improvements.sort(key=lambda x: priority_order.get(x.priority, 4))
        
        return improvements
    
    def get_context_help(
        self,
        code: str,
        line_number: int,
        language: ProgrammingLanguage
    ) -> Dict[str, Any]:
        """
        Get context-aware help for a specific line of code.
        
        Args:
            code: Source code
            line_number: Line number
            language: Programming language
            
        Returns:
            Context help dictionary
        """
        lines = code.split('\n')
        
        # Get surrounding lines
        start = max(0, line_number - 3)
        end = min(len(lines), line_number + 2)
        context_lines = lines[start:end]
        
        # Analyze the specific line
        target_line = lines[line_number - 1] if line_number <= len(lines) else ""
        
        # Provide context-specific help
        help_text = f"Looking at line {line_number}: `{target_line.strip()}`\n\n"
        
        # Check for common issues
        if not target_line.strip():
            help_text += "This line is empty. Make sure this is intentional."
        elif target_line.strip().startswith('#'):
            help_text += "This is a comment line."
        else:
            help_text += "This line contains executable code. "
            
            # Check for variables
            if '=' in target_line and not '==' in target_line:
                help_text += "It appears to be an assignment statement."
            elif 'def ' in target_line:
                help_text += "This defines a function."
            elif 'class ' in target_line:
                help_text += "This defines a class."
        
        return {
            'line_number': line_number,
            'target_line': target_line,
            'context_lines': context_lines,
            'help_text': help_text,
            'surrounding_context': {
                'start_line': start + 1,
                'end_line': end
            }
        }
    
    def _calculate_quality_score(
        self,
        syntax_errors: List,
        patterns: List,
        improvements: List,
        structure: Optional[Any]
    ) -> float:
        """Calculate overall code quality score (0-100)."""
        score = 100.0
        
        # Deduct for syntax errors
        score -= len(syntax_errors) * 20
        
        # Deduct for patterns/issues
        score -= len(patterns) * 5
        
        # Deduct for improvements needed
        for improvement in improvements:
            if improvement.priority == 'CRITICAL':
                score -= 15
            elif improvement.priority == 'HIGH':
                score -= 10
            elif improvement.priority == 'MEDIUM':
                score -= 5
            else:
                score -= 2
        
        # Bonus for good structure
        if structure and structure.complexity < 10:
            score += 5
        
        return max(0.0, min(100.0, score))
    
    def _python_improvements(self, code: str) -> List[Improvement]:
        """Generate Python-specific improvements."""
        improvements = []
        lines = code.split('\n')
        
        for i, line in enumerate(lines, 1):
            # Check for print statements (should use logging)
            if 'print(' in line and 'def ' not in line:
                improvements.append(Improvement(
                    type='BEST_PRACTICE',
                    priority='LOW',
                    line_number=i,
                    description='Consider using logging instead of print',
                    explanation='Using the logging module is better for production code as it provides more control over output.',
                    suggested_code=line.replace('print(', 'logging.info(')
                ))
            
            # Check for bare except
            if line.strip() == 'except:':
                improvements.append(Improvement(
                    type='BEST_PRACTICE',
                    priority='HIGH',
                    line_number=i,
                    description='Avoid bare except clauses',
                    explanation='Catching all exceptions can hide bugs. Specify the exception type you want to catch.',
                    suggested_code='except Exception as e:'
                ))
            
            # Check for long lines
            if len(line) > 100:
                improvements.append(Improvement(
                    type='READABILITY',
                    priority='LOW',
                    line_number=i,
                    description='Line is too long',
                    explanation='PEP 8 recommends lines should be no longer than 79-100 characters for better readability.'
                ))
        
        return improvements
    
    def _javascript_improvements(self, code: str) -> List[Improvement]:
        """Generate JavaScript-specific improvements."""
        improvements = []
        lines = code.split('\n')
        
        for i, line in enumerate(lines, 1):
            # Check for var usage
            if 'var ' in line:
                improvements.append(Improvement(
                    type='BEST_PRACTICE',
                    priority='MEDIUM',
                    line_number=i,
                    description='Use let or const instead of var',
                    explanation='var has function scope which can lead to bugs. Use let for variables that change and const for constants.',
                    suggested_code=line.replace('var ', 'let ')
                ))
            
            # Check for == instead of ===
            if '==' in line and '===' not in line and '!=' in line:
                improvements.append(Improvement(
                    type='BEST_PRACTICE',
                    priority='MEDIUM',
                    line_number=i,
                    description='Use === instead of ==',
                    explanation='=== checks both value and type, preventing unexpected type coercion bugs.'
                ))
        
        return improvements
