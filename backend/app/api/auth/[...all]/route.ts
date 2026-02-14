// This is the Better Auth API route for Next.js App Router
// Since we're using FastAPI on the backend, we need to properly integrate Better Auth

// For FastAPI backend, Better Auth would need to be integrated differently
// We would create API endpoints that mirror Better Auth's functionality
import { auth } from "../../../../auth";

export async function GET(request: Request, { params }: { params: { all: string[] } }) {
  const { all } = params;
  const path = all.join("/");
  return auth.handler({
    request,
    path,
  });
}

export async function POST(request: Request, { params }: { params: { all: string[] } }) {
  const { all } = params;
  const path = all.join("/");
  return auth.handler({
    request,
    path,
  });
}