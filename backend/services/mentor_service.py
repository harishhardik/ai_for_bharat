"""
Mentor Mode Service for interactive step-by-step guidance.
"""
import uuid
from typing import List, Dict, Any, Optional
from datetime import datetime
from backend.models import MentorSession, MentorStep
from backend.services.nlp_service import NLPModelService
from backend.database import get_database


class MentorService:
    """
    Service for providing interactive mentor mode guidance.
    """
    
    def __init__(self, db):
        """
        Initialize the mentor service.
        
        Args:
            db: Database connection
        """
        self.db = db
        self.nlp_service = NLPModelService()
    
    def start_session(
        self,
        user_id: str,
        problem_description: str,
        concept: Optional[str] = None,
        technology: Optional[str] = None
    ) -> MentorSession:
        """
        Start a new mentor session with problem decomposition.
        
        Args:
            user_id: User ID
            problem_description: Description of the problem
            concept: Associated concept
            technology: Technology/language
            
        Returns:
            Mentor session
        """
        # Decompose problem into steps
        steps = self._decompose_problem(problem_description, technology)
        
        # Create mentor session
        session = MentorSession(
            id=str(uuid.uuid4()),
            user_id=user_id,
            problem_description=problem_description,
            steps=steps,
            concept=concept,
            technology=technology
        )
        
        # Save to database
        self.db.mentor_sessions.insert_one(session.to_dict())
        
        return session
    
    def next_step(
        self,
        session_id: str,
        user_response: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get the next step in the mentor session.
        
        Args:
            session_id: Session ID
            user_response: User's response to previous step
            
        Returns:
            Next step information
        """
        # Get session
        session_data = self.db.mentor_sessions.find_one({'id': session_id})
        
        if not session_data:
            raise ValueError(f"Session {session_id} not found")
        
        session = MentorSession.from_dict(session_data)
        
        # If user provided response, validate it
        if user_response:
            current_step = session.get_current_step()
            if current_step:
                is_correct, feedback = self._validate_response(
                    current_step.instruction,
                    user_response
                )
                current_step.submit_response(user_response, is_correct, feedback)
                
                # Advance to next step if correct
                if is_correct:
                    session.advance_step()
        
        # Get next step
        next_step = session.get_current_step()
        
        if not next_step:
            # Session complete
            self._complete_session(session)
            
            # Update in database
            self.db.mentor_sessions.update_one(
                {'id': session_id},
                {'$set': session.to_dict()}
            )
            
            return {
                'completed': True,
                'session': session.to_dict()
            }
        
        # Update in database
        self.db.mentor_sessions.update_one(
            {'id': session_id},
            {'$set': session.to_dict()}
        )
        
        return {
            'completed': False,
            'step': next_step.to_dict(),
            'progress': {
                'current': session.current_step + 1,
                'total': session.total_steps()
            }
        }
    
    def validate_answer(
        self,
        session_id: str,
        step_order: int,
        user_answer: str
    ) -> Dict[str, Any]:
        """
        Validate user's answer and provide hint if incorrect.
        
        Args:
            session_id: Session ID
            step_order: Step order number
            user_answer: User's answer
            
        Returns:
            Validation result with hint if needed
        """
        # Get session
        session_data = self.db.mentor_sessions.find_one({'id': session_id})
        
        if not session_data:
            raise ValueError(f"Session {session_id} not found")
        
        session = MentorSession.from_dict(session_data)
        
        # Get step
        step = session.get_step_by_order(step_order)
        
        if not step:
            raise ValueError(f"Step {step_order} not found")
        
        # Validate answer
        is_correct, feedback = self._validate_response(step.instruction, user_answer)
        
        result = {
            'is_correct': is_correct,
            'feedback': feedback
        }
        
        # Provide hint if incorrect
        if not is_correct:
            hint = self._generate_hint(step.instruction, user_answer)
            result['hint'] = hint
            step.hint = hint
        
        # Update step
        step.submit_response(user_answer, is_correct, feedback)
        
        # Update in database
        self.db.mentor_sessions.update_one(
            {'id': session_id},
            {'$set': session.to_dict()}
        )
        
        return result
    
    def _decompose_problem(
        self,
        problem_description: str,
        technology: Optional[str]
    ) -> List[MentorStep]:
        """
        Decompose a problem into manageable steps.
        
        Args:
            problem_description: Problem description
            technology: Technology/language
            
        Returns:
            List of mentor steps
        """
        # Simple problem decomposition (in production, use AI)
        steps = []
        
        # Step 1: Understand the problem
        steps.append(MentorStep(
            order=0,
            instruction=f"First, let's make sure we understand the problem. "
                       f"In your own words, what is the problem asking you to do?"
        ))
        
        # Step 2: Identify inputs and outputs
        steps.append(MentorStep(
            order=1,
            instruction="What are the inputs to this problem? What should the output be?"
        ))
        
        # Step 3: Break down approach
        steps.append(MentorStep(
            order=2,
            instruction="What approach or algorithm would you use to solve this? "
                       "Think about the steps needed."
        ))
        
        # Step 4: Consider edge cases
        steps.append(MentorStep(
            order=3,
            instruction="What edge cases or special situations should we consider?"
        ))
        
        # Step 5: Implement solution
        steps.append(MentorStep(
            order=4,
            instruction=f"Now, try to implement the solution{' in ' + technology if technology else ''}. "
                       f"Start with a basic version."
        ))
        
        return steps
    
    def _validate_response(
        self,
        instruction: str,
        user_response: str
    ) -> tuple[bool, str]:
        """
        Validate user's response to a step.
        
        Args:
            instruction: Step instruction
            user_response: User's response
            
        Returns:
            Tuple of (is_correct, feedback)
        """
        # Simple validation (in production, use AI)
        if not user_response or len(user_response.strip()) < 10:
            return False, "Your response is too short. Please provide more detail."
        
        # Check for thoughtful response
        if any(word in user_response.lower() for word in ['understand', 'think', 'approach', 'consider']):
            return True, "Good thinking! You're on the right track."
        
        return True, "That's a reasonable response. Let's continue."
    
    def _generate_hint(
        self,
        instruction: str,
        user_answer: str
    ) -> str:
        """
        Generate a hint for incorrect answer.
        
        Args:
            instruction: Step instruction
            user_answer: User's answer
            
        Returns:
            Hint text
        """
        # Simple hint generation (in production, use AI)
        hints = [
            "Think about breaking the problem into smaller parts.",
            "Consider what information you already have and what you need to find.",
            "Try to relate this to similar problems you've solved before.",
            "What would be the first step you'd take to solve this?",
            "Think about the data structures or algorithms that might help here."
        ]
        
        # Return a contextual hint based on instruction
        if 'understand' in instruction.lower():
            return "Try to rephrase the problem in simpler terms. What is it really asking?"
        elif 'input' in instruction.lower() or 'output' in instruction.lower():
            return "List out what data you're given and what result you need to produce."
        elif 'approach' in instruction.lower() or 'algorithm' in instruction.lower():
            return "Think step-by-step: what would you do first, second, third?"
        elif 'edge' in instruction.lower():
            return "Consider unusual cases: empty inputs, very large numbers, special characters, etc."
        else:
            return hints[0]
    
    def _complete_session(self, session: MentorSession) -> None:
        """
        Complete a mentor session and generate learning outcomes.
        
        Args:
            session: Mentor session
        """
        # Generate learning outcomes
        outcomes = [
            "Problem decomposition: Breaking complex problems into manageable steps",
            "Critical thinking: Analyzing problems systematically",
            "Edge case consideration: Thinking about special situations",
            "Solution planning: Developing an approach before coding"
        ]
        
        session.complete_session(outcomes)
