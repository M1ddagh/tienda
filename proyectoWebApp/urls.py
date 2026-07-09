from django.urls import path
from proyectoWebApp import views
from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [
    path('',views.home, name='Home'),
    #path('servicios/',views.servicios, name='Servicios'), fue mudado a urls de servicios
    #path('tienda/',views.tienda, name='Tienda'),
    #path('blog/',views.blog, name='Blog'), fue mudado a urls de blog
    #path('contacto/',views.contacto, name='Contacto'), fue mudado a urls de contacto


]

urlpatterns+=static(settings.MEDIA_URL,document_root=settings.MEDIA_ROOT)