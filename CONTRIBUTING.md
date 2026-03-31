# Contributing to Swatch MCP Server

Thank you for your interest in contributing to the Swatch MCP Server! This document provides guidelines for contributing to this project.

## Getting Started

1. **Fork the repository** on GitHub
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/YOUR-USERNAME/swatch-mcp-server.git
   cd swatch-mcp-server
   ```
3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
4. **Set up the database:**
   ```bash
   python setup_database.py
   ```
5. **Run tests** to verify setup:
   ```bash
   python test_server.py
   ```

## Development Workflow

### Making Changes

1. **Create a feature branch:**
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes** - follow the code style below

3. **Test your changes:**
   ```bash
   python test_server.py
   ```

4. **Commit your changes:**
   ```bash
   git add .
   git commit -m "Brief description of your changes"
   ```

5. **Push to your fork:**
   ```bash
   git push origin feature/your-feature-name
   ```

6. **Open a Pull Request** on GitHub

## Code Style

- Follow PEP 8 for Python code
- Use meaningful variable and function names
- Add docstrings to functions and classes
- Keep functions focused and single-purpose
- Comment complex logic

## Adding New Features

### Adding a New MCP Tool

1. Add the tool handler in `server.py`:
   ```python
   @server.call_tool()
   async def call_tool(name: str, arguments: dict) -> list[types.TextContent]:
       if name == "your_new_tool":
           # Implementation
   ```

2. Add corresponding database query in `database.py`
3. Update the tool list in `server.py`'s `list_tools()`
4. Add tests in `test_server.py`
5. Update documentation (README.md, DEMO.md)

### Adding New Mock Data

1. Edit `generate_mock_data.py`
2. Update `schema.sql` if schema changes are needed
3. Regenerate database: `python setup_database.py --regenerate`
4. Verify with tests

## Testing

### Running Tests

```bash
# Run all tests
python test_server.py

# Test specific functionality
# Add your test cases to test_server.py
```

### What to Test

- New tools work correctly
- Database queries return expected results
- Error handling works properly
- Edge cases are handled

## Documentation

When adding features, update:

- **README.md** - If it affects setup or usage
- **DEMO.md** - Add example queries
- **QUICKSTART.md** - If it affects quick start
- **Code comments** - For complex logic

## Pull Request Guidelines

### Before Submitting

- [ ] Tests pass (`python test_server.py`)
- [ ] Code follows style guidelines
- [ ] Documentation is updated
- [ ] Commit messages are clear
- [ ] No hardcoded paths or credentials

### PR Description Should Include

- **What:** Brief description of changes
- **Why:** Reason for the changes
- **How:** Technical approach (if complex)
- **Testing:** How you tested the changes

### Example PR Template

```markdown
## Description
Brief description of what this PR does

## Motivation
Why these changes are needed

## Changes
- Change 1
- Change 2

## Testing
How the changes were tested

## Checklist
- [ ] Tests pass
- [ ] Documentation updated
- [ ] Code style followed
```

## Reporting Issues

### Bug Reports

Include:
- **Description:** What's wrong
- **Steps to reproduce:** How to trigger the bug
- **Expected behavior:** What should happen
- **Actual behavior:** What actually happens
- **Environment:** Python version, OS, etc.

### Feature Requests

Include:
- **Use case:** What problem does this solve
- **Proposed solution:** How it could work
- **Alternatives:** Other approaches considered

## Questions?

- Open an issue for questions
- Check existing documentation first
- Be specific and provide context

## Code of Conduct

- Be respectful and professional
- Welcome newcomers and help them learn
- Focus on constructive feedback
- Assume good intentions

## License

By contributing, you agree that your contributions will be licensed under the same license as the project (GPLv3).

---

Thank you for contributing to make Swatch MCP Server better! 🎉
