# Event Ticket Booking System

A full-stack web application developed using Django REST Framework and React. Customers can browse events, book tickets, and manage their bookings. Administrators can manage events and ticket availability.

## Live Demo

- **Frontend:** https://event-ticket-booking-frontend-548k.onrender.com
- **Backend API:** https://event-ticket-booking-system-xxu5.onrender.com

You can register as a customer and explore event browsing, ticket booking, booking history, and cancellation.

Administrators can log in to manage events, update event details, and manage ticket availability.

## GitHub Repository

https://github.com/MounikaBV-GIT/event-ticket-booking-system
## Features
### Customer
- User registration and login
- JWT-based authentication
- Browse and view available events
- Search and filter events by category
- Book event tickets
- View booking history
- Cancel confirmed bookings

### Admin
- Admin login and role-based access
- Create, view, update, and delete events
- Manage event details and ticket availability
- Add seats to existing events

## Tech Stack

**Backend**
- Python
- Django
- Django REST Framework
- Simple JWT
- SQLite

**Frontend**
- React
- JavaScript
- Vite
- Tailwind CSS

**Tools**
- Git and GitHub
- VS Code
- Postman

## Admin Demo Credentials

You can use the following demo account to explore the admin functionality:

- **Login URL:** `/login`
- **Email:** admin@gmail.com
- **Password:** 123

*Note: Replace these placeholders with a working demo account before publishing. Do not use personal or production credentials.*

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/MounikaBV-GIT/event-ticket-booking-system.git
cd event-ticket-booking-system
```

### 2. Backend Setup

```bash
python -m venv venv
venv\Scripts\activate
pip install -r backend/requirements.txt
cd backend
python manage.py migrate
python manage.py runserver
```

### 3. Frontend Setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

## Authentication

The application uses JWT authentication to secure protected API endpoints and manage user access.

## Learning Outcomes

- Building REST APIs using Django REST Framework
- Integrating React with a Django backend
- Implementing JWT authentication
- Managing user roles and permissions
- Implementing event booking and cancellation workflows
- Writing automated backend tests

## Author

**Mounika BV**

GitHub: https://github.com/MounikaBV-GIT
