from django import template

register = template.Library()

@register.filter
def multiply(value, arg):
    """Multiply two values"""
    try:
        return float(value) * float(arg)
    except (ValueError, TypeError):
        return 0

@register.filter
def currency(value):
    """Format as currency"""
    try:
        return f"₹{float(value):,.2f}"
    except (ValueError, TypeError):
        return "₹0.00"

@register.filter
def rating_stars(rating):
    """Convert rating to star display"""
    try:
        rating = float(rating)
        full_stars = int(rating)
        half_star = rating - full_stars >= 0.5
        empty_stars = 5 - full_stars - (1 if half_star else 0)
        
        stars = {'full': full_stars, 'half': half_star, 'empty': empty_stars}
        return stars
    except (ValueError, TypeError):
        return {'full': 0, 'half': False, 'empty': 5}