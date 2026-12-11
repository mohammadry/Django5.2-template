# Database

PostgreSQL in docker compose (SQLite also works for quick local runs, see
[environment.md](environment.md)). Tables below are the ones this template adds
(`accounts`) plus the Django auth tables they relate to.

## ER diagram

GitHub renders the diagram below automatically. To edit it, change the Mermaid
block and keep it in sync with `core/accounts/models/`.

```mermaid
erDiagram
    ACCOUNTS_USER ||--|| ACCOUNTS_PROFILE : "has one (same id)"
    ACCOUNTS_USER }o--o{ AUTH_GROUP : "accounts_user_groups"
    ACCOUNTS_USER }o--o{ AUTH_PERMISSION : "accounts_user_user_permissions"
    AUTH_GROUP }o--o{ AUTH_PERMISSION : "auth_group_permissions"

    ACCOUNTS_USER {
        bigint id PK
        varchar email UK "login identifier, stored lowercase"
        varchar username UK "optional, nullable"
        varchar password
        boolean is_active "default false"
        boolean is_staff "default false"
        boolean is_superuser "default false"
        boolean is_verified "default false"
        datetime last_login "nullable"
        datetime created_date
        datetime updated_date
    }

    ACCOUNTS_PROFILE {
        bigint id PK "equals user id"
        bigint user_id FK, UK
        varchar first_name "optional"
        varchar last_name "optional"
        varchar phone_number "optional, 09XXXXXXXXX"
        varchar image "path, default profile/default.png"
        text description "optional"
        datetime created_date
        datetime updated_date
    }

    AUTH_GROUP {
        int id PK
        varchar name UK
    }

    AUTH_PERMISSION {
        int id PK
        varchar name
        int content_type_id FK
        varchar codename
    }
```

## Tables

### `accounts_user`
Custom user model (`AUTH_USER_MODEL = "accounts.User"`). Users log in with
`email`. New users are inactive and unverified until you activate them
(admin or your own verification flow). Superusers are created with
`createsuperuser`, which sets `is_active`, `is_staff` and `is_verified`.

### `accounts_profile`
Created automatically by a `post_save` signal when a user is created
(`core/accounts/models/profiles.py`). The signal copies the user id into the
profile id, so `profile.id == user.id`. All personal fields are optional because
the profile starts empty.

### Notes
- Deleting a user deletes the profile (`on_delete=CASCADE`).
- Uploaded images are stored on disk under `core/media/profile/`; the database
  only keeps the file path.
- Regenerate migrations only when models change:
  `python manage.py makemigrations`, then commit the new file.
