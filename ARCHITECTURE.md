# Architecture & Technical Documentation

Complete technical documentation for the Form Submission & WhatsApp Integration system.

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Frontend (React)                         │
│                                                                 │
│   ┌──────────────────────────────────────────────────────────┐ │
│   │     SubmissionForm Component                            │ │
│   │  - Form validation (name, phone required)              │ │
│   │  - Email validation (optional)                         │ │
│   │  - Error/Success handling                             │ │
│   │  - Real-time API integration                          │ │
│   └──────────────────────────────────────────────────────────┘ │
│                          │                                      │
│                          │ REST API (HTTP/JSON)               │
│                          │                                      │
└──────────────────────────┼──────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                   Backend (Django + DRF)                        │
│                                                                 │
│   ┌──────────────────────────────────────────────────────────┐ │
│   │ API Layer (Django REST Framework)                       │ │
│   │ - FormSubmissionViewSet (CRUD)                         │ │
│   │ - WhatsAppConfigViewSet (Config management)           │ │
│   │ - AdminAccessView (Auth)                              │ │
│   └──────────────────────────────────────────────────────────┘ │
│                          │                                      │
│   ┌──────────────────────┴──────────────────────────────────┐ │
│   │ Models & Serializers                                   │ │
│   │ - FormSubmission (User data)                          │ │
│   │ - WhatsAppConfig (Admin settings)                     │ │
│   │ - WhatsAppScheduleLog (Tracking)                      │ │
│   │ - Serializers for validation                          │ │
│   └──────────────────────────────────────────────────────────┘ │
│                          │                                      │
└──────────────────────────┼──────────────────────────────────────┘
                           │
                  ┌────────┴────────┐
                  │                 │
                  ▼                 ▼
        ┌──────────────────┐  ┌────────────────┐
        │   Database       │  │  Celery Queue  │
        │  (SQLite/PG)     │  │   (Redis)      │
        │                  │  │                │
        │ • Submissions    │  │ • Tasks        │
        │ • Config         │  │ • Messages     │
        │ • Logs           │  │                │
        └──────────────────┘  └────────┬───────┘
                                       │
                    ┌──────────────────┼──────────────────┐
                    │                  │                  │
                    ▼                  ▼                  ▼
            ┌─────────────────┐ ┌──────────┐ ┌──────────────────┐
            │ Celery Worker   │ │Celery    │ │ Celery Beat      │
            │                 │ │ Beat     │ │ (Scheduler)      │
            │ Processes:      │ │          │ │                  │
            │ • WhatsApp      │ │Triggers  │ │ Triggers jobs at │
            │   messages      │ │ tasks at │ │ configured time  │
            │ • Error logging │ │ set time │ │                  │
            │ • Retries       │ │          │ │ • 7 PM daily     │
            │                 │ │          │ │ • 10 PM daily    │
            └─────────────────┘ └──────────┘ │ • Midnight       │
                    │                        │   cleanup        │
                    │                        └──────────────────┘
                    │
                    ▼
            ┌──────────────────────┐
            │ WhatsApp API Provider│
            │                      │
            │ Options:            │
            │ • Meta (Facebook)    │
            │ • Interakt           │
            │                      │
            │ Sends messages to:   │
            │ • Single number      │
            │ • WhatsApp group     │
            └──────────────────────┘
```

---

## Data Flow

### 1. Form Submission Flow

```
User fills form
      │
      ▼
Frontend validates locally
      │
      ▼
POST /api/submissions/form/
      │
      ▼
Django validates serializer
      │
      ├─ Errors? → Return 400 with validation errors
      │
      ▼
Save to FormSubmission model
      │
      ▼
Return 201 Created with submission data
      │
      ▼
Frontend shows success message
```

### 2. WhatsApp Scheduling Flow

```
Admin configures WhatsApp settings
      │
      ├─ Trigger time (7 PM / 10 PM)
      ├─ Target type (single / group)
      └─ Target number/group ID
      │
      ▼
Save to WhatsAppConfig model
      │
      ▼
Celery Beat waits for configured time
      │
      ▼
At trigger time → Celery Beat triggers task
      │
      ▼
Celery Worker executes send_whatsapp_messages()
      │
      ├─ Fetch today's submissions
      │
      ├─ For each submission:
      │  ├─ Check if already sent (idempotency)
      │  ├─ Format message
      │  ├─ Call WhatsApp API
      │  └─ Log result in WhatsAppScheduleLog
      │
      ▼
Log aggregated results
      │
      ▼
Admin can view logs in admin panel
```

### 3. Admin Configuration Flow

```
Admin accesses admin panel
      │
      ▼
Navigate to WhatsApp Configurations
      │
      ▼
Edit trigger time & target settings
      │
      ▼
Save configuration
      │
      ▼
Configuration updates immediately in database
      │
      ▼
No server restart needed
      │
      ▼
Next scheduled time uses new config
```

---

## Database Schema

### FormSubmission Table

```sql
CREATE TABLE submissions_formsubmission (
    id INTEGER PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    phone_number VARCHAR(20) NOT NULL,
    email VARCHAR(254),
    message TEXT,
    created_at TIMESTAMP NOT NULL,
    updated_at TIMESTAMP NOT NULL
);

CREATE INDEX idx_submissions_created ON submissions_formsubmission(created_at);
```

### WhatsAppConfig Table

```sql
CREATE TABLE submissions_whatsappconfig (
    id INTEGER PRIMARY KEY,
    trigger_time VARCHAR(5) NOT NULL,              -- Format: "HH:MM"
    target_type VARCHAR(10) NOT NULL,              -- "single" or "group"
    target_number VARCHAR(50) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP NOT NULL,
    updated_at TIMESTAMP NOT NULL
);
```

### WhatsAppScheduleLog Table

```sql
CREATE TABLE submissions_whatsappschedulelog (
    id INTEGER PRIMARY KEY,
    submission_id INTEGER NOT NULL REFERENCES submissions_formsubmission(id),
    scheduled_time TIMESTAMP NOT NULL,
    sent_at TIMESTAMP,
    status VARCHAR(20) NOT NULL,                   -- "pending", "sent", "failed"
    response JSON,                                 -- API response
    error TEXT,                                    -- Error message
    FOREIGN KEY(submission_id) REFERENCES submissions_formsubmission(id)
);

CREATE INDEX idx_schedule_status ON submissions_whatsappschedulelog(status);
CREATE INDEX idx_schedule_time ON submissions_whatsappschedulelog(scheduled_time);
```

---

## API Specification

### Form Submission API

#### Create Submission
```http
POST /api/submissions/form/
Content-Type: application/json

REQUEST:
{
  "name": "John Doe",
  "phone_number": "+1234567890",
  "email": "john@example.com",
  "message": "I have a question..."
}

RESPONSE (201 Created):
{
  "id": 1,
  "name": "John Doe",
  "phone_number": "+1234567890",
  "email": "john@example.com",
  "message": "I have a question...",
  "created_at": "2024-01-29T10:30:00Z",
  "updated_at": "2024-01-29T10:30:00Z"
}

ERROR (400 Bad Request):
{
  "name": ["Name is required and cannot be empty."],
  "phone_number": ["Phone number is required."]
}
```

#### List Submissions
```http
GET /api/submissions/form/?page=1

RESPONSE (200 OK):
{
  "count": 100,
  "next": "http://api/submissions/form/?page=2",
  "previous": null,
  "results": [
    {
      "id": 1,
      "name": "John Doe",
      "phone_number": "+1234567890",
      "email": "john@example.com",
      "message": "...",
      "created_at": "2024-01-29T10:30:00Z",
      "updated_at": "2024-01-29T10:30:00Z"
    }
  ]
}
```

#### Get Today's Submissions
```http
GET /api/submissions/form/today/

RESPONSE (200 OK):
[
  {
    "id": 1,
    "name": "John Doe",
    "phone_number": "+1234567890",
    ...
  }
]
```

### WhatsApp Config API

#### Get Active Configuration
```http
GET /api/submissions/config/active_config/

RESPONSE (200 OK):
{
  "id": 1,
  "trigger_time": "19:00",
  "target_type": "group",
  "target_number": "123456789-1234567890@g.us",
  "is_active": true,
  "created_at": "2024-01-29T10:00:00Z",
  "updated_at": "2024-01-29T10:00:00Z"
}
```

#### Update Configuration
```http
PUT /api/submissions/config/1/
Content-Type: application/json

REQUEST:
{
  "trigger_time": "21:00",
  "target_type": "single",
  "target_number": "+919876543210",
  "is_active": true
}

RESPONSE (200 OK):
{
  "id": 1,
  "trigger_time": "21:00",
  "target_type": "single",
  "target_number": "+919876543210",
  "is_active": true,
  "created_at": "2024-01-29T10:00:00Z",
  "updated_at": "2024-01-29T11:00:00Z"
}
```

### Admin Access API

```http
POST /api/submissions/admin-access/
Content-Type: application/json

REQUEST:
{
  "secret": "your-admin-secret"
}

RESPONSE (200 OK):
{
  "status": "authenticated",
  "message": "Admin access granted"
}

ERROR (401 Unauthorized):
{
  "status": "unauthorized",
  "message": "Invalid credentials"
}
```

---

## WhatsApp Integration Details

### Message Format

```python
message = """
New Form Submission:
Name: John Doe
Phone: +1234567890
Email: john@example.com
Message: User message here
Time: 2024-01-29 10:30:45
"""
```

### Meta API Integration

**Endpoint:** `https://graph.instagram.com/v18.0/{PHONE_ID}/messages`

**Request:**
```json
{
  "messaging_product": "whatsapp",
  "to": "919876543210",
  "type": "text",
  "text": {
    "body": "New Form Submission: ..."
  }
}
```

**Response:**
```json
{
  "messages": [
    {
      "id": "wamid.xxx",
      "message_status": "accepted"
    }
  ]
}
```

### Interakt API Integration

**Endpoint:** `https://api.interakt.ai/v1/messages/send`

**Request:**
```json
{
  "to": "919876543210",
  "body": "New Form Submission: ...",
  "type": "text"
}
```

**Response:**
```json
{
  "status": "success",
  "message_id": "xxx"
}
```

### Group Messaging

**Meta API (Group):**
```json
{
  "to": "123456789-1234567890@g.us",
  "type": "text",
  "text": { "body": "..." }
}
```

**Interakt (Group):**
```python
# Use interakt-group-id provided during setup
{
  "to": "<interakt-group-id>",
  "body": "..."
}
```

---

## Scheduling Logic

### Celery Beat Schedule

```python
CELERY_BEAT_SCHEDULE = {
    'send-whatsapp-7pm': {
        'task': 'submissions.tasks.send_whatsapp_messages',
        'schedule': crontab(hour=19, minute=0),
        'options': {'queue': 'default', 'time_limit': 30 * 60}
    },
    'send-whatsapp-10pm': {
        'task': 'submissions.tasks.send_whatsapp_messages',
        'schedule': crontab(hour=22, minute=0),
        'options': {'queue': 'default', 'time_limit': 30 * 60}
    },
    'cleanup-logs': {
        'task': 'submissions.tasks.cleanup_old_logs',
        'schedule': crontab(hour=0, minute=0),
        'options': {'queue': 'default', 'time_limit': 10 * 60}
    }
}
```

### Idempotency Implementation

```python
def send_whatsapp_messages():
    today = timezone.now().date()
    submissions = FormSubmission.objects.filter(created_at__date=today)
    
    for submission in submissions:
        # Check if already sent today
        already_sent = WhatsAppScheduleLog.objects.filter(
            submission=submission,
            scheduled_time__date=today,
            status='sent'
        ).exists()
        
        if already_sent:
            continue  # Skip if already sent
        
        # Send and log
        ...
```

This prevents duplicate messages even if:
- Task runs multiple times
- Server restarts
- Network failures and retries

---

## Error Handling

### Form Submission Validation

```
Input: {}
Error: {"name": ["Name is required"], "phone_number": ["Phone number is required"]}

Input: {"name": "John", "phone_number": "invalid"}
Error: {"phone_number": ["Phone number must contain only digits, +, or -"]}

Input: {"name": "John", "phone_number": "+123", "email": "invalid"}
Error: {"email": ["Invalid email format"]}
```

### WhatsApp Sending Errors

| Error | Cause | Solution |
|-------|-------|----------|
| Invalid API Key | Wrong credentials | Verify in .env |
| Invalid Phone ID | Wrong phone number ID | Check WhatsApp config |
| Rate Limited | Too many requests | Implement backoff |
| Group Not Found | Invalid group ID | Verify group ID format |
| Message Too Long | Text > 4096 chars | Truncate message |

### Database Errors

Handled automatically by Django ORM:
- Connection errors → Retry task
- Transaction errors → Rollback and log
- Constraint violations → Validation error

---

## Performance Considerations

### Database Optimization

1. **Indexes:**
   ```sql
   CREATE INDEX idx_created_at ON submissions_formsubmission(created_at);
   CREATE INDEX idx_status ON submissions_whatsappschedulelog(status);
   ```

2. **Pagination:**
   - Default: 10 items per page
   - Configurable in settings

3. **Query Optimization:**
   ```python
   # Good
   submissions = FormSubmission.objects.filter(created_at__date=today)
   
   # Avoid N+1
   submissions.select_related('user').prefetch_related('logs')
   ```

### Celery Optimization

1. **Worker Configuration:**
   ```bash
   celery -A backend worker -l info --concurrency=4 -O fair
   ```

2. **Task Time Limits:**
   ```python
   'time_limit': 30 * 60,  # 30 minutes hard limit
   'soft_time_limit': 25 * 60  # 25 minutes soft limit
   ```

3. **Queue Management:**
   - Monitor queue size
   - Increase workers if backlog
   - Use priority queues for urgent tasks

### Frontend Optimization

1. **Code Splitting:**
   - Lazy load components
   - Split vendor chunks

2. **API Optimization:**
   - Batch requests when possible
   - Implement client-side caching
   - Use request debouncing

3. **Asset Optimization:**
   - Minify CSS/JS
   - Gzip compression
   - CDN for static files

---

## Security Implementation

### Input Validation

```python
# Backend
- Serializer validation (required fields)
- Type validation
- Length validation
- Format validation (email, phone)

# Frontend
- HTML5 form validation
- Client-side type checking
- User-friendly error messages
```

### Authentication

```python
# Admin access
- Secret token based
- Can be upgraded to:
  - JWT tokens
  - OAuth2
  - API keys with rate limiting
```

### CSRF Protection

```python
# Django CSRF middleware enabled
# Token required for POST/PUT/DELETE
# Exempt for API if using token auth
```

### API Security

```python
# Rate limiting (recommended)
from rest_framework.throttling import UserRateThrottle

# Pagination (prevents data dumps)
DEFAULT_PAGINATION_CLASS = 'rest_framework.pagination.PageNumberPagination'

# CORS protection
CORS_ALLOWED_ORIGINS = ['frontend-domain.com']
```

---

## Monitoring & Logging

### Logging Configuration

```python
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': 'logs/django.log',
        },
        'celery': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': 'logs/celery.log',
        },
    },
    'loggers': {
        'django': {'handlers': ['file'], 'level': 'INFO'},
        'submissions': {'handlers': ['file'], 'level': 'INFO'},
        'celery': {'handlers': ['celery'], 'level': 'INFO'},
    },
}
```

### Metrics to Monitor

1. **API Metrics:**
   - Request latency
   - Error rates
   - Success rates
   - Submission count

2. **Celery Metrics:**
   - Task queue size
   - Task execution time
   - Failure rate
   - Retry count

3. **WhatsApp Metrics:**
   - Messages sent
   - Delivery success rate
   - API response times
   - Error frequency

4. **Database Metrics:**
   - Query execution time
   - Connection pool utilization
   - Table sizes
   - Index hit rates

---

## Scalability Strategy

### Horizontal Scaling

1. **Multiple Worker Processes:**
   ```bash
   celery -A backend worker -l info --concurrency=16
   ```

2. **Load Balancing:**
   - Use Nginx/HAProxy
   - Route requests across servers

3. **Database Replication:**
   - Master-slave setup
   - Read replicas for queries

### Vertical Scaling

1. **Increase Resources:**
   - More CPU cores
   - More RAM
   - Faster storage

2. **Optimize Code:**
   - Query optimization
   - Caching strategy
   - Async processing

### Microservices (Future)

1. **Separate Services:**
   - Form submission API
   - WhatsApp service
   - Scheduling service
   - Analytics service

2. **Communication:**
   - Message queues (RabbitMQ)
   - Event streaming (Kafka)
   - gRPC for internal APIs

---

Good luck with your implementation! 🚀
