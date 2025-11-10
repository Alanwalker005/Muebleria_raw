from datetime import date # la clase que maneja fechas 
from django.contrib import messages # modulo q muestra notificaciones de error o exito: como "prodcuto guardado"
from django.forms import modelformset_factory # funcion del modulo forms, crea clases ....como lo hace con la clase detalleFormset
from django.shortcuts import get_object_or_404, redirect, render #importa las 3 funciones del modu...buscar objetos(como cliente con id),redirifir a otra url con redirec, y render
from django.views import View # base para crear vistas  
from django.http import HttpResponse # clase del modulo http que devuelve la  respuesta http (texto/HTML)
from django.contrib.auth import authenticate, login, logout,update_session_auth_hash # las funciones para manejar la autenticación de usuarios login y logout(termina la sesioon  activa de usuario)
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
import random
from string import ascii_letters, digits
from .models import UserProfile

from apps.core.form import ClienteForm, DetalleRemitoForm, ProductoForm, ProveedorForm, RemitoForm, CategoriaForm,CrearUsuarioForm # todas las clases de Formulario (para crear,editar registros)
from .models import Categoria, DetalleRemito, Producto, Proveedor, Remito, Cliente, Usuario # los modelos
#from apps.core import models # se elimin porque es redundante , ya esta la linea anterior
from .form import EditarUsuarioForm, EditarUsuarioForm 
from apps.core import models
from django.db import transaction# modulo que  que un grupo de operaciones de DBbase de datos se completen o fallen juntas :transacciones atomicas(ej:a guardar un remito y  a descontar stock los trata como una sola unidad logica, si ocurre error en alguna deshace los cambios realizamos anteriormente)

from django.core.mail import EmailMultiAlternatives #  para enviar HTML/Texto
from django.template.loader import render_to_string # para renderizar la plantilla del correo
from django.contrib.auth import update_session_auth_hash#para mantener la sesion
from django.contrib.auth import get_user_model
from django.conf import settings # para acceder a EMAIL_HOST_USER

User = get_user_model()# definir la varieable user para instanciar el get user model
# _________________________________________________________________________________________________
# Templates
# _________________________________________________________________________________________________
def home(request):
    """funcion que muestra la pagina principal, el catalogo publico. Muestra la  lista de productos activos 
    y maneja el filtrado, la busqueda y el ordenamiento de los ítems 
    basado en los parametros get recibidos en la url(busqueda:?q,filtrado:?categoria=1, ordenamiento:?orden=precio_mayor)
    Retorna un HttpResponse que  renderiza la plantilla 'home.html' con el contexto( conla lista de productos filtrados y ordenados)
    """
    
    
    query = request.GET.get('q', '').strip() #request.GET (diccionario de django): accede a losparametros que vienen en la url despues de "?"...get('q', '')(metodo del diccionario):pide al diccionario que busque la clave 'q' (de query busqueda),si no existe en la url (o esta vacia), devuelve una cadena vacia (''). Strip es el metodo string q eliminia los espacios en blanco
    categoria_id = request.GET.get('categoria') #le asigna a la variable lo qeue el diccionario tiene como valor asociado a la clave 'categoria'
    orden = request.GET.get('orden') # guarda el parametro 'orden' de la url para saber como ordenar (por nombre , precio etc)

    items = Producto.objects.select_related('categoria', 'proveedor').filter(activo=True) #guarda todos los productos activos y precarga la informacion de categoria y proveedor para optimizar el rendimiento(haciendo una sola consulta a la base)

    if query:# si  la variable query ( el texto de busqueda) tiene contenido, aplica el filtro y solo incluye productos con el  nombre contiene el texto de query, el__icontains operado que ignora mayus y minus
        items = items.filter(nombre__icontains=query)

    if categoria_id and categoria_id.isdigit():# si categoria_id tiene contenido y el contenido son numero(el metodo isdigit devuelve true si lo son), en items carga los productos  que pasen el filtro(donde categoria_id coincida con el valor de url)
        items = items.filter(categoria_id=categoria_id)
        items = items.filter(categoria_id=categoria_id)

     # ordenamiento:
    # segun  el parametro 'orden' (en la url) ordena los productos

    if orden == 'nombre_asc':
        # ordena por nombre (ascendente)
        items = items.order_by('nombre')
    elif orden == 'nombre_desc':
        # ordena por nombre (descendente z-a por el signo -)
        items = items.order_by('-nombre')
    elif orden == 'precio_menor':
        #ordena por precio(ascendente)
        items = items.order_by('precio')
    elif orden == 'precio_mayor':
        # ordena por precio (descendente)
        items = items.order_by('-precio')
    elif orden == 'stock':
        #ordena por stock descendente() mas disponible a menos disponible)
        items = items.order_by('-stock')

    categorias = Categoria.objects.all() #obtiene todas las categorias para ser leidas por el template(menu despegable)

    contexto = {
        'items': items,
        'query': query,
        'categoria_id': categoria_id,
        'categorias': categorias
    }

    return render(request, 'home.html', contexto)



def loginView(request):
    """ funcion que maneja la autenticacion de los usuarios. Procesa las credenciales (post)  y si son validas inicia secion , 
     o muestra formulario vacio(get), o si la autenticacon falla lanza un  mensaje de error 
     Retorna un HttpResponse que  redirige al dashboard si el login es valido o  renderiza login.html con un mensaje de error
     """
    contexto={}
    # print(request.GET)
    if request.method == "POST":# si el metodo es post(cuando usuario envia el form de inicio de sesion) 
        # se capturan los datos enviados por post, para usarlos en la autenticacion
        username = request.POST.get("username") # se obtiene el nombre de usuario del formulario
        password = request.POST.get("password") # se obtiene la contraseña del formulario

        user = authenticate(request, username=username, password=password)
        if user is not None:# si las credenciales son validas
            login(request, user)# login es la funcion  que establece la sesion (guarda el id del usuario autenticado en request.session, por eso se pasa como parametro request)
            
            return redirect('dashboard')
           
        else:
            mensaje = "Credenciales invalidas, intente de nuevo"
            contexto = {
                'mensaje': mensaje
            }
           
        
    
    return render(request, "login.html", contexto)


def base(request):
    return render(request, "base.html")


def dashboard(request):
    """vista dashboard, esta  funcion recopila y prepara todos los datos 
        (productos, proveedores, clientes, remitos y metricas) para la visualizacion.
        Tambien se puede  filtrar la lista de productos dentro del dashboard.
        Retorna  la plantilla dashboard.html renderizada  con su  contexto(datos y metricas)
    """
    query = request.GET.get('q', '').strip()
    categoria_id = request.GET.get('categoria')
    productos = Producto.objects.select_related('categoria', 'proveedor').filter(activo=True)
    if query:
        productos = productos.filter(nombre__icontains=query)

    if categoria_id and categoria_id.isdigit():
        productos = productos.filter(categoria_id=categoria_id)
    

    total_productos = productos.count()
    stock_bajo = 0
    total_categorias = Categoria.objects.count()
    ventas = DetalleRemito.objects.select_related( 'producto', 'remito__cliente').order_by('producto__nombre') 
   
    producto_inactivo = Producto.objects.filter(activo=False)
    
    categorias = Categoria.objects.filter(activo=True)
    categorias_inactivas= Categoria.objects.filter(activo=False)

    proveedores = Proveedor.objects.filter(activo=True)
    proveedores_inactivos = Proveedor.objects.filter(activo=False)

    clientes = Cliente.objects.filter(activo=True)
    clientes_inactivos = Cliente.objects.filter(activo=False)

    remitos = Remito.objects.all().filter(activo=True) 
    remitos_inactivos = Remito.objects.filter(activo=False)

    
    usuarios_activos = Usuario.objects.filter(is_active=True) 
    usuarios_inactivos = Usuario.objects.filter(is_active=False) 
    
    

    contexto = {
        'productos': productos,
        'producto_inactivo':producto_inactivo,
        'total_productos': total_productos,
        'stock_bajo': stock_bajo,
        'total_categorias': total_categorias,
    
        'categorias': categorias,
        'categorias_inactivas': categorias_inactivas,

        'proveedores': proveedores, 
        'proveedores_inactivos' : proveedores_inactivos,

        'remitos': remitos,
        'remitos_inactivos': remitos_inactivos,

        'query': query,
        'categoria_id': categoria_id,

        'clientes': clientes,
        'clientes_inactivos' : clientes_inactivos,

        'usuarios': usuarios_activos, # Ahora 'usuario' solo contiene los activos
        'usuario_inactivos': usuarios_inactivos,

        'ventas': ventas
    }
    return render(request, 'dashboard.html', contexto)


def logoutView(request):
    """ funcion que finaliza la sesiun del usuario autenticado actualmente, usa la funcion
        logout() de django para limpiar los datos de la sesion. 
        el request contiene la sesion actual del usuario.retorna: redirige a home
    """
    logout(request)
    return redirect('home')  # redirige a home despues de cerrar sesion
# ______________________________________________________________________________________
# Producto
# _______________________________________________________________________________________

def producto_lista(request):
    """muestra la lista  de todos los productos en el inventario, la funcion trae todos los productos y
       retorna la platilla('producto_lista.html') renderizada con el contexto(los productos)
        
    """
    productos = Producto.objects.select_related('categoria', 'proveedor').all()
    return render(request, 'producto/producto_lista.html', {'productos': productos})


def ver_producto(request, pk):
    """funcion que muestra productos con sus detalles
    """
    producto = get_object_or_404(Producto, pk=pk)
    contexto = {
        'producto': producto,
        'titulo': f'Detalle del Producto: {producto.nombre}'
    }
    
    return render(request, 'producto/verProducto.html', contexto)


def producto_eliminar(request, pk):
    """elimina(desactiva el estado del producto) un producto especifico mediante la clave primaria (pk)
       si la solicitud es post le cambia el estado activo del a false y si la solicitud es get muestra una
       pagina de confirmacion. retorna: si se confirma la eliminacion(post)redirige al dashboard, sino 
       renderiza la plantilla(producto_confirmar_eliminar.html) de confirmacion(get)
    """
    producto = get_object_or_404(Producto, pk=pk)#obtiene producto por su id sino lanza el error
    if request.method == 'POST':
        producto.activo = False#aca es donde se marca el producto como inactivo, mantiendo el registro historico del producto en bd (si se usa producto.delete se elimina el registro  fisicamente)  
        producto.save()
        messages.success(request, "Producto desactivado correctamente")
        return redirect('dashboard')
    return render(request, 'producto/producto_eliminar', {'producto': producto})


def producto_agregar(request):
    """
    funcion que crea productos. procesa la solicitud, si es post valida y guarda el formulario, 
    Si la solicitud es get, muestra el formulario vacio. retorna: redirige al dashboard si el producto
    se guarda, sino renderiza producto_agregar.html mostrando el formualrio
    """
    if request.method == 'POST':
        #se intancia el fomrualrio: request.POST(contiene no,bre, stock, etc),request.FILES(contiene la imagenes) 
        form = ProductoForm(request.POST, request.FILES)
        #si es valido lo guarda, muestra el mensaje de exito y retorna al dashboard
        if form.is_valid():
            form.save()
            messages.success(request, 'Producto agregado exitosamente')
            return redirect('dashboard')
    else:
        #si metodo es get instancia un formulario vacio
        form = ProductoForm()
    return render(request, 'producto/producto_agregar.html', {'form': form})

def producto_editar(request, pk):
    """se encarga de la edicion los  producto (pk es el id del producto que se desea editar)
       cuando el request es get:carga el formualrio con los datos actuales del producto
       cuando es post: valida los datos y los guarda 
       retorna: redireciona al dashboard si los cambios se guardan 
    """
    producto = get_object_or_404(Producto, pk=pk)
    
    if request.method == 'POST':
        # se instancia el formulario con 3 parametros:request.POST(los datos enviados en el formulario),
        # request.FILES: la imagen  nueva (si se modifico),instance=producto: le dice al formulario que no cree un nuevo producto
        # sino que actualice el producto(en producto = get_object_or_404(Producto, pk=pk))

        form = ProductoForm(request.POST, request.FILES, instance=producto)
        if form.is_valid():
            form.save()
            messages.success(request, 'Producto actualizado correctamente')
            return redirect('dashboard')
    else:
        form = ProductoForm(instance=producto)
    
    return render(request, 'producto/producto_editar.html', {'form': form, 'producto': producto})

def reactivar_producto(request, pk):
    """funcion ue reactiva un producto previamente desactivado, busca el producto por su id (pk) y, si la solicitud es post  
        revierte el estado 'activo' a true. retorna: redirige al dashboard luego de  la reactivacion exitosa o si la solicitud es get
    """
    
    producto = get_object_or_404(Producto, pk=pk)

    if request.method == 'POST':
       
        producto.activo = True # marca el producto como activo
        producto.save() 
        messages.success(request, f"Producto '{producto.nombre}' reactivado correctamente")
        
        
        return redirect('dashboard')
        
    
    return redirect('dashboard')


# ____________________________________________________________________________________________________
# PROVEEDOR
# ______________________________________________________________________________________________________

def crear_proveedor(request):
    """funcion para crear proveedores, si  la solicitud es get muestra7renderiza el formulario vacio 
        y si es post valida y guarda los datos del nuevo proveedor  y redirige al dashboard
    """
    if request.method == 'POST':
        form = ProveedorForm(request.POST)# instancia el formulario con los datos enviados
        #valida, guarda y redirige al dashboard 
        if form.is_valid():
            form.save()
            messages.success(request, 'Proveedor agregado')
            return redirect('dashboard')
    else:
        form = ProveedorForm()
    return render(request, 'proveedor/crear_proveedor.html', {'form': form})

def editar_proveedor(request, pk):
    """ funcion que edita y actualiza los datos de un proveedor especifico(obtenido po el id)
    si el metodo es get muestra el formulario precargado con los datos del proveedor actual y 
    si es post valida los datos y guarda los cambios en la instancia existente
    return_ redirige al dashboard si edito correctamente o renderiza la plantilla del frmulario de edicion
    """
    proveedor = get_object_or_404(Proveedor, pk=pk)
    
    if request.method == 'POST':
        # instancia el formulario con los datos enviados en el request.POST y la instancia actual (instance=proveedor)
        form = ProveedorForm(request.POST, instance=proveedor)
        if form.is_valid():
            form.save()
            messages.success(request, 'Proveedor actualizado correctamente.')
            return redirect('dashboard')
    else:
        # crea la instancia del formulario precargado con los datos del proveedor actual
        form = ProveedorForm(instance=proveedor)
    
    return render(request, 'proveedor/editar_proveedor.html', {'form': form, 'proveedor': proveedor})

def reactivar_proveedor(request, pk):
    """
    funcion que reactiva un proveedor inactivo especifico, solo permite la accion mediante post, revirtiendo el estado 'activo' a true, 
    y regresando el proveedor a la lista principal del Dashboard
    """
    
    proveedor = get_object_or_404(Proveedor, pk=pk)#obtiene el  proveedorinactivo
    if request.method == 'POST':
        proveedor.activo = True # marca como activo
        proveedor.save()
        messages.success(request, f'Proveedor "{proveedor.nombre}" reactivado ')
        return redirect('dashboard') 
        
    
    return redirect('dashboard')

def eliminar_proveedor(request, pk):
    """funcion para eliminar un proveedor, es una eliminacion logica, le cambia
    el estado de activo a descativado"""
    proveedor = get_object_or_404(Proveedor, id=pk)
    if request.method == 'POST':
        proveedor.activo = False
        proveedor.save()
        messages.warning(request, f'El proveedor "{proveedor.nombre}" fue marcado como inactivo')
        return redirect('dashboard')
    return render(request, 'proveedor/eliminar_proveedor.html', {
        'proveedor': proveedor,
        'titulo': 'Eliminar Proveedor'
    })
def ver_proveedor(request, pk):
    """ funcion para verl al proveedor con sus detalles, obtine al proveedor(pk)
    """
    proveedor = get_object_or_404(Proveedor, pk=pk)
    contexto = {
        'proveedor': proveedor,
        'titulo': f'Detalle del Proveedor: {proveedor.nombre}'
    }
    
    return render(request, 'proveedor/ver_proveedor.html', contexto)

# _______________________________________________________________________________________________________
# CATEGORIA
# _________________________________________________________________________________________________________

def crear_categoria(request):
    """funcion que crea una categoria , la guarda , muestra mensaje de exitoy redirige a la plantilla
        para volver a crear una categoria"""
    form = CategoriaForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, f'Categoria creada correctamente')
        redirect('dashboard')
    return render(request, 'categoria/crear_categoria.html', {
        'form': form,
        'titulo': 'Crear categoría'
    })

def editar_categoria(request, pk):
    """edita una categoria especfica obtenida por id y redirige al dashboard sino
    retorna al fomualrio con los datos cargados de la categoria actual"""
    categoria = get_object_or_404(Categoria, pk=pk)
    
    if request.method == 'POST':
        form = CategoriaForm(request.POST, request.FILES, instance=categoria)
        if form.is_valid():
            form.save()
            messages.success(request, 'Categoria actualizada')
            return redirect('dashboard')
    else:
        form = CategoriaForm(instance=categoria)
    
    return render(request, 'categoria/editar_categoria.html', {'form': form, 'categoria': categoria})



def reactivar_categoria(request, pk):
    """reactiva una categoria inactiva  especifica
        y retorna al dashboard"""
    categoria= get_object_or_404(Categoria, id=pk)
    if request.method=='POST':
        categoria.activo=True
        categoria.save()
        messages.warning(request, 'Categoria reactivada')
        return redirect ('dashboard')
    return redirect('dashboard')

def eliminar_categoria(request, pk):
    """elimina una categoria especifica(obtenida por id) cambia su estado de activo a inactivo , realizando
    la eliminacion logica(desactivado). Y retorna al dashboard """
    categoria = get_object_or_404(Categoria, id=pk)
    if request.method == 'POST':
        categoria.activo = False
        categoria.save()
        messages.warning(request, f'Categoria "{categoria.nombre}" inactiva')
        return redirect('dashboard')
    return render(request, 'categoria/eliminar_categoria.html', {
        'categoria': categoria,
        'titulo': 'Eliminar Categoria'
    })

def ver_categoria(request , pk):
    """funcion que muestra a la categoria con sus detalles"""
    categoria = get_object_or_404(Categoria, pk=pk)
    contexto = {
        'categoria': categoria,
        'titulo': f'Detalle  {categoria.nombre}'
    }
    
    return render(request, 'categoria/ver_categoria.html', contexto)

# -------------------------------------------------------------------------------------------------
# REMITOS 
# ---------------------------------------------------------------------------------------------------

# def crear_remito(request):
#     """funcion que crea un nuevo remito y sus items de detalle.Maneja el formulario 8forremito) y el formSet anidado,que lo 
#         que hace:calcula el importe total sumando los subtotales de los detalles, valida el stock antes de guardar y descuenta el
#         stock del producto al finalizar.Retorno :redirige a la vista de detalle del remito o renderiza el formulario con errores
#         si falla la validacion o el stock
#     """

#     # captura la cantidad de lineas de detalle el usuario  quiere incorporar al remito (por defecto es  1)
#     cantidad = int(request.GET.get('cantidad', 1))
#     # se crea la clase del formset que genera un conjunto de formularios (DetalleRemitoForm), 
#     # añadiendo las lineas vacias como se soliciten en 'cantidad'
#     DetalleFormSet = modelformset_factory(DetalleRemito, form=DetalleRemitoForm, extra=cantidad)

#     if request.method == 'POST':
#         remito_form = RemitoForm(request.POST)# instancia el formulario maestro(la cabecera del remito)
#         # instancia el FormSet, indicanda que son registros nuevos (queryset=none)
#         formset = DetalleFormSet(request.POST, queryset=DetalleRemito.objects.none())

#         if remito_form.is_valid() and formset.is_valid():
#             # guarda el remito  en memoria (commit=False)
#             remito = remito_form.save(commit=False)
#             remito.importe_total = 0# inicializa el total
#             remito.save()# guarda en la base  para obtener el id 

#             total = 0

#             # itera sobre los detalles y valida el stock
#             for detalle in formset:

#                 # solo procesa la linea si tiene datos validos (ignora filas vacias)
#                 if detalle.cleaned_data:
#                     detalle_instance = detalle.save(commit=False)# guarda detalle en memoria(para validar el stock primero)
#                     producto = detalle_instance.producto

#                     # va stock antes de descontar
#                     if producto.stock < detalle_instance.cantidad:
#                         messages.error(request, f'Stock insuficiente para {producto.nombre}')
#                         remito.delete()
#                         return redirect('crear_remito')# vuelve a cargar el formulario

#                     # se guardan los detalles
#                     detalle_instance.remito = remito
#                     detalle_instance.precio_unitario = producto.precio
#                     detalle_instance.save()

#                     # descuenta el  stock
#                     producto.stock -= detalle_instance.cantidad
#                     producto.save()

#                     total += detalle_instance.subtotal()

#             remito.importe_total = total
#             remito.save()

#             messages.success(request, 'Remito ceado')
#             return redirect('crear_remito')
#     else:
#         remito_form = RemitoForm()
#         formset = DetalleFormSet(queryset=DetalleRemito.objects.none())

#     return render(request, 'remito/crear_Remito.html', {
#         'remito_form': remito_form,
#         'formset': formset,
#         'cantidad': cantidad
#     })

def crear_remito(request):
    cantidad = int(request.GET.get('cantidad', 1))
    DetalleFormSet = modelformset_factory(DetalleRemito, form=DetalleRemitoForm, extra=cantidad)

    if request.method == 'POST':
        remito_form = RemitoForm(request.POST)
        formset = DetalleFormSet(request.POST, queryset=DetalleRemito.objects.none())

        if remito_form.is_valid() and formset.is_valid():
            remito = remito_form.save(commit=False)
            remito.importe_total = 0
            remito.activo = True
            remito.save()

            total = 0
            for detalle in formset:
                if detalle.cleaned_data:
                    detalle_instance = detalle.save(commit=False)
                    producto = detalle_instance.producto

                    if producto.stock < detalle_instance.cantidad:
                        messages.error(request, f'Stock insuficiente para {producto.nombre}')
                        remito.delete()
                        return redirect('crear_remito')

                    detalle_instance.remito = remito
                    detalle_instance.precio_unitario = producto.precio
                    detalle_instance.save()

                    producto.stock -= detalle_instance.cantidad
                    producto.save()

                    total += detalle_instance.subtotal()

            remito.importe_total = total
            remito.save()

            # ✅ Envío de correo electrónico
            try:
                cliente_email = remito.cliente.email  # asumimos que Cliente tiene campo 'email'

                contexto_email = {
                    'cliente': remito.cliente.nombre,
                    'fecha': remito.fecha,
                    'importe_total': remito.importe_total,
                    'detalles': remito.detalles.all(),
                    'remito_id': remito.id,
                }

                # Renderiza un HTML (podés crearlo en templates/emails/remito_generado.html)
                html_content = render_to_string('emails/email_remito.html', contexto_email)

                email_obj = EmailMultiAlternatives(
                    subject=f"Nuevo Remito #{remito.id}",
                    body=f"Estimado {remito.cliente.nombre}, se ha generado su remito #{remito.id} por un total de ${remito.importe_total}.",
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    to=[cliente_email]
                )
                email_obj.attach_alternative(html_content, "text/html")
                email_obj.send()

                messages.success(request, 'Remito creado y correo enviado correctamente.')
                print("Se creó el remito", remito.id, remito.activo)

            except Exception as e:
                messages.warning(request, f'Remito creado, pero no se pudo enviar el correo: {e}')

            return redirect('crear_remito')

    else:
        remito_form = RemitoForm()
        formset = DetalleFormSet(queryset=DetalleRemito.objects.none())

    return render(request, 'remito/crear_Remito.html', {
        'remito_form': remito_form,
        'formset': formset,
        'cantidad': cantidad
    })

def editar_remito(request, pk):
    remito = get_object_or_404(Remito, id=pk)
    DetalleFormSet = modelformset_factory(DetalleRemito, form=DetalleRemitoForm, extra=0, can_delete=True)
    detalles_existentes = DetalleRemito.objects.filter(remito=remito)

    if request.method == 'POST':
        remito_form = RemitoForm(request.POST, instance=remito)
        formset = DetalleFormSet(request.POST, queryset=detalles_existentes)

        if remito_form.is_valid() and formset.is_valid():
            remito = remito_form.save(commit=False)
            remito.importe_total = 0
            remito.save()

            total = 0
            for detalle in formset:
                if detalle.cleaned_data:
                    if detalle.cleaned_data.get('DELETE'):
                        producto = detalle.instance.producto
                        producto.stock += detalle.instance.cantidad
                        producto.save()
                        detalle.instance.delete()
                        continue

                    detalle_instance = detalle.save(commit=False)
                    producto = detalle_instance.producto

                    cantidad_anterior = DetalleRemito.objects.get(pk=detalle.instance.pk).cantidad if detalle.instance.pk else 0
                    nueva_cantidad = detalle_instance.cantidad
                    diferencia = nueva_cantidad - cantidad_anterior

                    if producto.stock < diferencia:
                        messages.error(request, f'Stock insuficiente')
                        return redirect('editar_remito', pk=remito.id)

                    detalle_instance.remito = remito
                    detalle_instance.precio_unitario = producto.precio
                    detalle_instance.save()

                    producto.stock -= diferencia
                    producto.save()

                    total += detalle_instance.subtotal()

            remito.importe_total = total
            remito.save()

            # ✅ Envío de correo al cliente notificando la edición
            try:
                cliente_email = remito.cliente.email  # Asegurate de tener este campo en el modelo Cliente

                contexto_email = {
                    'cliente': remito.cliente.nombre,
                    'fecha': remito.fecha,
                    'importe_total': remito.importe_total,
                    'detalles': remito.detalles.all(),
                    'remito_id': remito.id,
                }

                html_content = render_to_string('emails/email_remito_editado.html', contexto_email)

                email_obj = EmailMultiAlternatives(
                    subject=f"Actualización de Remito #{remito.id}",
                    body=f"Estimado {remito.cliente.nombre}, su remito #{remito.id} ha sido actualizado. Total actualizado: ${remito.importe_total}.",
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    to=[cliente_email]
                )
                email_obj.attach_alternative(html_content, "text/html")
                email_obj.send()

                messages.success(request, 'Remito actualizado y correo enviado correctamente.')

            except Exception as e:
                messages.warning(request, f'Remito actualizado, pero no se pudo enviar el correo: {e}')

            return redirect('dashboard')
    else:
        remito_form = RemitoForm(instance=remito)
        formset = DetalleFormSet(queryset=detalles_existentes)

    return render(request, 'remito/crear_Remito.html', {
        'remito_form': remito_form,
        'formset': formset,
        'cantidad': detalles_existentes.count(),
        'editar': True,
        'remito_id': remito.id
    })

def eliminar_remito(request, pk):
    remito = get_object_or_404(Remito, pk=pk)

    if request.method == 'POST':
        remito.activo = False  
        remito.save()          
        messages.success(request, f'Remito del cliente "{remito.cliente.nombre}" eliminado ')
        return redirect('dashboard')

    return render(request, 'remito/eliminar_remito.html', {'remito': remito})

def reactivar_remito(request, pk):
    remito= get_object_or_404(Remito, id=pk)
    if request.method=='POST':
        remito.activo=True
        remito.save()
        messages.warning(request, 'Remito reactivado')
        return redirect ('dashboard')
    return redirect('dashboard')


# Ver remito
def ver_remito(request, remito_id):
    remito = get_object_or_404(Remito, id=remito_id)
    detalles = remito.detalles.all()
    return render(request, 'remito/ver_remito.html', {'remito': remito, 'detalles': detalles}) 


# _______________________________________________________________________________________________
#CLIENTE
# ________________________________________________________________________________________________

def crear_cliente(request):
    if request.method == 'POST':
        form = ClienteForm(request.POST)
        if form.is_valid():
            cliente = form.save()
            messages.success(request, f'Se creo el cliente: {cliente.nombre}')
            return redirect('crear_cliente')
    else:
        form = ClienteForm()

    return render(request, 'cliente/crear_cliente.html', {
        'form': form,
        'titulo': 'Agregar Cliente'
    })

def ver_cliente(request, pk):
    cliente = get_object_or_404(Cliente, id=pk)
    contexto = {
        'cliente': cliente,
        'titulo': f'Detalle del cliente: {cliente.nombre}'
    }
    return render(request, 'cliente/ver_cliente.html', contexto)


def editar_cliente(request, pk):
    cliente = get_object_or_404(Cliente, pk=pk)
    
    if request.method == 'POST':
        # el post, llena el formulario con datos nuevos y la instancia existente
        form = ClienteForm(request.POST, instance=cliente)
        if form.is_valid():
            form.save()
            messages.success(request, f'Cliente "{cliente.nombre}" editado con exito')
            
            return redirect('dashboard') 
    else:
        # el get, muestra el formulario con los datos actuales
        form = ClienteForm(instance=cliente)
    
    contexto = {
        'form': form,
        'cliente': cliente,
        'titulo': f'Editar Cliente: {cliente.nombre}'
    }
    return render(request, 'cliente/editar_cliente.html', contexto)

def eliminar_cliente(request, pk):
    """ funcion que elimina un client especifico (pk)"""
    cliente = get_object_or_404(Cliente, pk=pk) 
    
    if request.method == 'POST':
        cliente.activo = False
        cliente.save()
        
        
        messages.success(request, f'Cliente "{cliente.nombre}" desactivado ')
    
        return redirect('dashboard') 
        
    else:
        return redirect('dashboard')
    
def reactivar_cliente(request, pk):
    
    cliente = get_object_or_404(Cliente, pk=pk)#obtiene el cliente inactivo
    if request.method == 'POST':
        cliente.activo = True # marca como activo
        cliente.save()
        messages.success(request, f'Cliente "{cliente.nombre}" reactivado ')
        return redirect('dashboard') 
        
    
    return redirect('dashboard')

    
# ______________________________________________________________________________________________
# USUARIO
# ______________________________________________________________________________________________

def crear_usuario(request):
    
    
    # verifica si el usuario no esta logueado
    if not request.user.is_authenticated:
        return redirect('login') 
        
    # verificar si el usuario no tiene los permisos requeridos ( si es is_superuser o  is_staff)
    if not (request.user.is_superuser or request.user.is_staff):
        # si no es superusuario ni Staff lo  redirige al dashboard 
        messages.error(request, 'No tienes permiso para crear usuarios')
        return redirect('dashboard')
        
    #  se ejecuta si el usuario tiene permiso
    if request.method == 'POST':
        form = CrearUsuarioForm(request.POST)
        if form.is_valid():
            
            # 1. Guardar el nuevo usuario y capturar la instancia
            usuario_creado = form.save()
            
            # 2. Forzar la creación del Perfil y activar la bandera
            try:
                # Si por alguna razón (signals) ya tiene perfil, lo editamos.
                usuario_creado.profile.primer_ingreso = True
                usuario_creado.profile.save()
            except UserProfile.DoesNotExist:
                # Si no tiene perfil (lo más probable), lo creamos con bandera True.
                UserProfile.objects.create(user=usuario_creado, primer_ingreso=True)
            messages.success(request, f'Usuario {form.cleaned_data["username"]} Creado correctamente. Debe cambiar su contraseña al iniciar sesion')
            return redirect('dashboard')
    else:
        form = CrearUsuarioForm()
    
    contexto = {'form': form, 'titulo': 'Alta de Nuevo Usuario'}
    return render(request, 'usuario/crear_usuario.html', contexto)


def editar_usuario(request, pk):
    # obtiene la  instancia del usuario especifico
    usuario = get_object_or_404(Usuario, pk=pk)
    
    if request.method == 'POST':
        form = EditarUsuarioForm(request.POST, instance=usuario)
        
        if form.is_valid():
            #guardar en memoria paracambiar los datos antes de guardarlo en la base de datos
            user_instance = form.save(commit=False)
            
            
            # si el campo fue marcado en el formulario y existe en cleaned_data:
            if 'es_superusuario' in form.cleaned_data:
                es_superusuario_value = form.cleaned_data['es_superusuario']
                user_instance.is_superuser = es_superusuario_value
                user_instance.is_staff = es_superusuario_value 

            user_instance.save() 
            
            
            messages.success(request, 'Usuario actualizado correctamente')
            return redirect('dashboard')
            
    else:
        
        form = EditarUsuarioForm(instance=usuario)

    return render(request, 'usuario/editar_usuario.html', {'form': form, 'usuario': usuario, 'titulo': f'Editar Usuario: {usuario.username}'})



def eliminar_usuario(request, pk):
    """ Función que desactiva (elimina lógicamente) un usuario específico. """
    usuario = get_object_or_404(Usuario, pk=pk) 
    
    if request.method == 'POST':
        usuario.is_active = False
        usuario.activo = False 
        
        usuario.save() 
        
        
        messages.success(request, f"Usuario '{usuario.username}' desactivado ")
        
        return redirect('dashboard') 
        
   
    return render(request, 'usuario/eliminar_usuario.html', {'usuario': usuario})

def reactivar_usuario(request, pk):
    """funcion que reactiva un usuario previamente desactivado, cambia los campos 'is_active' y 'activo' a True 
    """
   
    usuario = get_object_or_404(Usuario, pk=pk)
    
   
    if request.method == 'POST':
        
      
        usuario.is_active = True  
        usuario.activo = True     
        
        usuario.save() 
        
        messages.success(request, f"Usuario '{usuario.username}' reactivado correctamente.")
        
        
        return redirect('dashboard')
   
    return redirect('dashboard')

def ver_usuario(request, pk):
    """
    
    """
   
    usuario = get_object_or_404(Usuario, pk=pk)
    
    contexto = {
        'usuario': usuario,
        'titulo': f'Detalle del Usuario: {usuario.username}'
    }
    
    return render(request, 'usuario/ver_usuario.html', contexto)
##########################

def generar_contrasena_temporal(longitud=8):
    """funcion que genera  contraseña alfanumerica """
    caracteres = ascii_letters + digits
    nueva_pass = "".join(random.choice(caracteres) for i in range(longitud))
    return nueva_pass

def cambiar_contrasena(request):
    
    if not request.user.is_authenticated:
        return redirect('login')
        
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            # accede y desactiva la bandera en el Perfil
            # si el usuario fue forzado a cambiar la contraseña (primer_ingreso esta en el profile)
            if user.profile.primer_ingreso:
                
                #desactiva la bandera
                user.profile.primer_ingreso = False
                
                # guardar el objeto profile (no el objeto user)
                user.profile.save() 
            
            # mantiene al usuario logueado despue que cambio la
            messages.success(request, 'Contraseña  actualizada')
            
            return redirect('dashboard')
            
    else:
       #inicializa el formulario para el usuario logueado
        form = PasswordChangeForm(request.user)

    contexto = {'form': form, 'titulo': 'Cambiar Contraseña'}
    return render(request, 'usuario/cambiar_contrasena.html', contexto)

def recuperar_contrasena(request):
    """ funcion que gestiona la solicitude de recuperacion , genera una clave
    activando el userprofile y manda el mail
    
    """
    if request.method == "POST":
        email = request.POST.get('email')
        
        try:
            usuario = User.objects.get(email=email)
            
            with transaction.atomic():
                #genera la contraseña y actualiza
                nueva_pass = generar_contrasena_temporal(longitud=8)
                usuario.set_password(nueva_pass) 
                usuario.save() 
                
                # forza el cambiio al activar la bandera
                usuario.profile.primer_ingreso = True
                usuario.profile.save() 
                
                # envio de correo
                contexto_email = {
                    'usuario_nombre': usuario.username,
                    'nueva_pass': nueva_pass,
                }
                
              
                html_content = render_to_string('emails/correo.html', contexto_email)
                
                email_obj = EmailMultiAlternatives(
                    subject="Recuperación de contraseña y acceso Temporal",
                    body=f"Nueva contraseña temporal : {nueva_pass}. Debes cambiarla al ingresar",
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    to=[email]
                )
                email_obj.attach_alternative(html_content, "text/html")
                email_obj.send() 
            
            messages.success(request, "Se ha enviado una nueva contraseña temporal a tu correo")
            
        except User.DoesNotExist:
            messages.error(request, "El correo ingresado no esta asociado a una cuenta")
        
        return redirect('login') 

    return render(request, 'usuario/recuperar_contrasena.html')