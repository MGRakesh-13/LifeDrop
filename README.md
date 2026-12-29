# LifeDrop for Vercel

[Deploy this branch on Vercel](https://vercel.com/new/clone?repository-url=https%3A%2F%2Fgithub.com%2FMGRakesh-13%2FLifeDrop%2Ftree%2Fvercel-lifedrop)

Use the Flask preset and repository root. No variables are needed for the academic demonstration. After deployment confirm the dashboard loads, submit a fictional request and use its ID to track it in the same tab. No real donors, patients, emergencies, or clinical data.

The default mode runs the Flask routes and SQLite database inside a browser worker using Pyodide 0.28.3 from jsDelivr. The browser needs WebAssembly and session storage. The first load downloads the Python runtime. Each tab has its own demo database that resets on close. The local demo login grants no server access. The packaged demo.zip includes the Python app, schema, Flask, Werkzeug, Blinker and ItsDangerous with their licenses. These assets were built from the LifeDrop academic prototype at 296c941.

For shared records, follow [DEPLOY.md](DEPLOY.md) and redeploy with **all three** Vercel environment variables. This enables the server API and private Blob snapshot instead of tab storage. No tab data is migrated. This mode still needs a live integration test. It is for small demos using fictional data only.
