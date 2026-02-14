import { toNextJsHandler } from "better-auth/next-js";
import { getDb } from "@/lib/db";
import { drizzleAdapter } from "better-auth/adapters/drizzle";
import { betterAuth } from "better-auth";
import * as schema from "@/lib/schema";

// Initialize auth with database connection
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
  emailAndPassword: {
    enabled: true,
    requireEmailVerification: false,
    passwordRequirements: {
      minLength: 6,
      requireSpecialChar: false,
      requireNumbers: false,
      requireUppercase: false,
      requireLowercase: false,
    },
  },
  session: {
    expiresIn: 7 * 24 * 60 * 60, // 7 days for session cookies
    rememberMe: true,
    updateAge: 24 * 60 * 60,
  },
  // Enable JWT for backend API authentication
  advanced: {
    generateId: () => crypto.randomUUID(),
    useSecureCookies: process.env.NODE_ENV === "production",
  },
  socialProviders: {
    // Add social providers if needed
  }
});

export const { GET, POST } = toNextJsHandler(auth);