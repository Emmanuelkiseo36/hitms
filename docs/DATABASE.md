# HITMS Database Schema

## Entity Relationship Overview

```
users ──┬── user_roles ── roles ── role_permissions ── permissions
        │
        └── departments (head_user)

departments ── buildings ── floors ── rooms

device_types ── devices ──┬── device_metrics
                          ├── device_status_history
                          ├── monitoring_agents
                          ├── alerts
                          ├── maintenance_tickets
                          ├── asset_assignments
                          ├── warranties
                          ├── software_inventory
                          ├── network_interfaces
                          └── custom_field_values

suppliers ── devices (purchase)

alert_rules ── alerts ── alert_escalations

maintenance_schedules ── maintenance_tickets ── maintenance_history

discovery_scans ── discovered_devices

monitoring_agents ── agent_heartbeats ── enrollment_tokens

customization:
  page_layouts, widget_definitions, navigation_config,
  feature_flags, custom_field_definitions, table_configs,
  theme_config, config_versions
```

## Core Tables (Phase 1)

### accounts

| Table | Purpose |
|-------|---------|
| `users` | Extended Django user with role, department, status |
| `roles` | Super Admin, IT Admin, Technician, Dept Officer, Auditor |
| `permissions` | Granular permission codes |
| `role_permissions` | M2M role-permission mapping |
| `login_attempts` | Failed login tracking |
| `password_reset_tokens` | Password reset workflow |

### organization

| Table | Purpose |
|-------|---------|
| `departments` | Hospital departments |
| `buildings` | Physical buildings |
| `floors` | Building floors |
| `rooms` | Floor rooms |
| `locations` | Composite location reference |

### devices

| Table | Purpose |
|-------|---------|
| `device_types` | Desktop, Laptop, Server, etc. |
| `devices` | Full device/asset record |
| `asset_id_sequences` | Auto-generation counters |
| `device_status_history` | Status change audit trail |
| `suppliers` | Vendor/supplier records |

### customization (foundation)

| Table | Purpose |
|-------|---------|
| `custom_field_definitions` | Admin-defined custom fields |
| `custom_field_values` | EAV values per device |
| `feature_flags` | Module enable/disable |
| `theme_config` | Branding settings |

### audit

| Table | Purpose |
|-------|---------|
| `audit_logs` | Immutable action log |

## Device Model Key Fields

```
devices:
  asset_id (unique)          HITMS-PC-0001
  name, description
  device_type_id (FK)
  manufacturer, model, serial_number (unique where set)
  ip_address, mac_address, hostname, network_segment
  monitoring_protocol        AGENT | SNMP | MANUAL | NONE
  department_id, building_id, floor_id, room_id
  assigned_user_id
  purchase_date, purchase_price, supplier_id
  warranty_start, warranty_expiry
  status                     UNKNOWN|ONLINE|WARNING|OFFLINE|MAINTENANCE|RETIRED
  condition, criticality
  monitoring_enabled         boolean
  monitoring_interval        seconds
  is_demo                    boolean (simulated devices)
  registration_source        MANUAL | AGENT | DISCOVERY
  soft_deleted_at            nullable timestamp
```

## Asset ID Generation

Prefix map by device type code:

| Type Code | Prefix |
|-----------|--------|
| PC | HITMS-PC- |
| LAP | HITMS-LAP- |
| SRV | HITMS-SRV- |
| PRN | HITMS-PRN- |
| RTR | HITMS-RTR- |
| SW | HITMS-SW- |
| AP | HITMS-AP- |
| FW | HITMS-FW- |
| UPS | HITMS-UPS- |
| STG | HITMS-STG- |
| OTH | HITMS-OTH- |

Sequence stored in `asset_id_sequences(type_code, last_number)`.

## Indexes

- `devices(asset_id)` UNIQUE
- `devices(status, monitoring_enabled)`
- `devices(department_id, status)`
- `devices(ip_address)` WHERE ip_address IS NOT NULL
- `devices(mac_address)` WHERE mac_address IS NOT NULL
- `audit_logs(timestamp DESC)`
- `device_metrics(device_id, recorded_at DESC)`

## Data Retention (configurable)

| Data Type | Default Retention |
|-----------|-------------------|
| Raw metrics | 30 days |
| Hourly aggregates | 1 year |
| Alerts | 2 years |
| Audit logs | Per hospital policy |
| Maintenance history | Long-term |
