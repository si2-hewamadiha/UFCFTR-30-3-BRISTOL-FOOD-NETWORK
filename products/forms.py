from django import forms
from django.utils.text import slugify

from .models import Product, Producer


class ProducerProfileForm(forms.ModelForm):
    class Meta:
        model = Producer
        fields = ['farm_name', 'farm_description', 'address', 'postcode', 'phone']
        widgets = {
            'farm_name': forms.TextInput(attrs={'class': 'form-control'}),
            'farm_description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'postcode': forms.TextInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
        }


class ProducerProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            'category',
            'name',
            'description',
            'price',
            'unit',
            'stock_quantity',
            'availability_status',
            'organic_certified',
            'allergen_info',
            'season_start_month',
            'season_end_month',
            'is_surplus',
            'surplus_discount',
            'surplus_expiry',
        ]
        widgets = {
            'category': forms.Select(attrs={'class': 'form-select'}),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'unit': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'kg, box, bunch'}),
            'stock_quantity': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'availability_status': forms.Select(attrs={'class': 'form-select'}),
            'organic_certified': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'allergen_info': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'season_start_month': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 12}),
            'season_end_month': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 12}),
            'is_surplus': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'surplus_discount': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'surplus_expiry': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['category'].required = False
        self.fields['is_surplus'].label = 'Mark as Fresh Saver deal'
        self.fields['surplus_discount'].label = 'Fresh Saver discount (%)'
        self.fields['surplus_expiry'].label = 'Fresh Saver expiry'

    def save(self, commit=True):
        product = super().save(commit=False)
        if not product.slug:
            base_slug = slugify(product.name)
            slug = base_slug
            counter = 1
            while Product.objects.filter(slug=slug).exclude(pk=product.pk).exists():
                counter += 1
                slug = f'{base_slug}-{counter}'
            product.slug = slug
        if commit:
            product.save()
            self.save_m2m()
        return product
