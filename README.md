# CollabFlow

A real-time collaborative project management application built to demonstrate full-stack engineering, WebSocket architecture, graph algorithms, and production deployment practices.

## Overview

CollabFlow is a team project management tool with live collaboration and task dependency management. When one user moves a task on the board, everyone else viewing that project sees the update immediately through WebSocket connections. Task dependencies are validated as a directed acyclic graph—circular dependencies are detected and prevented using depth-first search.

This project demonstrates practical engineering experience with:
- Real-time WebSocket architecture with connection management and automatic reconnection
- Graph algorithms (cycle detection, topological sort, critical path calculation)
- Full-stack type safety with Pydantic and TypeScript
- Security patterns including HttpOnly cookies, CSRF protection, and rate limiting
- Production containerization with Docker multi-stage builds
- AWS EC2 deployment with HTTPS/TLS automation

## Demo

### Real-Time Collaboration Video

[Watch the real-time collaboration demo](docs/demo/realtime-collaboration-demo.mov)

This 19-second recording shows two browser windows connected to the same project board. When a task is dragged in one window, it automatically appears in the other window without refresh, demonstrating WebSocket synchronization.

### Screenshots

**Login Page**

![Login Page](docs/screenshots/01-login.png)

**Kanban Board with Drag-and-Drop**

![Kanban Board](docs/screenshots/02-board-overview.png)

**Analytics Dashboard**

![Analytics](docs/screenshots/03-analytics.png)

## What This Project Solves

Teams need visibility into task status, dependencies, and blockers. Manual tracking of "Task B depends on Task A" relationships is error-prone and doesn't scale. Real-time updates matter when multiple people work on the same project—seeing changes as they happen reduces confusion and prevents duplicate work.

CollabFlow addresses these by:
- Enforcing valid dependency graphs (no circular dependencies)
- Broadcasting task changes instantly via WebSocket
- Providing analytics that identify critical paths and bottlenecks

## Features

**Workspaces and Projects**  
Create workspaces for teams, add members with roles (owner, admin, member, viewer), and organize work into projects. Role-based access control determines who can edit, create, or delete resources.

**Kanban Board**  
Drag-and-drop interface with five columns (Backlog, To Do, In Progress, In Review, Done). Task positions persist across sessions. Assign priority, due dates, and team members.

**Task Dependencies**  
Create dependencies between tasks to enforce execution order. The backend validates that dependencies form a directed acyclic graph. Attempts to create circular dependencies return a 400 error.

**Real-Time Collaboration**  
When a task is created, updated, or deleted, the backend broadcasts a WebSocket message to all users viewing that project. Clients invalidate their cache and refetch data, keeping the UI synchronized. Automatic reconnection with exponential backoff handles network interruptions.

**Conflict Resolution**  
Each task has a version number that increments on updates. If two users edit the same task simultaneously, the second update fails with a 409 Conflict error. The client can retry with the latest version.

**Analytics**  
View task counts by status, completion rate, overdue tasks, and 7-day completion trends. The graph analysis page shows topological sort order, critical path (longest dependency chain), and total project duration based on estimated hours.

**Graph Algorithms**
- **Cycle Detection:** Depth-first search with three-color marking finds back edges in O(V + E) time
- **Topological Sort:** Kahn's algorithm returns a valid task execution order in O(V + E) time
- **Critical Path:** Calculates earliest start times and identifies the longest path through the dependency graph

All algorithms are implemented in `backend/app/algorithms/graph.py` and covered by unit tests.

## Technology Stack

**Backend:** FastAPI (Python 3.11)  
Chosen for async support, automatic OpenAPI documentation, and built-in WebSocket support.

**Database:** PostgreSQL 15  
Relational model fits the workspace → project → task hierarchy. Foreign keys enforce referential integrity. Alembic manages schema migrations.

**Frontend:** React 18 + TypeScript 5 + Vite  
React for component architecture, TypeScript for type safety, Vite for fast development builds. TanStack Query manages server state caching and cache invalidation.

**Real-Time:** WebSockets  
Lower latency than HTTP polling. The browser automatically includes HttpOnly cookies in WebSocket handshakes for authentication.

**UI:** Tailwind CSS + Shadcn UI  
Utility-first styling with accessible component primitives. @dnd-kit provides drag-and-drop without React DnD dependencies.

**Testing:** Pytest (backend), Vitest (frontend)  
Comprehensive test coverage includes API endpoints, graph algorithms, WebSocket broadcasting, security hardening, and CSRF protection on the backend. Frontend tests cover state management, utilities, and API client behavior.

**Deployment:** Docker + Docker Compose + Caddy  
Multi-stage builds optimize production images. Caddy handles automatic HTTPS/TLS certificate management.

## Architecture

```mermaid
graph TB
    subgraph "Frontend (React + TypeScript)"
        UI[UI Components]
        Store[Zustand Stores]
        API[API Client]
        WS[WebSocket Service]
    end

    subgraph "Backend (FastAPI)"
        Auth[Auth Endpoints]
        Tasks[Task Endpoints]
        Analytics[Analytics Endpoints]
        WSHandler[WebSocket Handler]
        ConnMgr[Connection Manager]
        Graph[Graph Algorithms]
    end

    subgraph "Database (PostgreSQL)"
        Users[(Users)]
        Workspaces[(Workspaces)]
        Projects[(Projects)]
        TasksDB[(Tasks)]
        Deps[(Dependencies)]
    end

    UI -->|HTTP| API
    UI -->|WS| WS
    WS -->|Connect| WSHandler
    API -->|POST/PATCH/DELETE| Tasks
    Tasks -->|Broadcast| ConnMgr
    ConnMgr -->|Send JSON| WSHandler
    WSHandler -->|Message| WS
    Tasks -->|Query| TasksDB
    Tasks -->|Validate| Graph
    Graph -->|Check cycle| Deps
    Auth -->|Hash password| Users
    Analytics -->|Aggregate| TasksDB
```

**Data Flow for Drag-and-Drop:**

1. User drags task from column A to column B
2. Frontend optimistically updates UI
3. Frontend sends `PATCH /api/v1/tasks/{id}` with new status and version
4. Backend validates user permissions and version match
5. Backend updates database, increments version
6. Backend broadcasts WebSocket message to all project viewers
7. All connected clients receive message, invalidate cache, refetch tasks
8. UI updates with confirmed server state

For detailed sequence diagrams and message formats, see [ARCHITECTURE.md](./ARCHITECTURE.md).

## Real-Time Implementation

**WebSocket Connection Manager**  
The backend maintains a map of `project_id → Set[WebSocket]`. When a user connects, the backend:
1. Extracts JWT from the Cookie header
2. Verifies project access
3. Adds the connection to the project's room

Disconnections are detected via WebSocket close events or failed sends.

**Message Types:**
- `task_created`: New task added
- `task_updated`: Task modified (including drag-and-drop)
- `task_deleted`: Task removed
- `dependency_added`: Dependency created
- `dependency_removed`: Dependency deleted

**Automatic Reconnection:**  
The frontend WebSocket service retries on disconnect with exponential backoff: 1s, 2s, 4s, 8s, 16s (max 5 attempts). A heartbeat ping every 30 seconds detects stale connections.

**Optimistic Updates:**  
When you drag a task, the UI updates immediately. If the server rejects the change (version conflict or permission error), the client refetches and displays the server state.

Implementation: `backend/app/realtime/connection_manager.py` and `frontend/src/services/websocket.ts`

## Authentication and Security

**Registration and Login:**  
Passwords are hashed with bcrypt before storage. On login, the backend generates a JWT and sets it in an HttpOnly, SameSite=Lax cookie. HttpOnly prevents JavaScript from accessing the token (XSS mitigation). SameSite=Lax reduces CSRF risk by limiting cross-site cookie transmission.

**Protected Routes:**  
FastAPI dependency injection extracts the JWT from cookies, validates it, and injects the current user into route handlers. Invalid or expired tokens return 401.

**Roles:**  
Workspace members have roles: owner, admin, member, viewer. Owners can delete workspaces, admins can manage members, members can edit projects/tasks, viewers can only read.

**WebSocket Authentication:**  
The browser includes cookies in the WebSocket handshake. The backend extracts the JWT from the Cookie header, verifies the token and project access, then either accepts or rejects the connection.

**CSRF Protection:**  
State-changing operations (POST, PATCH, DELETE) require a CSRF token in the `X-CSRF-Token` header. The token is delivered in a non-HttpOnly cookie that JavaScript can read.

**Rate Limiting:**  
- Registration: 3 requests per 60 minutes per IP
- Login: 5 requests per 15 minutes per IP

## Task Dependencies and Graph Algorithms

**Graph Representation:**  
Tasks are nodes, dependencies are directed edges. "Task B depends on Task A" creates edge A → B (A must finish before B starts).

**Cycle Detection (DFS):**

```python
def has_cycle(graph: Dict[str, List[str]]) -> bool:
    WHITE, GRAY, BLACK = 0, 1, 2
    color = {node: WHITE for node in graph}
    
    def dfs(node):
        if color[node] == GRAY:  # Back edge found
            return True
        if color[node] == BLACK:
            return False
        color[node] = GRAY
        for neighbor in graph[node]:
            if dfs(neighbor):
                return True
        color[node] = BLACK
        return False
    
    return any(dfs(n) for n in graph if color[n] == WHITE)
```

When adding a dependency, the backend constructs the graph and runs cycle detection. If a cycle exists, the request fails with 400 Bad Request.

**Topological Sort (Kahn's Algorithm):**  
Calculates in-degree for each node, processes nodes with in-degree 0, and outputs a valid execution order.

**Critical Path:**  
Performs topological sort, calculates earliest start times by propagating durations forward, then backtracks from the node with maximum finish time to find the longest path.

**Testing:**  
9 test cases cover simple chains, complex DAGs, circular dependencies, disconnected components, and critical path calculation.

## AWS Production Deployment

This project was deployed to AWS EC2 to demonstrate production containerization, HTTPS configuration, and real-time WebSocket collaboration over secure connections.

**Deployment Details:**
- **Instance:** EC2 m7i-flex.large (2 vCPU, 8 GB RAM) in us-east-2
- **OS:** Ubuntu 24.04 LTS
- **Containers:** PostgreSQL, FastAPI backend, Nginx frontend
- **Reverse Proxy:** Caddy with automatic Let's Encrypt TLS certificates
- **Security:** HTTPS enforcement, secure cookies, CSRF protection, rate limiting
- **Verification:** Manual testing confirmed user authentication, WebSocket synchronization, task CRUD, dependency validation, and analytics

The deployment was used to capture the real-time collaboration demo video and verify production functionality. After completing the demonstration and documentation, the EC2 instance was intentionally terminated to avoid ongoing infrastructure costs.

**Deployment Architecture:**

```
Internet (HTTPS/WSS)
         ↓
┌────────────────────────────────────┐
│  AWS EC2 (us-east-2)               │
│  Ubuntu 24.04 · m7i-flex.large     │
│                                     │
│  ┌──────────────────────────────┐  │
│  │  Caddy Reverse Proxy         │  │
│  │  • Automatic HTTPS/TLS       │  │
│  │  • WebSocket upgrade         │  │
│  └──────┬────────────────┬──────┘  │
│         │                │          │
│    ┌────▼─────┐  ┌──────▼──────┐   │
│    │ FastAPI  │  │ React+Nginx │   │
│    │ Backend  │  │  Frontend   │   │
│    └────┬─────┘  └─────────────┘   │
│         │                           │
│    ┌────▼──────────┐                │
│    │  PostgreSQL   │                │
│    └───────────────┘                │
└────────────────────────────────────┘
```

Complete deployment documentation, including Docker configuration, security hardening, and infrastructure setup, is available in [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md).

## Local Development Setup

**Prerequisites:**  
- Docker and Docker Compose installed
- Ports 5433 (PostgreSQL), 8001 (backend), 5174 (frontend) available

**Steps:**

```bash
# Clone repository
git clone https://github.com/Latha2308/collabflow-realtime-project-management.git
cd collabflow-realtime-project-management

# Start services (uses default development credentials)
docker-compose up -d

# Check status
docker-compose ps

# View backend logs
docker-compose logs -f backend

# Wait for "Application startup complete"
```

**Access:**
- Frontend: http://localhost:5174
- Backend API: http://localhost:8001
- API Docs: http://localhost:8001/docs
- PostgreSQL: `localhost:5433` (user: `collabflow`, password: `local_dev_only_not_for_production`)

**Environment Configuration:**  
Docker Compose uses sensible defaults for local development. For production deployment, copy `.env.example` to `.env.prod` and set strong random values for `SECRET_KEY` and `POSTGRES_PASSWORD`.

## Running Tests

**Backend:**

```bash
docker-compose exec backend pytest tests/ -v
```

The test suite includes 81 tests covering authentication, authorization, task operations, dependency validation, graph algorithms (DFS, topological sort, critical path), WebSocket broadcasting and security, CSRF protection, rate limiting, and configuration validation.

**Frontend:**

```bash
docker-compose exec frontend npm test -- --run
```

Unit tests for Zustand stores, utility functions, and API client behavior. GitHub Actions CI runs both backend and frontend test suites on every push.

**Linting:**

```bash
docker-compose exec backend ruff check .
docker-compose exec frontend npm run lint
```

**Type Checking:**

```bash
docker-compose exec frontend npm run type-check
```

## Engineering Decisions and Tradeoffs

**WebSocket Authentication with HttpOnly Cookies:**  
Passing JWTs in WebSocket URLs would expose tokens in logs and browser history. Using HttpOnly cookies keeps tokens inaccessible to JavaScript and out of URLs. The backend extracts the token from the Cookie header by parsing `websocket.headers.get("cookie")`.

**Optimistic Concurrency Control:**  
Version numbers prevent the lost update problem when two users edit the same task simultaneously. Without versioning, the last write would silently overwrite the first user's changes. With versioning, conflicts return 409, and the client can refetch and retry.

**Broadcast Minimal Messages:**  
WebSocket messages contain only task IDs and change types. Clients refetch full data from the REST API after receiving notifications. This keeps WebSocket traffic low but requires an additional HTTP request. An alternative would be sending complete task objects in messages, eliminating refetches but increasing message size.

**Single-Server Limitation:**  
The connection manager stores WebSocket connections in memory. This works for a single backend instance but doesn't scale horizontally. For production multi-server deployments, use Redis pub/sub to broadcast messages across instances.

**Drag-and-Drop Concurrency:**  
If two users drag the same task simultaneously, the first request succeeds and increments the version. The second request fails with 409 Conflict. The losing client's optimistic UI update reverts when the refetch returns the new version from the server.

## Known Limitations

**What Works:**
- Complete CRUD for workspaces, projects, tasks
- Real-time collaboration via WebSocket
- Task dependencies with cycle detection
- Analytics dashboard
- Role-based access control
- Comprehensive test coverage (backend and frontend)
- Docker Compose local development
- GitHub Actions CI/CD
- AWS production deployment (demonstrated, then terminated)

**Current Limitations:**
- In-memory WebSocket connections (no Redis for multi-server scaling)
- No email notifications
- No file attachments on tasks
- No presence indicators (online users)
- No conflict resolution UI (409 errors require manual retry)
- FastAPI deprecation warnings for `@app.on_event` (functionality works, needs migration to lifespan context manager)

## Future Improvements

- Timeline/Gantt chart view with dependency arrows
- Presence indicators showing active users
- Collaborative cursors during drag-and-drop
- Email notifications for task assignments and due dates
- File attachment uploads
- Full-text search across tasks
- Redis pub/sub for multi-server WebSocket scaling
- Conflict resolution UI showing diffs when version conflicts occur
- Audit logs tracking all changes
- Mobile app (React Native or Flutter)

## Documentation

- [ARCHITECTURE.md](./ARCHITECTURE.md) - Detailed real-time collaboration architecture, sequence diagrams, message formats
- [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) - AWS deployment guide, Docker configuration, security hardening
- [docs/demo/README.md](docs/demo/README.md) - Demo materials, screenshot capture instructions
- API Documentation: http://localhost:8001/docs (Swagger UI when running locally)

## License

MIT License - See LICENSE file for details.
