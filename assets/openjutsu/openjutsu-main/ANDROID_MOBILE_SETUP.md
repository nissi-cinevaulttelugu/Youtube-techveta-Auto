# Android mobile access (website, not APK)

Openjutsu is a Next.js web interface for ComfyUI. This update improves the touch/mobile layout and adds network-listening scripts so the site can be opened from Android Chrome. It does **not** turn the AI models into Android-native models. Video generation still needs a separate computer/cloud server with a supported NVIDIA GPU, ComfyUI, the required custom nodes, workflows and model files.

## Recommended architecture

- **Android phone:** Chrome browser; upload videos/photos, configure edits, watch job progress and download results.
- **Remote server:** runs this Next.js app and the ComfyUI + comfy-api-proxy services.
- Keep ComfyUI and the proxy private on the server/network. Expose only the website through HTTPS and authentication.

## Server setup

1. Install Node.js 22.6+ and the original Openjutsu requirements on a supported server. Install and configure ComfyUI, the custom nodes, workflows and model files as described in `README.md`. A GPU server is required for generation.
2. Copy `.env.example` to `.env.local`. For a same-server ComfyUI proxy, keep `COMFY_BASE_URL=http://127.0.0.1:8189`. Set `COMFYUI_URL=http://127.0.0.1:8188` if you want the model/LoRA pickers to read the local ComfyUI model lists.
3. Set `OPENJUTSU_PASSWORD` to a unique password of at least 12 characters. Do not commit `.env.local`, publish the password, or put API keys in `NEXT_PUBLIC_` variables.
4. Install dependencies and build: `npm ci` then `npm run build`.
5. Start the app on the server network interface: `npm run start:mobile`. The password guard refuses password-free access from non-loopback interfaces. Use an HTTPS reverse proxy (for example, Caddy or Nginx with TLS) in front of the app. Preserve the public Host and scheme headers.
6. On Android, open the HTTPS website address in Chrome and sign in when prompted. You can use **Add to Home screen** in Chrome for a home-screen shortcut; this remains a website, not an APK.

For development on a trusted private network only, `npm run dev:mobile` listens on all interfaces. Do not expose the development server to the public internet.

## What this conversion does and does not do

- Adds mobile viewport metadata and touch-friendly controls/spacing.
- Keeps the existing desktop layout and original Openjutsu editing features.
- Adds `dev:mobile` and `start:mobile` scripts; original loopback-only scripts remain available.
- Does **not** make ComfyUI, MiniMax H3, SAM or the other AI models run on Android hardware.
- Does **not** remove the NVIDIA GPU, VRAM, storage, model, custom-node or workflow requirements.
- Does **not** include or configure a free cloud GPU. Hosting and GPU availability depend on the server provider.

## Troubleshooting

- If the page opens but model generation fails, check that ComfyUI and the proxy are running and that `COMFY_BASE_URL` points to the proxy from the Next.js server.
- If the model pickers are plain text fields, check `COMFYUI_URL` and server-side connectivity to ComfyUI.
- If uploads fail, check reverse-proxy request-size limits and timeouts. Openjutsu accepts large video uploads; the reverse proxy must allow the intended upload size.
- If the browser cannot connect, verify HTTPS, DNS/firewall rules, and that the reverse proxy forwards requests to the app. Do not expose ComfyUI port 8188 or proxy port 8189 directly to the internet.
