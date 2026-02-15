# Video and YT Automation Frontend

Next.js App Router UI for driving the Video and YT Automation pipeline. It lets a user:

1. Enter a topic and kick off backend generation.
2. Preview the rendered video + thumbnail.
3. Review AI-proposed SEO metadata (title, description, keywords).
4. Upload the finished asset directly to YouTube using stored OAuth credentials.

## Requirements

- Node.js 18+
- npm (or yarn/pnpm/bun)
- Astronova backend running locally (defaults to `http://localhost:8000`)

## Setup

```bash
cd frontend
npm install
```

Create `.env.local`:

```
NEXT_PUBLIC_BACKEND_URL=http://localhost:8000
```

## Development

```bash
npm run dev
```

Visit http://localhost:3000 to use the UI.

## Usage Flow

1. Type a topic in the **Generate** panel and click *Generate*.
2. Wait for processing (script → audio → video). The preview panel shows the thumbnail + video when done.
3. SEO metadata fields auto-fill; edit them if desired.
4. Submit the YouTube form to trigger `/upload` on the backend.

Status banners surface upload success/errors, and the UI gracefully handles missing thumbnails or backend failures.

## Build

```bash
npm run build
npm run start
```

Deploy like any standard Next.js site (Vercel, Netlify, custom hosting). Ensure `NEXT_PUBLIC_BACKEND_URL` points to the live backend.
