from django.db.models import Q
from django.shortcuts import render

from products.models import Category, Product

def home(request):
    products = Product.objects.select_related('producer', 'category').all()
    categories = Category.objects.all()

    search_query = request.GET.get('q', '')
    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query)
        )

    category_id = request.GET.get('category')
    selected_category = int(category_id) if category_id and category_id.isdigit() else None
    if selected_category:
        products = products.filter(category_id=selected_category)

    organic = request.GET.get('organic')
    if organic:
        products = products.filter(organic_certified=True)

    context = {
        'products': products,
        'categories': categories,
        'search_query': search_query,
        'selected_category': selected_category,
        'organic_filter': organic,
    }
    return render(request, 'core/home.html', context)

def contact(request):
    return render(request, 'core/contact.html')
