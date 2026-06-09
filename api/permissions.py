from rest_framework import permissions

class IsRecruiter(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_recruiter()


class IsCandidate(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_candidate()


class IsOwnerOrRecruiter(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if hasattr(obj, 'candidate'):
            return obj.candidate == request.user or request.user.is_recruiter()
        if hasattr(obj, 'user'):
            return obj.user == request.user or request.user.is_recruiter()
        if hasattr(obj, 'recruiter'):
            return obj.recruiter == request.user or request.user.is_recruiter()
        return request.user.is_recruiter()
