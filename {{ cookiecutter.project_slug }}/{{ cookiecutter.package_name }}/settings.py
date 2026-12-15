"""
Django settings for {{ cookiecutter.project_slug }} project.

For more information on this file, see
https://docs.djangoproject.com/en/6.1/topics/settings/

For the full list of settings and their values, see
https://docs.djangoproject.com/en/6.1/ref/settings/
"""

from pathlib import Path
from urllib.parse import urlparse

import environs

env = environs.Env()

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# Read the .env file (if it exists)
env.read_env(BASE_DIR / ".env")


# Quick-start development settings - unsuitable for production
# See https://docs.djangoproject.com/en/6.1/howto/deployment/checklist/

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = env("SECRET_KEY")

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = env.bool("DEBUG", default=False)

# Security
# https://docs.djangoproject.com/en/6.1/topics/security/
ALLOWED_HOSTS = env.list("ALLOWED_HOSTS", default=[])
SESSION_COOKIE_SECURE = env.bool("SESSION_COOKIE_SECURE", default=True)
CSRF_COOKIE_SECURE = env.bool("CSRF_COOKIE_SECURE", default=True)
CSRF_TRUSTED_ORIGINS = env.list("CSRF_TRUSTED_ORIGINS", default=[])
SECURE_HSTS_SECONDS = env.int("SECURE_HSTS_SECONDS", default=0)
SECURE_HSTS_INCLUDE_SUBDOMAINS = env.bool("SECURE_HSTS_INCLUDE_SUBDOMAINS", default=False)
SECURE_HSTS_PRELOAD = env.bool("SECURE_HSTS_PRELOAD", default=False)
SECURE_REFERRER_POLICY = env("SECURE_REFERRER_POLICY", default="same-origin")
SECURE_CROSS_ORIGIN_OPENER_POLICY = env("SECURE_CROSS_ORIGIN_OPENER_POLICY", default="same-origin")
SECURE_CONTENT_TYPE_NOSNIFF = env.bool("SECURE_CONTENT_TYPE_NOSNIFF", default=True)
SECURE_SSL_REDIRECT = env.bool("SECURE_SSL_REDIRECT", default=False)
USE_X_FORWARDED_HOST = env.bool("USE_X_FORWARDED_HOST", default=True)

# Application definition

SHARED_APPS = [
    # Tenancy-related apps must be listed first.
    "django_tenants",
    "{{ cookiecutter.package_name }}.tenants",
    # Django apps
    "django.contrib.auth",
    "django.contrib.admin",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.sites",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # First-party apps
    "{{ cookiecutter.package_name }}.accounts",
    # Third-party apps
    "allauth",
    "allauth.account",
    "allauth.socialaccount",
    "allauth.mfa",
    "corsheaders",
    "debug_toolbar",
    "django_extensions",
    "django_celery_results",
    "django_celery_beat",
    "django_htmx",
    "django_recaptcha",
    "health_check",
]

TENANT_APPS = [
    # Django apps
    "django.contrib.sessions",
    # First-party apps
    "{{ cookiecutter.package_name }}.accounts",
    # Third-party apps
    "constance",
    "constance.backends.database",
    "waffle",
]

INSTALLED_APPS = [
    *SHARED_APPS,
    *(app for app in TENANT_APPS if app not in SHARED_APPS),
]

TENANT_MODEL = "tenants.Tenant"
TENANT_DOMAIN_MODEL = "tenants.Domain"

MIDDLEWARE = [
    ##
    # Tenant middleware must be placed at the top of the middleware stack.
    #
    # See: https://django-tenants.readthedocs.io/en/latest/install.html
    "django_tenants.middleware.TenantMainMiddleware",
    ##
    # Near the top of the list if you're going to turn on the SSL redirect as
    # that avoids running through a bunch of other unnecessary middleware.
    #
    # See: https://docs.djangoproject.com/en/6.1/ref/middleware/#middleware-ordering
    "django.middleware.security.SecurityMiddleware",
    ##
    # As early as possible, especially before any middleware that can produce
    # responses (e.g. common or whitenoise).
    #
    # See: https://github.com/adamchainz/django-cors-headers#setup
    "corsheaders.middleware.CorsMiddleware",
    ##
    # As early as possible, but after the SecurityMiddleware.
    #
    # See: https://whitenoise.evans.io/en/latest/#quickstart-for-django-apps
    "whitenoise.middleware.WhiteNoiseMiddleware",
    ##
    # Before those that modify the Vary header (SessionMiddleware, GZipMiddleware, LocaleMiddleware).
    #
    # See: https://docs.djangoproject.com/en/6.1/ref/middleware/#middleware-ordering
    "django.middleware.cache.UpdateCacheMiddleware",
    ##
    # Before any middleware that may change or use the response body.
    #
    # After UpdateCacheMiddleware: Modifies Vary header.
    #
    # See: https://docs.djangoproject.com/en/6.1/ref/middleware/#middleware-ordering
    "django.middleware.gzip.GZipMiddleware",
    ##
    # The django-debug-toolbar requires that its middleware be placed as early
    # as possible in the list, but after any middleware that encodes the
    # response (e.g., gzip).
    #
    # See: https://django-debug-toolbar.readthedocs.io/en/latest/installation.html#add-the-middleware
    "debug_toolbar.middleware.DebugToolbarMiddleware",
    ##
    # Before any middleware that may raise an exception to trigger an error view (such as PermissionDenied) if you're using CSRF_USE_SESSIONS.
    #
    # After UpdateCacheMiddleware: Modifies Vary header.
    #
    # See: https://docs.djangoproject.com/en/6.1/ref/middleware/#middleware-ordering
    "django.contrib.sessions.middleware.SessionMiddleware",
    ##
    # Before any middleware that may change the response (it sets the ETag header).
    #
    # After GZipMiddleware so it won't calculate an ETag header on gzipped contents.
    #
    # See: https://docs.djangoproject.com/en/6.1/ref/middleware/#middleware-ordering
    "django.middleware.http.ConditionalGetMiddleware",
    ##
    # One of the topmost, after SessionMiddleware (uses session data) and UpdateCacheMiddleware (modifies Vary header).
    #
    # See: https://docs.djangoproject.com/en/6.1/ref/middleware/#middleware-ordering
    "django.middleware.locale.LocaleMiddleware",
    ##
    # Before any middleware that may change the response (it sets the Content-Length header). A middleware that appears before CommonMiddleware and changes the response must reset Content-Length.
    #
    # Close to the top: it redirects when APPEND_SLASH or PREPEND_WWW are set to True.
    #
    # After SessionMiddleware if you're using CSRF_USE_SESSIONS.
    #
    # See: https://docs.djangoproject.com/en/6.1/ref/middleware/#middleware-ordering
    "django.middleware.common.CommonMiddleware",
    ##
    # Before any view middleware that assumes that CSRF attacks have been dealt
    # with.
    #
    # Before RemoteUserMiddleware, or any other authentication middleware that
    # may perform a login, and hence rotate the CSRF token, before calling down
    # the middleware chain.
    #
    # After SessionMiddleware if you're using CSRF_USE_SESSIONS.
    #
    # See: https://docs.djangoproject.com/en/6.1/ref/middleware/#middleware-ordering
    "django.middleware.csrf.CsrfViewMiddleware",
    ##
    # After SessionMiddleware: uses session storage.
    #
    # See: https://docs.djangoproject.com/en/6.1/ref/middleware/#middleware-ordering
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    ##
    # After SessionMiddleware: can use session-based storage.
    #
    # See: https://docs.djangoproject.com/en/6.1/ref/middleware/#middleware-ordering
    "django.contrib.messages.middleware.MessageMiddleware",
    ##
    # After any middleware that modifies the Vary header: that header is used to
    # pick a value for the cache hash-key.
    #
    # See: https://docs.djangoproject.com/en/6.1/ref/middleware/#middleware-ordering
    "django.middleware.cache.FetchFromCacheMiddleware",
    ##
    # Adds the X-Frame-Options header. No placement constraints.
    #
    # See: https://docs.djangoproject.com/en/6.1/ref/clickjacking/#how-to-use-it
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    ##
    # Adds headers for HTMX.
    #
    # See: https://django-htmx.readthedocs.io/en/latest/middleware.html#django_htmx.middleware.HtmxMiddleware
    "django_htmx.middleware.HtmxMiddleware",
    ##
    # Manages django-waffle's rollout features.
    #
    # See: https://waffle.readthedocs.io/en/stable/starting/installation.html#settings
    "waffle.middleware.WaffleMiddleware",
    ##
    # Activates a user's time zone based on their preferences.
    #
    # See: {{ cookiecutter.package_name }}.accounts.middleware.TimeZoneMiddleware  # noqa: ERA001
    "{{ cookiecutter.package_name }}.accounts.middleware.TimeZoneMiddleware",
    ##
    # Enforces the use of 2FA for eligible users.
    #
    # See: {{ cookiecutter.package_name }}.accounts.middleware.Enforce2FAMiddleware  # noqa: ERA001
    "{{ cookiecutter.package_name }}.accounts.middleware.Enforce2FAMiddleware",
    # Manages django-allauth's account features.
    #
    # See: https://docs.allauth.org/en/latest/installation/quickstart.html
    "allauth.account.middleware.AccountMiddleware",
]

# Disable the cache middleware when DEBUG is enabled.
CACHE_MIDDLEWARE_SECONDS = 0 if DEBUG else env("CACHE_MIDDLEWARE_SECONDS", default=600)

ROOT_URLCONF = "{{ cookiecutter.package_name }}.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [
            BASE_DIR / "{{ cookiecutter.package_name }}" / "templates",
        ],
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

WSGI_APPLICATION = "{{ cookiecutter.package_name }}.wsgi.application"


# Database
# https://docs.djangoproject.com/en/6.1/ref/settings/#databases
DATABASES = {
    # Parse the DATABASE_URL from the environment and create a database
    # configuration from it.
    "default": env.dj_db_url("DATABASE_URL", engine="django_tenants.postgresql_backend")
}

DATABASE_ROUTERS = ("django_tenants.routers.TenantSyncRouter",)

# Cache
# https://docs.djangoproject.com/en/6.1/ref/settings/#caches
CACHE_URL = env("CACHE_URL")
CACHES = {
    # Parse the CACHE_URL from the environment and create a cache configuration
    # from it.
    "default": {
        **env.dj_cache_url("CACHE_URL"),
        "KEY_FUNCTION": "django_tenants.cache.make_key",
    }
}

# Password validation
# https://docs.djangoproject.com/en/6.1/ref/settings/#auth-password-validators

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


# Internationalization
# https://docs.djangoproject.com/en/6.1/topics/i18n/

LANGUAGE_CODE = "en-us"

TIME_ZONE = "UTC"

USE_I18N = True

USE_TZ = True

# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/6.1/howto/static-files/

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = (BASE_DIR / "{{ cookiecutter.package_name }}" / "static",)

# Media storage (powered by django-storages and S3)
# https://django-storages.readthedocs.io/en/latest/backends/amazon-S3.html
AWS_S3_ENDPOINT_URL = urlparse(env("AWS_S3_ENDPOINT_URL", default=None))
AWS_S3_REGION_NAME = env("AWS_S3_REGION_NAME", default="us-east-1")
STORAGES = {
    # Storage for file uploads.
    "default": {
        "BACKEND": "{{ cookiecutter.package_name }}.storage.TenantAwareS3Boto3Storage",
        "OPTIONS": {
            "bucket_name": env("AWS_STORAGE_BUCKET_NAME"),
            "access_key": env("AWS_ACCESS_KEY_ID"),
            "secret_key": env("AWS_SECRET_ACCESS_KEY"),
            "region_name": env("AWS_S3_REGION_NAME", default="us-west-2"),
            # Advanced S3 settings used primarily for mocking S3 in local development.
            #
            #   * AWS_S3_ENDPOINT_URL allows us to point our S3 client to any S3-compatible
            #     endpoint (e.g., RustFS or B2)
            #   * AWS_S3_CUSTOM_DOMAIN allows us to specify the domain (and optional path)
            #     that assets should be served from, if different from the AWS_S3_ENDPOINT_URL
            #     (e.g. a CDN, or the exposed port of a local service container like RustFS)
            #   * AWS_S3_URL_PROTOCOL allows us to specify whether generated asset URLs
            #     should use the "http" or "https" protocol.
            #
            # For more information, see:
            #
            #   * https://django-storages.readthedocs.io/en/latest/backends/amazon-S3.html
            #   * https://github.com/jschneier/django-storages/blob/master/storages/backends/s3boto3.py
            #
            "endpoint_url": AWS_S3_ENDPOINT_URL.geturl() if AWS_S3_ENDPOINT_URL else None,
            "custom_domain": env("AWS_S3_CUSTOM_DOMAIN", default=None),
            "url_protocol": env(
                "AWS_S3_SECURE_URLS",
                default=f"{AWS_S3_ENDPOINT_URL.scheme if AWS_S3_ENDPOINT_URL else 'https'}:",
            ),
        },
    },
    # Storage for static files (e.g., CSS, JavaScript, images)
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    },
}

AUTH_USER_MODEL = "accounts.User"

SITE_ID = 1

SILENCED_SYSTEM_CHECKS = env.list("SILENCED_SYSTEM_CHECKS", default=[])

LOGOUT_REDIRECT_URL = "account_login"

AUTHENTICATION_BACKENDS = [
    "django.contrib.auth.backends.ModelBackend",
    "allauth.account.auth_backends.AuthenticationBackend",
]

# Email
# https://docs.djangoproject.com/en/6.1/topics/email/
EMAIL_SUBJECT_PREFIX = env("EMAIL_SUBJECT_PREFIX", default="[{{ cookiecutter.project_name }}] ")
DEFAULT_FROM_EMAIL = env(
    "DEFAULT_FROM_EMAIL",
    default="{{ cookiecutter.project_name }} <{{ cookiecutter.author_email }}>",
)
SERVER_EMAIL = env("SERVER_EMAIL", default=DEFAULT_FROM_EMAIL)
ADMINS = env.list("ADMINS", default=["{{ cookiecutter.author_email }}"])
MANAGERS = env.list("MANAGERS", default=ADMINS)

# Translate the EMAIL_URL into a mailer. dj-email-url produces the legacy
# EMAIL_* settings for every scheme; only the ones that are set map onto the
# backend's options, since backends reject options they don't support.
EMAIL_URL_OPTIONS = {"EMAIL_HOST_USER": "username", "EMAIL_HOST_PASSWORD": "password"}
_email_config = env.dj_email_url("EMAIL_URL")
MAILERS = {
    "default": {
        "BACKEND": _email_config.pop("EMAIL_BACKEND"),
        "OPTIONS": {
            EMAIL_URL_OPTIONS.get(key, key.removeprefix("EMAIL_").lower()): value
            for key, value in _email_config.items()
            if value
        },
    }
}

# Celery
# https://docs.celeryq.dev/en/stable/userguide/configuration.html
CELERY_BROKER_URL = env("CELERY_BROKER_URL")
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_RESULT_BACKEND = "django-db"
CELERY_RESULT_EXTENDED = True
CELERY_TASK_SERIALIZER = "json"
CELERY_TASK_IGNORE_RESULT = env.bool("CELERY_TASK_IGNORE_RESULT", default=True)
CELERY_TASK_STORE_ERRORS_EVEN_IF_IGNORED = True
CELERY_TASK_TRACK_STARTED = env.bool("CELERY_TASK_TRACK_STARTED", default=True)
CELERY_WORKER_DISABLE_RATE_LIMITS = env.bool("CELERY_WORKER_DISABLE_RATE_LIMITS", default=True)
CELERY_WORKER_CONCURRENCY = env.int("CELERY_WORKER_CONCURRENCY", default=12)
CELERY_WORKER_MAX_TASKS_PER_CHILD = env.int("CELERY_WORKER_MAX_TASKS_PER_CHILD", default=12)
CELERY_WORKER_MAX_MEMORY_PER_CHILD = env.int(
    "CELERY_WORKER_MAX_MEMORY_PER_CHILD", default=(128 * 1024)
)
CELERY_BEAT_SCHEDULER = "django_celery_beat.schedulers:DatabaseScheduler"

# Allow the debug toolbar to be toggled with an environment variable. It never
# shows unless DEBUG is also on, since it exposes settings and SQL.
DEBUG_TOOLBAR_ENABLED = DEBUG and env.bool("DEBUG_TOOLBAR_ENABLED", default=True)
DEBUG_TOOLBAR_CONFIG = {"SHOW_TOOLBAR_CALLBACK": lambda _: DEBUG_TOOLBAR_ENABLED}

# Constance
# https://django-constance.readthedocs.io/en/latest/
CONSTANCE_BACKEND = "constance.backends.database.DatabaseBackend"
CONSTANCE_DATABASE_CACHE_BACKEND = "default"
CONSTANCE_CONFIG: dict[str, tuple[object, ...]] = {
    "ACCOUNTS_REGISTRATION_OPEN": (
        env.bool("ACCOUNTS_REGISTRATION_OPEN", default=False),
        "Allow registration of new user accounts",
        bool,
    ),
}
CONSTANCE_CONFIG_FIELDSETS: dict[str, tuple[object, ...]] = {}

# Allauth
# https://django-allauth.readthedocs.io/en/latest/configuration.html
ACCOUNT_ADAPTER = "{{ cookiecutter.package_name }}.accounts.adapters.AccountAdapter"
ACCOUNT_DEFAULT_HTTP_PROTOCOL = env("ACCOUNT_DEFAULT_HTTP_PROTOCOL", default="https")
ACCOUNT_LOGIN_METHODS = {"email"}
ACCOUNT_SIGNUP_FIELDS = ["email*", "password1*"]
ACCOUNT_PRESERVE_USERNAME_CASING = False
ACCOUNT_LOGOUT_ON_GET = True
ACCOUNT_AUTHENTICATED_LOGIN_REDIRECTS = False
ACCOUNT_LOGIN_ON_EMAIL_CONFIRMATION = True
ACCOUNT_CONFIRM_EMAIL_ON_GET = True
ACCOUNT_LOGIN_ON_PASSWORD_RESET = True

# Use a custom signup form (for ReCAPTCHA integration).
ACCOUNT_FORMS = {"signup": "{{ cookiecutter.package_name }}.accounts.forms.SignupForm"}
ACCOUNT_RATE_LIMITS = {
    "login_failed": "10/m/ip,5/5m/key",
}

# Require 2FA for all staff (and superuser) accounts.
MFA_ENABLED = env.bool("MFA_ENABLED", default=True)
MFA_REQUIRE_FOR_STAFF = env.bool("MFA_REQUIRE_FOR_STAFF", default=not DEBUG)
MFA_SUPPORTED_TYPES = env.list(
    "MFA_SUPPORTED_TYPES",
    default=["totp", "recovery_codes", "webauthn"],
)
MFA_PASSKEY_LOGIN_ENABLED = env.bool(
    "MFA_PASSKEY_LOGIN_ENABLED",
    default="webauthn" in MFA_SUPPORTED_TYPES,
)
MFA_WEBAUTHN_ALLOW_INSECURE_ORIGIN = env.bool(
    "MFA_WEBAUTHN_ALLOW_INSECURE_ORIGIN",
    default=DEBUG,
)

# ReCAPTCHA
# https://github.com/torchbox/django-recaptcha
RECAPTCHA_PUBLIC_KEY = env("RECAPTCHA_PUBLIC_KEY")
RECAPTCHA_PRIVATE_KEY = env("RECAPTCHA_PRIVATE_KEY")
RECAPTCHA_DOMAIN = env("RECAPTCHA_DOMAIN", default="www.google.com")

# CORS configuration.
# https://github.com/adamchainz/django-cors-headers
CORS_ALLOWED_ORIGINS = env.list("CORS_ALLOWED_ORIGINS", default=[])
CORS_ALLOW_ALL_ORIGINS = env.bool("CORS_ALLOW_ALL_ORIGINS", default=DEBUG)
