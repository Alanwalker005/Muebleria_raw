
from django.shortcuts import redirect
from django.urls import reverse
from .models import UserProfile

#middleware se ejecuta  en todas las paginas , aplica regla de seguridad global:
#si detecta que un usuario tiene una contraseña temporal (primer_ingreso = true), le bloquea 
# el acceso a cualquier otra parte del sitio y lo redirige al formulario cambiar_contraseña

#para activac middleware hay que añadirle la ruta al  settings.py


#froma manual con user.is_authenticated:

#def dashboard(request):
# if request.user.is_authenticated and request.user.primer_ingreso:
# return redirect('cambiar_contrasena')

class ForzarCambioContrasenaMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated:
            
           
            try:
                # accede al perfil del usuario logueado
                perfil = request.user.profile 
                
                #redireige (solo si el perfil existe y la bandera es True)
                if perfil.primer_ingreso and request.path != reverse('cambiar_contrasena'):
                    return redirect('cambiar_contrasena')
                    
            except UserProfile.DoesNotExist:
                # si el perfil no esxiste o estaba ya creado lo  crear inmediatamente
                # le pone el primera conexion en falsepara que el usuario pueda navegar hasta que recupere la clave
                UserProfile.objects.create(user=request.user, primer_ingreso=False) 
                
                

        response = self.get_response(request)
        return response
    
    #def dashboard(request):
# if request.user.is_authenticated and request.user.primer_ingreso:
# return redirect('cambiar_contrasena')

# if request.user.is_authethicated:
# if request.user.primer_ingreso:
# #redirecciona a cambiar passwoer
# else:
# redirecciona a dashboard