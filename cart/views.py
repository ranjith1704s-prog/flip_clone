from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from .models import Cart, CartItem
from products.models import Product
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST

import json

@login_required
def cart_view(request):
    """Display cart page"""
    cart, created = Cart.objects.get_or_create(user=request.user)
    cart_items = cart.items.all().select_related('product')
    
    context = {
        'cart': cart,
        'cart_items': cart_items,
        'total_price': cart.get_total_price(),
        'total_items': cart.get_total_items(),
    }
    return render(request, 'cart.html', context)

@login_required
def add_to_cart(request):
    """Fixed AJAX view to add item to cart"""
    try:
        # Try to get data from POST or JSON
        if request.content_type == 'application/json':
            data = json.loads(request.body)
            product_id = data.get('product_id')
            quantity = int(data.get('quantity', 1))
        else:
            product_id = request.POST.get('product_id')
            quantity = int(request.POST.get('quantity', 1))
        
        if not product_id:
            return JsonResponse({
                'success': False, 
                'message': 'Product ID is required'
            }, status=400)
        
        # Get product
        try:
            product = Product.objects.get(id=product_id, is_active=True)
        except Product.DoesNotExist:
            return JsonResponse({
                'success': False, 
                'message': 'Product not found'
            }, status=404)
        
        # Check stock
        if product.stock < quantity:
            return JsonResponse({
                'success': False, 
                'message': f'Only {product.stock} units available'
            })
        
        # Get or create cart
        cart, created = Cart.objects.get_or_create(user=request.user)
        
        # Add/update cart item
        cart_item, item_created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            defaults={'quantity': quantity}
        )
        
        if not item_created:
            # Check if new total exceeds stock
            new_quantity = cart_item.quantity + quantity
            if new_quantity > product.stock:
                return JsonResponse({
                    'success': False,
                    'message': f'Cannot add more than {product.stock} units'
                })
            cart_item.quantity = new_quantity
            cart_item.save()
        
        return JsonResponse({
            'success': True,
            'message': f'{product.name} added to cart!',
            'cart_total': cart.get_total_items(),
            'cart_total_price': str(cart.get_total_price()),
            'item_count': cart_item.quantity
        })
        
    except Exception as e:
        print(f"Error adding to cart: {str(e)}")  # For debugging
        return JsonResponse({
            'success': False,
            'message': 'Error adding to cart. Please try again.'
        }, status=500)
@login_required
def update_cart_item(request):
    """AJAX view to update cart item quantity"""
    if request.method == 'POST' and request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        item_id = request.POST.get('item_id')
        quantity = int(request.POST.get('quantity', 1))
        
        try:
            cart_item = CartItem.objects.get(id=item_id, cart__user=request.user)
            
            if quantity <= 0:
                cart_item.delete()
                message = 'Item removed from cart'
            else:
                cart_item.quantity = quantity
                cart_item.save()
                message = 'Cart updated successfully'
            
            cart = cart_item.cart
            
            return JsonResponse({
                'success': True,
                'message': message,
                'cart_total': cart.get_total_items(),
                'cart_total_price': str(cart.get_total_price()),
                'item_total': str(cart_item.get_total_price()) if quantity > 0 else 0
            })
        except CartItem.DoesNotExist:
            return JsonResponse({'success': False, 'message': 'Item not found'})
    
    return JsonResponse({'success': False, 'message': 'Invalid request'})

@login_required
def remove_from_cart(request, item_id):
    """Remove item from cart"""
    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    cart_item.delete()
    messages.success(request, 'Item removed from cart.')
    return redirect('cart:cart_view')