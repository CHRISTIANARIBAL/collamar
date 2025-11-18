from django import forms
from .models import *

class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        exclude = ['total_price', 'user', 'date_ordered']  # Exclude total_price

class ProductForm(forms.ModelForm):
    category = forms.CharField(
        label="Category",
        required=False,
        widget=forms.TextInput(attrs={
            "class": "border border-gray-300 rounded-md px-3 py-2 w-full",
            "placeholder": "Type or select a category..."
        })
    )

    class Meta:
        model = Product
        fields = ['name', 'description', 'price', 'stock', 'image', 'category']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'border border-gray-300 rounded-md px-3 py-2 w-full'}),
            'description': forms.Textarea(attrs={'class': 'border border-gray-300 rounded-md px-3 py-2 w-full', 'rows': 4}),
            'price': forms.NumberInput(attrs={'class': 'border border-gray-300 rounded-md px-3 py-2 w-full'}),
            'stock': forms.NumberInput(attrs={'class': 'border border-gray-300 rounded-md px-3 py-2 w-full'}),
            'image': forms.ClearableFileInput(attrs={'class': 'border border-gray-300 rounded-md px-3 py-2 w-full'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 🔧 Add the datalist link dynamically
        self.fields['category'].widget.attrs['list'] = 'category-list'
