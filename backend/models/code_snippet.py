"""
Code Snippet data model for AI Learning Assistant.
"""
from datetime import datetime
from typing import List, Optional, Dict, Any
from enum import Enum


class ProgrammingLanguage(Enum):
    """Supported programming languages."""
    PYTHON = "python"
    JAVASCRIPT = "javascript"
    JAVA = "java"
    CPP = "cpp"
    CSHARP = "csharp"
    GO = "go"
    RUST = "rust"
    TYPESCRIPT = "typescript"


class CodeSnippet:
    """
    Represents a code snippet submitted by a user.
    """
    
    def __init__(
        self,
        id: str,
        user_id: str,
        code: str,
        language: ProgrammingLanguage,
        title: str,
        description: Optional[str] = None,
        tags: Optional[List[str]] = None,
        associated_concept: Optional[str] = None,
        created_at: Optional[datetime] = None,
        last_modified: Optional[datetime] = None,
        notes: Optional[str] = None
    ):
        self.id = id
        self.user_id = user_id
        self.code = code
        self.language = language if isinstance(language, ProgrammingLanguage) else ProgrammingLanguage(language)
        self.title = title
        self.description = description
        self.tags = tags or []
        self.associated_concept = associated_concept
        self.created_at = created_at or datetime.utcnow()
        self.last_modified = last_modified or datetime.utcnow()
        self.notes = notes
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert code snippet to dictionary."""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'code': self.code,
            'language': self.language.value,
            'title': self.title,
            'description': self.description,
            'tags': self.tags,
            'associated_concept': self.associated_concept,
            'created_at': self.created_at.isoformat() if isinstance(self.created_at, datetime) else self.created_at,
            'last_modified': self.last_modified.isoformat() if isinstance(self.last_modified, datetime) else self.last_modified,
            'notes': self.notes
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'CodeSnippet':
        """Create code snippet from dictionary."""
        created_at = data.get('created_at')
        if isinstance(created_at, str):
            created_at = datetime.fromisoformat(created_at)
        
        last_modified = data.get('last_modified')
        if isinstance(last_modified, str):
            last_modified = datetime.fromisoformat(last_modified)
        
        return cls(
            id=data['id'],
            user_id=data['user_id'],
            code=data['code'],
            language=data['language'],
            title=data['title'],
            description=data.get('description'),
            tags=data.get('tags', []),
            associated_concept=data.get('associated_concept'),
            created_at=created_at,
            last_modified=last_modified,
            notes=data.get('notes')
        )
    
    def add_tag(self, tag: str) -> None:
        """Add a tag to the snippet."""
        if tag not in self.tags:
            self.tags.append(tag)
            self.last_modified = datetime.utcnow()
    
    def remove_tag(self, tag: str) -> None:
        """Remove a tag from the snippet."""
        if tag in self.tags:
            self.tags.remove(tag)
            self.last_modified = datetime.utcnow()
    
    def update_code(self, new_code: str) -> None:
        """Update the code content."""
        self.code = new_code
        self.last_modified = datetime.utcnow()
    
    def update_notes(self, notes: str) -> None:
        """Update the notes."""
        self.notes = notes
        self.last_modified = datetime.utcnow()


class AnalysisResult:
    """
    Represents the analysis result for a code snippet.
    """
    
    def __init__(
        self,
        snippet_id: str,
        syntax_errors: Optional[List[Dict[str, Any]]] = None,
        logical_issues: Optional[List[Dict[str, Any]]] = None,
        improvements: Optional[List[Dict[str, Any]]] = None,
        overall_quality_score: float = 0.0,
        analyzed_at: Optional[datetime] = None
    ):
        self.snippet_id = snippet_id
        self.syntax_errors = syntax_errors or []
        self.logical_issues = logical_issues or []
        self.improvements = improvements or []
        self.overall_quality_score = max(0.0, min(100.0, overall_quality_score))
        self.analyzed_at = analyzed_at or datetime.utcnow()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert analysis result to dictionary."""
        return {
            'snippet_id': self.snippet_id,
            'syntax_errors': self.syntax_errors,
            'logical_issues': self.logical_issues,
            'improvements': self.improvements,
            'overall_quality_score': self.overall_quality_score,
            'analyzed_at': self.analyzed_at.isoformat() if isinstance(self.analyzed_at, datetime) else self.analyzed_at
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'AnalysisResult':
        """Create analysis result from dictionary."""
        analyzed_at = data.get('analyzed_at')
        if isinstance(analyzed_at, str):
            analyzed_at = datetime.fromisoformat(analyzed_at)
        
        return cls(
            snippet_id=data['snippet_id'],
            syntax_errors=data.get('syntax_errors', []),
            logical_issues=data.get('logical_issues', []),
            improvements=data.get('improvements', []),
            overall_quality_score=data.get('overall_quality_score', 0.0),
            analyzed_at=analyzed_at
        )
    
    def has_errors(self) -> bool:
        """Check if there are any errors."""
        return len(self.syntax_errors) > 0 or len(self.logical_issues) > 0
    
    def error_count(self) -> int:
        """Get total error count."""
        return len(self.syntax_errors) + len(self.logical_issues)
    
    def improvement_count(self) -> int:
        """Get total improvement suggestion count."""
        return len(self.improvements)
