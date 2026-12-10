from django.urls import path
from . import views

urlpatterns = [
    # Inicio de sesión
    path("", views.login, name="login"),

    # Registro de usuarios
    path("registro/", views.registro, name="registro"),

    # Página principal
    path("inicio/", views.inicio, name="inicio"),

    # Cerrar sesión
    path("cerrar-sesion/", views.cerrar_sesion, name="cerrar_sesion"),

    # Tradiciones
    path("tradiciones/", views.tradiciones, name="tradiciones"),

    # Audios: sección integrada en tradiciones.html
    path("audios/", views.tradiciones, name="audios"),

    # Videos: sección integrada en tradiciones.html
    path("videos/", views.tradiciones, name="videos"),

    # Gastronomía
    path("gastronomia/", views.gastronomia, name="gastronomia"),

    # Textiles mazahuas
    path("textiles/", views.textiles, name="textiles"),

    # Artesanías mazahuas
    path("artesanias/", views.artesanias, name="artesanias"),

    # Artesanos de Villa de Allende
    path("artesanos/", views.artesanos, name="artesanos"),

    # Turismo
    path("turismo/", views.turismo, name="turismo"),

    # Opiniones y calificaciones
    path("contacto/", views.contacto, name="contacto"),

    # Ubicación de Villa de Allende
    path("ubicacion/", views.ubicacion, name="ubicacion"),
]