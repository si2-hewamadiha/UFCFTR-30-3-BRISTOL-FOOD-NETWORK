from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from notifications.utils import create_notification

from .forms import ProducerProductForm, ProducerProfileForm
from .models import Product, Category, Producer


def _producer_required(request):
    producer = getattr(request.user, 'producer', None)
    if producer:
        return producer
    return None

def product_list(request):
    products = Product.objects.all()
    categories = Category.objects.all()
    
    search_query = request.GET.get('q', '')
    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) | 
            Q(description__icontains=search_query)
        )
    
    category_id = request.GET.get('category')
    if category_id:
        products = products.filter(category_id=category_id)
    
    organic = request.GET.get('organic')
    if organic:
        products = products.filter(organic_certified=True)
    
    context = {
        'products': products,
        'categories': categories,
        'search_query': search_query,
        'selected_category': int(category_id) if category_id else None,
        'organic_filter': organic,
    }
    return render(request, 'products/product_list.html', context)

def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug)
    food_miles = None
    
    if request.user.is_authenticated:
        if hasattr(request.user, 'profile'):
            customer_postcode = request.user.profile.postcode
            producer_postcode = getattr(product.producer, 'postcode', '')
            if customer_postcode and producer_postcode:
                import random
                random.seed(hash(customer_postcode + producer_postcode) % 100)
                food_miles = round(random.uniform(2, 25), 1)
    
    context = {
        'product': product,
        'food_miles': food_miles,
    }
    return render(request, 'products/product_detail.html', context)

def surplus_deals(request):
    """Display surplus products with discounts"""
    from django.utils import timezone
    
    surplus_products = Product.objects.filter(
        is_surplus=True,
        surplus_expiry__gt=timezone.now(),
        stock_quantity__gt=0
    ).order_by('surplus_expiry')
    
    context = {
        'products': surplus_products,
    }
    return render(request, 'products/surplus_deals.html', context)


@login_required
def producer_dashboard(request):
    producer = _producer_required(request)
    if not producer:
        messages.error(request, 'Only producer accounts can manage products.')
        return redirect('home')

    products = Product.objects.filter(producer=producer)
    return render(request, 'products/producer_dashboard.html', {
        'producer': producer,
        'products': products,
    })


@login_required
def producer_profile(request):
    producer = _producer_required(request)
    if not producer:
        messages.error(request, 'Only producer accounts can manage producer profiles.')
        return redirect('home')

    if request.method == 'POST':
        form = ProducerProfileForm(request.POST, instance=producer)
        if form.is_valid():
            form.save()
            create_notification(
                request.user,
                'Producer profile updated',
                'Your producer profile details were updated successfully.',
            )
            messages.success(request, 'Producer profile updated.')
            return redirect('products:producer_dashboard')
    else:
        form = ProducerProfileForm(instance=producer)

    return render(request, 'products/producer_profile.html', {'form': form, 'producer': producer})


@login_required
def producer_product_create(request):
    producer = _producer_required(request)
    if not producer:
        messages.error(request, 'Only producer accounts can add products.')
        return redirect('home')

    if request.method == 'POST':
        form = ProducerProductForm(request.POST)
        if form.is_valid():
            product = form.save(commit=False)
            product.producer = producer
            product.save()
            create_notification(
                request.user,
                'Product created',
                f'{product.name} has been added to your product list.',
            )
            messages.success(request, 'Product created successfully.')
            return redirect('products:producer_dashboard')
    else:
        form = ProducerProductForm()

    return render(request, 'products/producer_product_form.html', {
        'form': form,
        'title': 'Add Product',
    })


@login_required
def producer_product_edit(request, product_id):
    producer = _producer_required(request)
    if not producer:
        messages.error(request, 'Only producer accounts can edit products.')
        return redirect('home')

    product = get_object_or_404(Product, id=product_id, producer=producer)
    if request.method == 'POST':
        form = ProducerProductForm(request.POST, instance=product)
        if form.is_valid():
            product = form.save()
            create_notification(
                request.user,
                'Product updated',
                f'{product.name} was updated successfully.',
            )
            messages.success(request, 'Product updated successfully.')
            return redirect('products:producer_dashboard')
    else:
        form = ProducerProductForm(instance=product)

    return render(request, 'products/producer_product_form.html', {
        'form': form,
        'product': product,
        'title': 'Edit Product',
    })


@login_required
def producer_product_delete(request, product_id):
    producer = _producer_required(request)
    if not producer:
        messages.error(request, 'Only producer accounts can delete products.')
        return redirect('home')

    product = get_object_or_404(Product, id=product_id, producer=producer)
    if request.method == 'POST':
        product_name = product.name
        product.delete()
        create_notification(
            request.user,
            'Product deleted',
            f'{product_name} was removed from your product list.',
        )
        messages.success(request, 'Product deleted successfully.')
        return redirect('products:producer_dashboard')

    return render(request, 'products/producer_product_confirm_delete.html', {'product': product})
