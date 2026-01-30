# Form Submission & WhatsApp Integration App

A full-stack application for collecting form submissions and sending them via WhatsApp with scheduled background tasks.

## Features

✅ React form for user submissions
✅ Django REST API backend  
✅ WhatsApp integration (single number & group)
✅ Scheduled background tasks (7 PM / 10 PM)
✅ Admin panel for WhatsApp configuration
✅ Idempotency (no duplicate messages)
✅ Database logging & history
✅ Production-ready code structure

---

## Tech Stack

**Backend:**
- Python 3.10+
- Django 4.2
- Django REST Framework
- Celery (background tasks)
- APScheduler (scheduling)
- PostgreSQL / SQLite

**Frontend:**
- React 18
- Axios (HTTP client)
- CSS3

**Deployment:**
- Render / Railway / Fly.io / AWS / GCP / Azure

---

## Project Structure

```
assignment/
├── backend/
│   ├── backend/
│   │   ├── __init__.py
│   │   ├── settings.py
│   │   ├── urls.py
│   │   ├── celery.py
│   │   ├── asgi.py
│   │   └── wsgi.py
│   ├── submissions/
│   │   ├── models.py          (FormSubmission, WhatsAppConfig, WhatsAppScheduleLog)
│   │   ├── serializers.py     (DRF serializers)
│   │   ├── views.py           (REST API endpoints)
│   │   ├── tasks.py           (Celery background tasks)
│   │   ├── admin.py           (Django admin)
│   │   └── urls.py            (API routes)
│   ├── manage.py
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   └── my-app/
│       ├── public/
│       │   └── index.html
│       ├── src/
│       │   ├── components/
│       │   │   ├── SubmissionForm.jsx
│       │   │   └── SubmissionForm.css
│       │   ├── services/
│       │   │   └── api.js      (Axios API calls)
│       │   ├── App.js
│       │   ├── index.js
│       │   └── index.css
│       ├── package.json
│       └── README.md
└── README.md

```

---

## Setup Instructions

### Backend Setup

1. **Create virtual environment:**
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables:**
   ```bash
   # Copy .env.example to .env
   cp .env.example .env
   
   # Edit .env with your settings
   ```

4. **Run migrations:**
   ```bash
   python manage.py migrate
   ```

5. **Create superuser:**
   ```bash
   python manage.py createsuperuser
   ```

6. **Start Django server:**
   ```bash
   python manage.py runserver
   ```

   Backend will be available at: `http://localhost:8000`

### Frontend Setup

1. **Navigate to frontend directory:**
   ```bash
   cd frontend/my-app
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Configure API URL (optional):**
   Create `.env` file:
   ```
   REACT_APP_API_URL=http://localhost:8000/api
   ```

4. **Start React app:**
   ```bash
   npm start
   ```

   Frontend will be available at: `http://localhost:3000`

---

## WhatsApp Integration Setup

### Option 1: Meta WhatsApp Cloud API

1. Go to [Meta Business Platform](https://business.facebook.com/)
2. Create an app and enable WhatsApp
3. Get your Access Token and Business Account ID
4. Get your Phone Number ID from your WhatsApp Business Account

**Set environment variables:**
```bash
WHATSAPP_API_KEY=<your-access-token>
WHATSAPP_API_URL=https://graph.instagram.com/v18.0/<phone-number-id>/messages
WHATSAPP_PHONE_NUMBER=<your-business-phone-number>
```

### Option 2: Interakt WhatsApp API

1. Sign up at [Interakt](https://www.interakt.ai/)
2. Get your API Key
3. Configure webhook for receiving messages

**Set environment variables:**
```bash
WHATSAPP_API_KEY=<your-interakt-api-key>
WHATSAPP_API_URL=https://api.interakt.ai/v1/messages/send
WHATSAPP_PHONE_NUMBER=<your-whatsapp-number>
```

---

## Background Scheduling Setup

### Using Celery + Beat (Recommended)

1. **Install Redis:**
   ```bash
   # Windows: Download Redis from https://github.com/microsoftarchive/redis/releases
   # Or use WSL: sudo apt-get install redis-server
   # macOS: brew install redis
   ```

2. **Start Redis:**
   ```bash
   redis-server
   ```

3. **Update settings.py for Celery Beat:**
   ```python
   from celery.schedules import crontab
   
   CELERY_BEAT_SCHEDULE = {
       'send-whatsapp-7pm': {
           'task': 'submissions.tasks.send_whatsapp_messages',
           'schedule': crontab(hour=19, minute=0),  # 7 PM
       },
       'send-whatsapp-10pm': {
           'task': 'submissions.tasks.send_whatsapp_messages',
           'schedule': crontab(hour=22, minute=0),  # 10 PM
       },
       'cleanup-logs': {
           'task': 'submissions.tasks.cleanup_old_logs',
           'schedule': crontab(hour=0, minute=0),  # Midnight daily
       },
   }
   ```

4. **Start Celery worker (in separate terminal):**
   ```bash
   celery -A backend worker -l info
   ```

5. **Start Celery Beat (in separate terminal):**
   ```bash
   celery -A backend beat -l info --scheduler django_celery_beat.schedulers:DatabaseScheduler
   ```

### Using APScheduler (Simple Alternative)

For simpler deployments without Redis:

```python
# In backend/settings.py
SCHEDULER_CONFIG = {
    'apscheduler.schedulers.background': {
        'type': 'background'
    }
}
```

Create a custom scheduler service for deployment.

---

## API Endpoints

### Form Submission Endpoints

**Create Submission:**
```http
POST /api/submissions/form/
Content-Type: application/json

{
  "name": "John Doe",
  "phone_number": "+1234567890",
  "email": "john@example.com",
  "message": "Hello!"
}
```

**Get All Submissions:**
```http
GET /api/submissions/form/
```

**Get Today's Submissions:**
```http
GET /api/submissions/form/today/
```

### WhatsApp Config Endpoints

**Get All Configs:**
```http
GET /api/submissions/config/
```

**Get Active Config:**
```http
GET /api/submissions/config/active_config/
```

**Update Config:**
```http
PUT /api/submissions/config/1/
Content-Type: application/json

{
  "trigger_time": "19:00",
  "target_type": "group",
  "target_number": "<group-id>",
  "is_active": true
}
```

### Admin Access

**Verify Admin Credentials:**
```http
POST /api/submissions/admin-access/
Content-Type: application/json

{
  "secret": "your-admin-secret"
}
```

---

## Admin Panel Configuration

### Accessing Admin Panel

1. Go to `http://localhost:8000/admin`
2. Login with superuser credentials
3. Navigate to "WhatsApp Configurations"

### Configure WhatsApp Settings

1. **Set Trigger Time:** Choose when messages should be sent (6 PM - 10 PM)
2. **Select Target Type:** 
   - Single: One phone number
   - Group: WhatsApp group
3. **Enter Target Number/Group ID:** WhatsApp phone number or group identifier
4. **Activate:** Enable/disable the configuration

**Changes take effect immediately without server restart!**

---

## Database Models

### FormSubmission
```python
- id: Primary Key
- name: String (required)
- phone_number: String (required)
- email: Email (optional)
- message: Text (optional)
- created_at: DateTime
- updated_at: DateTime
```

### WhatsAppConfig
```python
- id: Primary Key
- trigger_time: Choice (18:00 - 22:00)
- target_type: Choice (single / group)
- target_number: String
- is_active: Boolean
- created_at: DateTime
- updated_at: DateTime
```

### WhatsAppScheduleLog
```python
- id: Primary Key
- submission: FK → FormSubmission
- scheduled_time: DateTime
- sent_at: DateTime (null until sent)
- status: Choice (pending / sent / failed)
- response: JSON (API response)
- error: Text (error message if failed)
```

---

## Deployment Guide

### Option 1: Deploy to Render

**Backend:**
1. Push code to GitHub
2. Connect repo to Render
3. Create new "Web Service"
4. Build command: `pip install -r requirements.txt && python manage.py migrate`
5. Start command: `gunicorn backend.wsgi:application`
6. Add environment variables (WHATSAPP_API_KEY, etc.)

**Frontend:**
1. Create new "Static Site"
2. Build command: `cd frontend/my-app && npm install && npm run build`
3. Publish directory: `frontend/my-app/build`

**Worker (for Celery):**
1. Create new "Background Worker"
2. Build: `pip install -r requirements.txt`
3. Start: `celery -A backend worker -l info`

### Option 2: Deploy to Railway

Similar process with Railway dashboard configuration.

### Option 3: Deploy to Fly.io

```bash
fly apps create
fly launch
fly deploy
```

---

## Testing

### Run Tests

```bash
cd backend
python manage.py test submissions
```

### Manual Testing

1. Fill form on frontend
2. Check database in Django admin
3. Verify WhatsApp message sent
4. Check WhatsApp schedule logs

---

## Troubleshooting

### WhatsApp API Not Sending

- Verify API credentials in `.env`
- Check WhatsApp Business Account status
- Review API response in WhatsApp schedule logs
- Ensure phone number format is correct

### Scheduler Not Running

- Verify Redis is running: `redis-cli ping`
- Check Celery worker logs
- Verify Celery Beat is running
- Check `CELERY_BROKER_URL` in settings

### CORS Issues

- Update `CORS_ALLOWED_ORIGINS` in settings
- Ensure frontend URL matches exactly

### Database Issues

- Run migrations: `python manage.py migrate`
- Check database connection string
- Verify database file permissions

---

## Security Considerations

- ✅ Use environment variables for all secrets
- ✅ Never commit `.env` file to repository
- ✅ Use HTTPS in production
- ✅ Implement rate limiting on API
- ✅ Validate all inputs server-side
- ✅ Use strong admin secrets
- ✅ Implement proper authentication for admin panel

---

## Performance Optimization

- Implement caching for config
- Use database indexes on frequently queried fields
- Implement pagination on submissions list
- Use async tasks for WhatsApp API calls
- Monitor scheduler execution times

---

## Future Enhancements

- 📧 Email notifications
- 📱 SMS integration
- 🔐 JWT authentication
- 📊 Dashboard with analytics
- 🌍 Multi-language support
- 📞 Phone number validation
- 🗂️ File attachments support
- 🔄 Webhook support for WhatsApp receipts

---

## License

MIT License - Feel free to use for your projects.

---

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review API logs
3. Check Django admin for data integrity
4. Verify environment variables

---

## Interview Preparation

Be ready to explain:
- ✅ Django project architecture
- ✅ REST API design patterns
- ✅ Celery + Beat scheduling mechanism
- ✅ WhatsApp API integration flow
- ✅ Idempotency implementation
- ✅ React form handling & validation
- ✅ CORS and security considerations
- ✅ Deployment strategy and scalability

Good luck with your assessment! 🚀
