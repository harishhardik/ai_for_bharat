# AI Learning Assistant - API Documentation

## Base URL
```
http://localhost:5000/api/v1
```

## Authentication
All protected endpoints require a JWT token in the Authorization header:
```
Authorization: Bearer <token>
```

---

## Authentication Endpoints

### Register User
**POST** `/auth/register`

Create a new user account.

**Request Body:**
```json
{
  "name": "John Doe",
  "email": "john@example.com",
  "password": "securepassword123"
}
```

**Response:** `201 Created`
```json
{
  "message": "User registered successfully",
  "data": {
    "user": {
      "id": "user_123",
      "name": "John Doe",
      "email": "john@example.com"
    },
    "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
  }
}
```

### Login
**POST** `/auth/login`

Authenticate user and receive JWT token.

**Request Body:**
```json
{
  "email": "john@example.com",
  "password": "securepassword123"
}
```

**Response:** `200 OK`
```json
{
  "message": "Login successful",
  "data": {
    "user": {
      "id": "user_123",
      "name": "John Doe",
      "email": "john@example.com"
    },
    "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
  }
}
```

### Logout
**POST** `/auth/logout`

Invalidate current session.

**Headers:** `Authorization: Bearer <token>`

**Response:** `200 OK`

---

## Concept Explanation Endpoints

### Explain Concept
**POST** `/concepts/explain`

Get an explanation for a programming concept.

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "concept": "recursion",
  "technology": "python",
  "skill_level": "beginner"
}
```

**Response:** `200 OK`
```json
{
  "message": "Concept explained successfully",
  "data": {
    "concept_id": "concept_123",
    "concept": "recursion",
    "explanation": "Recursion is when a function calls itself...",
    "examples": ["def factorial(n):\n    if n <= 1:\n        return 1\n    return n * factorial(n-1)"],
    "skill_level": "beginner"
  }
}
```

### Get Prerequisites
**GET** `/concepts/prerequisites/{concept_id}`

Get prerequisite concepts for learning a specific concept.

**Headers:** `Authorization: Bearer <token>`

**Response:** `200 OK`
```json
{
  "message": "Prerequisites retrieved successfully",
  "data": {
    "prerequisites": [
      {
        "name": "functions",
        "description": "Understanding how functions work"
      }
    ]
  }
}
```

### Alternative Explanation
**POST** `/concepts/alternative-explanation`

Get an alternative explanation for a concept.

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "concept_id": "concept_123"
}
```

**Response:** `200 OK`

---

## Code Analysis Endpoints

### Analyze Code
**POST** `/code/analyze`

Analyze code for errors and improvements.

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "code": "def hello():\nprint('Hello')",
  "language": "python"
}
```

**Response:** `200 OK`
```json
{
  "message": "Code analyzed successfully",
  "data": {
    "errors": ["IndentationError: expected an indented block"],
    "issues": ["Missing docstring"],
    "improvements": ["Add type hints", "Use f-strings"],
    "quality_score": 65
  }
}
```

### Debug Code
**POST** `/code/debug`

Debug code with an error message.

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "code": "def hello():\nprint('Hello')",
  "error_message": "IndentationError: expected an indented block",
  "language": "python"
}
```

**Response:** `200 OK`
```json
{
  "message": "Debug analysis completed",
  "data": {
    "explanation": "The error occurs because...",
    "fix_steps": [
      "Indent the print statement",
      "Ensure consistent indentation"
    ],
    "corrected_code": "def hello():\n    print('Hello')"
  }
}
```

### Save Code Snippet
**POST** `/code/save-snippet`

Save a code snippet for later reference.

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "code": "def factorial(n):\n    return 1 if n <= 1 else n * factorial(n-1)",
  "language": "python",
  "title": "Factorial Function",
  "description": "Recursive factorial implementation",
  "tags": ["recursion", "math"]
}
```

**Response:** `201 Created`

### Get Snippets
**GET** `/code/snippets?language=python&search=factorial&limit=20`

Retrieve user's saved code snippets.

**Headers:** `Authorization: Bearer <token>`

**Query Parameters:**
- `language` (optional): Filter by programming language
- `tag` (optional): Filter by tag
- `search` (optional): Search in title/description
- `limit` (optional): Maximum results (default: 20)

**Response:** `200 OK`
```json
{
  "message": "Snippets retrieved successfully",
  "data": {
    "snippets": [...],
    "count": 5
  }
}
```

### Get Snippet by ID
**GET** `/code/snippets/{snippet_id}`

Get a specific code snippet.

**Headers:** `Authorization: Bearer <token>`

**Response:** `200 OK`

### Update Snippet
**PUT** `/code/snippets/{snippet_id}`

Update a code snippet.

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "title": "Updated Title",
  "tags": ["new", "tags"],
  "notes": "Updated notes"
}
```

**Response:** `200 OK`

### Delete Snippet
**DELETE** `/code/snippets/{snippet_id}`

Delete a code snippet.

**Headers:** `Authorization: Bearer <token>`

**Response:** `200 OK`

---

## Learning Path Endpoints

### Generate Learning Path
**POST** `/learning-paths/generate`

Generate a personalized learning path.

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "user_id": "user_123",
  "goal": "Learn web development",
  "technology": "javascript",
  "current_level": "beginner"
}
```

**Response:** `201 Created`
```json
{
  "message": "Learning path generated successfully",
  "data": {
    "path": {
      "id": "path_123",
      "goal": "Learn web development",
      "concepts": [...],
      "completion_percentage": 0
    }
  }
}
```

### Get Learning Path
**GET** `/learning-paths/{user_id}`

Get user's current learning path.

**Headers:** `Authorization: Bearer <token>`

**Response:** `200 OK`

### Update Progress
**PUT** `/learning-paths/{path_id}/progress`

Update progress on learning path.

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "concept_id": "concept_123",
  "status": "completed",
  "performance_score": 85
}
```

**Response:** `200 OK`

---

## Progress Tracking Endpoints

### Get Progress
**GET** `/progress/{user_id}`

Get user's learning progress summary.

**Headers:** `Authorization: Bearer <token>`

**Response:** `200 OK`
```json
{
  "message": "Progress retrieved successfully",
  "data": {
    "concepts_mastered": 15,
    "time_spent": 7200,
    "completion_percentage": 45,
    "skill_profiles": [...],
    "recent_activities": [...]
  }
}
```

### Record Activity
**POST** `/progress/record-activity`

Record a learning activity.

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "user_id": "user_123",
  "activity_type": "concept_learned",
  "concept": "recursion",
  "duration": 1800
}
```

**Response:** `201 Created`

### Get Analytics
**GET** `/progress/analytics/{user_id}`

Get detailed learning analytics.

**Headers:** `Authorization: Bearer <token>`

**Response:** `200 OK`

---

## Task Management Endpoints

### Create Task
**POST** `/tasks`

Create a new learning task.

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "user_id": "user_123",
  "description": "Complete recursion exercises",
  "due_date": "2026-03-01",
  "priority": "high",
  "concept": "recursion"
}
```

**Response:** `201 Created`

### Get Tasks
**GET** `/tasks/{user_id}?status=pending&priority=high`

Get user's tasks with optional filters.

**Headers:** `Authorization: Bearer <token>`

**Query Parameters:**
- `status` (optional): Filter by status (pending, completed)
- `priority` (optional): Filter by priority (low, medium, high)

**Response:** `200 OK`

### Update Task
**PUT** `/tasks/{task_id}`

Update a task.

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "status": "completed",
  "notes": "Completed all exercises"
}
```

**Response:** `200 OK`

### Delete Task
**DELETE** `/tasks/{task_id}`

Delete a task.

**Headers:** `Authorization: Bearer <token>`

**Response:** `200 OK`

---

## Mentor Mode Endpoints

### Start Mentor Session
**POST** `/mentor/start-session`

Start a guided learning session.

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "user_id": "user_123",
  "problem": "I want to understand how to implement a binary search algorithm",
  "context": "I know basic loops and arrays"
}
```

**Response:** `201 Created`
```json
{
  "session_id": "session_123",
  "first_step": {
    "order": 0,
    "instruction": "Let's start by understanding what binary search does...",
    "hint": "Think about how you find a word in a dictionary"
  }
}
```

### Next Step
**POST** `/mentor/next-step`

Get the next step in the mentor session.

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "session_id": "session_123",
  "user_response": "Binary search divides the array in half"
}
```

**Response:** `200 OK`
```json
{
  "step": {
    "order": 1,
    "instruction": "Great! Now let's implement the first part...",
    "hint": "Start with the base case"
  },
  "completed": false
}
```

### Validate Answer
**POST** `/mentor/validate-answer`

Validate user's answer for current step.

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "session_id": "session_123",
  "answer": "if left > right: return -1"
}
```

**Response:** `200 OK`
```json
{
  "is_correct": true,
  "feedback": "Excellent! That's the correct base case."
}
```

---

## Error Responses

All endpoints may return error responses in the following format:

```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable error message",
    "timestamp": 1709251200.0
  }
}
```

### Common Error Codes
- `400` - Bad Request (invalid input)
- `401` - Unauthorized (missing or invalid token)
- `403` - Forbidden (insufficient permissions)
- `404` - Not Found (resource doesn't exist)
- `429` - Too Many Requests (rate limit exceeded)
- `500` - Internal Server Error

---

## Rate Limiting

API requests are rate-limited to prevent abuse:
- **Anonymous requests**: 100 requests per hour
- **Authenticated requests**: 1000 requests per hour

Rate limit headers are included in responses:
```
X-RateLimit-Limit: 1000
X-RateLimit-Remaining: 999
X-RateLimit-Reset: 1709251200
```
