# Python Development Rules

## Code Style

- Follow PEP 8 style guide
- Use type hints for function signatures
- Maximum line length: 88 characters (Black formatter)
- Use meaningful variable and function names

## Best Practices

- Write docstrings for all public functions and classes
- Use virtual environments (venv, poetry, uv)
- Pin dependencies with version constraints
- Implement proper error handling
- Write unit tests with pytest
- Use logging instead of print statements

## Project Structure

```
project/
├── src/
│   └── package/
│       ├── __init__.py
│       └── module.py
├── tests/
│   └── test_module.py
├── pyproject.toml
└── README.md
```

## Testing

- Aim for >80% code coverage
- Use fixtures for test data
- Mock external dependencies
- Test edge cases and error conditions
