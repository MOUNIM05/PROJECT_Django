import math
import binascii
import zlib

from django.conf import settings
from django.core import signing
from django.contrib.sessions.serializers import JSONSerializer


class LegacyDatasetMiddleware:
    """Import ONLY statistical values from the former signed-cookie sessions.

    The old key was public. Never trust authentication or arbitrary session keys
    from these cookies, and never add that key to SECRET_KEY_FALLBACKS.
    """
    legacy_key = 'django-insecure-stats-proba-education-key-2026-maths'

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        cookie = request.COOKIES.get(settings.SESSION_COOKIE_NAME, '')
        if ':' in cookie and len(cookie) < 20000:
            try:
                signer = signing.TimestampSigner(
                    key=self.legacy_key, fallback_keys=[],
                    salt='django.contrib.sessions.backends.signed_cookies',
                )
                payload = signer.unsign(cookie, max_age=settings.SESSION_COOKIE_AGE)
                compressed = payload.startswith('.')
                raw = signing.b64_decode(payload.lstrip('.').encode('ascii'))
                if compressed:
                    inflater = zlib.decompressobj()
                    raw = inflater.decompress(raw, 131072)
                    if not inflater.eof or inflater.unconsumed_tail:
                        return self.get_response(request)
                legacy = JSONSerializer().loads(raw)
                values = legacy.get('dataset')
                if isinstance(values, list) and len(values) <= 10000:
                    clean = [float(value) for value in values]
                    if all(math.isfinite(value) for value in clean):
                        request.session['dataset'] = clean
                        request.session['dataset_source'] = str(legacy.get('dataset_source', 'Série précédente'))[:255]
                columns = legacy.get('multi_column_data')
                if isinstance(columns, dict) and len(columns) <= 100:
                    clean_columns = {
                        str(key)[:255]: [float(value) for value in values]
                        for key, values in columns.items()
                        if isinstance(values, list) and len(values) <= 10000
                    }
                    if all(math.isfinite(v) for values in clean_columns.values() for v in values):
                        request.session['multi_column_data'] = clean_columns
            except (signing.BadSignature, ValueError, TypeError, AttributeError, OverflowError,
                    zlib.error, binascii.Error, UnicodeError):
                pass
        return self.get_response(request)
