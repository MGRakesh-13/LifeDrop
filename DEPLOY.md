# Optional shared storage on Vercel

This standalone package is for an academic demo using fictional records only. Never enter real donor, patient, or clinical information. It is separate from the original local checkout. The server serves both Flask and the frontend.

1. Create a Vercel project with the Flask preset. Use this folder as the project root. Link the existing project with the Vercel CLI using `vercel link` if deploying from a terminal.
2. Connect a dedicated **private** Vercel Blob store to production. Confirm Vercel injects BLOB_READ_WRITE_TOKEN. Do not share the store with other projects or untrusted previews.
3. Create two distinct sensitive production environment variables in Vercel. Generate each independently with a password manager using at least 32 random characters. LIFEDROP_SECRET signs sessions. LIFEDROP_ADMIN_PASSWORD is the password for the admin username. Save the password privately. Never add a Vercel deployment token to this app.
4. From this directory run `vercel deploy --prod` with an authenticated Vercel CLI. Verify the homepage, /api/summary, a fictional request tracked in a second browser, and administrator sign-in. Check the deployment logs if any requests fail.
5. Rotate both secrets and redeploy to invalidate existing admin sessions when changing administrator access.

The app uses a small SQLite snapshot in private Blob storage. It loads the snapshot for each API request and conditionally writes the whole file when data changes. Refresh after a write conflict. The live feed uses EventSource reconnections. Storage traffic scales with database size and visitor count. This design is only for small demos. For production use, migrate to a managed transactional database and complete security, privacy and clinical review.

Local checks exercised a simulated Blob backend. The Vercel build and live Blob integration require verification with an authorized Vercel account.
