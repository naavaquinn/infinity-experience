import { cookies } from "next/headers";
import { NextRequest, NextResponse } from "next/server";

const API_URL = process.env.API_INTERNAL_URL || "http://127.0.0.1:8000";

type RouteContext = {
  params: Promise<{ segments: string[] }>;
};

async function proxyRequest(
  request: NextRequest,
  context: RouteContext,
  method: "PATCH" | "POST" | "DELETE"
) {
  const token = (await cookies()).get("infinity_access_token")?.value;

  if (!token) {
    return NextResponse.json({ detail: "Not authenticated" }, { status: 401 });
  }

  const { segments } = await context.params;
  const path = segments.map(encodeURIComponent).join("/");
  const body = method === "DELETE" ? undefined : await request.text();

  try {
    const response = await fetch(
      `${API_URL}/api/v1/management/experiences/${path}`,
      {
        method,
        headers: {
          Authorization: `Bearer ${token}`,
          ...(body ? { "Content-Type": "application/json" } : {}),
        },
        body,
        cache: "no-store",
      }
    );

    const data = await response.text();

    return new NextResponse(data || null, {
      status: response.status,
      headers: {
        "Content-Type":
          response.headers.get("content-type") || "application/json",
      },
    });
  } catch {
    return NextResponse.json(
      { detail: "Unable to connect to the API" },
      { status: 503 }
    );
  }
}

export async function PATCH(request: NextRequest, context: RouteContext) {
  return proxyRequest(request, context, "PATCH");
}

export async function POST(request: NextRequest, context: RouteContext) {
  return proxyRequest(request, context, "POST");
}

export async function DELETE(request: NextRequest, context: RouteContext) {
  return proxyRequest(request, context, "DELETE");
}
