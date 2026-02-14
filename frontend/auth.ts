import { betterAuth } from "better-auth";

// Default export for CLI compatibility
// Actual auth with DB will be initialized in the API route
export default betterAuth({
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
    expiresIn: 7 * 24 * 60 * 60,
    rememberMe: true,
    updateAge: 24 * 60 * 60,
  },
  socialProviders: {
    // Add social providers if needed
  }
});