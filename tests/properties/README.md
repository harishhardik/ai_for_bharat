# Property-Based Tests

This directory contains property-based tests using the Hypothesis framework. Property-based tests verify that certain properties hold true across a wide range of randomly generated inputs.

## Requirements

- **MongoDB**: Property tests require a running MongoDB instance
- **Python 3.9+**: With all dependencies from `backend/requirements.txt`
- **Hypothesis**: Property-based testing framework (included in requirements)

## Running Property Tests

### Prerequisites

1. **Start MongoDB** (if not already running):
   
   **macOS/Linux:**
   ```bash
   # Using Homebrew (macOS)
   brew services start mongodb-community
   
   # Using systemd (Linux)
   sudo systemctl start mongod
   ```
   
   **Windows:**
   ```powershell
   # Start MongoDB service
   net start MongoDB
   
   # Or run mongod directly
   mongod --dbpath C:\data\db
   ```

2. **Activate virtual environment:**
   ```bash
   # macOS/Linux
   source venv/bin/activate
   
   # Windows
   venv\Scripts\activate
   ```

### Run All Property Tests

```bash
pytest tests/properties/ -v
```

### Run Specific Property Test

```bash
pytest tests/properties/test_auth_properties.py::TestPasswordHashingProperties::test_property_35_password_hashing_security -v
```

### Run with Coverage

```bash
pytest tests/properties/ --cov=backend --cov-report=term-missing
```

## Property Tests Overview

### Authentication Properties

**File:** `test_auth_properties.py`

#### Property 35: Password Hashing Security

**Validates:** Requirements 9.1

**Description:** For any user registration, the stored password should be hashed (not plaintext), verified by checking that the stored value differs from the input password.

**Test Strategy:**
- Generates random valid emails, passwords (8-100 chars), and names
- Registers users with generated credentials
- Verifies password hash differs from plaintext
- Verifies hash is bcrypt format (starts with `$2b$`)
- Verifies hash is at least 50 characters
- Verifies authentication works with original password

**Iterations:** 100 examples per test run

## Understanding Property-Based Testing

Property-based tests differ from traditional unit tests:

- **Unit Tests**: Test specific examples (e.g., "password123" → hashed correctly)
- **Property Tests**: Test universal properties (e.g., ANY password → always hashed, never plaintext)

### Benefits

1. **Broader Coverage**: Tests hundreds of random inputs automatically
2. **Edge Case Discovery**: Finds edge cases you might not think of
3. **Regression Prevention**: Shrinks failing examples to minimal reproducible cases
4. **Specification Validation**: Ensures properties hold universally

### Example Output

When a property test passes:
```
test_property_35_password_hashing_security PASSED [100%]
```

When a property test fails, Hypothesis provides:
```
Falsifying example: test_property_35_password_hashing_security(
    email='test@example.com',
    password='password123',
    name='Test User'
)
```

## Troubleshooting

### MongoDB Connection Error

**Error:** `pymongo.errors.ServerSelectionTimeoutError`

**Solution:**
1. Verify MongoDB is running: `mongosh` (should connect successfully)
2. Check MongoDB URI in `.env` file
3. Ensure port 27017 is not blocked by firewall

### Test Skipped

**Message:** `SKIPPED [100%] - MongoDB is not available`

**Solution:** Start MongoDB service before running tests (see Prerequisites above)

### Slow Test Execution

Property tests run 100 examples by default, which can take time. This is normal and expected for thorough testing.

To reduce iterations during development:
```python
@settings(max_examples=10)  # Reduce from 100 to 10
```

## Adding New Property Tests

1. Create test file in `tests/properties/`
2. Import Hypothesis: `from hypothesis import given, strategies as st, settings`
3. Define property test with `@given` decorator
4. Use `@settings(max_examples=100)` for minimum 100 iterations
5. Add comment tag: `# Feature: ai-learning-assistant, Property {N}: {description}`
6. Document in this README

### Template

```python
from hypothesis import given, strategies as st, settings

class TestMyProperties:
    @skip_if_no_mongodb
    @given(
        input_data=st.text(min_size=1)
    )
    @settings(max_examples=100, deadline=None)
    def test_property_N_description(self, fixture, input_data):
        """
        Property N: Description
        
        Universal property that should hold for all valid inputs.
        
        **Validates: Requirements X.Y**
        """
        # Feature: ai-learning-assistant, Property N: Description
        
        # Test implementation
        result = function_under_test(input_data)
        assert property_holds(result)
```

## References

- [Hypothesis Documentation](https://hypothesis.readthedocs.io/)
- [Property-Based Testing Guide](https://increment.com/testing/in-praise-of-property-based-testing/)
- [AI Learning Assistant Design Document](../../.kiro/specs/ai-learning-assistant/design.md)
