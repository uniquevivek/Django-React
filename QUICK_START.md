# Quick Start Guide

Get the application running in 15 minutes!

## Prerequisites
- Python 3.8+
- Node.js 14+
- Git

## Option A: Local Development (Fastest)

### Step 1: Clone & Navigate
```bash
cd assignment
```

### Step 2: Backend Setup (5 minutes)

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env

# Run migrations
python manage.py migrate

# Create superuser (optional)
python manage.py createsuperuser

# Start server
python manage.py runserver
```

**Backend running at:** `http://localhost:8000`

### Step 3: Frontend Setup (5 minutes)

```bash
cd ../frontend/my-app

# Install dependencies
npm install

# Start React app
npm start
```

**Frontend running at:** `http://localhost:3000`

## Option B: Docker (Recommended for Production)

### Step 1: Create Dockerfile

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

### Step 2: Build & Run

```bash
docker build -t my-app .
docker run -p 8000:8000 -e WHATSAPP_API_KEY=xxx my-app
```

## Option C: Deploy to Render (Free)

### Step 1: Push to GitHub

```bash
git init
git add .
git commit -m "Initial commit"
git push origin main
```

### Step 2: Deploy Backend

1. Go to [Render Dashboard](https://dashboard.render.com/)
2. Create → Web Service
3. Select your GitHub repo
4. Build: `pip install -r requirements.txt && cd backend && python manage.py migrate`
5. Start: `cd backend && gunicorn backend.wsgi:application`
6. Add env variables:
   - `WHATSAPP_API_KEY`
   - `WHATSAPP_API_URL`
   - `WHATSAPP_PHONE_NUMBER`
7. Deploy ✓

### Step 3: Deploy Frontend

1. Create → Static Site
2. Select your GitHub repo
3. Build: `cd frontend/my-app && npm install && npm run build`
4. Publish: `frontend/my-app/build`
5. Deploy ✓

## Configuration

### Required Environment Variables

```env
WHATSAPP_API_KEY=your-api-key
WHATSAPP_API_URL=https://api.provider.com/send
WHATSAPP_PHONE_NUMBER=+91xxxxxxxxxx
```

### Optional Environment Variables

```env
DEBUG=True
SECRET_KEY=your-secret-key
ADMIN_SECRET=admin-password
CORS_ALLOWED_ORIGINS=http://localhost:3000
```

## Testing

### Test Form Submission

1. Open `http://localhost:3000`
2. Fill form with:
   - Name: John Doe
   - Phone: +919876543210
   - Email: john@example.com
   - Message: Hello!
3. Click Submit
4. Should see success message ✓

### Verify Data in Database

1. Go to `http://localhost:8000/admin`
2. Login with superuser credentials
3. Navigate to "Form Submissions"
4. Should see your submission ✓

### Test WhatsApp Configuration

1. In admin panel, go to "WhatsApp Configurations"
2. Create new config:
   - Trigger Time: 19:00 (7 PM)
   - Target Type: Single
   - Target Number: +919876543210
   - Active: ✓
3. Submit a form
4. Wait for scheduled time
5. Should receive WhatsApp message ✓

## Common Issues & Solutions

### Issue: CORS Error

**Solution:**
```python
# In backend/settings.py, update:
CORS_ALLOWED_ORIGINS = ['http://localhost:3000']
```

### Issue: Database Error

**Solution:**
```bash
# Reset database
rm db.sqlite3
python manage.py migrate
```

### Issue: Port Already in Use

**Solution:**
```bash
# Use different port
python manage.py runserver 8001
npm start --port 3001
```

### Issue: WhatsApp Not Sending

**Solution:**
1. Verify API credentials in .env
2. Check WhatsApp logs in admin panel
3. Ensure phone number format: +919876543210

### Issue: Module Not Found

**Solution:**
```bash
pip install -r requirements.txt --force-reinstall
```

## Next Steps

1. ✅ Get app running locally
2. ✅ Test form submission
3. ✅ Set up WhatsApp API
4. ✅ Configure background scheduler (Celery)
5. ✅ Deploy to cloud platform
6. ✅ Test in production

See [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) for detailed deployment steps.

See [ARCHITECTURE.md](ARCHITECTURE.md) for technical details.

---

## File Structure

```
assignment/
├── README.md                 # Main documentation
├── DEPLOYMENT_GUIDE.md       # Deployment instructions
├── ARCHITECTURE.md           # Technical architecture
├── QUICK_START.md           # This file
│
├── backend/
│   ├── manage.py
│   ├── requirements.txt
│   ├── .env.example
│   ├── README.md
│   │
│   ├── backend/
│   │   ├── settings.py
│   │   ├── urls.py
│   │   ├── wsgi.py
│   │   ├── celery.py
│   │   └── __init__.py
│   │
│   └── submissions/
│       ├── models.py
│       ├── views.py
│       ├── serializers.py
│       ├── tasks.py (Celery)
│       ├── urls.py
│       ├── admin.py
│       └── migrations/
│
└── frontend/
    └── my-app/
        ├── public/
        │   └── index.html
        ├── src/
        │   ├── App.js
        │   ├── App.css
        │   ├── index.js
        │   │
        │   ├── components/
        │   │   ├── SubmissionForm.jsx
        │   │   └── SubmissionForm.css
        │   │
        │   └── services/
        │       └── api.js
        │
        ├── package.json
        ├── README.md
        └── .env (create this)
```

## Learning Resources

**Django:**
- [Django Official Docs](https://docs.djangoproject.com/)
- [Django REST Framework](https://www.django-rest-framework.org/)

**Celery:**
- [Celery Docs](https://docs.celeryproject.org/)
- [Celery Beat](https://docs.celeryproject.org/en/stable/userguide/periodic-tasks.html)

**React:**
- [React Official Docs](https://react.dev/)
- [Axios Docs](https://axios-http.com/)

**WhatsApp API:**
- [Meta WhatsApp Cloud API](https://developers.facebook.com/docs/whatsapp/cloud-api/)
- [Interakt API](https://www.interakt.ai/api-docs)

---

## Support

### Documentation Files
- 📖 [README.md](README.md) - Full project overview
- 🚀 [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) - Deployment steps
- 🏗️ [ARCHITECTURE.md](ARCHITECTURE.md) - Technical details
- ⚡ [backend/README.md](backend/README.md) - Backend setup
- ⚛️ [frontend/README.md](frontend/README.md) - Frontend setup

### Stack Overflow Tags
- `django` `django-rest-framework` `celery` `react` `whatsapp`

### Community
- Django: https://discourse.djangoproject.com/
- React: https://stackoverflow.com/questions/tagged/react

---

**Happy coding! 🎉**

Ready to build? Start with Option A for local development!
