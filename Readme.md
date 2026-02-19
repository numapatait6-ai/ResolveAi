
# Support Ticket System

A full-stack support ticket system with LLM-powered category and priority suggestions. 


### Prerequisites
- Docker and Docker Compose installed
- An OpenAI API key (for the AI suggestions feature)

### Setup Instructions

1. **Clone and navigate to the project**
```bash
cd support-ticket-system
Set your OpenAI API key

Create a .env file in the root directory:

LLM_API_KEY=your-openai-api-key-here

Run with Docker Compose


docker-compose up --build

Access the application

Frontend: http://localhost:3000

Backend API: http://localhost:8000/api

The app should now be fully functional! The first build might take a few minutes.

🤖 LLM Integration
Why I chose OpenAI GPT-3.5-turbo
I chose OpenAI's GPT-3.5-turbo for several reasons:

Easy to use - Great documentation and simple API

Cost-effective - Very cheap for simple classification tasks

Reliable - Good uptime and consistent responses

Fast - Usually responds within 1-2 seconds

How it works
User starts typing a description in the ticket form

When description is long enough (10+ chars), frontend calls /api/tickets/classify/

Backend sends this prompt to OpenAI:

Given this support ticket description, suggest a category and priority.
Description: "[user description]"
Categories: billing, technical, account, general
Priorities: low, medium, high, critical
Return JSON: {"category": "...", "priority": "..."}
The category and priority dropdowns are pre-filled with AI suggestions

User can accept or override these suggestions

Error Handling
The system handles LLM failures gracefully:

If API key is missing → uses defaults

If API times out → uses defaults

If response is malformed → uses defaults

If network error occurs → uses defaults

The ticket submission always works, even without AI suggestions.

🏗️ Design Decisions
Backend (Django)
Database-level aggregation - The stats endpoint uses Django's ORM annotate() and values() to do counting in the database, not in Python loops. This is more efficient for larger datasets.

Model constraints - All choices are enforced at the database level using Django's choices parameter. This ensures data integrity.

REST Framework - Used Django REST Framework because it makes building APIs really fast and handles serialization/validation well.

Indexes - Added database indexes on fields that are frequently filtered (category, priority, status, created_at) for better performance.

Frontend (React)
Functional components with hooks - Used modern React patterns with useState and useEffect because they're cleaner and easier to understand.

Component separation - Split into three main components (TicketForm, TicketList, StatsDashboard) to keep code organized.

Loading states - Added loading indicators for all async operations so users know what's happening.

Error handling - Show user-friendly error messages when things go wrong.

Refresh mechanism - Used a refreshTrigger pattern to update lists and stats when new tickets are added.

Docker
Multi-stage builds - Frontend uses multi-stage building for smaller images.

Health checks - Database has health checks to ensure backend waits for it.

Environment variables - All configuration (including API key) is passed via environment variables.

Volume mounts - For development, code is mounted so changes reflect immediately.

📁 Project Structure
text
support-ticket-system/
├── backend/                 # Django backend
│   ├── tickets/            # Main app
│   │   ├── models.py       # Database models
│   │   ├── views.py        # API endpoints
│   │   ├── serializers.py  # Data serializers
│   │   └── urls.py         # App URLs
│   ├── ticket_system/      # Project config
│   ├── manage.py
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/                # React frontend
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── App.js
│   │   └── index.js
│   ├── public/
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
└── README.md
🧪 Testing the App
Create a ticket - Fill out the form and submit

Test AI suggestions - Type a description and watch the dropdowns update

Filter tickets - Use the filter controls above the ticket list

Update status - Click a ticket to expand it and change its status

Check stats - Watch the dashboard update when you add tickets

⚠️ Notes
The app runs in development mode with debug settings

CORS is configured to allow all origins (only for development)

No authentication is implemented (as per requirements)

The OpenAI API key must be valid for AI suggestions to work

🎓 What I Learned
Database aggregation is important - I initially tried to calculate stats in Python but learned that's inefficient

Error handling matters - LLM APIs can fail, so graceful degradation is crucial

User experience - Loading states and clear feedback make the app feel professional

Docker orchestration - Getting all services to work together took some trial and error

📝 License
This project was created for a technical assessment. Feel free to use it as a learning resource.

