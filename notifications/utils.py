from .models import Notification


def create_notification(user, title, message=""):
    if not user or not getattr(user, "is_authenticated", False):
        return None
    return Notification.objects.create(user=user, title=title, message=message)
