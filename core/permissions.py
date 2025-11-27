from rest_framework import permissions
from .models import AccessRule

class HasPermission(permissions.BasePermission):
    def has_permission(self, request, view):
        if not request.user or not request.user.is_active:
            return False

        element_name = getattr(view, 'business_element', None)
        action = getattr(view, 'required_action', None)
        
        if not element_name or not action:
            return False
        
        try:
            rule = AccessRule.objects.get(
                role=request.user.role,
                element__name=element_name
            )
        except AccessRule.DoesNotExist:
            return False
        
        permission_map = {
            'read': rule.can_read,
            'read_all': rule.can_read_all,
            'create': rule.can_create,
            'update': rule.can_update,
            'update_all': rule.can_update_all,
            'delete': rule.can_delete,
            'delete_all': rule.can_delete_all,
        }
        
        return permission_map.get(action, False)