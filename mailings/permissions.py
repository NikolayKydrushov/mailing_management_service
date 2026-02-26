from django.core.exceptions import PermissionDenied

from users.models import ROLE_MANAGER


class UserAccessMixin:
    """Миксин для проверки прав доступа"""

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.role == ROLE_MANAGER:
            return qs
        return qs.filter(user=self.request.user)

    def dispatch(self, request, *args, **kwargs):
        # Для DetailView и UpdateView проверяем доступ к конкретному объекту
        if hasattr(self, 'get_object'):
            obj = self.get_object()
            if (request.user.role != ROLE_MANAGER and
                    hasattr(obj, 'user') and
                obj.user != request.user):
                raise PermissionDenied("У вас нет прав для доступа к этому объекту")
        return super().dispatch(request, *args, **kwargs)
