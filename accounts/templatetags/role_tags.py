from django import template
from django.contrib.auth import get_user_model

register = template.Library()

User = get_user_model()

@register.filter
def is_recruiter(user):
    return user.is_authenticated and user.role == User.Role.RECRUITER

@register.filter
def is_candidate(user):
    return user.is_authenticated and user.role == User.Role.CANDIDATE

@register.simple_tag(takes_context=True)
def user_role(context):
    user = context.get('user')
    if user and user.is_authenticated:
        return user.role
    return None
