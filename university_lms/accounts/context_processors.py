from django.conf import settings


def global_context(request):
    return {
        'JITSI_DOMAIN': settings.JITSI_DOMAIN,
        'user_role': getattr(request.user, 'role', None) if request.user.is_authenticated else None,
    }
