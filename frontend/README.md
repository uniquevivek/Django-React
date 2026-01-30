# Frontend README

## Getting Started

This is the React frontend for the Form Submission & WhatsApp Integration app.

### Prerequisites

- Node.js 14+ 
- npm or yarn

### Installation

1. Navigate to the frontend directory:
   ```bash
   cd my-app
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Create `.env` file (optional):
   ```
   REACT_APP_API_URL=http://localhost:8000/api
   ```

### Running the App

**Development mode:**
```bash
npm start
```

Opens [http://localhost:3000](http://localhost:3000) in the browser.

**Build for production:**
```bash
npm run build
```

Builds the app for production to the `build` folder.

### Project Structure

```
src/
├── components/
│   ├── SubmissionForm.jsx    # Main form component
│   └── SubmissionForm.css    # Form styling
├── services/
│   └── api.js               # API calls with Axios
├── App.js                   # Root app component
├── App.css                  # App styling
├── index.js                 # React entry point
└── index.css                # Global styles
```

### Features

✅ Form validation (name, phone required)
✅ Email validation (optional)
✅ Success/error messages
✅ Loading states
✅ Responsive design
✅ Clean UI with gradient background
✅ Real-time API integration

### Form Fields

- **Name** (required) - Full name of the user
- **Phone Number** (required) - Contact number
- **Email** (optional) - Email address
- **Message** (optional) - Additional notes

### API Integration

The app connects to the Django backend API at:
- Default: `http://localhost:8000/api`
- Configurable via `REACT_APP_API_URL` environment variable

**Main endpoints used:**
- `POST /submissions/form/` - Submit the form
- `GET /submissions/form/today/` - Get today's submissions (admin)

### Styling

- Custom CSS with gradient backgrounds
- Mobile responsive
- Smooth transitions and animations
- Error state styling
- Success state styling

### Admin Panel Link

Form page includes "Admin Panel" link which directs to admin configuration page for WhatsApp settings.

### Deployment

For Render deployment:
1. Frontend builds to `build` folder
2. Set publish directory to `frontend/my-app/build`
3. Build command: `npm install && npm run build`

### Troubleshooting

**API Connection Issues:**
- Verify backend is running on `http://localhost:8000`
- Check CORS settings in Django
- Verify `REACT_APP_API_URL` environment variable

**Form Not Submitting:**
- Check browser console for errors
- Verify API endpoint is correct
- Ensure all required fields are filled

**Styling Issues:**
- Clear browser cache
- Hard refresh (Ctrl+Shift+R or Cmd+Shift+R)
- Verify CSS files are loaded

---

Created as part of the Django + React Assessment
