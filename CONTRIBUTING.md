# Contributing

## Development Workflow
1. Install dependencies with `python -m pip install -e .[dev]`
2. Run `python -m pytest`
3. Keep contracts typed and tests updated with behavior changes
4. Document any new provider, agent, or API surface

## Code Standards
- Prefer small, testable modules
- Keep adapters behind interfaces
- Preserve deterministic local test behavior
- Avoid coupling business logic directly to third-party providers

## Pull Request Checklist
- tests pass locally
- docs updated where behavior changed
- security implications reviewed
- new endpoints include auth and validation
