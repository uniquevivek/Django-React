# Deployment & Setup Guide

Complete step-by-step guide for deploying the Form Submission & WhatsApp Integration app.

## Table of Contents
1. [Local Development Setup](#local-development-setup)
2. [WhatsApp API Setup](#whatsapp-api-setup)
3. [Background Scheduling Setup](#background-scheduling-setup)
4. [Cloud Deployment](#cloud-deployment)
5. [Post-Deployment Verification](#post-deployment-verification)

---

## Local Development Setup

### Backend Setup (Django)

**Step 1: Environment Setup**
```bash
cd assignment/backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
```

**Step 2: Install Dependencies**
```bash
pip install -r requirements.txt
```

**Step 3: Configure Environment Variables**
```bash
# Copy example .env
cp .env.example .env

# Edit .env with your settings
# Required for local development:
# - WHATSAPP_API_KEY
# - WHATSAPP_API_URL
# - WHATSAPP_PHONE_NUMBER
```

**Step 4: Database Setup**
```bash
# Run migrations
python manage.py migrate

# Create superuser for admin access
python manage.py createsuperuser
# Follow prompts to set username and password
```

**Step 5: Start Django Server**
```bash
python manage.py runserver
```

Server will be available at: `http://localhost:8000`

### Frontend Setup (React)

**Step 1: Navigate to Frontend Directory**
```bash
cd assignment/frontend/my-app
```

**Step 2: Install Dependencies**
```bash
npm install
```

**Step 3: Configure API URL (Optional)**
Create `.env` file:
```
REACT_APP_API_URL=http://localhost:8000/api
```

**Step 4: Start React App**
```bash
npm start
```

App will open at: `http://localhost:3000`

---

## WhatsApp API Setup

### Option 1: Meta WhatsApp Cloud API (Recommended)

**Prerequisites:**
- Business Facebook account
- Business Manager access
- WhatsApp Business Account

**Steps:**

1. **Create Meta App**
   - Go to [Meta Developers](https://developers.facebook.com/)
   - Create new app → Select "Business" type
   - Add "WhatsApp" product

2. **Get Phone Number ID**
   - In WhatsApp settings, get your Phone Number ID
   - Example: `1234567890`

3. **Get Access Token**
   - Generate temporary token or permanent token
   - Save securely

4. **Configure Environment Variables**
   ```env
   WHATSAPP_API_KEY=<access-token>
   WHATSAPP_API_URL=https://graph.instagram.com/v18.0/<phone-number-id>/messages
   WHATSAPP_PHONE_NUMBER=+91xxxxxxxxxx
   ```

5. **Test API**
   ```bash
   # Using curl
   curl -X POST https://graph.instagram.com/v18.0/<PHONE_ID>/messages \
   -H "Authorization: Bearer <ACCESS_TOKEN>" \
   -d '{
     "messaging_product": "whatsapp",
     "to": "919876543210",
     "type": "text",
     "text": { "body": "Test message" }
   }'
   ```

### Option 2: Interakt WhatsApp API

**Prerequisites:**
- Interakt account ([signup here](https://www.interakt.ai/))
- WhatsApp Business Account verified

**Steps:**

1. **Sign Up on Interakt**
   - Create account at interakt.ai
   - Verify email

2. **Link WhatsApp Account**
   - Connect your WhatsApp Business Account
   - Get verification code

3. **Get API Key**
   - Go to API settings
   - Copy API Key

4. **Configure Environment Variables**
   ```env
   WHATSAPP_API_KEY=<your-api-key>
   WHATSAPP_API_URL=https://api.interakt.ai/v1/messages/send
   WHATSAPP_PHONE_NUMBER=+91xxxxxxxxxx
   ```

5. **Test API**
   ```bash
   curl -X POST https://api.interakt.ai/v1/messages/send \
   -H "Authorization: Bearer <API_KEY>" \
   -d '{
     "to": "919876543210",
     "body": "Test message"
   }'
   ```

### WhatsApp Group Messaging

**For Meta API:**
```python
# Group ID format: <group-id>@g.us
target = "123456789-1234567890@g.us"
```

**For Interakt:**
```python
# Group ID provided by Interakt
target = "<interakt-group-id>"
```

---

## Background Scheduling Setup

### Setup Celery + Redis + Beat

**Step 1: Install Redis**

**Windows:**
- Download from: https://github.com/microsoftarchive/redis/releases
- Or use WSL (Windows Subsystem for Linux)

**macOS:**
```bash
brew install redis
```

**Linux:**
```bash
sudo apt-get install redis-server
```

**Step 2: Start Redis**

**Windows (WSL):**
```bash
redis-server
```

**macOS/Linux:**
```bash
redis-server  # or
brew services start redis
```

Verify Redis is running:
```bash
redis-cli ping  # Should return: PONG
```

**Step 3: Configure Celery in settings.py**

Already configured in backend/settings.py:
```python
CELERY_BROKER_URL = 'redis://localhost:6379'
CELERY_RESULT_BACKEND = 'redis://localhost:6379'
CELERY_TIMEZONE = 'UTC'
```

**Step 4: Update Celery Beat Schedule**

Edit `backend/settings.py` and add after Celery config:
```python
from celery.schedules import crontab

CELERY_BEAT_SCHEDULE = {
    'send-whatsapp-7pm': {
        'task': 'submissions.tasks.send_whatsapp_messages',
        'schedule': crontab(hour=19, minute=0),  # 7 PM UTC
    },
    'send-whatsapp-10pm': {
        'task': 'submissions.tasks.send_whatsapp_messages',
        'schedule': crontab(hour=22, minute=0),  # 10 PM UTC
    },
    'cleanup-old-logs': {
        'task': 'submissions.tasks.cleanup_old_logs',
        'schedule': crontab(hour=0, minute=0),  # Midnight UTC
    },
}
```

**Step 5: Start Services** (in separate terminals)

**Terminal 1 - Django:**
```bash
python manage.py runserver
```

**Terminal 2 - Celery Worker:**
```bash
cd backend
celery -A backend worker -l info
```

**Terminal 3 - Celery Beat:**
```bash
cd backend
celery -A backend beat -l info
```

**Verify All Running:**
```bash
# In a new terminal, check Redis
redis-cli PING  # Returns: PONG

# Check Celery active tasks
celery -A backend inspect active
```

### Alternative: APScheduler (Without Redis)

If you don't want to use Redis, use APScheduler:

**Step 1: Install APScheduler**
```bash
pip install APScheduler
```

**Step 2: Create Scheduler Service**

Create `backend/scheduler.py`:
```python
from apscheduler.schedulers.background import BackgroundScheduler
from submissions.tasks import send_whatsapp_messages, cleanup_old_logs
import atexit

scheduler = BackgroundScheduler()

# Add jobs
scheduler.add_job(
    func=send_whatsapp_messages,
    trigger="cron",
    hour=19,
    minute=0,
    id='send_whatsapp_7pm',
    name='Send WhatsApp at 7 PM'
)

scheduler.add_job(
    func=send_whatsapp_messages,
    trigger="cron",
    hour=22,
    minute=0,
    id='send_whatsapp_10pm',
    name='Send WhatsApp at 10 PM'
)

scheduler.add_job(
    func=cleanup_old_logs,
    trigger="cron",
    hour=0,
    minute=0,
    id='cleanup_logs',
    name='Cleanup old logs'
)

scheduler.start()

# Shut down scheduler when exiting the app
atexit.register(lambda: scheduler.shutdown())
```

**Step 3: Start Scheduler**

In `backend/wsgi.py`:
```python
import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
application = get_wsgi_application()

# Import scheduler
from backend.scheduler import scheduler
```

---

## Cloud Deployment

### Deploy to Render.com

**Step 1: Prepare Repository**

Create `.gitignore`:
```
venv/
__pycache__/
*.pyc
.env
db.sqlite3
node_modules/
.DS_Store
```

Push code to GitHub.

**Step 2: Deploy Backend**

1. Go to [Render Dashboard](https://dashboard.render.com/)
2. Click "New" → "Web Service"
3. Connect GitHub repo
4. Configure:
   - Name: `my-app-backend`
   - Environment: Python 3
   - Build Command: `pip install -r requirements.txt && cd backend && python manage.py migrate`
   - Start Command: `cd backend && gunicorn backend.wsgi:application --bind 0.0.0.0`
5. Add Environment Variables:
   ```
   ALLOWED_HOSTS=my-app-backend.onrender.com,yourfrontenddomain.com
   DEBUG=False
   SECRET_KEY=your-secure-key
   WHATSAPP_API_KEY=<your-key>
   WHATSAPP_API_URL=<your-url>
   WHATSAPP_PHONE_NUMBER=<your-number>
   ```
6. Deploy

**Step 3: Deploy Frontend**

1. Click "New" → "Static Site"
2. Connect GitHub repo
3. Configure:
   - Build Command: `cd frontend/my-app && npm install && npm run build`
   - Publish Directory: `frontend/my-app/build`
4. Add Environment Variables:
   ```
   REACT_APP_API_URL=https://my-app-backend.onrender.com/api
   ```
5. Deploy

**Step 4: Deploy Background Worker**

1. Click "New" → "Background Worker"
2. Configure:
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `cd backend && celery -A backend worker -l info`
3. Add same environment variables as backend
4. Deploy

**Step 5: Deploy Scheduler**

1. Click "New" → "Background Worker"
2. Configure:
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `cd backend && celery -A backend beat -l info`
3. Deploy

### Deploy to Railway.app

Similar to Render:
1. Connect GitHub
2. Create service for backend, frontend, worker, and beat
3. Configure environment variables
4. Deploy

### Deploy to Fly.io

**Step 1: Install Fly CLI**
```bash
curl -L https://fly.io/install.sh | sh
```

**Step 2: Login**
```bash
fly auth login
```

**Step 3: Create app.toml**

In `assignment/` directory, create `fly.toml`:
```toml
app = "my-app"

[env]
  ALLOWED_HOSTS = "my-app.fly.dev"
  DEBUG = "False"
  SECRET_KEY = "your-key"

[build]
  dockerfile = "Dockerfile"

[[services]]
  internal_port = 8000
  protocol = "tcp"

  [services.concurrency]
    hard_limit = 25
    soft_limit = 20
```

**Step 4: Create Dockerfile**

In `assignment/` directory:
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

RUN python backend/manage.py collectstatic --noinput

CMD ["gunicorn", "-b", "0.0.0.0:8000", "backend.wsgi:application"]
```

**Step 5: Deploy**
```bash
fly launch
fly deploy
```

---

## Post-Deployment Verification

### Test Backend API

```bash
# Replace with your deployed URL
curl https://your-backend-url/api/submissions/form/
```

Should return empty list: `{"count":0,"next":null,"previous":null,"results":[]}`

### Test Form Submission

1. Open frontend URL
2. Fill and submit form
3. Check if data appears in admin panel

### Verify WhatsApp Sending

1. Configure WhatsApp via admin panel
2. Submit a form
3. Wait for scheduled time
4. Verify message received on WhatsApp

### Monitor Logs

**Render:**
- Backend logs: Dashboard → Web Service → Logs
- Worker logs: Dashboard → Background Worker → Logs

**Fly.io:**
```bash
fly logs
```

**Railway:**
- View logs in dashboard

### Troubleshooting Deployment

**Backend not starting:**
```bash
# Check logs for errors
# Verify all environment variables are set
# Ensure migrations ran successfully
```

**API not responding:**
```bash
# Verify CORS_ALLOWED_ORIGINS includes frontend URL
# Check backend logs
# Ensure database is accessible
```

**WhatsApp not sending:**
```bash
# Check WhatsApp API credentials
# Verify worker/beat is running
# Check schedule logs in admin panel
```

**Scheduler not running:**
```bash
# Verify Redis URL if using Celery
# Check worker logs
# Verify beat service is running
```

---

## Environment Variables Checklist

### Backend (.env)

- [ ] `SECRET_KEY` - Django secret key
- [ ] `DEBUG` - Set to False in production
- [ ] `ALLOWED_HOSTS` - Your domain
- [ ] `CORS_ALLOWED_ORIGINS` - Frontend URL
- [ ] `WHATSAPP_API_KEY` - WhatsApp API key
- [ ] `WHATSAPP_API_URL` - WhatsApp API endpoint
- [ ] `WHATSAPP_PHONE_NUMBER` - Your WhatsApp number
- [ ] `ADMIN_SECRET` - Admin access secret
- [ ] `CELERY_BROKER_URL` - Redis URL (if using Celery)

### Frontend (.env)

- [ ] `REACT_APP_API_URL` - Backend API URL

---

## Security Checklist

- [ ] DEBUG = False in production
- [ ] SECRET_KEY is strong and unique
- [ ] ALLOWED_HOSTS updated with domain
- [ ] CORS properly configured
- [ ] API credentials in environment variables (not in code)
- [ ] Database backups configured
- [ ] HTTPS enabled
- [ ] Admin secret changed from default
- [ ] Superuser created with strong password
- [ ] Firebase/email configured for notifications (optional)

---

## Performance Optimization

1. **Database:**
   - Enable query caching
   - Add database indexes
   - Use select_related/prefetch_related

2. **Celery:**
   - Monitor queue size
   - Increase worker processes if needed
   - Set task time limits

3. **Frontend:**
   - Implement lazy loading
   - Use code splitting
   - Enable gzip compression

4. **API:**
   - Implement rate limiting
   - Add pagination
   - Use ETags for caching

---

Good luck with deployment! 🚀
