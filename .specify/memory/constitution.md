<!--
SYNC IMPACT REPORT
==================
Version: 0.0.0 → 1.0.0
Change Type: MAJOR (Initial constitution establishment)
Ratification Date: 2025-10-19
Last Amended: 2025-10-19

Modified Principles:
- NEW: I. Simplicity First (YAGNI)
- NEW: II. Incremental Development
- NEW: III. Testability & Maintainability

Added Sections:
- Core Principles (3 principles defined)
- Development Practices
- Quality Standards
- Governance

Templates Requiring Updates:
- ✅ plan-template.md: Reviewed - "Constitution Check" section aligns with new principles
- ✅ spec-template.md: Reviewed - User stories and requirements align with incremental approach
- ✅ tasks-template.md: Reviewed - Phased approach supports incremental development
- ✅ agent-file-template.md: Reviewed - Generic template, no changes needed
- ✅ checklist-template.md: Reviewed - Generic template, no changes needed

Follow-up TODOs:
- None - All placeholders have been filled with concrete values
-->

# AI Tutor Constitution

## Core Principles

### I. Simplicity First (YAGNI)

**You Aren't Gonna Need It (YAGNI)** - Build only what is needed now, not what might be needed later.

- Start with the simplest solution that solves the current problem
- Avoid premature optimization and over-engineering
- Each feature MUST justify its necessity against current requirements
- Complexity MUST be explicitly justified in writing before implementation
- Prefer flat structures over deep hierarchies unless depth serves a clear purpose
- Default to single files, single modules, single services until proven insufficient

**Rationale**: Complexity is a liability. Simple code is easier to understand, test, modify, and debug. Speculative features add maintenance burden without proven value.

### II. Incremental Development

**Build in small, working increments** - Each step MUST be independently testable and deliverable.

- Features MUST be broken down into independently deployable user stories
- Each user story MUST be prioritized (P1, P2, P3...) and testable on its own
- Complete and verify one user story before starting the next
- Every increment MUST leave the system in a working, deployable state
- Refactor only when current code blocks current work, not for future hypotheticals

**Rationale**: Incremental delivery reduces risk, provides early feedback, and ensures continuous value delivery. Working software at every step prevents integration nightmares.

### III. Testability & Maintainability

**Write code that is easy to test and maintain** - Design for clarity and verifiability.

- Code MUST be self-documenting through clear naming and simple structure
- Functions SHOULD do one thing and do it well (Single Responsibility)
- Dependencies MUST be explicit and minimal
- Testing SHOULD be easy without mocking frameworks when possible
- Public interfaces MUST be stable; internal changes SHOULD NOT break external contracts
- Documentation MUST explain "why" decisions were made, not "what" the code does

**Rationale**: Testable code is modular code. Maintainable code survives team changes and time. Clear design reduces cognitive load and onboarding time.

## Development Practices

### Code Organization

- Organize by feature/domain, not by technical layer, when it improves clarity
- Keep related code close together
- Avoid premature abstraction - wait for patterns to emerge from at least 3 use cases

### Dependency Management

- Minimize external dependencies
- Each dependency MUST justify its inclusion (what problem does it solve that we cannot solve simply?)
- Prefer standard library solutions over third-party when reasonable
- Document why each major dependency was chosen

### Error Handling

- Fail fast and fail clearly
- Error messages MUST be actionable for developers and safe for users
- Log errors with sufficient context for debugging
- Avoid silent failures

## Quality Standards

### Code Review Requirements

- All code MUST be reviewed before merge
- Reviews MUST verify compliance with this constitution
- Reviewers MUST challenge unnecessary complexity
- If complexity is needed, justification MUST be documented in code or commit message

### Testing Discipline

- Tests are OPTIONAL unless explicitly required by feature specification
- When tests are required:
  - Write tests before implementation when following TDD
  - Tests MUST be clear about what they verify and why
  - Integration tests for critical user journeys
  - Avoid testing implementation details; test behavior

### Performance & Scalability

- Optimize for readability first, performance second
- Performance optimization MUST be driven by measured bottlenecks, not assumptions
- Document performance requirements in feature specifications
- Load testing SHOULD be done before optimization

## Governance

### Constitutional Authority

This constitution supersedes all other practices, conventions, and preferences. When in doubt, refer to this document.

### Amendment Process

1. Amendments MUST be proposed in writing with clear rationale
2. Amendments MUST identify impact on existing code and templates
3. Version bumps follow semantic versioning:
   - **MAJOR**: Backward-incompatible principle changes or removals
   - **MINOR**: New principles or expanded guidance
   - **PATCH**: Clarifications, wording fixes, non-semantic changes
4. All templates and dependent files MUST be updated before ratification
5. Migration plan MUST be documented for breaking changes

### Compliance Review

- All pull requests MUST verify compliance with constitutional principles
- Violations MUST be called out in code review
- Repeated violations trigger team discussion about whether constitution needs updating or enforcement needs strengthening

### Living Document

This constitution is a living document. As the project evolves:

- Update principles when they no longer serve the project
- Remove principles that are no longer relevant
- Add principles when patterns emerge that need codification
- Treat this as code: version it, review changes, test impact

**Version**: 1.0.0 | **Ratified**: 2025-10-19 | **Last Amended**: 2025-10-19
