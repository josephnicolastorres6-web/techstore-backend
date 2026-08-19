from django import forms


from .models import Producto, DetalleVenta

class ProductoForm(forms.ModelForm):
    class Meta:
        model = Producto
        fields = ['categoria', 'nombre', 'precio', 'stock', 'activo']

class RegistroVentaForm(forms.ModelForm):
    class Meta:
        model = DetalleVenta
        fields = ['producto', 'cantidad']
    
    def clean(self):
        cleaned_data = super().clean()
        producto = cleaned_data.get("producto")
        cantidad = cleaned_data.get("cantidad")
        
        if producto and cantidad:
            if cantidad > producto.stock:
                raise forms.ValidationError(
                    f"No hay stock suficiente para {producto.nombre}. Stock actual: {producto.stock}"
                )
        return cleaned_data
