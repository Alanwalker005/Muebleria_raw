from django.urls import path
from . import views

urlpatterns = [

path('', views.home, name='home'),
path('login/', views.loginView, name='login'),
path('base/', views.base, name='base'),
path('dashboard/', views.dashboard, name='dashboard'),
path('logout/', views.logoutView, name='logout'),



# Rutas para gestionar productos
path('producto/agregar/', views.producto_agregar, name='producto_agregar'),
path('producto/editar/<int:pk>/', views.producto_editar, name='producto_editar'),
path('producto/eliminar/<int:pk>/', views.producto_eliminar, name='producto_eliminar'),
path('producto/lista/', views.producto_lista, name='producto_lista'),
path('producto/crear_remito/', views.crear_remito, name='crear_remito'),
path('producto/crear_cliente/', views.crear_cliente, name='crear_cliente'),
path('producto/ver/<int:pk>', views.ver_producto, name='ver_producto'),
path('producto/reactivar/<int:pk>/', views.reactivar_producto, name='reactivar_producto'),

# Rutas para gestionar categoria
path('categoria/crear_categoria/',views.crear_categoria,name='crear_categoria'),
path('categoria/editar_categoria/<int:pk>/', views.editar_categoria, name='editar_categoria'),
path('categoria/eliminar_categoria/<int:pk>/', views.eliminar_categoria, name= 'eliminar_categoria'),
path('categoria/ver_categoria/<int:pk>/', views.ver_categoria, name='ver_categoria'),
path('categoria/reactivar/<int:pk>/', views.reactivar_categoria, name='reactivar_categoria'),

# Ruta para generar provedores
path('proveedor/crear_proveedor/', views.crear_proveedor, name='crear_proveedor'),
path('proveedor/editar_proveedor/<int:pk>/',views.editar_proveedor,name='editar_proveedor'),
path('proveedor/eliminar_proveedor/<int:pk>/',views.eliminar_proveedor,name='eliminar_proveedor'),
path('proveedor/reactivar/<int:pk>/', views.reactivar_proveedor, name='reactivar_proveedor'),
path('proveedor/ver_proveedor/<int:pk>/', views.ver_proveedor, name='ver_proveedor'),

# Rutas para gestionar clientes
path('cliente/crear_cliente/',views.crear_cliente,name='crear_cliente'),
path('cliente/editar_cliente/<int:pk>/', views.editar_cliente, name='editar_cliente'),
path('cliente/ver_cliente/<int:pk>/', views.ver_cliente, name='ver_cliente'),
path('cliente/eliminar_cliente/<int:pk>/', views.eliminar_cliente, name= 'eliminar_cliente'),
path('cliente/reactivar/<int:pk>/', views.reactivar_cliente, name='reactivar_cliente'),

path('remito/crear_remito/', views.crear_remito, name='crear_remito'),
path('remito/ver_remito/<int:remito_id>/', views.ver_remito, name='ver_remito'),
path('remito/editar_remito/<int:pk>/', views.editar_remito, name='editar_remito'),
path('remito/eliminar_remito/<int:pk>/', views.eliminar_remito, name= 'eliminar_remito'),
path('remito/reactivar/<int:pk>/', views.reactivar_remito, name='reactivar_remito'),


# Rutas para gestionar usuarios 

path('usuario/crear/', views.crear_usuario, name='crear_usuario'),
path('usuario/editar_usuario/<int:pk>/', views.editar_usuario, name='editar_usuario'),
path('usuario/eliminar_usuario/<int:pk>/', views.eliminar_usuario, name= 'eliminar_usuario'),
path('usuario/ver_usuario/<int:pk>/', views.ver_usuario, name='ver_usuario'),
path('usuario/reactivar/<int:pk>/', views.reactivar_usuario, name='reactivar_usuario'),
path('usuario/cambiar_contrasena/', views.cambiar_contrasena, name='cambiar_contrasena'),
path('usuario/recuperar_contrasena/', views.recuperar_contrasena, name='recuperar_contrasena'),


]
