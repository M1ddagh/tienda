from django.shortcuts import render, HttpResponse 
#from servicios.models import Servicio /lo mude al views de servicios

def home(request):
    return render(request,'proyectoWebApp/home.html')

"""def servicios(request):
    servicios= Servicio.objects.all()
    return render(request,'proyectoWebApp/servicios.html', {'servicios':servicios})   |lo mude al views de servicio"""

"""def tienda(request): tambien fue mudado
    return render(request,'proyectoWebApp/tienda.html')"""

"""def blog(request): fue mudado al views de la app blog 
    return render(request,'proyectoWebApp/blog.html')
"""
"""def contacto(request): fue mudado al views de contacto
    return render(request,'proyectoWebApp/contacto.html')"""