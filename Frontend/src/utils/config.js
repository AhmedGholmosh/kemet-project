/**
 * config.js — centralised backend URL constants
 *
 * All fetch/axios calls that need to reach a backend server should import
 * from here instead of hardcoding URLs in individual components.
 *
 * In development the Vite dev-server proxy (vite.config.js) can forward
 * relative paths, but absolute URLs are more reliable and work correctly
 * when the app is served from the built `dist/` folder without the proxy.
 *
 * To override these in a specific environment, add a `Frontend/.env` file:
 *   VITE_DJANGO_BASE=http://127.0.0.1:8000
 *   VITE_FASTAPI_BASE=http://127.0.0.1:8001
 *   VITE_JOURNEY_BASE=http://127.0.0.1:8003
 */

/** Main Django REST backend (auth, explore, profile) */
export const DJANGO_BASE =
  import.meta.env.VITE_DJANGO_BASE ?? "http://127.0.0.1:8000";

/** FastAPI AI recommendations backend */
export const FASTAPI_BASE =
  import.meta.env.VITE_FASTAPI_BASE ?? "http://127.0.0.1:8001";

/** Journey-planner Django backend */
export const JOURNEY_BASE =
  import.meta.env.VITE_JOURNEY_BASE ?? "http://127.0.0.1:8003";
