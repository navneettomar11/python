# .claude/commands/unit-test-generator.md


---
description: Generate comprehensive pytest unit tests for a Python file
---



Generate comprehensive pytest unit tests for the file: $ARGUMENTS

## Steps

1. **Read the target file** to understand:
   - Functions/classes to test
   - External dependencies (APIs, DBs, file I/O)
   - Edge cases and error paths
   - Type hints and expected behavior

2. **Identify test scenarios**:
   - Happy path (normal inputs → expected outputs)
   - Edge cases (empty strings, None, zero, negative numbers)
   - Error cases (invalid inputs, API failures, timeouts)
   - Boundary conditions
   - Mock all external dependencies

3. **Create the test file** at `tests/test_<name>.py` with:

   - ✅ One test per public function/method
   - ✅ Clear test names: `test_<function>_<scenario>_<expected_result>`
   - ✅ Arrange-Act-Assert structure
   - ✅ Fixtures for reusable setup
   - ✅ `pytest-mock` (`mocker.patch`) for external deps
   - ✅ `pytest.parametrize` for multiple input cases
   - ✅ Docstrings explaining what's being tested
   - ✅ Type hints throughout
   - ✅ Coverage for error/exception paths
   - ✅ `conftest.py` updates if needed

4. **Test file template** (use this structure):

```python
"""Tests for <module>."""
import pytest
from unittest.mock import patch, MagicMock
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.<module> import <ClassName>, <function>


# ─────────────────────────────────────
# Fixtures
# ─────────────────────────────────────
@pytest.fixture
def sample_data():
    """Reusable test data."""
    return {...}


# ─────────────────────────────────────
# Happy path tests
# ─────────────────────────────────────
def test_<function>_with_valid_input_returns_expected_output():
    """Test normal usage."""
    # Arrange
    input_data = ...

    # Act
    result = function(input_data)

    # Assert
    assert result == expected


# ─────────────────────────────────────
# Edge cases
# ─────────────────────────────────────
@pytest.mark.parametrize("input,expected", [
    ("", ...),
    (None, ...),
    (0, ...),
])
def test_<function>_edge_cases(input, expected):
    """Test boundary conditions."""
    assert function(input) == expected


# ─────────────────────────────────────
# Error handling
# ─────────────────────────────────────
def test_<function>_raises_on_invalid_input():
    """Test that errors are raised/handled properly."""
    with pytest.raises(ValueError):
        function(bad_input)


# ─────────────────────────────────────
# Mocked external calls
# ─────────────────────────────────────
@patch("src.module.external_api_call")
def test_<function>_with_mocked_api(mock_api):
    """Test behavior when external API is mocked."""
    mock_api.return_value = "fake response"
    result = function()
    assert result == "..."
    mock_api.assert_called_once_with(.
