# HITMS Security

## Scope

HITMS monitors **IT infrastructure only**. No patient medical data is collected, processed, or stored.

## Authentication

- Argon2 password hashing (Django default hasher)
- Token-based API authentication
- Session management with secure cookies
- Failed login tracking with rate limiting (10/minute)
- Password minimum length: 10 characters
- Force password change flag for seeded accounts

## Authorization

- Role-Based Access Control (RBAC) with granular permissions
- Permission checks enforced at API layer via DRF permissions
- Frontend hides UI elements but never relies on hiding alone

## Roles

| Role | Access Level |
|------|-------------|
| Super Administrator | Full access including system customization |
| IT Administrator | Device, alert, maintenance, report management |
| IT Technician | Assigned devices, tickets, monitoring view |
| Department Officer | Department devices, create maintenance requests |
| Auditor | Read-only access to assets, logs, reports |

## Agent Security

- Enrollment tokens (single-use, time-limited)
- Per-agent unique credentials (Phase 2)
- Agent revocation support (Phase 2)
- HTTPS/TLS for all agent communication

## Network Discovery

- Admin-initiated scans only
- Configurable authorized IP ranges
- Discovered devices require manual approval
- No offensive security tooling

## Data Protection

- SNMP credentials encrypted at rest (Fernet)
- Secrets via environment variables only
- No secrets in source control
- Audit logs are immutable for standard users

## Customization Security

- `system.customize` permission required
- Predefined components only — no arbitrary code execution
- Configuration versioning with rollback
- All customization actions audited

## Production Checklist

- [ ] Change all default passwords
- [ ] Set strong DJANGO_SECRET_KEY
- [ ] Enable HTTPS
- [ ] Set DJANGO_DEBUG=False
- [ ] Configure firewall rules
- [ ] Enable database backup schedule
- [ ] Review RBAC assignments
- [ ] Disable DEMO_MODE_ENABLED
