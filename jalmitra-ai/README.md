# JalMitra AI

## Deploy: Render backend + Vercel frontend

Use the `jalmitra-ai` folder as the project root in the GitHub repository.

### Render Web Service

- Root directory: `jalmitra-ai/backend` (or `backend` if this folder is the repository root)
- Build command:

  ```bash
  pip install -r requirements.txt && python ml/generate_dataset.py && python ml/train_rainfall_model.py && python ml/train_irrigation_model.py
  ```

- Start command:

  ```bash
  python -m uvicorn app.main:app --host 0.0.0.0 --port $PORT
  ```

- Set `CORS_ORIGINS` to the deployed Vercel origin, for example
  `https://jalmitra-ai.vercel.app`.
- Set `PYTHON_VERSION` to `3.12.8`.

### Vercel

- Root directory: `jalmitra-ai/frontend` (or `frontend` if this folder is the repository root)
- Framework preset: Vite
- Build command: `npm run build`
- Output directory: `dist`
- Set `VITE_API_URL` to the Render service origin, for example
  `https://jalmitra-api.onrender.com` (the frontend adds `/api` automatically).

After deploying, check `/api/health` on Render and open the Vercel URL.

The current prototype stores data and uploads on the service filesystem. Free
hosting may not preserve those files between restarts or redeployments. Use a
persistent database and object storage before storing real farmer data.
