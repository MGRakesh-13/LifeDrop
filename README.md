# LifeDrop for Vercel

[Import LifeDrop on Vercel](https://vercel.com/new/clone?repository-url=https%3A%2F%2Fgithub.com%2FMGRakesh-13%2FLifeDrop%2Ftree%2Fvercel-lifedrop&env=LIFEDROP_ADMIN_PASSWORD&envDescription=Use%20a%20private%20random%20admin%20password%20of%20at%20least%2016%20characters)

Use this branch as the source. Leave the root directory at the repository root and select Flask. Enter a random administrator password of at least 16 characters. The initial deployment displays a setup page until the store is connected.

In the Vercel project, open **Storage**, create a **private Blob** store, and connect it to Production. Vercel supplies BLOB_READ_WRITE_TOKEN. Redeploy production after connecting it. See [shared storage instructions](DEPLOY.md).

LifeDrop is an academic demonstration for small groups. Use fictional records only. Never submit real health or contact information. No real-world blood availability or emergency services are provided.
