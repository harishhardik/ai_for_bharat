"""
Concept Explanation API endpoints.
"""
from flask import Blueprint, request, jsonify
from backend.services.concept_explanation_engine import ConceptExplanationEngine
from backend.database import get_database
from backend.api.auth import jwt_required
import time

concepts_bp = Blueprint('concepts', __name__)
db = get_database()
concept_engine = ConceptExplanationEngine(db, use_ai=False)


@concepts_bp.route('/explain', methods=['POST'])
@jwt_required
def explain_concept():
    """
    Generate an explanation for a concept.
    
    Request body:
        {
            "concept": "recursion",
            "technology": "python"  // optional
        }
    
    Returns:
        200: Explanation generated successfully
        400: Invalid request
        401: Unauthorized
    """
    try:
        data = request.get_json()
        
        if not data or not data.get('concept'):
            return jsonify({
                'error': {
                    'code': 'MISSING_CONCEPT',
                    'message': 'Concept name is required',
                    'timestamp': time.time()
                }
            }), 400
        
        concept_name = data['concept']
        technology = data.get('technology')
        user_id = request.user['user_id']
        
        # Generate explanation
        result = concept_engine.explain_concept(
            concept_name=concept_name,
            user_id=user_id,
            technology=technology
        )
        
        return jsonify({
            'message': 'Explanation generated successfully',
            'data': result
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'EXPLANATION_FAILED',
                'message': f'Failed to generate explanation: {str(e)}',
                'timestamp': time.time()
            }
        }), 500


@concepts_bp.route('/prerequisites/<concept_id>', methods=['GET'])
@jwt_required
def get_prerequisites(concept_id):
    """
    Get prerequisite concepts for a concept.
    
    Path parameters:
        concept_id: ID of the concept
    
    Returns:
        200: Prerequisites retrieved successfully
        404: Concept not found
        401: Unauthorized
    """
    try:
        prerequisites = concept_engine.get_prerequisites(concept_id)
        
        return jsonify({
            'message': 'Prerequisites retrieved successfully',
            'data': {
                'concept_id': concept_id,
                'prerequisites': prerequisites
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'PREREQUISITES_FAILED',
                'message': f'Failed to retrieve prerequisites: {str(e)}',
                'timestamp': time.time()
            }
        }), 500


@concepts_bp.route('/alternative-explanation', methods=['POST'])
@jwt_required
def alternative_explanation():
    """
    Generate an alternative explanation for a concept.
    
    Request body:
        {
            "concept": "recursion",
            "previous_explanation_id": "uuid",
            "technology": "python"  // optional
        }
    
    Returns:
        200: Alternative explanation generated successfully
        400: Invalid request
        401: Unauthorized
    """
    try:
        data = request.get_json()
        
        if not data or not data.get('concept') or not data.get('previous_explanation_id'):
            return jsonify({
                'error': {
                    'code': 'MISSING_FIELDS',
                    'message': 'Concept name and previous_explanation_id are required',
                    'timestamp': time.time()
                }
            }), 400
        
        concept_name = data['concept']
        previous_explanation_id = data['previous_explanation_id']
        technology = data.get('technology')
        user_id = request.user['user_id']
        
        # Generate alternative explanation
        result = concept_engine.generate_alternative_explanation(
            concept_name=concept_name,
            user_id=user_id,
            previous_explanation_id=previous_explanation_id,
            technology=technology
        )
        
        return jsonify({
            'message': 'Alternative explanation generated successfully',
            'data': result
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'ALTERNATIVE_EXPLANATION_FAILED',
                'message': f'Failed to generate alternative explanation: {str(e)}',
                'timestamp': time.time()
            }
        }), 500


@concepts_bp.route('/search', methods=['GET'])
@jwt_required
def search_concepts():
    """
    Search for concepts by name or technology.
    
    Query parameters:
        q: Search query
        technology: Filter by technology
        limit: Maximum results (default: 20)
    
    Returns:
        200: Search results
        401: Unauthorized
    """
    try:
        query = request.args.get('q', '')
        technology = request.args.get('technology')
        limit = int(request.args.get('limit', 20))
        
        # Build database query
        db_query = {}
        if query:
            db_query['name'] = {'$regex': query, '$options': 'i'}
        if technology:
            db_query['technology'] = technology
        
        # Search concepts
        concepts = list(db.concepts.find(db_query).limit(limit))
        
        # Remove MongoDB _id field
        for concept in concepts:
            concept.pop('_id', None)
        
        return jsonify({
            'message': 'Search completed successfully',
            'data': {
                'concepts': concepts,
                'count': len(concepts)
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'SEARCH_FAILED',
                'message': f'Failed to search concepts: {str(e)}',
                'timestamp': time.time()
            }
        }), 500
