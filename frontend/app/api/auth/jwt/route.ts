import { NextRequest, NextResponse } from 'next/server';
import jwt from 'jsonwebtoken';
import { betterAuth } from "better-auth";
import { getDb } from "@/lib/db";
import { drizzleAdapter } from "better-auth/adapters/drizzle";
import * as schema from "@/lib/schema";

// Initialize auth instance
const db = getDb();
const auth = betterAuth({
  database: drizzleAdapter(db, {
    provider: "pg",
    schema: {
      user: schema.users,
      account: schema.accounts,
      session: schema.sessions,
      verification: schema.verification,
    },
  }),
  secret: process.env.BETTER_AUTH_SECRET || "your-super-secret-jwt-key-here-make-sure-it-is-long-and-random",
  baseURL: process.env.NEXT_PUBLIC_APP_URL || "http://localhost:3000",
  trustHost: true,
});

export async function GET(request: NextRequest) {
  try {
    // Get session from Better Auth
    const session = await auth.api.getSession({
      headers: request.headers,
    });

    if (!session?.user) {
      return NextResponse.json(
        { error: 'Unauthorized' },
        { status: 401 }
      );
    }

    // Generate JWT with user information
    const token = jwt.sign(
      {
        userId: session.user.id,
        email: session.user.email,
        name: session.user.name,
      },
      process.env.BETTER_AUTH_SECRET || "your-super-secret-jwt-key-here-make-sure-it-is-long-and-random",
      {
        expiresIn: '7d', // Match session expiration
        issuer: 'todo-app',
        audience: 'todo-api',
      }
    );

    return NextResponse.json({
      token,
      user: {
        id: session.user.id,
        email: session.user.email,
        name: session.user.name,
      },
    });
  } catch (error) {
    console.error('JWT generation error:', error);
    return NextResponse.json(
      { error: 'Failed to generate token' },
      { status: 500 }
    );
  }
}
