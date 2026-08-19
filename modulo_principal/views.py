from django.shortcuts import render, redirect
from django.db import transaction
from django.contrib import messages
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from .models import Producto, Venta, DetalleVenta
from .forms import ProductoForm, RegistroVentaForm

@login_required(login_url='login')
def listar_productos(request):
    productos = Producto.objects.filter(activo=True)
    return render(request, 'modulo_principal/productos.html', {'productos': productos})

@login_required(login_url='login')
def registrar_venta(request):
    if request.method == 'POST':
        form = RegistroVentaForm(request.POST)
        if form.is_valid():
            producto = form.cleaned_data['producto']
            cantidad = form.cleaned_data['cantidad']
            
            try:
                with transaction.atomic():
                    # Crear Venta
                    venta = Venta.objects.create(
                        cliente_id=request.user.id,
                        total=0
                    )
                    
                    # Crear DetalleVenta
                    detalle = DetalleVenta(
                        venta=venta,
                        producto=producto,
                        cantidad=cantidad,
                        precio_unitario=producto.precio
                    )
                    detalle.save()
                    
                    # Actualizar Venta Total
                    venta.total = detalle.subtotal
                    venta.save()
                    
                    # Reducir Stock
                    producto.stock -= cantidad
                    producto.save()
                    
                messages.success(request, 'Venta registrada exitosamente!')
                return redirect('listar_productos')
            except Exception as e:
                messages.error(request, f'Error al procesar la venta: {str(e)}')
    else:
        form = RegistroVentaForm()
        
    return render(request, 'modulo_principal/venta.html', {'form': form})

def registro(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('listar_productos')
    else:
        form = UserCreationForm()
    return render(request, 'modulo_principal/registro.html', {'form': form})

def iniciar_sesion(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect('listar_productos')
    else:
        form = AuthenticationForm()
    return render(request, 'modulo_principal/login.html', {'form': form})

def cerrar_sesion(request):
    logout(request)
    return redirect('login')
