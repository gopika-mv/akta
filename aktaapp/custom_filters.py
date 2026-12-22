from django import template

register = template.Library()

@register.filter
def approved_join_requests(group):
    return group.joinrequest_set.filter(status='approved')
