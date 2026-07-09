def importe_total(request):#creando variable global
    total=0
    if request.user.is_authenticated:
        for key, value in request.session["carro"].items():
            total=total+(float(value["precio"])*value["cantidad"])
    return {"importe_total":total}
#proyecto suspendido hasta nuevo aviso 
#login middagh contrasña middagh29s