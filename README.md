# InternX - Smart Internship Tracking System

A modern, hackathon-winning web application for tracking internship applications with separate dashboards for students and admins. Enhanced with beautiful UI/UX and interactive navigation for project expos.

## ✨ New Features (Project Expo Edition)

- **Interactive Navigation**: Click sidebar options to show/hide sections instead of scrolling
- **Enhanced UI/UX**:
  - Glassmorphism design with advanced animations
  - Gradient backgrounds and hover effects
  - Smooth transitions and micro-interactions
  - Dark mode toggle with persistence
  - Active link highlighting in sidebar
- **Responsive Design**: Optimized for all screen sizes
- **Professional Animations**: Fade-in, slide-up, and pulse effects

## Features

### Student Features
- User registration with resume upload
- Smart company eligibility based on CGPA and skills
- Application tracking with status updates
- Professional dashboard with analytics
- Interactive charts (Chart.js)

### Admin Features
- Company management
- Application review and status updates
- Comprehensive analytics dashboard
- Real-time insights

## Tech Stack
- **Backend**: Flask (Python)
- **Database**: SQLite
- **Frontend**: HTML, CSS, JavaScript
- **Charts**: Chart.js
- **Styling**: Modern SaaS-style with glassmorphism

## Installation & Setup

1. **Clone or download the project**
   ```
   cd path/to/InternX
   ```

2. **Create virtual environment** (if not already done)
   ```
   python -m venv .venv
   ```

3. **Activate virtual environment**
   - Windows: `.venv\Scripts\activate`
   - macOS/Linux: `source .venv/bin/activate`

4. **Install dependencies**
   ```
   pip install -r requirements.txt
   ```

5. **Run the application**
   ```
   python app.py
   ```

6. **Open in browser**
   - Go to `http://127.0.0.1:5000/`
   - Register as admin or student
   - Start using the application!

## Database Setup
The database (`internx.db`) is automatically created when you run the app for the first time.

## Folder Structure
```
InternX/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── templates/             # HTML templates
│   ├── base.html
│   ├── login.html
│   ├── register.html
│   ├── student_dashboard.html
│   └── admin_dashboard.html
├── static/                # Static files
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   └── script.js
│   └── uploads/           # Resume uploads
└── README.md
```

## Usage

### For Students
1. Register with your details and upload resume
2. View eligible companies based on your CGPA and skills
3. Apply to companies
4. Track application status in your dashboard
5. View analytics and charts

### For Admins
1. Register as admin
2. Add companies with requirements
3. Review student applications
4. Update application statuses
5. View comprehensive analytics

## Security Features
- Password hashing with Werkzeug
- Session-based authentication
- Secure file uploads
- CSRF protection with Flask-WTF

## Advanced Features
- Smart eligibility matching
- Real-time status updates
- Interactive data visualizations
- Responsive design
- Modern UI with animations

## Hackathon Winning Elements
- Clean, modern UI inspired by Superset
- Comprehensive analytics dashboards
- Smart matching algorithms
- Professional code structure
- Scalable architecture

## UI/UX Highlights
- **Glassmorphism Design:** Modern frosted glass effects
- **Gradient Backgrounds:** Dynamic color schemes
- **Micro-animations:** Hover effects, transitions, and loading animations
- **Interactive Navigation:** Section-based navigation with active states
- **Dark Mode:** Complete theme switching with local storage persistence
- **Responsive Layout:** Mobile-friendly design

Enjoy building your career with InternX! 🚀

*Perfect for hackathons and project expos - impress judges with stunning visuals and smooth interactions!*