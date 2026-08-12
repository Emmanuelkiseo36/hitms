# HITMS API Specification (Phase 1)

Base URL: `/api/v1/`

Authentication: Token header `Authorization: Token <token>` or session cookie.

OpenAPI docs: `/api/docs/` (Swagger UI)

## Authentication

| Method | Endpoint | Description | Permission |
|--------|----------|-------------|------------|
| POST | `/auth/login/` | Login, returns token | Public |
| POST | `/auth/logout/` | Logout | Authenticated |
| GET | `/auth/me/` | Current user profile | Authenticated |
| POST | `/auth/change-password/` | Change password | Authenticated |
| POST | `/auth/password-reset/` | Request reset | Public |
| POST | `/auth/password-reset/confirm/` | Confirm reset | Public |

## Users & Roles

| Method | Endpoint | Description | Permission |
|--------|----------|-------------|------------|
| GET | `/users/` | List users | `users.view` |
| POST | `/users/` | Create user | `users.create` |
| GET | `/users/{id}/` | User detail | `users.view` |
| PUT | `/users/{id}/` | Update user | `users.edit` |
| DELETE | `/users/{id}/` | Deactivate user | `users.delete` |
| GET | `/roles/` | List roles | `roles.view` |

## Organization

| Method | Endpoint | Description | Permission |
|--------|----------|-------------|------------|
| GET/POST | `/departments/` | Departments CRUD | `departments.manage` |
| GET/POST | `/buildings/` | Buildings CRUD | `locations.manage` |
| GET/POST | `/floors/` | Floors CRUD | `locations.manage` |
| GET/POST | `/rooms/` | Rooms CRUD | `locations.manage` |

## Devices

| Method | Endpoint | Description | Permission |
|--------|----------|-------------|------------|
| GET | `/devices/` | List devices (paginated, filterable) | `devices.view` |
| POST | `/devices/` | Register device | `devices.create` |
| GET | `/devices/{id}/` | Device detail | `devices.view` |
| PUT | `/devices/{id}/` | Update device | `devices.edit` |
| DELETE | `/devices/{id}/` | Soft delete device | `devices.delete` |
| POST | `/devices/{id}/retire/` | Retire device | `devices.edit` |
| POST | `/devices/generate-asset-id/` | Generate asset ID preview | `devices.create` |
| GET | `/devices/check-duplicate/` | Duplicate detection | `devices.create` |
| GET/POST | `/device-types/` | Device types | `devices.manage_types` |

## Custom Fields

| Method | Endpoint | Description | Permission |
|--------|----------|-------------|------------|
| GET/POST | `/custom-fields/` | Field definitions | `system.customize` |
| GET/PUT | `/devices/{id}/custom-fields/` | Device custom values | `devices.edit` |

## Audit

| Method | Endpoint | Description | Permission |
|--------|----------|-------------|------------|
| GET | `/audit-logs/` | Audit log (read-only) | `audit.view` |

## System

| Method | Endpoint | Description | Permission |
|--------|----------|-------------|------------|
| GET | `/health/` | System health | Authenticated |
| GET | `/features/` | Feature flags | Authenticated |

## Response Format

```json
{
  "count": 100,
  "next": "/api/v1/devices/?page=2",
  "previous": null,
  "results": [...]
}
```

## Error Format

```json
{
  "error": "validation_error",
  "message": "Asset ID already exists.",
  "details": {
    "asset_id": ["A device with this asset ID already exists."]
  }
}
```

## HTTP Status Codes

- `200` OK
- `201` Created
- `204` No Content
- `400` Bad Request
- `401` Unauthorized
- `403` Forbidden
- `404` Not Found
- `409` Conflict (duplicate)
- `429` Too Many Requests
- `500` Internal Server Error
