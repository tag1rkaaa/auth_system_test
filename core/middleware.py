from django.utils import timezone
from .models import UserSession

class AuthenticationMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        session_token = request.COOKIES.get('sessionid')
        request.user = None
        
        if session_token:
            try:
                session = UserSession.objects.select_related('user').get(
                    session_token=session_token,
                    expires_at__gt=timezone.now(),
                    user__is_active=True
                )
                request.user = session.user
            except UserSession.DoesNotExist:
                pass
        
        response = self.get_response(request)
        return response