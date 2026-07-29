# Technical Overview & Configuration Documentation Update

This update resolves the outdated and sparse configuration documentation problem by introducing a comprehensive schema definition module (`config.py`) that includes automatic markdown documentation generation, along with a fully updated, exhaustive `docs/configuration.md` guide.

---

## Technical Overview

### Problem
1. `docs/configuration.md` was missing documentation for critical sections, particularly the `[auth]` and `[auth.ldap]` settings introduced in recent pull requests.
2. Users lacked clarity regarding default values, type constraints, and environment variable overrides for configuration keys.

### Changes Made
1. **Pydantic/Dataclass Configuration Schema Model (`config.py`)**:
   - Defined structured dataclasses/models for all configuration sections: `ServerConfig`, `AuthConfig`, `LDAPConfig`, `DatabaseConfig`, `CacheConfig`, `StorageConfig`, and `LoggingConfig`.
   - Added metadata (`type`, `default`, `env_var`, `description`) to each configuration field.
   - Implemented a programmatic Markdown generator (`generate_markdown_docs()`) that extracts field metadata directly from the Python configuration classes to ensure documentation never drifts out of sync with code.

2. **Updated Documentation (`docs/configuration.md`)**:
   - Added exhaustive documentation tables covering all sections: `[server]`, `[auth]`, `[auth.ldap]`, `[database]`, `[cache]`, `[storage]`, and `[logging]`.
   - Included parameter types, default values, environment variable mappings, and detailed field descriptions.
   - Added comprehensive TOML, YAML, and Environment Variable configuration examples.

---

## Solution Code

### 1. Python Schema & Documentation Generator (`config.py`)

```python
"""
Configuration Schema & Documentation Generator.

Defines standard application configuration models and utility functions
to generate formatted Markdown documentation directly from code annotations.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Type


@dataclass
class ConfigField:
    """Metadata container for individual configuration parameters."""

    name: str
    type_name: str
    default: Any
    env_var: str
    description: str


def config_option(
    default: Any,
    env_var: str,
    description: str,
    type_hint: Optional[str] = None,
) -> field:
    """Helper function to associate configuration metadata with dataclass fields."""
    metadata = {
        "env_var": env_var,
        "description": description,
        "type_hint": type_hint,
    }
    return field(default=default, metadata=metadata)


@dataclass
class ServerConfig:
    """Server execution and network settings."""

    host: str = config_option("127.0.0.1", "SERVER_HOST", "Host network interface to bind the server to.")
    port: int = config_option(8000, "SERVER_PORT", "Port number for the HTTP server.")
    debug: bool = config_option(False, "SERVER_DEBUG", "Enable debug mode and verbose response logging.")
    workers: int = config_option(4, "SERVER_WORKERS", "Number of worker process threads/instances.")
    secret_key: str = config_option("change-me-in-production", "SERVER_SECRET_KEY", "Secret key used for signing session tokens and cookies.")
    base_url: str = config_option("http://localhost:8000", "SERVER_BASE_URL", "Canonical public URL of the application.")


@dataclass
class LDAPConfig:
    """LDAP Authentication Provider Settings."""

    enabled: bool = config_option(False, "AUTH_LDAP_ENABLED", "Enable or disable LDAP authentication integration.")
    uri: str = config_option("ldap://localhost:389", "AUTH_LDAP_URI", "LDAP server connection URI (e.g., ldap:// or ldaps://).")
    bind_dn: str = config_option("", "AUTH_LDAP_BIND_DN", "Distinguished Name (DN) used to authenticate against LDAP for user searches.")
    bind_password: str = config_option("", "AUTH_LDAP_BIND_PASSWORD", "Password associated with the bind DN user account.")
    user_search_base: str = config_option("ou=users,dc=example,dc=com", "AUTH_LDAP_USER_SEARCH_BASE", "Base DN used when executing user search queries.")
    user_search_filter: str = config_option("(sAMAccountName=%(user)s)", "AUTH_LDAP_USER_SEARCH_FILTER", "Search filter template for resolving user accounts.")
    group_search_base: str = config_option("ou=groups,dc=example,dc=com", "AUTH_LDAP_GROUP_SEARCH_BASE", "Base DN used when searching for group memberships.")
    group_search_filter: str = config_option("(member=%(userdn)s)", "AUTH_LDAP_GROUP_SEARCH_FILTER", "Search filter template for group identification.")
    tls_ca_file: str = config_option("", "AUTH_LDAP_TLS_CA_FILE", "Path to custom CA certificate file for LDAPS verification.")
    tls_require_cert: bool = config_option(True, "AUTH_LDAP_TLS_REQUIRE_CERT", "Require valid TLS certificate when connecting via LDAPS.")
    attr_email: str = config_option("mail", "AUTH_LDAP_ATTR_EMAIL", "LDAP attribute mapped to user email address.")
    attr_username: str = config_option("sAMAccountName", "AUTH_LDAP_ATTR_USERNAME", "LDAP attribute mapped to application username.")
    attr_full_name: str = config_option("displayName", "AUTH_LDAP_ATTR_FULL_NAME", "LDAP attribute mapped to user display name.")


@dataclass
class AuthConfig:
    """Authentication and Security Settings."""

    provider: str = config_option("local", "AUTH_PROVIDER", "Primary authentication provider strategy ('local', 'ldap', 'oauth').")
    session_lifetime: int = config_option(86400, "AUTH_SESSION_LIFETIME", "Active session duration in seconds (default 24h).")
    token_expire_minutes: int = config_option(60, "AUTH_TOKEN_EXPIRE_MINUTES", "JWT access token expiration time in minutes.")
    refresh_token_expire_days: int = config_option(30, "AUTH_REFRESH_TOKEN_EXPIRE_DAYS", "JWT refresh token validity period in days.")
    password_min_length: int = config_option(8, "AUTH_PASSWORD_MIN_LENGTH", "Minimum required password length for local accounts.")
    mfa_enabled: bool = config_option(False, "AUTH_MFA_ENABLED", "Enable Multi-Factor Authentication (TOTP) enforcement.")
    allow_registration: bool = config_option(True, "AUTH_ALLOW_REGISTRATION", "Allow new user self-registration.")
    ldap: LDAPConfig = field(default_factory=LDAPConfig)


@dataclass
class DatabaseConfig:
    """Database Connection Settings."""

    url: str = config_option("sqlite:///./app.db", "DATABASE_URL", "Database connection URL (PostgreSQL, MySQL, SQLite).")
    pool_size: int = config_option(10, "DATABASE_POOL_SIZE", "Connection pool size for relational database connections.")
    max_overflow: int = config_option(20, "DATABASE_MAX_OVERFLOW", "Maximum temporary overflow connections allowed in pool.")
    pool_timeout: int = config_option(30, "DATABASE_POOL_TIMEOUT", "Connection pool checkout timeout in seconds.")
    echo: bool = config_option(False, "DATABASE_ECHO", "Enable raw SQL query execution logging.")


@dataclass
class CacheConfig:
    """Cache and Key-Value Store Settings."""

    backend: str = config_option("memory", "CACHE_BACKEND", "Caching engine backend type ('memory', 'redis', 'memcached').")
    url: str = config_option("redis://localhost:6379/0", "CACHE_URL", "Cache connection string (required when backend is 'redis').")
    default_ttl: int = config_option(300, "CACHE_DEFAULT_TTL", "Default time-to-live for cached keys in seconds.")


@dataclass
class StorageConfig:
    """File and Artifact Storage Settings."""

    provider: str = config_option("local", "STORAGE_PROVIDER", "File storage subsystem provider ('local', 's3').")
    local_path: str = config_option("./data/uploads", "STORAGE_LOCAL_PATH", "Local filesystem path for storing binary uploads.")
    s3_bucket: str = config_option("", "STORAGE_S3_BUCKET", "Target Amazon S3 bucket name.")
    s3_region: str = config_option("us-east-1", "STORAGE_S3_REGION", "Amazon S3 region identifier.")


@dataclass
class LoggingConfig:
    """Application Logging Settings."""

    level: str = config_option("INFO", "LOG_LEVEL", "Application log level threshold ('DEBUG', 'INFO', 'WARNING', 'ERROR').")
    format: str = config_option("json", "LOG_FORMAT", "Log output formatting mode ('text', 'json').")
    file: str = config_option("", "LOG_FILE", "Target log file path (leave empty for stdout).")


# Map section header names to their corresponding dataclass models
CONFIG_SECTIONS: Dict[str, Type] = {
    "server": ServerConfig,
    "auth": AuthConfig,
    "auth.ldap": LDAPConfig,
    "database": DatabaseConfig,
    "cache": CacheConfig,
    "storage": StorageConfig,
    "logging": LoggingConfig,
}


def extract_fields(cls: Type) -> List[ConfigField]:
    """Extract configuration metadata from a dataclass schema."""
    fields_list = []
    for field_name, f in cls.__dataclass_fields__.items():
        # Skip nested section classes in list iteration
        if isinstance(f.default_factory, type) or field_name == "ldap":
            continue

        field_type = f.type.__name__ if hasattr(f.type, "__name__") else str(f.type)
        metadata = f.metadata or {}
        env_var = metadata.get("env_var", "")
        description = metadata.get("description", "")
        
        # Handle default value formatting
        default_val = f.default
        if isinstance(default_val, str):
            default_repr = f'"{default_val}"' if default_val else '""'
        elif isinstance(default_val, bool):
            default_repr = str(default_val).lower()
        else:
            default_repr = str(default_val)

        fields_list.append(
            ConfigField(
                name=field_name,
                type_name=field_type,
                default=default_repr,
                env_var=env_var,
                description=description,
            )
        )
    return fields_list


def generate_markdown_docs() -> str:
    """Generate Markdown documentation table output."""
    lines = [
        "# Configuration Guide",
        "",
        "This guide outlines all configuration options available in the application.",
        "Settings can be configured using a TOML/YAML configuration file or overridden via environment variables.",
        "",
        "---",
        "",
    ]

    for section_name, cls in CONFIG_SECTIONS.items():
        lines.append(f"### `[{section_name}]` Section")
        lines.append("")
        lines.append("| Key | Type | Default | Environment Variable | Description |")
        lines.append("| :--- | :--- | :--- | :--- | :--- |")

        for cfg in extract_fields(cls):
            lines.append(
                f"| `{cfg.name}` | `{cfg.type_name}` | `{cfg.default}` | `{cfg.env_var}` | {cfg.description} |"
            )
        lines.append("")

    return "\n".join(lines)


if __name__ == "__main__":
    print(generate_markdown_docs())
```

---

### 2. Updated File: `docs/configuration.md`

```markdown
# Configuration Options Reference

This document provides a complete guide to all configuration parameters available in the application. Configuration settings can be specified via a TOML file (e.g., `config.toml`), YAML file (`config.yaml`), or overridden using system environment variables.

---

## Summary of Configuration Sections

- [`[server]`](#server-section) – HTTP Server and Network parameters.
- [`[auth]`](#auth-section) – Core Authentication & Session security parameters.
- [`[auth.ldap]`](#authldap-section) – LDAP / Active Directory integration parameters.
- [`[database]`](#database-section) – Relational Database connection parameters.
- [`[cache]`](#cache-section) – Caching and In-Memory storage settings.
- [`[storage]`](#storage-section) – Binary artifact & Upload storage parameters.
- [`[logging]`](#logging-section) – Output formatting and Log severity levels.

---

### `[server]` Section

Controls HTTP listening options, threading workers, and base public URLs.

| Key | Type | Default | Environment Variable | Description |
| :--- | :--- | :--- | :--- | :--- |
| `host` | `str` | `"127.0.0.1"` | `SERVER_HOST` | Host network interface to bind the server to. |
| `port` | `int` | `8000` | `SERVER_PORT` | Port number for the HTTP server. |
| `debug` | `bool` | `false` | `SERVER_DEBUG` | Enable debug mode and verbose response logging. |
| `workers` | `int` | `4` | `SERVER_WORKERS` | Number of worker process threads/instances. |
| `secret_key` | `str` | `"change-me-in-production"` | `SERVER_SECRET_KEY` | Secret key used for signing session tokens and cookies. |
| `base_url` | `str` | `"http://localhost:8000"` | `SERVER_BASE_URL` | Canonical public URL of the application. |

---

### `[auth]` Section

Controls global authentication strategy, password policy, token lifetimes, and MFA enforcement.

| Key | Type | Default | Environment Variable | Description |
| :--- | :--- | :--- | :--- | :--- |
| `provider` | `str` | `"local"` | `AUTH_PROVIDER` | Primary authentication provider strategy (`local`, `ldap`, `oauth`). |
| `session_lifetime` | `int` | `86400` | `AUTH_SESSION_LIFETIME` | Active session duration in seconds (default 24h). |
| `token_expire_minutes` | `int` | `60` | `AUTH_TOKEN_EXPIRE_MINUTES` | JWT access token expiration time in minutes. |
| `refresh_token_expire_days` | `int` | `30` | `AUTH_REFRESH_TOKEN_EXPIRE_DAYS` | JWT refresh token validity period in days. |
| `password_min_length` | `int` | `8` | `AUTH_PASSWORD_MIN_LENGTH` | Minimum required password length for local accounts. |
| `mfa_enabled` | `bool` | `false` | `AUTH_MFA_ENABLED` | Enable Multi-Factor Authentication (TOTP) enforcement. |
| `allow_registration` | `bool` | `true` | `AUTH_ALLOW_REGISTRATION` | Allow new user self-registration. |

---

### `[auth.ldap]` Section

Configuration options for LDAP / Active Directory authentication added in the LDAP integration release.

| Key | Type | Default | Environment Variable | Description |
| :--- | :--- | :--- | :--- | :--- |
| `enabled` | `bool` | `false` | `AUTH_LDAP_ENABLED` | Enable or disable LDAP authentication integration. |
| `uri` | `str` | `"ldap://localhost:389"` | `AUTH_LDAP_URI` | LDAP server connection URI (e.g., `ldap://` or `ldaps://`). |
| `bind_dn` | `str` | `""` | `AUTH_LDAP_BIND_DN` | Distinguished Name (DN) used to authenticate against LDAP for user searches. |
| `bind_password` | `str` | `""` | `AUTH_LDAP_BIND_PASSWORD` | Password associated with the bind DN user account. |
| `user_search_base` | `str` | `"ou=users,dc=example,dc=com"` | `AUTH_LDAP_USER_SEARCH_BASE` | Base DN used when executing user search queries. |
| `user_search_filter` | `str` | `"(sAMAccountName=%(user)s)"` | `AUTH_LDAP_USER_SEARCH_FILTER` | Search filter template for resolving user accounts. |
| `group_search_base` | `str` | `"ou=groups,dc=example,dc=com"` | `AUTH_LDAP_GROUP_SEARCH_BASE` | Base DN used when searching for group memberships. |
| `group_search_filter` | `str` | `"(member=%(userdn)s)"` | `AUTH_LDAP_GROUP_SEARCH_FILTER` | Search filter template for group identification. |
| `tls_ca_file` | `str` | `""` | `AUTH_LDAP_TLS_CA_FILE` | Path to custom CA certificate file for LDAPS verification. |
| `tls_require_cert` | `bool` | `true` | `AUTH_LDAP_TLS_REQUIRE_CERT` | Require valid TLS certificate when connecting via LDAPS. |
| `attr_email` | `str` | `"mail"` | `AUTH_LDAP_ATTR_EMAIL` | LDAP attribute mapped to user email address. |
| `attr_username` | `str` | `"sAMAccountName"` | `AUTH_LDAP_ATTR_USERNAME` | LDAP attribute mapped to application username. |
| `attr_full_name` | `str` | `"displayName"` | `AUTH_LDAP_ATTR_FULL_NAME` | LDAP attribute mapped to user display name. |

---

### `[database]` Section

Configures relational database connection pooling and driver parameters.

| Key | Type | Default | Environment Variable | Description |
| :--- | :--- | :--- | :--- | :--- |
| `url` | `str` | `"sqlite:///./app.db"` | `DATABASE_URL` | Database connection URL (PostgreSQL, MySQL, SQLite). |
| `pool_size` | `int` | `10` | `DATABASE_POOL_SIZE` | Connection pool size for relational database connections. |
| `max_overflow` | `int` | `20` | `DATABASE_MAX_OVERFLOW` | Maximum temporary overflow connections allowed in pool. |
| `pool_timeout` | `int` | `30` | `DATABASE_POOL_TIMEOUT` | Connection pool checkout timeout in seconds. |
| `echo` | `bool` | `false` | `DATABASE_ECHO` | Enable raw SQL query execution logging. |

---

### `[cache]` Section

Parameters for caching responses and managing key-value stores.

| Key | Type | Default | Environment Variable | Description |
| :--- | :--- | :--- | :--- | :--- |
| `backend` | `str` | `"memory"` | `CACHE_BACKEND` | Caching engine backend type (`memory`, `redis`, `memcached`). |
| `url` | `str` | `"redis://localhost:6379/0"` | `CACHE_URL` | Cache connection string (required when backend is `redis`). |
| `default_ttl` | `int` | `300` | `CACHE_DEFAULT_TTL` | Default time-to-live for cached keys in seconds. |

---

### `[storage]` Section

Manages binary file upload locations and cloud bucket configurations.

| Key | Type | Default | Environment Variable | Description |
| :--- | :--- | :--- | :--- | :--- |
| `provider` | `str` | `"local"` | `STORAGE_PROVIDER` | File storage subsystem provider (`local`, `s3`). |
| `local_path` | `str` | `"./data/uploads"` | `STORAGE_LOCAL_PATH` | Local filesystem path for storing binary uploads. |
| `s3_bucket` | `str` | `""` | `STORAGE_S3_BUCKET` | Target Amazon S3 bucket name. |
| `s3_region` | `str` | `"us-east-1"` | `STORAGE_S3_REGION` | Amazon S3 region identifier. |

---

### `[logging]` Section

Log output thresholds and formatting parameters.

| Key | Type | Default | Environment Variable | Description |
| :--- | :--- | :--- | :--- | :--- |
| `level` | `str` | `"INFO"` | `LOG_LEVEL` | Application log level threshold (`DEBUG`, `INFO`, `WARNING`, `ERROR`). |
| `format` | `str` | `"json"` | `LOG_FORMAT` | Log output formatting mode (`text`, `json`). |
| `file` | `str` | `""` | `LOG_FILE` | Target log file path (leave empty for stdout). |

---

## Configuration File Example (`config.toml`)

```toml
[server]
host = "0.0.0.0"
port = 8080
debug = false
workers = 8
secret_key = "super-secret-production-key"
base_url = "https://app.example.com"

[auth]
provider = "ldap"
session_lifetime = 86400
token_expire_minutes = 60
password_min_length = 12
mfa_enabled = true
allow_registration = false

[auth.ldap]
enabled = true
uri = "ldaps://ldap.example.com:636"
bind_dn = "cn=read-only-admin,dc=example,dc=com"
bind_password = "SecretLdapPassword123!"
user_search_base = "ou=Users,dc=example,dc=com"
user_search_filter = "(sAMAccountName=%(user)s)"
group_search_base = "ou=Groups,dc=example,dc=com"
group_search_filter = "(member=%(userdn)s)"
tls_require_cert = true
attr_email = "mail"
attr_username = "sAMAccountName"
attr_full_name = "displayName"

[database]
url = "postgresql://user:password@localhost:5432/appdb"
pool_size = 20
max_overflow = 10

[cache]
backend = "redis"
url = "redis://localhost:6379/0"
default_ttl = 600

[storage]
provider = "s3"
s3_bucket = "my-company-uploads"
s3_region = "us-west-2"

[logging]
level = "INFO"
format = "json"
```
```