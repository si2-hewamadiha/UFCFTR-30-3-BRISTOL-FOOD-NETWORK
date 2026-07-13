from collections import defaultdict
from datetime import timedelta
from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from notifications.utils import create_notification
from products.models import Product

from .models import Cart, CartItem, Order, OrderItem, RecurringOrder, RecurringOrderItem, SubOrder


def _get_cart(request):
    cart, _ = Cart.objects.get_or_create(user=request.user, is_active=True)
    return cart


@login_required
def cart(request):
    return render(request, 'orders/cart.html', {'cart': _get_cart(request)})


@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if product.stock_quantity <= 0 or product.availability_status == 'unavailable':
        messages.error(request, 'This product is currently unavailable.')
        return redirect('products:product_detail', slug=product.slug)
    cart_obj = _get_cart(request)
    item, created = CartItem.objects.get_or_create(
        cart=cart_obj,
        product=product,
        defaults={'quantity': 1},
    )
    if not created:
        if item.quantity >= product.stock_quantity:
            messages.error(request, 'You already have the maximum available stock in your cart.')
            return redirect('orders:cart')
        item.quantity += 1
        item.save(update_fields=['quantity'])
    messages.success(request, f'{product.name} added to your cart.')
    return redirect('orders:cart')


@login_required
def update_cart_item(request, item_id):
    item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    if request.method == 'POST':
        try:
            quantity = max(1, int(request.POST.get('quantity', 1)))
        except ValueError:
            quantity = 1
        if quantity > item.product.stock_quantity:
            messages.error(request, f'Only {item.product.stock_quantity} units are available.')
            return redirect('orders:cart')
        item.quantity = quantity
        item.save(update_fields=['quantity'])
        messages.success(request, 'Cart updated.')
    return redirect('orders:cart')


@login_required
def remove_from_cart(request, item_id):
    item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    item.delete()
    messages.success(request, 'Item removed from your cart.')
    return redirect('orders:cart')


@login_required
def checkout(request):
    cart_obj = _get_cart(request)
    cart_items = cart_obj.items.select_related('product', 'product__producer')

    if not cart_items.exists():
        messages.info(request, 'Your cart is empty. Add products before checkout.')
        return redirect('orders:cart')

    subtotal = sum(item.subtotal for item in cart_items)
    commission = (subtotal * Decimal('0.05')).quantize(Decimal('0.01'))
    total = subtotal
    producers = {item.product.producer for item in cart_items}
    min_delivery = timezone.localdate() + timedelta(days=2)

    if request.method == 'POST':
        for item in cart_items:
            if item.quantity > item.product.stock_quantity:
                messages.error(request, f'Only {item.product.stock_quantity} units of {item.product.name} are available.')
                return redirect('orders:cart')

        delivery_date = request.POST.get('delivery_date') or None
        delivery_address = request.POST.get('delivery_address', '').strip()
        instructions = request.POST.get('instructions', '').strip()

        if not delivery_address or not delivery_date:
            messages.error(request, 'Please provide delivery date and address.')
        else:
            order = Order.objects.create(
                customer=request.user,
                delivery_address=delivery_address,
                delivery_date=delivery_date,
                delivery_instructions=instructions,
                status='pending',
                subtotal=subtotal,
                commission=commission,
                total=total,
            )

            producer_totals = defaultdict(lambda: Decimal('0.00'))
            for item in cart_items:
                product = item.product
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    producer=product.producer,
                    quantity=item.quantity,
                    unit_price=product.price,
                )
                producer_totals[product.producer] += item.subtotal
                product.stock_quantity = max(0, product.stock_quantity - int(item.quantity))
                product.save(update_fields=['stock_quantity'])

            created_suborders = []
            for producer, producer_subtotal in producer_totals.items():
                producer_commission = (producer_subtotal * Decimal('0.05')).quantize(Decimal('0.01'))
                suborder = SubOrder.objects.create(
                    order=order,
                    producer=producer,
                    status='pending',
                    subtotal=producer_subtotal,
                    commission=producer_commission,
                    producer_payment=producer_subtotal - producer_commission,
                    delivery_date=delivery_date,
                )
                created_suborders.append(suborder)

            cart_items.delete()
            create_notification(
                request.user,
                'Order placed successfully',
                f'Your order {order.order_number} has been placed and is waiting for producer confirmation.',
            )
            for suborder in created_suborders:
                create_notification(
                    suborder.producer.user,
                    'New incoming order',
                    f'Order {order.order_number} includes products from {suborder.producer.farm_name}.',
                )
            messages.success(request, f'Order {order.order_number} placed successfully.')
            return redirect('orders:order_detail', order_id=order.id)

    return render(request, 'orders/checkout.html', {
        'cart': cart_obj,
        'total': total,
        'subtotal': subtotal,
        'commission': commission,
        'producers': producers,
        'is_multi': len(producers) > 1,
        'min_delivery': min_delivery,
    })


@login_required
def order_history(request):
    orders = Order.objects.filter(customer=request.user)
    return render(request, 'orders/order_history.html', {'orders': orders})


@login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id, customer=request.user)
    return render(request, 'orders/order_detail.html', {'order': order})


@login_required
def producer_orders(request):
    producer = getattr(request.user, 'producer', None)
    suborders = SubOrder.objects.filter(producer=producer) if producer else SubOrder.objects.none()
    return render(request, 'orders/producer_orders.html', {'suborders': suborders})


@login_required
def bulk_order(request):
    return render(request, 'orders/bulk_order.html')


@login_required
def recurring_orders(request):
    recurring = RecurringOrder.objects.filter(customer=request.user, is_active=True)
    return render(request, 'orders/recurring_orders.html', {'recurring_orders': recurring})


@login_required
def create_recurring(request):
    cart_obj = _get_cart(request)
    if request.method == 'POST':
        recurring = RecurringOrder.objects.create(
            customer=request.user,
            name=request.POST.get('name', 'Recurring Order'),
            frequency=request.POST.get('frequency', 'weekly'),
            next_delivery_date=request.POST.get('next_delivery_date') or None,
            delivery_instructions=request.POST.get('instructions', ''),
        )
        for item in cart_obj.items.select_related('product'):
            RecurringOrderItem.objects.create(
                recurring_order=recurring,
                product=item.product,
                quantity=item.quantity,
            )
        create_notification(
            request.user,
            'Recurring order created',
            f'Your recurring order "{recurring.name}" has been created.',
        )
        messages.success(request, 'Recurring order created.')
        return redirect('orders:recurring_orders')

    return render(request, 'orders/create_recurring.html', {
        'cart': cart_obj,
        'min_date': timezone.localdate() + timedelta(days=7),
    })


@login_required
def cancel_recurring_order(request, recurring_id):
    recurring = get_object_or_404(RecurringOrder, id=recurring_id, customer=request.user)
    recurring.is_active = False
    recurring.save(update_fields=['is_active'])
    create_notification(
        request.user,
        'Recurring order cancelled',
        f'Your recurring order "{recurring.name}" has been cancelled.',
    )
    messages.success(request, 'Recurring order cancelled.')
    return redirect('orders:recurring_orders')


@login_required
def update_order_status(request, suborder_id):
    suborder = get_object_or_404(SubOrder, id=suborder_id)
    producer = getattr(request.user, 'producer', None)
    if producer and suborder.producer_id == producer.id and request.method == 'POST':
        allowed_statuses = {'confirmed', 'cancelled', 'processing', 'delivered'}
        requested_status = request.POST.get('status', suborder.status)
        if requested_status in allowed_statuses:
            suborder.status = requested_status
            suborder.save(update_fields=['status'])
            order_statuses = list(suborder.order.suborders.values_list('status', flat=True))
            if all(status == 'cancelled' for status in order_statuses):
                suborder.order.status = 'cancelled'
            elif all(status == 'delivered' for status in order_statuses):
                suborder.order.status = 'delivered'
            elif any(status in {'confirmed', 'processing', 'delivered'} for status in order_statuses):
                suborder.order.status = 'processing'
            suborder.order.save(update_fields=['status'])
            create_notification(
                suborder.order.customer,
                'Order status updated',
                f'{suborder.producer.farm_name} updated order {suborder.order.order_number} to {suborder.get_status_display()}.',
            )
        else:
            messages.error(request, 'Invalid order status.')
            return redirect('orders:producer_orders')
        messages.success(request, 'Order status updated.')
    return redirect('orders:producer_orders')
