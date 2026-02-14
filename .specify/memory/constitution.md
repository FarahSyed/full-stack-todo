<!--
Sync Impact Report:
Version change: N/A → 1.0.0 (initial creation)
Modified principles: None (initial creation)
Added sections: All sections (initial creation)
Removed sections: None
Templates requiring updates: ✅ updated / ⚠ pending
Follow-up TODOs: None
-->
# Todo App - Hackathon II Constitution

## Core Principles

### Spec-Driven Development
All development begins with and follows specifications located in /specs directory; Features must be implemented according to their respective spec files (features, api, database, ui); Specifications must be updated when requirements change to maintain consistency.

### Full-Stack Architecture
Backend services developed using FastAPI with SQLModel ORM and Neon PostgreSQL; Frontend built with Next.js 14 using TypeScript and Tailwind CSS; API communication follows standardized patterns through /lib/api.ts client.

### Test-First (NON-NEGOTIABLE)
Testing strategy must be planned before implementation; Tests must be written and validated before feature implementation begins; Red-Green-Refactor cycle strictly enforced for all code changes.

### Monorepo Organization
All code resides in a single repository with clear separation between frontend and backend; Specification documents guide both frontend and backend implementations; Dependencies between frontend and backend managed through well-defined API contracts.

### API-First Design
All backend routes follow /api/ convention; Pydantic models used for all request/response validation; JSON responses returned consistently across all endpoints.

### Component-Based Frontend
Frontend follows server-first pattern with client components only when interactivity is required; Components organized in /components directory with pages/layouts in /app directory; API calls centralized through dedicated client library.

## Additional Constraints
Technology stack requirements: Next.js 14, FastAPI, SQLModel, Neon PostgreSQL, TypeScript, Tailwind CSS; Environment variables used for configuration; Docker compose for local development environment.

## Development Workflow
Specification-driven development: Always read relevant spec before implementing; Backend implementation follows @backend/CLAUDE.md guidelines; Frontend implementation follows @frontend/CLAUDE.md guidelines; Both frontend and backend tested together using docker-compose up.

## Governance
This constitution governs all development practices for the Todo App project; All pull requests must verify compliance with these principles; Changes to core principles require team approval and documentation update; Use CLAUDE.md files for detailed implementation guidance.

**Version**: 1.0.0 | **Ratified**: 2026-01-28 | **Last Amended**: 2026-01-28