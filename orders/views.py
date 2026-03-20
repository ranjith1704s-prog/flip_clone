from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from .models import Order, OrderItem
from cart.models import Cart

@login_required
def checkout_view(request):
    """Checkout page"""
    cart = Cart.objects.get(user=request.user)
    cart_items = cart.items.all().select_related('product')
    
    if not cart_items:
        messages.warning(request, 'Your cart is empty!')
        return redirect('products:home')
    
    # Pre-fill user information
    user = request.user
    initial_data = {
        'full_name': f"{user.first_name} {user.last_name}",
        'email': user.email,
        'phone': user.profile.phone_number,
        'address': user.profile.address,
        'city': user.profile.city,
        'state': user.profile.state,
        'pincode': user.profile.pincode,
    }
    
    if request.method == 'POST':
        # Process order
        with transaction.atomic():
            # Create order
            order = Order.objects.create(
                user=request.user,
                full_name=request.POST.get('full_name'),
                email=request.POST.get('email'),
                phone=request.POST.get('phone'),
                address=request.POST.get('address'),
                city=request.POST.get('city'),
                state=request.POST.get('state'),
                pincode=request.POST.get('pincode'),
                total_amount=cart.get_total_price(),
                payment_method=request.POST.get('payment_method'),
                payment_status=(request.POST.get('payment_method') != 'cod'),
                order_status='confirmed'
            )
            
            # Create order items
            for cart_item in cart_items:
                OrderItem.objects.create(
                    order=order,
                    product=cart_item.product,
                    product_name=cart_item.product.name,
                    product_price=cart_item.product.get_display_price(),
                    quantity=cart_item.quantity
                )
                
                # Update product stock
                product = cart_item.product
                product.stock -= cart_item.quantity
                product.save()
            
            # Clear the cart
            cart_items.delete()
            
            messages.success(request, 'Order placed successfully!')
            return redirect('orders:order_confirmation', order_number=order.order_number)
    
    context = {
        'cart': cart,
        'cart_items': cart_items,
        'total_price': cart.get_total_price(),
        'total_items': cart.get_total_items(),
        'initial_data': initial_data,
    }
    return render(request, 'checkout.html', context)

@login_required
def order_confirmation(request, order_number):
    """Order confirmation page"""
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    order_items = order.items.all()
    
    context = {
        'order': order,
        'order_items': order_items,
    }
    return render(request, 'orders/order_confirmation.html', context)

@login_required
def order_history(request):
    """User order history"""
    orders = Order.objects.filter(user=request.user).prefetch_related('items')
    
    context = {
        'orders': orders,
    }
    return render(request, 'orders/order_history.html', context)