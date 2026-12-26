/**
 * Yepzhi Reels Studio — Cloudflare Worker Static Assets Router
 * Mounted at https://yepzhi.com/reels
 */

const BASE_PATH = "/reels";

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    let path = url.pathname;

    // Canonical trailing slash for subpath relative assets
    if (path === BASE_PATH) {
      url.pathname = `${BASE_PATH}/`;
      return Response.redirect(url.toString(), 301);
    }

    // Health endpoint
    if (path === `${BASE_PATH}/api/health`) {
      return new Response(
        JSON.stringify({
          ok: true,
          service: "yepzhi-reels",
          processor: "minipc-yzai",
          model: "qwen",
          tools: ["hyperframes", "ffmpeg", "whisper", "edge-tts"]
        }),
        {
          status: 200,
          headers: {
            "Content-Type": "application/json; charset=utf-8",
            "Cache-Control": "no-store"
          }
        }
      );
    }

    // Strip /reels prefix so env.ASSETS serves ./public/*
    if (path.startsWith(`${BASE_PATH}/`)) {
      path = path.slice(BASE_PATH.length);
    }

    // Serve "/" cleanly (avoid Cloudflare Assets 307 redirect from /index.html -> /)
    if (path === "/index.html" || path === "") {
      path = "/";
    }

    const assetUrl = new URL(request.url);
    assetUrl.pathname = path;
    const assetRequest = new Request(assetUrl.toString(), request);

    const response = await env.ASSETS.fetch(assetRequest);
    if (response.status === 404 && !path.includes(".")) {
      assetUrl.pathname = "/";
      return env.ASSETS.fetch(new Request(assetUrl.toString(), request));
    }

    return response;
  }
};
