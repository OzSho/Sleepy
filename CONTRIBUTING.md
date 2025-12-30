# Contributing to Sleepy

Thank you for your interest in contributing to Sleepy! This document provides guidelines and instructions for contributing.

## Code of Conduct

By participating in this project, you agree to maintain a respectful and inclusive environment for everyone.

## How to Contribute

### Reporting Bugs

Before creating a bug report, please check existing issues to avoid duplicates.

When filing a bug report, include:
- **Clear title** describing the issue
- **Steps to reproduce** the problem
- **Expected behavior** vs actual behavior
- **Environment details**: OS, Docker version, Python version
- **Logs** from the container (`docker logs sleepy`)
- **Configuration** (sanitized - remove IPs, webhooks, domains)

### Suggesting Features

Feature requests are welcome! Please include:
- **Use case**: Why is this feature needed?
- **Proposed solution**: How should it work?
- **Alternatives considered**: Other approaches you've thought of

### Pull Requests

1. **Fork the repository** and create your branch from `main`
2. **Follow coding standards** (see below)
3. **Test your changes** thoroughly
4. **Update documentation** if needed
5. **Submit PR** with a clear description

## Development Setup

### Prerequisites

- Docker and Docker Compose
- Python 3.11+
- Git

### Local Development

```bash
# Clone your fork
git clone https://github.com/OzSho/sleepy.git
cd sleepy

# Build locally
cd sleepy/
docker build -t sleepy:dev .

# Or for wakey
cd wakey/
docker build -t wakey:dev .

# Run with test configuration
docker run --rm -it \
  -e IDLE_TIMEOUT=60 \
  -e CHECK_INTERVAL=10 \
  -e SERVICE_TEST=http,http://httpbin.org/status/200 \
  sleepy:dev
```

### Testing

Currently, testing is manual. Please verify:
- [ ] Container builds successfully
- [ ] Service checks work (HTTP, Docker, TCP)
- [ ] Webhook triggers correctly
- [ ] Logs are clear and informative

## Coding Standards

### Python

- Follow PEP 8 style guide
- Use meaningful variable and function names
- Add docstrings to functions
- Keep functions focused and small
- Handle exceptions gracefully with logging

### Docker

- Use specific base image tags (not `latest` in Dockerfile)
- Minimize layer count
- Don't run as root when possible
- Include health checks where applicable

### Documentation

- Update README.md for user-facing changes
- Update example files if configuration changes
- Use clear, concise language
- Include code examples where helpful

## Git Workflow

### Branch Naming

- `feature/description` - New features
- `fix/description` - Bug fixes
- `docs/description` - Documentation updates
- `refactor/description` - Code refactoring

### Commit Messages

Follow conventional commits format:

```
type(scope): description

[optional body]

[optional footer]
```

Types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation
- `refactor`: Code refactoring
- `test`: Adding tests
- `chore`: Maintenance tasks

Examples:
```
feat(sleepy): add MQTT service check type
fix(wakey): handle timeout on slow networks
docs: update installation instructions
```

### Pull Request Process

1. Ensure your PR has a clear title and description
2. Link any related issues
3. Request review from maintainers
4. Address review feedback
5. Squash commits if requested

## Project Structure

```
sleepy/
├── sleepy/           # Activity monitor
│   ├── sleepy.py     # Main script
│   └── Dockerfile
├── wakey/            # Wake service
│   ├── wakey.py      # Flask app
│   ├── Dockerfile
│   └── templates/    # HTML templates
├── examples/         # Example configurations
├── docs/             # Documentation
└── README.md
```

## Areas for Contribution

We especially welcome contributions in these areas:

- **New service check types** (e.g., MQTT, gRPC, Redis)
- **Improved documentation** and examples
- **Testing infrastructure**
- **CI/CD pipelines**
- **Alternative notification methods** (beyond webhooks)
- **Web UI for status monitoring**
- **Prometheus metrics export**

## Questions?

If you have questions about contributing:
- Open a GitHub Discussion
- Check existing issues and PRs

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
