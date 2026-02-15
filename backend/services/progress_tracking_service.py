"""
Progress Tracking Service for monitoring user learning progress.
"""
import uuid
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from backend.models import ActivityRecord, ActivityType, PerformanceMetrics
from backend.database import get_database


class ProgressTrackingService:
    """
    Service for tracking and analyzing user learning progress.
    """
    
    def __init__(self, db):
        """
        Initialize the progress tracking service.
        
        Args:
            db: Database connection
        """
        self.db = db
    
    def record_activity(
        self,
        user_id: str,
        activity_type: ActivityType,
        concept: Optional[str] = None,
        performance: Optional[PerformanceMetrics] = None,
        duration: Optional[int] = None,  # minutes
        technology: Optional[str] = None
    ) -> ActivityRecord:
        """
        Record a learning activity.
        
        Args:
            user_id: User ID
            activity_type: Type of activity
            concept: Associated concept
            performance: Performance metrics
            duration: Duration in minutes
            technology: Technology/language
            
        Returns:
            Activity record
        """
        # Create activity record
        activity = ActivityRecord(
            id=str(uuid.uuid4()),
            user_id=user_id,
            activity_type=activity_type,
            concept=concept,
            duration=timedelta(minutes=duration) if duration else None,
            performance_metrics=performance or PerformanceMetrics(),
            technology=technology
        )
        
        # Save to database
        self.db.activity_records.insert_one(activity.to_dict())
        
        # Update user's skill profile if applicable
        if concept and technology:
            self._update_skill_progression(user_id, technology, performance)
        
        return activity
    
    def get_progress_summary(self, user_id: str) -> Dict[str, Any]:
        """
        Get a summary of user's progress.
        
        Args:
            user_id: User ID
            
        Returns:
            Progress summary dictionary
        """
        # Get all activities
        activities = list(self.db.activity_records.find({'user_id': user_id}))
        
        # Get learning paths
        paths = list(self.db.learning_paths.find({'user_id': user_id}))
        
        # Calculate metrics
        total_activities = len(activities)
        concepts_mastered = set()
        total_time_minutes = 0
        
        for activity in activities:
            if activity.get('concept'):
                concepts_mastered.add(activity['concept'])
            if activity.get('duration'):
                total_time_minutes += activity['duration']
        
        # Calculate completion percentages for paths
        path_progress = []
        for path in paths:
            completed = sum(1 for c in path.get('concepts', []) if c.get('status') == 'completed')
            total = len(path.get('concepts', []))
            path_progress.append({
                'path_id': path['id'],
                'goal': path['goal'],
                'completion_percentage': (completed / total * 100) if total > 0 else 0,
                'completed_concepts': completed,
                'total_concepts': total
            })
        
        # Identify areas needing improvement
        areas_needing_improvement = self._identify_weak_areas(user_id, activities)
        
        return {
            'total_activities': total_activities,
            'concepts_mastered': len(concepts_mastered),
            'total_time_spent_minutes': total_time_minutes,
            'total_time_spent_hours': round(total_time_minutes / 60, 1),
            'learning_paths': path_progress,
            'areas_needing_improvement': areas_needing_improvement,
            'last_activity': activities[-1] if activities else None
        }
    
    def get_analytics(
        self,
        user_id: str,
        time_range: Optional[Dict[str, datetime]] = None
    ) -> Dict[str, Any]:
        """
        Get detailed analytics for a user.
        
        Args:
            user_id: User ID
            time_range: Optional time range filter
            
        Returns:
            Analytics dictionary
        """
        # Build query
        query = {'user_id': user_id}
        
        if time_range:
            query['timestamp'] = {
                '$gte': time_range.get('start', datetime.min).isoformat(),
                '$lte': time_range.get('end', datetime.max).isoformat()
            }
        
        # Get activities
        activities = list(self.db.activity_records.find(query))
        
        # Activity breakdown by type
        activity_breakdown = {}
        for activity in activities:
            activity_type = activity.get('activity_type', 'unknown')
            activity_breakdown[activity_type] = activity_breakdown.get(activity_type, 0) + 1
        
        # Time spent by technology
        time_by_technology = {}
        for activity in activities:
            tech = activity.get('technology', 'general')
            duration = activity.get('duration', 0)
            time_by_technology[tech] = time_by_technology.get(tech, 0) + duration
        
        # Performance trends
        performance_trend = []
        for activity in sorted(activities, key=lambda x: x.get('timestamp', '')):
            if activity.get('performance_metrics'):
                performance_trend.append({
                    'timestamp': activity['timestamp'],
                    'score': activity['performance_metrics'].get('score', 0),
                    'accuracy': activity['performance_metrics'].get('accuracy', 0)
                })
        
        # Concepts learned over time
        concepts_timeline = []
        concepts_seen = set()
        for activity in sorted(activities, key=lambda x: x.get('timestamp', '')):
            if activity.get('concept') and activity['concept'] not in concepts_seen:
                concepts_seen.add(activity['concept'])
                concepts_timeline.append({
                    'timestamp': activity['timestamp'],
                    'concept': activity['concept'],
                    'total_concepts': len(concepts_seen)
                })
        
        return {
            'activity_breakdown': activity_breakdown,
            'time_by_technology': time_by_technology,
            'performance_trend': performance_trend,
            'concepts_timeline': concepts_timeline,
            'total_activities': len(activities)
        }
    
    def calculate_skill_progression(
        self,
        user_id: str,
        technology: str
    ) -> Dict[str, Any]:
        """
        Calculate skill progression for a technology.
        
        Args:
            user_id: User ID
            technology: Technology name
            
        Returns:
            Skill progression data
        """
        # Get activities for this technology
        activities = list(self.db.activity_records.find({
            'user_id': user_id,
            'technology': technology
        }).sort('timestamp', 1))
        
        if not activities:
            return {
                'technology': technology,
                'current_level': 'beginner',
                'progression': [],
                'total_time_spent': 0
            }
        
        # Calculate progression over time
        progression = []
        total_time = 0
        concepts_learned = 0
        
        for activity in activities:
            concepts_learned += 1 if activity.get('concept') else 0
            total_time += activity.get('duration', 0)
            
            # Estimate skill level based on concepts and time
            if concepts_learned < 5:
                level = 'beginner'
            elif concepts_learned < 15:
                level = 'intermediate'
            else:
                level = 'advanced'
            
            progression.append({
                'timestamp': activity['timestamp'],
                'concepts_learned': concepts_learned,
                'time_spent': total_time,
                'estimated_level': level
            })
        
        # Get current skill profile
        user = self.db.users.find_one({'id': user_id})
        current_level = 'beginner'
        
        if user and 'skill_profiles' in user:
            for profile in user['skill_profiles']:
                if profile.get('technology') == technology:
                    current_level = profile.get('skill_level', 'beginner')
                    break
        
        return {
            'technology': technology,
            'current_level': current_level,
            'progression': progression,
            'total_time_spent': total_time,
            'concepts_learned': concepts_learned
        }
    
    def _identify_weak_areas(
        self,
        user_id: str,
        activities: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Identify areas where user needs improvement."""
        weak_areas = []
        
        # Group activities by concept
        concept_performance = {}
        
        for activity in activities:
            concept = activity.get('concept')
            if not concept:
                continue
            
            if concept not in concept_performance:
                concept_performance[concept] = []
            
            metrics = activity.get('performance_metrics', {})
            if metrics.get('score') is not None:
                concept_performance[concept].append(metrics['score'])
        
        # Identify concepts with low average scores
        for concept, scores in concept_performance.items():
            if scores:
                avg_score = sum(scores) / len(scores)
                if avg_score < 60:  # Below 60% threshold
                    weak_areas.append({
                        'concept': concept,
                        'average_score': round(avg_score, 1),
                        'attempts': len(scores),
                        'recommendation': 'Review this concept and practice more'
                    })
        
        # Sort by average score (lowest first)
        weak_areas.sort(key=lambda x: x['average_score'])
        
        return weak_areas[:5]  # Return top 5 weak areas
    
    def _update_skill_progression(
        self,
        user_id: str,
        technology: str,
        performance: Optional[PerformanceMetrics]
    ) -> None:
        """Update user's skill progression based on performance."""
        if not performance or performance.score is None:
            return
        
        user = self.db.users.find_one({'id': user_id})
        if not user:
            return
        
        skill_profiles = user.get('skill_profiles', [])
        
        # Find or create skill profile for technology
        profile_index = -1
        for i, profile in enumerate(skill_profiles):
            if profile.get('technology') == technology:
                profile_index = i
                break
        
        if profile_index >= 0:
            # Update proficiency score (weighted average)
            current_score = skill_profiles[profile_index].get('proficiency_score', 0)
            new_score = (current_score * 0.8 + (performance.score / 100) * 0.2)
            skill_profiles[profile_index]['proficiency_score'] = new_score
            skill_profiles[profile_index]['last_assessed'] = datetime.utcnow().isoformat()
            
            # Update in database
            self.db.users.update_one(
                {'id': user_id},
                {'$set': {'skill_profiles': skill_profiles}}
            )
