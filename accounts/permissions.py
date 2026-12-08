from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied

from .models import CustomUser


def student_required(view):
    @login_required
    @wraps(view)
    def wrapped(request, *args, **kwargs):
        if request.user.is_superuser or request.user.role != CustomUser.Role.USER:
            raise PermissionDenied
        return view(request, *args, **kwargs)

    return wrapped
