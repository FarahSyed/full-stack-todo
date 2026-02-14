# Frontend - Todo App

Next.js 16 frontend with Better Auth authentication and task management.

## Stack

- **Next.js 16** (App Router)
- **TypeScript**
- **Tailwind CSS**
- **Better Auth** - Authentication with session management
- **Neon PostgreSQL** - Database for auth sessions

## Setup

1. Install dependencies:
```bash
npm install
```

2. Configure environment variables in `.env.local`:
```env
BETTER_AUTH_SECRET=your-secret-key-here
NEXT_PUBLIC_APP_URL=http://localhost:3000
DATABASE_URL=postgresql://...
```

**Important:** `BETTER_AUTH_SECRET` must match the backend's secret.

## Running

```bash
npm run dev
```

App will be available at: http://localhost:3000

## Features

- User registration and login
- Session-based authentication (Better Auth)
- JWT token generation for backend API calls
- Task CRUD operations
- Real-time task status updates
- Responsive design with Tailwind CSS

## Project Structure

```
frontend/
├── app/
│   ├── api/auth/        # Better Auth API routes
│   ├── dashboard/       # Main task dashboard
│   ├── login/           # Login page
│   └── register/        # Registration page
├── components/
│   ├── LoginForm.tsx
│   ├── RegisterForm.tsx
│   ├── TaskList.tsx
│   ├── TaskItem.tsx
│   └── TaskForm.tsx
└── lib/
    ├── auth.ts          # Better Auth client
    ├── api.ts           # Backend API client with JWT
    ├── schema.ts        # Database schema
    └── db.ts            # Database connection
```

## Authentication Flow

1. User logs in via Better Auth (session + cookie)
2. Frontend generates JWT from session (`/api/auth/jwt`)
3. JWT cached for 6 days
4. All backend API calls include JWT in Authorization header
5. Backend verifies JWT and enforces user ownership

## Development Notes

- Use server components by default
- Client components only for interactivity
- All backend API calls go through `/lib/api.ts`
- Tailwind CSS for all styling
