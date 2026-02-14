---
name: better-auth-nextjs
description: This skill should be used when users need to implement Better Auth in Next.js applications with proper database configuration, API routes, and security best practices.
---

# Better Auth Next.js Implementation

Create a complete Better Auth implementation for Next.js applications with proper database configuration, API routes, and security best practices.

## When to Use This Skill

Use this skill when users need to:
- Set up Better Auth in a new Next.js project
- Add authentication to an existing Next.js app
- Configure database integration with PostgreSQL/MySQL
- Implement secure API routes for auth
- Set up environment configuration properly

## Required Clarifications

1. **Project Type**: Is this a new Next.js project or existing?
   - New project setup
   - Adding to existing project

2. **Router**: Which Next.js router are you using?
   - App Router (recommended)
   - Pages Router

3. **Database**: What database are you using?
   - PostgreSQL
   - MySQL
   - SQLite
   - Neon (serverless)
   - Other (specify)

4. **Features**: Which authentication features do you need?
   - Email/password only
   - Social logins (Google, GitHub, etc.)
   - Both email/password and social logins

5. **Hosting**: Where will this be deployed?
   - Vercel (recommended)
   - Other hosting platform

## Before Implementation

Gather context to ensure successful implementation:

| Source | Gather |
|--------|--------|
| **Codebase** | Next.js version, existing auth setup, project structure |
| **Conversation** | User's specific requirements, constraints, preferences |
| **Skill References** | Better Auth patterns from `references/` |
| **User Guidelines** | Project-specific conventions, team standards |

## Implementation Steps

### Step 1: Install Dependencies

```bash
npm install better-auth @better-auth/next-js
```

For PostgreSQL/Neon:
```bash
npm install drizzle-orm @neondatabase/serverless better-auth/adapters/drizzle
```

For MySQL:
```bash
npm install drizzle-orm better-auth/adapters/drizzle
```

For SQLite:
```bash
npm install drizzle-orm better-auth/adapters/drizzle
```

### Step 2: Create Environment Variables

Create `.env.local`:
```env
# Database Configuration
DATABASE_URL="your_database_connection_string_here"

# Better Auth Configuration
BETTER_AUTH_SECRET="generate_a_secure_random_string_here"
NEXT_PUBLIC_APP_URL="http://localhost:3000"
```

Generate a secure secret:
```bash
node -e "console.log(require('crypto').randomBytes(32).toString('hex'))"
```

### Step 3: Create Database Schema (Drizzle)

Create `lib/schema.ts`:
```typescript
import { pgTable, serial, text, timestamp, boolean, index } from "drizzle-orm/pg-core";

// Users table
export const users = pgTable("users", {
  id: text("id").primaryKey(),
  name: text("name").notNull(),
  email: text("email").notNull().unique(),
  emailVerified: boolean("emailVerified").default(false),
  image: text("image"),
  password: text("password"),
  createdAt: timestamp("created_at").defaultNow().notNull(),
  updatedAt: timestamp("updated_at").defaultNow().notNull(),
}, (table) => ({
  emailIdx: index("email_idx").on(table.email),
}));

// Accounts table
export const accounts = pgTable("accounts", {
  id: text("id").primaryKey(),
  userId: text("user_id").notNull(),
  providerId: text("provider_id").notNull(),
  providerAccountId: text("provider_account_id").notNull(),
  accessToken: text("access_token"),
  refreshToken: text("refresh_token"),
  idToken: text("id_token"),
  expiresAt: timestamp("expires_at"),
  password: text("password"),
  createdAt: timestamp("created_at").defaultNow().notNull(),
  updatedAt: timestamp("updated_at").defaultNow().notNull(),
});

// Sessions table
export const sessions = pgTable("sessions", {
  id: text("id").primaryKey(),
  userId: text("user_id").notNull(),
  token: text("token").notNull().unique(),
  expiresAt: timestamp("expires_at").notNull(),
  ipAddress: text("ip_address"),
  userAgent: text("user_agent"),
  createdAt: timestamp("created_at").defaultNow().notNull(),
  updatedAt: timestamp("updated_at").defaultNow().notNull(),
});

// Verification table
export const verification = pgTable("verification", {
  id: text("id").primaryKey(),
  identifier: text("identifier").notNull(),
  value: text("value").notNull(),
  expiresAt: timestamp("expires_at").notNull(),
  createdAt: timestamp("created_at").defaultNow().notNull(),
  updatedAt: timestamp("updated_at").defaultNow().notNull(),
});
```

### Step 4: Create Database Connection

Create `lib/db.ts`:
```typescript
import { neon } from '@neondatabase/serverless';
import { drizzle } from 'drizzle-orm/neon-http';
import * as schema from './schema';

const connectionString = process.env.DATABASE_URL;
if (!connectionString) {
  throw new Error('DATABASE_URL is not set in environment variables');
}

const sql = neon(connectionString);
export const db = drizzle(sql, { schema });
```

### Step 5: Create Auth Configuration

Create `lib/auth.ts`:
```typescript
import { betterAuth } from "better-auth";
import { drizzleAdapter } from "better-auth/adapters/drizzle";
import { db } from "./db";

export const auth = betterAuth({
  database: drizzleAdapter(db, {
    provider: "pg", // Change to "mysql" or "sqlite" as needed
  }),
  secret: process.env.BETTER_AUTH_SECRET || "fallback_secret_for_dev",
  baseURL: process.env.NEXT_PUBLIC_APP_URL || "http://localhost:3000",
  trustHost: true,
  emailAndPassword: {
    enabled: true,
    requireEmailVerification: false,
    passwordRequirements: {
      minLength: 8,
      requireSpecialChar: true,
    },
  },
  socialProviders: {
    // Add social providers as needed
    // google: {
    //   clientId: process.env.GOOGLE_CLIENT_ID!,
    //   clientSecret: process.env.GOOGLE_CLIENT_SECRET!,
    // },
    // github: {
    //   clientId: process.env.GITHUB_CLIENT_ID!,
    //   clientSecret: process.env.GITHUB_CLIENT_SECRET!,
    // },
  },
  session: {
    expiresIn: 7 * 24 * 60 * 60, // 7 days
    rememberMe: true,
    updateAge: 24 * 60 * 60, // 24 hours
  },
});
```

### Step 6: Create API Route (App Router)

Create `app/api/auth/[...betterauth]/route.ts`:
```typescript
import { auth } from "@/lib/auth";
import { toNextJsHandler } from "better-auth/next-js";

export const { GET, POST } = toNextJsHandler(auth);
```

### Step 7: Protect Routes (Server Components)

For server components, protect routes:
```typescript
import { auth } from "@/lib/auth";
import { headers } from "next/headers";
import { redirect } from "next/navigation";

export default async function ProtectedPage() {
  const session = await auth.api.getSession({
    headers: await headers(),
  });

  if (!session) {
    redirect("/sign-in");
  }

  return (
    <div>
      <h1>Welcome {session.user.name}</h1>
      {/* Protected content */}
    </div>
  );
}
```

### Step 8: Protect Routes (Client Components)

For client components:
```typescript
"use client";

import { authClient } from "@/lib/auth"; // Need to export client instance
import { redirect } from "next/navigation";

export default function ProtectedComponent() {
  const { data: session, isLoading, error } = authClient.useSession();

  if (isLoading) return <div>Loading...</div>;
  if (!session) return redirect("/sign-in");

  return (
    <div>
      <h1>Welcome {session.user.name}</h1>
      {/* Protected content */}
    </div>
  );
}
```

### Step 9: Add Client Instance

Update `lib/auth.ts` to also export client:
```typescript
import { betterAuth } from "better-auth";
import { drizzleAdapter } from "better-auth/adapters/drizzle";
import { db } from "./db";

export const auth = betterAuth({
  // ... previous config
});

// Export client for client-side usage
export const authClient = auth;
```

### Step 10: Run Database Migrations

Run the Better Auth CLI to create tables:
```bash
npx @better-auth/cli migrate
```

## Security Best Practices

- Store `BETTER_AUTH_SECRET` in environment variables
- Use HTTPS in production
- Validate all user inputs
- Implement rate limiting for auth endpoints
- Regularly rotate secrets

## Common Issues and Solutions

1. **Database connection issues**: Ensure DATABASE_URL is correctly set
2. **Migration failures**: Check database permissions and connectivity
3. **Environment variables**: Ensure they're available in both client and server contexts
4. **Route protection**: Use server components when possible for initial auth checks

## Testing

After setup, test the following:
- User registration flow
- Login/logout functionality
- Protected route access
- Session persistence
- Social login (if configured)