# Backend README

## Getting Started

This is the Django REST Framework backend for the Form Submission & WhatsApp Integration app.

### Prerequisites

- Python 3.8+
- pip
- Virtual Environment (recommended)
- PostgreSQL (optional, SQLite by default)

### Installation

1. Create and activate virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Configure environment variables:
   ```bash
   cp .env.example .env
   # Edit .env with your settings
   ```

4. Run migrations:
   ```bash
   python manage.py migrate
   ```

5. Create superuser:
   ```bash
   python manage.py createsuperuser
   ```

### Running the Server

**Development:**
```bash
python manage.py runserver
```

Server runs at `http://localhost:8000`

**Production:**
```bash
gunicorn backend.wsgi:application
```

### Project Structure

```
backend/
├── backend/
│   ├── __init__.py
│   ├── settings.py      # Django settings
│   ├── urls.py          # URL routing
│   ├── celery.py        # Celery configuration
│   ├── asgi.py          # ASGI config
│   └── wsgi.py          # WSGI config
├── submissions/
│   ├── models.py        # Database models
│   ├── serializers.py   # DRF serializers
│   ├── views.py         # API views
│   ├── tasks.py         # Celery tasks
│   ├── urls.py          # App URLs
│   ├── admin.py         # Admin config
│   ├── apps.py          # App config
│   └── tests.py         # Unit tests
├── manage.py
├── requirements.txt
└── .env.example
```

### Database Models

**FormSubmission**
- Stores user form submissions
- Fields: name, phone_number, email, message, created_at, updated_at

**WhatsAppConfig**
- Admin configuration for WhatsApp
- Fields: trigger_time, target_type, target_number, is_active

**WhatsAppScheduleLog**
- Tracks message sending (prevents duplicates)
- Fields: submission, scheduled_time, sent_at, status, response, error

### API Endpoints

**Form Submissions:**
- `POST /api/submissions/form/` - Create submission
- `GET /api/submissions/form/` - List all submissions
- `GET /api/submissions/form/today/` - Get today's submissions
- `GET /api/submissions/form/{id}/` - Get specific submission
- `DELETE /api/submissions/form/{id}/` - Delete submission

**WhatsApp Config:**
- `GET /api/submissions/config/` - List all configs
- `POST /api/submissions/config/` - Create config
- `GET /api/submissions/config/active_config/` - Get active config
- `PUT /api/submissions/config/{id}/` - Update config

**Admin:**
- `POST /api/submissions/admin-access/` - Verify admin credentials

### WhatsApp Integration

#### Setup Meta API

1. Get access token from [Meta Business Platform](https://business.facebook.com/)
2. Configure environment variables:
   ```env
   WHATSAPP_API_KEY=your-access-token
   WHATSAPP_API_URL=https://graph.instagram.com/v18.0/{phone-id}/messages
   WHATSAPP_PHONE_NUMBER=+919876543210
   ```

#### Setup Interakt API

1. Register at [Interakt](https://www.interakt.ai/)
2. Configure environment variables:
   ```env
   WHATSAPP_API_KEY=your-api-key
   WHATSAPP_API_URL=https://api.interakt.ai/v1/messages/send
   WHATSAPP_PHONE_NUMBER=+919876543210
   ```

### Background Tasks & Scheduling

#### Using Celery + Redis + Beat

1. **Install Redis:**
   ```bash
   # Windows: https://github.com/microsoftarchive/redis/releases
   # macOS: brew install redis
   # Linux: sudo apt-get install redis-server
   ```

2. **Start Redis:**
   ```bash
   redis-server
   ```

3. **Start Celery Worker** (new terminal):
   ```bash
   celery -A backend worker -l info
   ```

4. **Start Celery Beat** (new terminal):
   ```bash
   celery -A backend beat -l info
   ```

#### Scheduled Tasks

- **send_whatsapp_messages**: Daily at configured time (7 PM / 10 PM)
  - Fetches today's submissions
  - Sends via WhatsApp API
  - Logs status for each submission
  - Prevents duplicates with idempotency check

- **cleanup_old_logs**: Daily at midnight
  - Deletes logs older than 30 days
  - Keeps database clean

### Admin Panel

Access Django admin: `http://localhost:8000/admin`

**Manage:**
- Form submissions
- WhatsApp configurations
- Schedule logs

### Configuration

#### Environment Variables

```env
# Django
DEBUG=True
SECRET_KEY=your-secret-key
ALLOWED_HOSTS=localhost,127.0.0.1

# Database
DATABASE_URL=sqlite:///db.sqlite3

# CORS
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://localhost:5173

# Celery
CELERY_BROKER_URL=redis://localhost:6379
CELERY_RESULT_BACKEND=redis://localhost:6379

# WhatsApp
WHATSAPP_API_KEY=your-api-key
WHATSAPP_API_URL=your-api-url
WHATSAPP_PHONE_NUMBER=+91xxx...

# Admin
ADMIN_SECRET=your-admin-secret
```

### Testing

Run tests:
```bash
python manage.py test submissions
```

Test specific test case:
```bash
python manage.py test submissions.tests.FormSubmissionTestCase.test_create_submission
```

### Performance Considerations

1. **Database Indexes** - Indexed on created_at, submission ID
2. **Pagination** - Default 10 items per page
3. **Caching** - Can be added for WhatsApp config
4. **Async Tasks** - Celery handles background jobs
5. **Batch Operations** - Process multiple submissions efficiently

### Security

- ✅ Input validation on all API endpoints
- ✅ CORS protection
- ✅ Admin secret for sensitive operations
- ✅ Environment variables for secrets
- ✅ SQL injection prevention (Django ORM)
- ✅ CSRF protection

### Deployment

#### Render Deployment

1. Push to GitHub
2. Create web service on Render
3. Build command: `pip install -r requirements.txt && python manage.py migrate`
4. Start: `gunicorn backend.wsgi:application`
5. Add environment variables
6. Create separate worker/background service for Celery

#### Railway Deployment

Similar to Render with Railway dashboard.

#### Heroku Deployment

1. Install Heroku CLI
2. `heroku login`
3. `heroku create`
4. `git push heroku main`

### Troubleshooting

**Database Issues:**
- Run migrations: `python manage.py migrate`
- Check database path/connection string

**Celery Not Working:**
- Verify Redis is running
- Check `CELERY_BROKER_URL` setting
- Review Celery worker logs

**WhatsApp API Errors:**
- Verify credentials in .env
- Check API endpoint format
- Review WhatsApp schedule logs in admin

**CORS Errors:**
- Update `CORS_ALLOWED_ORIGINS`
- Ensure frontend URL is in allowed list

### Useful Commands

```bash
# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Collect static files
python manage.py collectstatic

# Shell access
python manage.py shell

# Flush database
python manage.py flush

# Check deployment
python manage.py check --deploy
```

---

Created as part of the Django + React Assessment
