from django import forms
from .models import Categoria, Cliente, DetalleRemito, Producto, Proveedor, Remito, Usuario
from django.contrib.auth.forms import UserChangeForm # Importar el formulario de edición base
from django.contrib.auth.forms import UserCreationForm


class ProductoForm(forms.ModelForm):
    class Meta:
        model = Producto
        fields = [
            'nombre',
            'precio',
            'stock',
            # 'stock_minimo',
            'activo',
            'categoria',
            'proveedor',
            'descripcion',
            'imagen',
        ]
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre del producto'}),
            'precio': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Precio'}),
            'stock': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Stock'}),
            # 'stock_minimo': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Stock mínimo'}),
            'activo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'categoria': forms.Select(attrs={'class': 'form-control'}),
            'proveedor': forms.Select(attrs={'class': 'form-control'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Descripción del producto'}),
            'imagen': forms.ClearableFileInput(attrs={'class': 'form-control-file'}),

        }


class ClienteForm(forms.ModelForm):
    class Meta:
        model = Cliente
        fields = ['nombre', 'direccion', 'telefono', 'email','activo']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'direccion': forms.TextInput(attrs={'class': 'form-control'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'activo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

class ProveedorForm(forms.ModelForm):
    class Meta:
        model = Proveedor
        fields = ['nombre', 'direccion', 'telefono', 'activo']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'direccion': forms.TextInput(attrs={'class': 'form-control'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control'}),
            'activo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

class CategoriaForm(forms.ModelForm):
    class Meta:
        model = Categoria
        fields = ['nombre','activo']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'activo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

class RemitoForm(forms.ModelForm):
    class Meta:
        model = Remito
        fields = ['cliente','activo']
        widgets = {
            'cliente': forms.Select(attrs={'class': 'form-select'}),
            'activo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),

        }


class DetalleRemitoForm(forms.ModelForm):
    class Meta:
        model = DetalleRemito
        fields = ['producto', 'cantidad', 'descripcion']
        widgets = {
            'producto': forms.Select(attrs={'class': 'form-select'}),
            'cantidad': forms.NumberInput(attrs={'class': 'form-control'}),
            'descripcion': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Opcional'}),
        }


class CrearUsuarioForm(UserCreationForm):


        # no estan en el bloque class Meta porque se estaa sobrescribiendo o añadiendo campos directamente a la clase CrearUsuarioForm
        email = forms.EmailField(required=True)#campo de correo electrónico al formulario y lo hace obligatorio, ya que UserCreationForm generalmente no lo exige por defecto
        es_superusuario = forms.BooleanField(required=False, label='¿Es superusuario?')#: Añade la casilla de verificación necesaria para que un administrador pueda otorgar permisos de Superusuario al nuevo registro.
        

        class Meta:
            model = Usuario
            fields = [
                'username', 
                'email', 
         
        ]
        
        def save(self, commit=True):
            """sobrescribe el metodo save para guardar campos personalizados y activa banderas"""
        
        # lama al guardado original
            user = super().save(commit=False)
        
        
            user.activo = True 

        # asigna permisos si la casilla fue marcada
            if self.cleaned_data.get('es_superusuario'):
                user.is_superuser = True
                user.is_staff = True
            
        # activa la bandera de cambio forzado de contraseña 
            user.primer_ingreso = True 
        
            if commit:
                user.save()
            
            return user

class EditarUsuarioForm(UserChangeForm):
    """formulario para editar la informacion de un Usuario existente
    """
    class Meta:
        model = Usuario
        # campos que el administrador puede modificar:
        
        fields = (
            'username', 
            'email', 
            'activo',        
            'is_superuser',  
            'is_staff',
            

        
        )
        exclude = ('password',)
        