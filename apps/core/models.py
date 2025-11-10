
from django.db import models
from django.contrib.auth.models import AbstractUser # clase  para crear un modelo de usuario personalizado

# Productos, Proveedores, Clientes, Remitos y Detalles de Remitos


class Categoria(models.Model):
    """modelo categoria , campos nombre y estado activo"""
    nombre = models.CharField(max_length=100, unique=True)
    activo = models.BooleanField(default=True)# activo por default 

    def __str__(self):
 
        return self.nombre
    


class Proveedor(models.Model):
    """modelo proveedor , campos nombre,direccion,telefono , estado activo por defecto"""
    nombre = models.CharField(max_length=100)
    direccion = models.CharField(max_length=150)
    telefono = models.CharField(max_length=50, blank=True, null=True)
    activo = models.BooleanField(default=True)


    def __str__(self):
        return self.nombre


class Producto(models.Model):
    """modelo prodcuto con sus campos, incluyendo imagen y es estado activo
        y sus relaciones a las tabla categoria y proveedor"""
    nombre = models.CharField(max_length=100)
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    descripcion = models.TextField(blank=True, null=True)
    stock = models.PositiveIntegerField()
    stock_minimo = 0
    activo = models.BooleanField(default=True)
    # ImageField: Permite subir archivos de imagen, guardándolos en la subcarpeta 'productos/'.
    imagen = models.ImageField(upload_to='productos/',default='productos/default.jpg')
    categoria = models.ForeignKey(
        Categoria, on_delete=models.PROTECT, related_name="productos"
    )
    proveedor = models.ForeignKey(
        Proveedor, on_delete=models.PROTECT, related_name="productos"
    )

    def __str__(self):
        return f"{self.nombre} (${self.precio})"


class Cliente(models.Model):
    """modelo cliente con sus campos nombre,direccion,telefono 
    mail y estado activo por defecto"""
    nombre = models.CharField(max_length=100)
    direccion = models.CharField(max_length=150)
    telefono = models.CharField(max_length=50, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    activo = models.BooleanField(default=True)


    def __str__(self):
        return self.nombre


class Remito(models.Model):
    """modelo remito, es la cabecera del remito , muestra el nombre del cliente 
    que se va a realizar la boleta. campos fecha , imprte total y activo por defecto"""
    cliente = models.ForeignKey(
        Cliente, on_delete=models.PROTECT, related_name="remitos"
    )
    fecha = models.DateField(auto_now_add=True)
    importe_total = models.DecimalField(max_digits=12, decimal_places=2)
    activo = models.BooleanField(default=True)

    def __str__(self):
        return f"Remito #{self.id} - {self.cliente.nombre} ({self.fecha})"


class DetalleRemito(models.Model):
    """modelo detalle remito, son los detalles del remito  como producto, cantidad
        precio unitario y descripcion. retorna el subtotal de la compra"""
    remito = models.ForeignKey(
        Remito, on_delete=models.CASCADE, related_name="detalles"
    )
    producto = models.ForeignKey(
        Producto, on_delete=models.PROTECT, related_name="detalles"
    )
    cantidad = models.PositiveIntegerField()
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    descripcion = models.CharField(max_length=200, blank=True, null=True)

    def subtotal(self):
        return self.cantidad * self.precio_unitario

    def __str__(self):
        return f"{self.producto.nombre} x{self.cantidad}"
    

class Usuario(AbstractUser):
    """moedelos usuariao, lutiliza abstractUser  que hereda: username, password, is_active, is_superuser, is_staff, etc."""
    email = models.EmailField(unique=True)# unique=true (no puede haber dos usuarios con el mismo correo)
    activo = models.BooleanField(default=True)
   

    def __str__(self):
        return self.username
    
class UserProfile(models.Model):
    # el 'related_name' define como se eaccede desde el ususario: usuario.profile
    user = models.OneToOneField(
        Usuario,
        on_delete=models.CASCADE,
        related_name='profile' 
    )
    
  
    primer_ingreso = models.BooleanField(default=True) 

    def __str__(self):
        return f"Perfil de {self.user.username}"