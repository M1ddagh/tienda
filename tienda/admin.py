from django.contrib import admin
from .models import CategoriaProd,Producto


class categoriaProdAdmin(admin.ModelAdmin):
    readonly_fields=('created','updated')

class ProducAdmin(admin.ModelAdmin):
    readonly_fields=('created','updated')

admin.site.register(CategoriaProd,categoriaProdAdmin)
admin.site.register(Producto,ProducAdmin)