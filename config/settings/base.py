import os
from pathlib import Path

import environ
import firebase_admin
from corsheaders.defaults import default_headers
from firebase_admin import credentials

# General
# ------------------------------------------------------------------------------
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
APPS_DIR = ROOT_DIR / "apps"
SECRET_KEY = "django-insecure-&3s#_f9e*6*f40&7im%$r4_t&#vl2urwp)k$%_+zw(gcd)l7^!"
DEBUG = True
ALLOWED_HOSTS = ["*"]

# CSRF
# ------------------------------------------------------------------------------
CSRF_TRUSTED_ORIGINS = [
    "http://localhost",
    "https://staging-api.gohizligo.com",
    "https://staging-keycloak.gohizligo.com",
    "https://production-api.gohizligo.com",
    "https://production-keycloak.gohizligo.com",
]

# Environment Helpers
# ------------------------------------------------------------------------------
env = environ.Env()
env.read_env(str(ROOT_DIR / ".env"))

# Timezone & Localization
# ------------------------------------------------------------------------------
LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Kolkata"
USE_I18N = True
USE_TZ = True

# Apps
# ------------------------------------------------------------------------------
DJANGO_APPS = [
    "daphne",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
]

THIRD_PARTY_APPS = [
    # rest api
    "rest_framework",
    # Phone Number Field
    "phonenumber_field",
    # For storage files
    "storages",
    # Swagger
    "drf_spectacular",
    # Cron Jobs
    "django_crontab",
    # Firebase
    "fcm_django",
    # Celery Beat
    "django_celery_beat",
]

CUSTOM_APPS = [
    "apps.common",
    "apps.access",
    "apps.inventory",
    "apps.customer",
    "apps.kitchen",
    "apps.order",
    "apps.administration",
    "apps.mobile_api",
    "apps.tealivery",
    "apps.uengage",
    "apps.notification",
    "apps.reward",
]

INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + CUSTOM_APPS

# Middlewares
# ------------------------------------------------------------------------------
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

# Urls
# ------------------------------------------------------------------------------
ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"
APPEND_SLASH = True

# Templates
# ------------------------------------------------------------------------------
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [APPS_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]


# Media
# ------------------------------------------------------------------------------
MEDIA_URL = "/media/"
MEDIA_ROOT = str(APPS_DIR / "media")

# Static
# ------------------------------------------------------------------------------
STATIC_URL = "/staticfiles/"
STATIC_ROOT = os.path.join(ROOT_DIR, "staticfiles")
STATICFILES_FINDERS = [
    "django.contrib.staticfiles.finders.FileSystemFinder",
    "django.contrib.staticfiles.finders.AppDirectoriesFinder",
]
STATICFILES_DIRS = [
    os.path.join(ROOT_DIR, ".well-known"),
]
# Database
# ------------------------------------------------------------------------------
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

DATABASES = {
    # default database user and credentials | others are added on runtime
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": env.str("DATABASE_DB", default=""),
        "USER": env.str("DATABASE_USER", default=""),
        "PASSWORD": env.str("DATABASE_PASSWORD", default=""),
        "HOST": env.str("DATABASE_HOST", default=""),
        "PORT": env.str("DATABASE_PORT", default=""),
    }
}

# App Super Admin
# ------------------------------------------------------------------------------
AUTH_USER_MODEL = "access.User"
ADMIN_URL = env.str("DJANGO_ADMIN_URL", default="django-admin/")

# Authentication
# ------------------------------------------------------------------------------
AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]

# Api & Rest Framework
# ------------------------------------------------------------------------------
REST_FRAMEWORK = {
    "DEFAULT_PARSER_CLASSES": [
        "rest_framework.parsers.JSONParser",
        "rest_framework.parsers.FormParser",
        "rest_framework.parsers.MultiPartParser",
    ],
    "DEFAULT_RENDERER_CLASSES": [
        "rest_framework.renderers.JSONRenderer",
        "rest_framework.renderers.BrowsableAPIRenderer",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework.authentication.SessionAuthentication",
        "apps.access.authenticator.KeycloakAuthentication",
    ),
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
}

PASSWORD_RESET_TIMEOUT = 300

CORS_ORIGIN_ALLOW_ALL = True
CORS_ALLOW_CREDENTIALS = True
CORS_ALLOW_HEADERS = [*default_headers]

# Celery
# ------------------------------------------------------------------------------
if USE_TZ:
    CELERY_TIMEZONE = TIME_ZONE
CELERY_BROKER_URL = env.str("CELERY_BROKER_URL")
CELERY_RESULT_BACKEND = CELERY_BROKER_URL
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_BEAT_SCHEDULER = "django_celery_beat.schedulers:DatabaseScheduler"

# Channels / WebSockets
# ------------------------------------------------------------------------------
CHANNEL_LAYERS = {
    "default": {
        "BACKEND": "channels_redis.core.RedisChannelLayer",
        "CONFIG": {
            "hosts": [env.str("REDIS_CACHE_LOCATION")],
        },
    },
}

# App Configurations
# ------------------------------------------------------------------------------
APP_DATE_FORMAT = "%Y-%m-%d"
APP_TIME_FORMAT = "%H:%M:%S"
APP_DATETIME_FORMAT = "%Y-%m-%dT%H:%M:%S"

# AWS S3 Storage Bucket
# -------------------------------------------------------------------------------
AWS_ACCESS_KEY_ID = env.str("AWS_ACCESS_KEY")
AWS_SECRET_ACCESS_KEY = env.str("AWS_SECRET_KEY")
AWS_STORAGE_BUCKET_NAME = env.str("AWS_BUCKET_NAME")
AWS_QUERYSTRING_AUTH = False
STORAGES = {
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
    },
    "default": {
        "BACKEND": "storages.backends.s3boto3.S3Boto3Storage",
    },
}

# Base Config
# -------------------------------------------------------------------------------

APP_URL = env.str("APP_URL", "http://localhost:8001/")
REFERRAL_BONUS = env.int("REFERRAL_BONUS", 50)
MAX_REDEEMABLE_COINS = env.int("MAX_REDEEMABLE_COINS")
PLAYSTORE_APP_ID = env.str("PLAYSTORE_APP_ID", "com.hizli.android")
RADIUS_KM = env.float("RADIUS_KM", 1.2)

# Keycloak config
# -------------------------------------------------------------------------------
KEYCLOAK_SERVER_URL = env.str("KEYCLOAK_SERVER_URL")
KEYCLOAK_REALM = env.str("KEYCLOAK_REALM")
KEYCLOAK_CLIENT_ID = env.str("KEYCLOAK_CLIENT_ID")
KEYCLOAK_CLIENT_SECRET = env.str("KEYCLOAK_CLIENT_SECRET")
KEYCLOAK_BACKEND_URL = env.str("KEYCLOAK_BACKEND_URL")

# Razorpay
# -------------------------------------------------------------------------------
RAZORPAY_API_KEY = env.str("RAZORPAY_API_KEY")
RAZORPAY_SECRET_KEY = env.str("RAZORPAY_SECRET_KEY")
RAZORPAY_WEBHOOK_SECRET = env.str("RAZORPAY_WEBHOOK_SECRET")

# GallaBox
# -------------------------------------------------------------------------------
GALLABOX_NOTIFICATION_TOGGLE = env.bool("GALLABOX_NOTIFICATION_TOGGLE", default=False)
GALLABOX_BASE_URL = env.str("GALLABOX_BASE_URL", default="https://server.gallabox.com/devapi/messages/whatsapp")
GALLABOX_API_KEY = env.str("GALLABOX_API_KEY")
GALLABOX_API_SECRET = env.str("GALLABOX_API_SECRET")
GALLABOX_CHANNEL_ID = env.str("GALLABOX_CHANNEL_ID")

# uEngaga
# -------------------------------------------------------------------------------
UENGAGE_ON = env.bool("UENGAGE_ON", default=False)
UENGAGE_BASE_URL = env.str("UENGAGE_BASE_URL")
UENGAGE_API_KEY = env.str("UENGAGE_API_KEY")


# APP FORCE UPDATE
# -------------------------------------------------------------------------------

LATEST_APP_VERSION = env.str("LATEST_APP_VERSION", default="1.0.0")
FORCE_UPDATE_VERSION = env.str("FORCE_UPDATE_VERSION", default="1.0.0")

# Swagger
# -------------------------------------------------------------------------------
SPECTACULAR_SETTINGS = {
    "TITLE": "Hizli API",
    "DESCRIPTION": "API Documentation for Hizli",
    "VERSION": "1.0.0",
    "SCHEMA_PATH_PREFIX": r"/api/",  # Adjust based on your API structure
    "SWAGGER_UI_SETTINGS": {
        "filter": True,  # Allows filtering APIs in UI
    },
    "SERVE_INCLUDE_SCHEMA": True,  # MUST be True for schema to be served
    "AUTHENTICATION_CLASSES": ("apps.access.authenticator.KeycloakAuthentication",),
    "EXTENSIONS": ["apps.access.spectacular_extensions.KeycloakAuthenticationScheme"],
}


# Docker LOG
# ------------------------------------------------------------------------------
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "simple": {
            "format": "{asctime} {levelname} {module} {message}",
            "style": "{",
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "simple",
        },
        "file": {
            "class": "logging.FileHandler",
            "filename": os.path.join(ROOT_DIR, "docker_error_log.log"),
            "formatter": "simple",
        },
    },
    "loggers": {
        "django": {
            "handlers": ["console", "file"],
            "level": "INFO",
            "propagate": True,
        },
        "django.request": {
            "handlers": ["console", "file"],
            "level": "INFO",  # Captures API hits
            "propagate": False,
        },
        "django.server": {
            "handlers": ["console", "file"],
            "level": "INFO",
            "propagate": False,
        },
        "django.db.backends": {
            "handlers": ["console", "file"],
            "level": "ERROR",  # Only log DB errors, not SQL queries
            "propagate": False,
        },
        "rest_framework": {
            "handlers": ["console", "file"],
            "level": "INFO",  # Logs API hits in DRF
            "propagate": False,
        },
    },
}

# Firebase Configuration
# -------------------------------------------------------------------------------
FIREBASE_CREDENTIALS = ROOT_DIR / "google-services.json"
PUSH_NOTIFICATION_ON = env.bool("PUSH_NOTIFICATION_ON", False)

if not firebase_admin._apps:
    cred = credentials.Certificate(FIREBASE_CREDENTIALS)
    firebase_admin.initialize_app(cred)
