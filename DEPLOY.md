# Shared storage on Vercel

1. Import this branch using the link in README.md. Set LIFEDROP_ADMIN_PASSWORD as a sensitive production environment variable. Generate it with a password manager, keep it private and use at least 16 characters. The username is admin.
2. Create a dedicated private Vercel Blob store in the project's Storage tab. Connect the store to Production with the default BLOB_READ_WRITE_TOKEN binding. Keep untrusted previews disconnected. Never give this app a Vercel account token.
3. Redeploy production from the Deployments tab. The server derives a stable session key from the private store credential unless LIFEDROP_SECRET is supplied. To invalidate all existing sessions when changing the password, set a new independent LIFEDROP_SECRET of at least 32 random characters and redeploy.
4. Confirm /api/summary returns JSON. Submit a fictional request, open the site from another browser, and track its ID. Sign in as admin, advance the status, and confirm the other browser sees the change. Repeat after redeployment.

The app creates a shared SQLite snapshot on the first successful write. It reads the private snapshot on API calls and uses conditional writes to avoid overwriting another user's changes. Refresh after a conflict. Storage traffic grows with database size and visitor count. It is suitable only for small academic demos. Use fictional data only. A production service needs a managed transactional database and security, privacy and clinical review.

Tests with simulated storage exercised request creation, admin updates, process restarts, and conflicting writes. The live Vercel build and private storage integration still need verification.
