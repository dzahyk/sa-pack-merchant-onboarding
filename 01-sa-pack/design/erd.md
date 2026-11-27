# ERD

> **Simulated engagement by one person, fictional client, no real client.** Disusun dengan bantuan AI (Claude).

```mermaid
erDiagram
    USER ||--o{ MERCHANT_MEMBER : "menjadi"
    MERCHANT ||--o{ MERCHANT_MEMBER : "memiliki"
    MERCHANT ||--o{ APPLICATION : "mengajukan"
    APPLICATION ||--o{ DOCUMENT : "memuat"
    APPLICATION ||--o{ REVIEW_DECISION : "diputuskan"
    DOCUMENT ||--o{ DOCUMENT_REVIEW : "dinilai"
    REVIEW_DECISION ||--o{ DOCUMENT_REVIEW : "memuat"
    APPLICATION ||--o{ BANK_VERIFICATION : "diverifikasi"
    MERCHANT ||--o{ API_KEY : "memiliki"
    MERCHANT ||--o| WEBHOOK_ENDPOINT : "mengonfigurasi"
    WEBHOOK_ENDPOINT ||--o{ WEBHOOK_DELIVERY : "mengirim"
    USER ||--o{ AUDIT_LOG : "pelaku"
    APPLICATION ||--o{ NOTIFICATION : "memicu"

    USER {
        uuid id PK
        string email UK
        string password_hash
        string role
        boolean email_verified
        int failed_login_count
        timestamp locked_until
    }
    MERCHANT {
        uuid id PK
        string business_name
        string status "ACTIVE|SUSPENDED|PENDING"
        timestamp activated_at
    }
    MERCHANT_MEMBER {
        uuid user_id FK
        uuid merchant_id FK
        string member_role "OWNER|DEVELOPER"
    }
    APPLICATION {
        uuid id PK
        uuid merchant_id FK
        string status
        string entity_type "PT|CV|PERORANGAN"
        string business_category
        bigint expected_monthly_volume
        string risk_tier "LOW|MEDIUM|HIGH"
        string risk_override_reason
        int revision_count
        uuid claimed_by FK
        timestamp claimed_at
        timestamp submitted_at
        timestamp reapply_allowed_from
    }
    DOCUMENT {
        uuid id PK
        uuid application_id FK
        string doc_type
        string file_name
        string content_type
        int size_bytes
        string storage_key
        string scan_result
        boolean is_current
    }
    REVIEW_DECISION {
        uuid id PK
        uuid application_id FK
        uuid reviewer_id FK
        string stage "REVIEWER|COMPLIANCE"
        string decision
        string reason_code
        string note
    }
    DOCUMENT_REVIEW {
        uuid decision_id FK
        uuid document_id FK
        string result "ACCEPTED|REJECTED"
        string reason
    }
    BANK_VERIFICATION {
        uuid id PK
        uuid application_id FK
        string result "MATCH|MISMATCH|UNAVAILABLE"
        int attempt_no
    }
    API_KEY {
        uuid id PK
        uuid merchant_id FK
        string environment "SANDBOX|PRODUCTION"
        string key_prefix
        string secret_hash
        string status "ACTIVE|ROTATING|REVOKED"
        timestamp valid_until
    }
    WEBHOOK_ENDPOINT {
        uuid id PK
        uuid merchant_id FK
        string url
        string secret_hash
    }
    WEBHOOK_DELIVERY {
        uuid id PK
        uuid endpoint_id FK
        string event_type
        int attempt_no
        string status "PENDING|DELIVERED|FAILED"
        int last_http_status
    }
    AUDIT_LOG {
        bigint id PK
        uuid actor_id
        string action
        string object_type
        uuid object_id
        string reason
        timestamp occurred_at
    }
    NOTIFICATION {
        uuid id PK
        uuid application_id FK
        string template
        string status
    }
```

Catatan: `AUDIT_LOG` tanpa FK keras agar tidak ikut terhapus; izin tabel hanya INSERT/SELECT. Waktu disimpan UTC.
