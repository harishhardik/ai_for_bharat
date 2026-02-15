"""
Code Parser for multi-language support.
"""
import ast
import re
from typing import List, Dict, Any, Optional
from backend.models.code_snippet import ProgrammingLanguage


class SyntaxError:
    """Represents a syntax error in code."""
    
    def __init__(self, line: int, column: int, message: str, severity: str = 'error'):
        self.line = line
        self.column = column
        self.message = message
        self.severity = severity
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'line': self.line,
            'column': self.column,
            'message': self.message,
            'severity': self.severity
        }


class CodePattern:
    """Represents a code pattern or anti-pattern."""
    
    def __init__(self, name: str, description: str, line: int, suggestion: str):
        self.name = name
        self.description = description
        self.line = line
        self.suggestion = suggestion
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'name': self.name,
            'description': self.description,
            'line': self.line,
            'suggestion': self.suggestion
        }


class CodeStructure:
    """Represents the structure of code."""
    
    def __init__(self):
        self.functions = []
        self.classes = []
        self.imports = []
        self.variables = []
        self.complexity = 0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'functions': self.functions,
            'classes': self.classes,
            'imports': self.imports,
            'variables': self.variables,
            'complexity': self.complexity
        }


class CodeParser:
    """
    Parser for analyzing code in multiple programming languages.
    """
    
    def __init__(self):
        self.supported_languages = [
            ProgrammingLanguage.PYTHON,
            ProgrammingLanguage.JAVASCRIPT,
            ProgrammingLanguage.JAVA,
            ProgrammingLanguage.CPP
        ]
    
    def parse(self, code: str, language: ProgrammingLanguage) -> Optional[Any]:
        """
        Parse code into an abstract syntax tree.
        
        Args:
            code: Source code to parse
            language: Programming language
            
        Returns:
            AST or None if parsing fails
        """
        if language == ProgrammingLanguage.PYTHON:
            return self._parse_python(code)
        elif language == ProgrammingLanguage.JAVASCRIPT:
            return self._parse_javascript(code)
        elif language == ProgrammingLanguage.JAVA:
            return self._parse_java(code)
        elif language == ProgrammingLanguage.CPP:
            return self._parse_cpp(code)
        else:
            return None
    
    def detect_syntax_errors(
        self,
        code: str,
        language: ProgrammingLanguage
    ) -> List[SyntaxError]:
        """
        Detect syntax errors in code.
        
        Args:
            code: Source code
            language: Programming language
            
        Returns:
            List of syntax errors
        """
        errors = []
        
        try:
            if language == ProgrammingLanguage.PYTHON:
                ast.parse(code)
            elif language == ProgrammingLanguage.JAVASCRIPT:
                errors.extend(self._check_javascript_syntax(code))
            elif language == ProgrammingLanguage.JAVA:
                errors.extend(self._check_java_syntax(code))
            elif language == ProgrammingLanguage.CPP:
                errors.extend(self._check_cpp_syntax(code))
        except SyntaxError as e:
            errors.append(SyntaxError(
                line=e.lineno if hasattr(e, 'lineno') else 0,
                column=e.offset if hasattr(e, 'offset') else 0,
                message=str(e),
                severity='error'
            ))
        except Exception as e:
            errors.append(SyntaxError(
                line=0,
                column=0,
                message=f"Parse error: {str(e)}",
                severity='error'
            ))
        
        return errors
    
    def identify_patterns(self, ast_tree: Any, language: ProgrammingLanguage) -> List[CodePattern]:
        """
        Identify code patterns and anti-patterns.
        
        Args:
            ast_tree: Abstract syntax tree
            language: Programming language
            
        Returns:
            List of identified patterns
        """
        patterns = []
        
        if language == ProgrammingLanguage.PYTHON and ast_tree:
            patterns.extend(self._identify_python_patterns(ast_tree))
        
        return patterns
    
    def extract_structure(self, ast_tree: Any, language: ProgrammingLanguage) -> CodeStructure:
        """
        Extract code structure from AST.
        
        Args:
            ast_tree: Abstract syntax tree
            language: Programming language
            
        Returns:
            Code structure
        """
        structure = CodeStructure()
        
        if language == ProgrammingLanguage.PYTHON and ast_tree:
            structure = self._extract_python_structure(ast_tree)
        
        return structure
    
    def _parse_python(self, code: str) -> Optional[ast.AST]:
        """Parse Python code."""
        try:
            return ast.parse(code)
        except:
            return None
    
    def _parse_javascript(self, code: str) -> Optional[Dict]:
        """Parse JavaScript code (placeholder)."""
        # In production, use esprima or similar library
        return {'type': 'Program', 'body': []}
    
    def _parse_java(self, code: str) -> Optional[Dict]:
        """Parse Java code (placeholder)."""
        # In production, use javalang or similar library
        return {'type': 'CompilationUnit'}
    
    def _parse_cpp(self, code: str) -> Optional[Dict]:
        """Parse C++ code (placeholder)."""
        # In production, use clang or similar library
        return {'type': 'TranslationUnit'}
    
    def _check_javascript_syntax(self, code: str) -> List[SyntaxError]:
        """Check JavaScript syntax (basic checks)."""
        errors = []
        
        # Check for common syntax errors
        if code.count('{') != code.count('}'):
            errors.append(SyntaxError(
                line=0,
                column=0,
                message="Mismatched curly braces",
                severity='error'
            ))
        
        if code.count('(') != code.count(')'):
            errors.append(SyntaxError(
                line=0,
                column=0,
                message="Mismatched parentheses",
                severity='error'
            ))
        
        return errors
    
    def _check_java_syntax(self, code: str) -> List[SyntaxError]:
        """Check Java syntax (basic checks)."""
        errors = []
        
        # Check for class definition
        if 'class' not in code:
            errors.append(SyntaxError(
                line=0,
                column=0,
                message="No class definition found",
                severity='warning'
            ))
        
        return errors
    
    def _check_cpp_syntax(self, code: str) -> List[SyntaxError]:
        """Check C++ syntax (basic checks)."""
        errors = []
        
        # Check for common issues
        if code.count('{') != code.count('}'):
            errors.append(SyntaxError(
                line=0,
                column=0,
                message="Mismatched curly braces",
                severity='error'
            ))
        
        return errors
    
    def _identify_python_patterns(self, tree: ast.AST) -> List[CodePattern]:
        """Identify Python code patterns."""
        patterns = []
        
        for node in ast.walk(tree):
            # Check for long functions
            if isinstance(node, ast.FunctionDef):
                if len(node.body) > 50:
                    patterns.append(CodePattern(
                        name='long_function',
                        description=f'Function "{node.name}" is too long',
                        line=node.lineno,
                        suggestion='Consider breaking this function into smaller functions'
                    ))
            
            # Check for nested loops
            if isinstance(node, ast.For) or isinstance(node, ast.While):
                for child in ast.walk(node):
                    if child != node and (isinstance(child, ast.For) or isinstance(child, ast.While)):
                        patterns.append(CodePattern(
                            name='nested_loop',
                            description='Nested loop detected',
                            line=node.lineno,
                            suggestion='Consider optimizing nested loops for better performance'
                        ))
                        break
        
        return patterns
    
    def _extract_python_structure(self, tree: ast.AST) -> CodeStructure:
        """Extract Python code structure."""
        structure = CodeStructure()
        
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                structure.functions.append({
                    'name': node.name,
                    'line': node.lineno,
                    'args': [arg.arg for arg in node.args.args]
                })
            elif isinstance(node, ast.ClassDef):
                structure.classes.append({
                    'name': node.name,
                    'line': node.lineno
                })
            elif isinstance(node, ast.Import) or isinstance(node, ast.ImportFrom):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        structure.imports.append(alias.name)
                else:
                    structure.imports.append(node.module)
        
        # Calculate cyclomatic complexity (simplified)
        structure.complexity = self._calculate_complexity(tree)
        
        return structure
    
    def _calculate_complexity(self, tree: ast.AST) -> int:
        """Calculate cyclomatic complexity."""
        complexity = 1  # Base complexity
        
        for node in ast.walk(tree):
            if isinstance(node, (ast.If, ast.For, ast.While, ast.And, ast.Or)):
                complexity += 1
            elif isinstance(node, ast.ExceptHandler):
                complexity += 1
        
        return complexity
