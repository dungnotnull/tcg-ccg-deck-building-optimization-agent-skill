# Contributing to tcg-ccg-deck-building-optimization

Thank you for your interest in contributing to tcg-ccg-deck-building-optimization! This document provides guidelines and standards for contributing to the project.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Workflow](#development-workflow)
- [Coding Standards](#coding-standards)
- [Testing Guidelines](#testing-guidelines)
- [Documentation Standards](#documentation-standards)
- [Submission Guidelines](#submission-guidelines)

## Code of Conduct

Please read and follow our [Code of Conduct](CODE_OF_CONDUCT.md) to ensure a welcoming and inclusive community for all contributors.

## Getting Started

### Prerequisites

- Python 3.9 or higher
- Git
- Familiarity with TCG/CCG concepts (helpful but not required)
- Basic understanding of Markdown and JSON schemas

### Setup Development Environment

```bash
# Clone the repository
git clone https://github.com/your-org/tcg-ccg-deck-building-optimization.git
cd tcg-ccg-deck-building-optimization

# Install dependencies
pip install -r requirements.txt

# Install in editable mode for development
pip install -e .

# Verify installation
python tools/validate_project.py
python tools/run_test_scenarios.py
```

### Project Structure

```
tcg-ccg-deck-building-optimization/
├── config/              # Configuration management
├── references/          # Documentation and templates
├── assets/              # Static resources and schemas
├── skills/              # Claude Code skill definitions
├── tools/               # CLI tools and utilities
├── tcg_deck_optimizer/  # Production engine
└── tests/               # Test suite
```

## Development Workflow

### 1. Branch Strategy

- `main` - Stable production code
- `develop` - Integration branch for features
- `feature/*` - Feature branches
- `fix/*` - Bug fix branches
- `docs/*` - Documentation updates

### 2. Creating a Feature Branch

```bash
# Update your local main branch
git checkout main
git pull origin main

# Create a new feature branch
git checkout -b feature/your-feature-name
```

### 3. Making Changes

- Make small, focused commits
- Write clear commit messages following [Conventional Commits](https://www.conventionalcommits.org/)
- Test your changes thoroughly

#### Commit Message Format

```
type(scope): description

[optional body]

[optional footer]
```

**Types:**
- `feat` - New feature
- `fix` - Bug fix
- `docs` - Documentation changes
- `style` - Code style changes (formatting, etc.)
- `refactor` - Code refactoring
- `test` - Adding or updating tests
- `chore` - Maintenance tasks

**Example:**
```
feat(config): add environment variable support for API keys

Add support for configuring API keys through environment variables
(TCG_ARXIV_API_KEY, TCG_S2_API_KEY) for enhanced security.

Closes #123
```

### 4. Testing

Before submitting:

```bash
# Run validation
python tools/validate_project.py

# Run all tests
python tools/run_test_scenarios.py
pytest -q

# Run specific test
python tests/test_hypergeometric.py
```

### 5. Submitting Pull Requests

- Create a pull request from your feature branch to `develop`
- Fill out the PR template completely
- Link related issues
- Ensure all CI checks pass
- Request review from maintainers

## Coding Standards

### Python Code Style

Follow [PEP 8](https://www.python.org/dev/peps/pep-0008/) and [PEP 257](https://www.python.org/dev/peps/pep-0257/):

```python
"""Module docstring explaining purpose."""

from __future__ import annotations


def function_name(param1: str, param2: int) -> bool:
    """Brief function description.

    Args:
        param1: Description of param1
        param2: Description of param2

    Returns:
        Description of return value
    """
    # Implementation here
    return True
```

### Key Guidelines

1. **Type Hints** - Always include type hints for function signatures
2. **Docstrings** - Provide clear docstrings for all modules, classes, and functions
3. **Error Handling** - Use proper exception handling with specific error types
4. **Logging** - Use structured logging with appropriate severity levels
5. **No Placeholders** - Never submit code with TODO, FIXME, or placeholder implementations

### Configuration Code

Configuration should be defined in `/config` with proper dataclass models:

```python
from dataclasses import dataclass
from typing import List


@dataclass(frozen=True)
class ConfigSection:
    """Configuration section description."""
    field1: str
    field2: int = 10
    field3: List[str] = field(default_factory=list)
```

### JSON Schema Standards

All schemas must follow JSON Schema draft-07:

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "Descriptive Title",
  "type": "object",
  "required": ["field1", "field2"],
  "properties": {
    "field1": {
      "type": "string",
      "description": "Field description"
    }
  }
}
```

## Testing Guidelines

### Unit Tests

- Test individual functions and classes in isolation
- Use descriptive test names that explain what is being tested
- Follow the Arrange-Act-Assert pattern
- Mock external dependencies

```python
def test_hypergeometric_p_at_least_one():
    """Test calculation of P(at least one success)."""
    # Arrange
    population = 60
    successes = 4
    sample = 7
    
    # Act
    result = p_at_least_one(population, successes, sample)
    
    # Assert
    assert 0 <= result <= 1
    assert result > 0.3  # Known value for this case
```

### Integration Tests

- Test interactions between components
- Use real data where appropriate
- Test error conditions and edge cases

### End-to-End Tests

- Test complete workflows
- Defined in `tests/test-scenarios.md`
- Run via `tools/run_test_scenarios.py`

### Test Coverage

- Aim for >80% code coverage
- All critical paths must be tested
- All quality gates must be exercised

## Documentation Standards

### Code Documentation

- Every module must have a docstring explaining its purpose
- Every public function/class must have a docstring
- Use Google style docstrings

### Markdown Documentation

- Use proper markdown formatting
- Include tables for structured information
- Use code blocks with language specification
- Include diagrams where helpful (ASCII or mermaid)

### Updating Documentation

When making changes:

1. Update relevant code documentation
2. Update README.md if user-facing changes
3. Update CHANGELOG.md for notable changes
4. Update relevant reference docs in `/references`

### Documentation Files

- **CLAUDE.md** - Skill identity (only changes for skill-level changes)
- **README.md** - User-facing documentation
- **PROJECT-detail.md** - Technical specification
- **CHANGELOG.md** - Version history

## Submission Guidelines

### Before Submitting

- [ ] All tests pass
- [ ] Code follows style guidelines
- [ ] Documentation is updated
- [ ] CHANGELOG.md is updated
- [ ] Commit messages follow conventions
- [ ] PR description is complete

### Pull Request Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
- [ ] Unit tests added/updated
- [ ] Integration tests pass
- [ ] Manual testing completed

## Documentation
- [ ] README.md updated (if needed)
- [ ] CHANGELOG.md updated
- [ ] Code documentation updated

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Comments added for complex logic
- [ ] Documentation updated
- [ ] No new warnings generated
- [ ] Tests added/updated
- [ ] All tests passing
```

## Getting Help

### Questions?

- Check existing [Issues](https://github.com/your-org/tcg-ccg-deck-building-optimization/issues)
- Read the [Documentation](README.md)
- Ask in [Discussions](https://github.com/your-org/tcg-ccg-deck-building-optimization/discussions)

### Bug Reports

Use the issue tracker with the `bug` label and provide:
- Python version
- Steps to reproduce
- Expected vs actual behavior
- Relevant logs/errors

### Feature Requests

Use the issue tracker with the `enhancement` label and describe:
- Use case and motivation
- Proposed solution (if any)
- Potential impact

## Recognition

Contributors will be recognized in:
- CONTRIBUTORS.md file
- Release notes for significant contributions
- Project documentation for major contributions

Thank you for contributing to tcg-ccg-deck-building-optimization! 🚀
