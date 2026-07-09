from django.shortcuts import render ,redirect
from .forms import FormularioContacto
from django.core.mail import EmailMessage


def contacto(request):
    Formulario_Contacto=FormularioContacto()
    if request.method=='POST':
        Formulario_Contacto=FormularioContacto(data=request.POST)
        if Formulario_Contacto.is_valid():
            nombre=request.POST.get('nombre')
            email=request.POST.get('email')
            contenido=request.POST.get('contenido')
            email=EmailMessage('Mensaje desde app Django',
            'El usuario con nombre {} con la direccion {} te escribe lo siguiente:\n\n {}'.format(nombre,email,contenido),
            '',['misaelmiddagh29@gmail.com'],reply_to=[email])

            try:
                email.send()
                return redirect("/contacto/?valido")
            except:
                return redirect("/contacto/?NoValido")


    return render(request,'contacto/contacto.html', {'miFormulario':Formulario_Contacto})

