# HITMS Architecture

## System Overview

HITMS is a modular, configuration-driven hospital IT monitoring platform designed for on-premises deployment within a hospital's authorized local network.

```
                    HOSPITAL IT NETWORK
                            |
       +--------------------+--------------------+
       |                    |                    |
       v                    v                    v
 Windows Computers       Servers          Network Devices
       |                    |                    |
 HITMS Agent          Monitoring/API          SNMP
       |                    |                    |
       +--------------------+--------------------+
                            |
                            v
                    HITMS BACKEND API
                            |
          +-----------------+-----------------+
          |                 |                 |
          v                 v                 v
      PostgreSQL       Alert Engine      Analytics Engine
          |                 |                 |
          +-----------------+-----------------+
                            |
                            v
                  Configuration Engine
                            |
                            v
                     WEB APPLICATION
```

## Technology Stack

| Layer | Technology |
|-------|------------|
| Frontend | React 18, TypeScript, Vite, Tailwind CSS, Recharts |
| Backend | Python 3.12, Django 5, Django REST Framework |
| Database | PostgreSQL 16 |
| Task Queue | Celery + Redis |
| Agent | Python (Windows) |
| ML (optional) | Scikit-learn |
| Real-time | Django Channels (WebSockets) |

## Backend Module Structure

```
backend/
├── hitms/                    # Django project settings
├── apps/
│   ├── accounts/             # Users, auth, RBAC, sessions
│   ├── organization/         # Departments, buildings, locations
│   ├── devices/              # Devices, types, metrics, discovery
│   ├── monitoring/           # Agents, heartbeats, SNMP
│   ├── alerts/               # Alert rules, escalation, notifications
│   ├── maintenance/          # Tickets, schedules, history
│   ├── assets/               # Asset lifecycle, QR codes, warranties
│   ├── reports/              # Report generation
│   ├── audit/                # Immutable audit logs
│   ├── analytics/            # Metrics aggregation, anomaly detection
│   ├── customization/        # Page builder, widgets, features, themes
│   └── core/                 # Shared utilities, permissions, health
```

## Frontend Module Structure

```
frontend/src/
├── api/                      # API client modules
├── auth/                     # Login, session, password
├── components/               # Reusable UI components
│   ├── layout/               # Sidebar, navbar, breadcrumbs
│   ├── forms/                # Form fields, validation
│   ├── tables/               # Data tables with config support
│   └── charts/               # Chart wrappers
├── pages/                    # Route pages
├── hooks/                    # Custom React hooks
├── store/                    # State management
├── types/                    # TypeScript interfaces
└── utils/                    # Helpers
```

## Agent Architecture

```
agent/
├── hitms_agent/
│   ├── collector/            # CPU, RAM, disk, network metrics
│   ├── communicator/         # HTTPS API client
│   ├── enrollment/           # Token-based registration
│   └── config/               # Local agent configuration
├── main.py
└── requirements.txt
```

## Core vs Optional Features

### Core (Phase 1–3)
- Authentication & RBAC
- Department/location management
- Manual device registration
- Agent enrollment & heartbeat
- Metrics collection
- Dashboard
- Alert engine
- Maintenance tickets
- Audit logs

### Extended (Phase 4–6)
- Network discovery (SNMP)
- Reporting (PDF/CSV/Excel)
- QR asset codes
- Analytics & aggregation
- Configuration engine

### Optional
- Anomaly detection (statistical)
- Predictive maintenance (ML)
- Email/SMS notifications
- Demo/simulation mode

## Security Architecture

- Argon2 password hashing
- Token-based API authentication (DRF Token + Session)
- Agent enrollment tokens (single-use, revocable)
- SNMP credentials encrypted at rest (Fernet)
- RBAC enforced at API layer
- Rate limiting on auth endpoints
- Audit logging for privileged actions
- No patient data collection

## Configuration Engine

Stored in PostgreSQL, versioned with draft/publish workflow:

- `page_layouts` — Dashboard and page widget arrangements
- `widget_definitions` — Available dashboard widgets
- `navigation_config` — Sidebar menu structure
- `feature_flags` — Module enable/disable with dependency graph
- `custom_field_definitions` / `custom_field_values` — EAV custom fields
- `table_configs` — Column visibility and ordering
- `theme_config` — Branding and colors
- `config_versions` — Version history with rollback

## Assumptions

1. Hospital operates primarily on a private local network
2. PostgreSQL and Redis run on-premises or in hospital VM infrastructure
3. HTTPS terminates at reverse proxy (nginx) in production
4. SNMP uses read-only community strings or v3 auth
5. Windows agents deployed via IT standard software distribution
6. No internet required for core monitoring operations

## Security Risks & Mitigations

| Risk | Mitigation |
|------|------------|
| Unauthorized network scanning | Admin-initiated scans only; configurable IP ranges |
| Agent impersonation | Enrollment tokens; per-agent credentials; revocation |
| Privilege escalation | RBAC at API; permission checks on every endpoint |
| SNMP credential exposure | Encrypted storage; never returned in API responses |
| Customization code injection | Predefined components only; no arbitrary code execution |
| Default credentials | Seed data forces password change flag |

## Scalability Targets

- 500 registered devices (design target)
- 1,000 devices (extension target)
- Metric aggregation/downsampling for retention
- Pagination on all list endpoints
- Background processing via Celery

## Development Roadmap

See [README.md](../README.md) implementation phases 1–24.
