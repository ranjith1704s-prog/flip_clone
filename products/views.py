from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db.models import Q
from django.http import JsonResponse
from .models import Product, Category

def home_view(request):
    """Home page view with featured products and categories"""
    featured_products = Product.objects.filter(is_active=True, is_featured=True)[:8]
    categories = Category.objects.filter(is_active=True)[:6]
    
    # Get latest products
    latest_products = Product.objects.filter(is_active=True).order_by('-created_at')[:8]
    
    context = {
        'featured_products': featured_products,
        'latest_products': latest_products,
        'categories': categories,
    }
    return render(request, 'home.html', context)

def product_list_view(request, category_slug=None):
    """Product listing page with category filtering and pagination"""
    products = Product.objects.filter(is_active=True)
    categories = Category.objects.filter(is_active=True)
    selected_category = None
    
    if category_slug:
        selected_category = get_object_or_404(Category, slug=category_slug, is_active=True)
        products = products.filter(category=selected_category)
    
    # Search functionality
    query = request.GET.get('q', '')
    if query:
        products = products.filter(
            Q(name__icontains=query) | 
            Q(description__icontains=query) |
            Q(category__name__icontains=query)
        )
    
    # Pagination
    page = request.GET.get('page', 1)
    paginator = Paginator(products, 12)  # Show 12 products per page
    
    try:
        products = paginator.page(page)
    except PageNotAnInteger:
        products = paginator.page(1)
    except EmptyPage:
        products = paginator.page(paginator.num_pages)
    
    context = {
        'products': products,
        'categories': categories,
        'selected_category': selected_category,
        'query': query,
        'is_paginated': products.has_other_pages(),
    }
    return render(request, 'product_list.html', context)

def product_detail_view(request, slug):
    """Product detail page"""
    product = get_object_or_404(Product, slug=slug, is_active=True)
    
    # Get related products from same category
    related_products = Product.objects.filter(
        category=product.category, 
        is_active=True
    ).exclude(id=product.id)[:4]
    
    context = {
        'product': product,
        'related_products': related_products,
    }
    return render(request, 'product_detail.html', context)

def search_suggestions(request):
    """AJAX view for search suggestions"""
    query = request.GET.get('q', '')
    suggestions = []
    
    if query:
        products = Product.objects.filter(
            Q(name__icontains=query) | 
            Q(category__name__icontains=query),
            is_active=True
        )[:5]
        
        for product in products:
            suggestions.append({
                'name': product.name,
                'slug': product.slug,
                'price': str(product.get_display_price()),
                'image': product.image.url if product.image else '',
                'category': product.category.name,
            })
    
    return JsonResponse({'suggestions': suggestions})