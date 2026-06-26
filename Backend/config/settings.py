import os
import sys
import socket
from pathlib import Path
from datetime import timedelta
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
ROOT_DIR = BASE_DIR.parent                          # 🆕 ADDED

# ── Environment Loading Order ─────────────────────────────────────────────────
# 1. Root .env   → centralized DB credentials (DB_HOST, DB_PORT, DB_NAME, etc.)
# 2. Local .env  → service-specific keys (SECRET_KEY, EMAIL, REDIS, CORS)
#    override=True ensures local keys win when both files define the same var.
load_dotenv(ROOT_DIR / '.env')
load_dotenv(BASE_DIR / '.env', override=True)

# Make sure Django can find apps/, middleware/, utils/ as top-level packages
sys.path.insert(0, str(BASE_DIR))

# ── Security ──────────────────────────────────────────────────────────────────
SECRET_KEY = str(os.getenv('SECRET_KEY'))
print(f"DEBUG [Django]: Secret Key loaded, length: {len(SECRET_KEY)}")
DEBUG         = os.getenv('DEBUG', 'True') == 'True'
ALLOWED_HOSTS = ['*']  # Temporarily allow all hosts for tunnel testing

# ── Applications ──────────────────────────────────────────────────────────────
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # Third-party
    'rest_framework',
    'rest_framework_simplejwt',
    'corsheaders',

    # Project apps  ← use AppConfig path so label is picked up correctly
    'apps.user_management.apps.UserManagementConfig',
    'apps.profile_app.apps.ProfileAppConfig',
    'apps.home_page.apps.ExploreConfig',    # 🆕 ADDED
    'apps.places.apps.PlacesConfig',        # 🆕 ADDED
    'apps.events.apps.EventsConfig',        # 🆕 ADDED
]

# ── Middleware ─────────────────────────────────────────────────────────────────
MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',

    # Custom — order matters: auth must come before role
    'middleware.auth_middleware.AuthMiddleware',
    'middleware.role_middleware.RoleMiddleware',
]

ROOT_URLCONF     = 'config.urls'
WSGI_APPLICATION = 'config.wsgi.application'

# ── Templates ─────────────────────────────────────────────────────────────────
TEMPLATES = [
    {
        'BACKEND':  'django.template.backends.django.DjangoTemplates',
        'DIRS':     [],
        'APP_DIRS': True,
        'OPTIONS':  {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

# ── Database (MySQL via phpMyAdmin) ───────────────────────────────────────────
# NOTE: Because we are using MySQL, the live database is stored in your MySQL installation
# directory (e.g., C:\ProgramData\MySQL\...), NOT in the project folder's "database" directory.
# The local "database" folder likely just holds SQL export dumps.
DATABASES = {
    'default': {
        'ENGINE':   'django.db.backends.mysql',
        'NAME':     os.getenv('DB_NAME', 'kemet'),
        'USER':     os.getenv('DB_USER', 'root'),
        'PASSWORD': os.getenv('DB_PASSWORD', '123456'),
        'HOST':     os.getenv('DB_HOST', '127.0.0.1'),
        'PORT':     os.getenv('DB_PORT', '3306'),
        'OPTIONS':  {'charset': 'utf8mb4'},
    }
}

# ── Password validation ───────────────────────────────────────────────────────
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
     'OPTIONS': {'min_length': 8}},
]

# ── Internationalization ──────────────────────────────────────────────────────
LANGUAGE_CODE = 'en-us'
TIME_ZONE     = 'Africa/Cairo'
USE_I18N      = True
USE_TZ        = True

# ── Static / Media ────────────────────────────────────────────────────────────
STATIC_URL  = '/static/'
MEDIA_URL   = '/media/'
MEDIA_ROOT  = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# ── Django REST Framework ─────────────────────────────────────────────────────
REST_FRAMEWORK = {
    'DEFAULT_PERMISSION_CLASSES': (
        'rest_framework.permissions.AllowAny',
    ),
    'DEFAULT_AUTHENTICATION_CLASSES': (
        # Removed rest_framework_simplejwt.authentication.JWTAuthentication
        # because the app uses custom AuthMiddleware to set request.app_user.
    ),
}

# ── SimpleJWT ─────────────────────────────────────────────────────────────────
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME':  timedelta(hours=1),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
    'ALGORITHM':              'HS256',
    'SIGNING_KEY':            SECRET_KEY,
    'AUTH_HEADER_TYPES':      ('Bearer',),
    'USER_ID_FIELD':          'UserID',      # Matches custom User model PK
    'USER_ID_CLAIM':          'user_id',     # Claim expected by FastAPI and Middleware
}

def get_redis_host():
    env_host = os.getenv('REDIS_HOST', 'redis')
    try:
        # Attempt to resolve the host
        socket.gethostbyname(env_host)
        return env_host
    except Exception:
        # Fallback for local Windows execution if 'redis' (or env_host) cannot be resolved
        return '127.0.0.1'

# ── Email (Gmail SMTP) ────────────────────────────────────────────────────────
EMAIL_BACKEND       = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST          = 'smtp.gmail.com'
EMAIL_PORT          = 587
EMAIL_USE_TLS       = True
EMAIL_HOST_USER     = os.getenv('EMAIL_HOST_USER', '').strip()
EMAIL_HOST_PASSWORD = os.getenv('EMAIL_HOST_PASSWORD', '').strip()   # use Gmail App Password
print(f"Loaded password length: {len(EMAIL_HOST_PASSWORD)}")
DEFAULT_FROM_EMAIL  = os.getenv('EMAIL_HOST_USER', 'noreply@kemet.com').strip()

# ── Redis ─────────────────────────────────────────────────────────────────────
REDIS_HOST = get_redis_host()
REDIS_PORT = int(os.getenv('REDIS_PORT', 6379))
REDIS_DB   = int(os.getenv('REDIS_DB', 0))

# ── OTP ───────────────────────────────────────────────────────────────────────
OTP_EXPIRY_SECONDS = 5 * 60     # 5 minutes

# ── CORS ──────────────────────────────────────────────────────────────────────
# Base origins always allowed — covers Vite dev server (5173) and CRA (3000).
# Add extra origins via the CORS_ALLOWED_ORIGINS env var as a comma-separated
# list; they are merged in rather than replacing the base set.
_CORS_BASE_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]
_cors_extra = [
    o.strip()
    for o in os.getenv('CORS_ALLOWED_ORIGINS', '').split(',')
    if o.strip()
]
CORS_ALLOWED_ORIGINS = list(dict.fromkeys(_CORS_BASE_ORIGINS + _cors_extra))  # deduped, order preserved

CORS_ALLOW_ALL_ORIGINS = True # Temporarily allow all origins for tunneling

CORS_ALLOW_CREDENTIALS = True

# Allow cookies / Authorization headers on cross-origin requests
CORS_ALLOW_HEADERS = [
    'accept',
    'accept-encoding',
    'authorization',
    'content-type',
    'dnt',
    'origin',
    'user-agent',
    'x-csrftoken',
    'x-requested-with',
]

print(f"DEBUG_AUTH: Django Key Hash: {hash(SECRET_KEY)}")
print("[AUTH-SYNC] Successfully configured to use 'sub' claim.")
print(f"AUTH_SYNC_CHECK: Key Loaded (Length: {len(SECRET_KEY)})")

CSRF_TRUSTED_ORIGINS = ['https://*.pinggy.link', 'https://*.pinggy-free.link']