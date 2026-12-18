# Contributing to Higgsfield MCP

Thank you for your interest in contributing!

## Development Setup

### Clone the Repository

```bash
git clone <repository-url>
cd higgsfield-mcp
```

### Install Development Dependencies

```bash
pip install -e ".[dev]"
```

### Run Tests

```bash
# Run test suite
python test_server.py

# Run with pytest (if installed)
pytest
```

### Code Quality

```bash
# Format code
black .

# Lint code
ruff check .
```

## Git Workflow

This repository has its own git history separate from the parent mcp_creator project.

### Current Status

```bash
# Check current branch
git branch

# View commit history
git log --oneline
```

### Publishing to GitHub

To publish this repository:

```bash
# Add remote
git remote add origin <url-del-tuo-repo>

# Push to GitHub
git push -u origin main
```

### Creating a New Release

1. Update version in `pyproject.toml`
2. Update CHANGELOG (if you create one)
3. Commit changes:
   ```bash
   git add pyproject.toml
   git commit -m "Bump version to x.y.z"
   ```
4. Tag the release:
   ```bash
   git tag -a v0.1.0 -m "Release v0.1.0"
   git push origin v0.1.0
   ```

## Project Structure

```
higgsfield-mcp/
├── src/higgsfield_mcp/
│   ├── __init__.py         # Package exports
│   └── server.py           # MCP server (tools + transports), uses higgsfield-client
├── examples/               # Example code
├── tests/                  # Test suite (add here)
├── docs/                   # Additional documentation (add here)
├── pyproject.toml          # Package configuration
├── requirements.txt        # Dependencies
└── README.md              # Main documentation
```

## Making Changes

### Adding New Features

1. Create a feature branch:
   ```bash
   git checkout -b feature/your-feature
   ```

2. Make your changes
3. Test thoroughly
4. Commit with descriptive message
5. Push and create Pull Request

### Code Style

- Use Black for formatting (line length: 100)
- Use type hints
- Add docstrings to all public functions
- Follow PEP 8

### Commit Messages

Format:
```
<type>: <short description>

<optional longer description>

<optional footer>
```

Types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `refactor`: Code refactoring
- `test`: Test additions/changes
- `chore`: Build/tooling changes

Example:
```
feat: Add support for custom motion presets

- Implement motion preset validation
- Add documentation for motion parameters
- Update test suite

Closes #123
```

## Testing

### Manual Testing

```bash
# Test with real API
export HF_KEY=<key-id>:<key-secret>
python test_server.py --live
```

### Adding Tests

Create test files in `tests/` directory:

```python
# tests/test_tools.py
import pytest
from higgsfield_mcp import server

@pytest.mark.asyncio
async def test_tools_registered():
    names = {t.name for t in await server.list_tools()}
    assert "run_model" in names
```

## Documentation

### Updating Documentation

- **README.md** - Main API documentation
- **QUICKSTART.md** - Quick start guide
- **CLAUDE_CODE_SETUP.md** - Claude Code specific setup
- **PROJECT_SUMMARY.md** - Project overview

### Adding Examples

Add new examples to `examples/` directory with clear comments.

## Publishing to PyPI

### Prerequisites

```bash
pip install build twine
```

### Build Package

```bash
python -m build
```

### Test on TestPyPI

```bash
python -m twine upload --repository testpypi dist/*
```

### Publish to PyPI

```bash
python -m twine upload dist/*
```

## Questions?

- Open an issue for bugs
- Start a discussion for questions
- Submit PRs for improvements

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
