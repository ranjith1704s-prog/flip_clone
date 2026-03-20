from django.contrib import admin
from .models import Category, Product

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """Category admin configuration"""
    list_display = ['name', 'slug', 'is_active', 'created_at']
    list_filter = ['is_active']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ['created_at', 'updated_at']

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """Product admin configuration"""
    list_display = ['name', 'category', 'price', 'discounted_price', 'stock', 'rating', 'is_active', 'is_featured']
    list_filter = ['category', 'is_active', 'is_featured', 'created_at']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ['created_at', 'updated_at']
    list_editable = ['price', 'discounted_price', 'stock', 'is_active', 'is_featured']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('category', 'name', 'slug', 'description')
        }),
        ('Pricing', {
            'fields': ('price', 'discounted_price')
        }),
        ('Images', {
            'fields': ('image', 'image_2', 'image_3')
        }),
        ('Inventory', {
            'fields': ('stock',)
        }),
        ('Ratings', {
            'fields': ('rating', 'total_reviews')
        }),
        ('Status', {
            'fields': ('is_featured', 'is_active', 'created_at', 'updated_at')
        }),
    )