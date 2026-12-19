from rest_framework.authentication import SessionAuthentication


class CsrfExemptSessionAuthentication(SessionAuthentication):
    """Session authentication without DRF's CSRF check."""

    def enforce_csrf(self, request):
        return
