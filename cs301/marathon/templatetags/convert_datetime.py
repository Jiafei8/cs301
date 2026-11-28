from datetime import timedelta
from django import template

register = template.Library()

@register.filter(name='convert_datetime')
def convert_datetime(seconds):
    return timedelta(seconds=seconds)