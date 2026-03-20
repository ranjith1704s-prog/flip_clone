from django.urls import path
from . import views

app_name = 'products'

urlpatterns = [
    path('', views.home_view, name='home'),
    path('products/', views.product_list_view, name='product_list'),
    path('products/category/<slug:category_slug>/', views.product_list_view, name='category_products'),
    path('products/<slug:slug>/', views.product_detail_view, name='product_detail'),
    path('search/suggestions/', views.search_suggestions, name='search_suggestions'),
]