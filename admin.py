from django.contrib import admin
from django.contrib.auth.models import User, Permission
from django.contrib.auth.admin import UserAdmin

from .models import (
    PerfilUsuario,
    Tradicion,
    Audio,
    Video,
    Gastronomia,
    Textil,
    FondoPagina,
    Artesania,
    Turismo,
    ImagenTurismo,
    CargaInicial,
    Artesano,
    Opinion,
    LogotipoSitio,
    Administrador,
)


admin.site.site_url = '/inicio/'
admin.site.site_header = "Administración de Villa 360"
admin.site.site_title = "Panel de administración"
admin.site.index_title = "Gestión de contenidos"


# ==========================================
# PERFIL DE USUARIO
# ==========================================

@admin.register(PerfilUsuario)
class PerfilUsuarioAdmin(admin.ModelAdmin):

    list_display = ("usuario", "telefono")
    search_fields = ("usuario__username", "telefono")


# ==========================================
# TRADICIONES
# ==========================================

@admin.register(Tradicion)
class TradicionAdmin(admin.ModelAdmin):

    list_display = ("nombre", "fecha")
    search_fields = ("nombre", "descripcion")
    list_filter = ("fecha",)


# ==========================================
# AUDIOS
# ==========================================

@admin.register(Audio)
class AudioAdmin(admin.ModelAdmin):

    list_display = ("nombre", "fecha_subida")
    search_fields = ("nombre", "descripcion")
    list_filter = ("fecha_subida",)


# ==========================================
# VIDEOS
# ==========================================

@admin.register(Video)
class VideoAdmin(admin.ModelAdmin):

    list_display = ("nombre", "fecha_subida")
    search_fields = ("nombre", "descripcion")
    list_filter = ("fecha_subida",)


# ==========================================
# GASTRONOMÍA
# ==========================================

@admin.register(Gastronomia)
class GastronomiaAdmin(admin.ModelAdmin):

    list_display = ("nombre", "categoria")
    search_fields = ("nombre", "descripcion")
    list_filter = ("categoria",)


# ==========================================
# TEXTILES
# ==========================================

@admin.register(Textil)
class TextilAdmin(admin.ModelAdmin):

    list_display = ("nombre",)
    search_fields = ("nombre", "descripcion")


# ==========================================
# FONDOS DE PÁGINAS
# ==========================================

@admin.register(FondoPagina)
class FondoPaginaAdmin(admin.ModelAdmin):

    list_display = ("pagina", "descripcion")
    list_filter = ("pagina",)
    search_fields = ("descripcion",)


# ==========================================
# ARTESANÍAS
# ==========================================

@admin.register(Artesania)
class ArtesaniaAdmin(admin.ModelAdmin):

    list_display = ("nombre", "categoria")
    list_filter = ("categoria",)
    search_fields = ("nombre", "descripcion", "representa")
    list_per_page = 20

    fields = (
        "nombre",
        "categoria",
        "descripcion",
        "representa",
        "imagen",
        "imagen_estatica",
    )


# ==========================================
# GALERÍA DE TURISMO
# ==========================================

class ImagenTurismoInline(admin.TabularInline):

    model = ImagenTurismo
    extra = 1
    fields = ("imagen", "imagen_estatica", "orden")


@admin.register(Turismo)
class TurismoAdmin(admin.ModelAdmin):

    list_display = ("nombre", "ubicacion", "orden")
    search_fields = ("nombre", "descripcion", "ubicacion")
    list_per_page = 20
    inlines = [ImagenTurismoInline]

    fields = (
        "nombre",
        "descripcion",
        "ubicacion",
        "mapa",
        "imagen",
        "imagen_estatica",
        "orden",
    )


# ==========================================
# CARGA INICIAL
# ==========================================

@admin.register(CargaInicial)
class CargaInicialAdmin(admin.ModelAdmin):

    list_display = ("seccion", "fecha")
    list_filter = ("seccion",)
    readonly_fields = ("fecha",)

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


# ==========================================
# ARTESANOS
# ==========================================

@admin.register(Artesano)
class ArtesanoAdmin(admin.ModelAdmin):

    list_display = (
        "nombre",
        "telefono",
        "comunidad",
        "producto",
        "correo",
    )

    search_fields = (
        "nombre",
        "telefono",
        "comunidad",
        "correo",
    )

    list_filter = ("producto", "comunidad")
    list_per_page = 20


# ==========================================
# OPINIONES Y CALIFICACIONES
# ==========================================

@admin.register(Opinion)
class OpinionAdmin(admin.ModelAdmin):

    list_display = (
        "nombre",
        "calificacion",
        "correo",
        "fecha",
    )

    search_fields = (
        "nombre",
        "correo",
        "comentario",
    )

    list_filter = (
        "calificacion",
        "fecha",
    )

    readonly_fields = ("fecha",)
    list_per_page = 20


# ==========================================
# LOGOTIPO PRINCIPAL DE VILLA 360
# ==========================================

@admin.register(LogotipoSitio)
class LogotipoSitioAdmin(admin.ModelAdmin):

    list_display = (
        "nombre",
        "activo",
        "fecha_actualizacion",
    )

    list_filter = ("activo",)
    search_fields = ("nombre",)
    list_editable = ("activo",)

    fields = (
        "nombre",
        "imagen",
        "activo",
        "fecha_actualizacion",
    )

    readonly_fields = ("fecha_actualizacion",)


# ==========================================
# SEPARAR USUARIOS Y ADMINISTRADORES
# ==========================================

# Quitar el registro original de User para personalizarlo.
admin.site.unregister(User)


# ==========================================
# USUARIOS NORMALES
# ==========================================

@admin.register(User)
class UsuarioNormalAdmin(UserAdmin):

    list_display = (
        "username",
        "first_name",
        "email",
        "is_active",
    )

    search_fields = (
        "username",
        "first_name",
        "email",
    )

    ordering = ("username",)

    fieldsets = (
        ("Cuenta", {
            "fields": ("username", "password")
        }),
        ("Información personal", {
            "fields": ("first_name", "last_name", "email")
        }),
        ("Estado", {
            "fields": ("is_active",)
        }),
        ("Fechas", {
            "fields": ("last_login", "date_joined")
        }),
    )

    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": (
                "username",
                "password1",
                "password2",
            ),
        }),
    )

    readonly_fields = ("last_login", "date_joined")

    def get_queryset(self, request):
        return super().get_queryset(request).filter(
            is_staff=False,
            is_superuser=False
        )

    def save_model(self, request, obj, form, change):
        obj.is_staff = False
        obj.is_superuser = False
        super().save_model(request, obj, form, change)

    def has_module_permission(self, request):
        return request.user.is_staff

    def has_view_permission(self, request, obj=None):
        return request.user.is_staff

    def has_add_permission(self, request):
        return request.user.is_staff

    def has_change_permission(self, request, obj=None):
        return request.user.is_staff

    def has_delete_permission(self, request, obj=None):
        return request.user.is_staff


# ==========================================
# ADMINISTRADORES DE VILLA 360
# ==========================================

@admin.register(Administrador)
class AdministradorAdmin(UserAdmin):

    list_display = (
        "username",
        "first_name",
        "email",
        "is_active",
    )

    search_fields = (
        "username",
        "first_name",
        "email",
    )

    ordering = ("username",)

    fieldsets = (
        ("Cuenta", {
            "fields": ("username", "password")
        }),
        ("Información personal", {
            "fields": ("first_name", "last_name", "email")
        }),
        ("Estado", {
            "fields": ("is_active",)
        }),
        ("Fechas", {
            "fields": ("last_login", "date_joined")
        }),
    )

    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": (
                "username",
                "password1",
                "password2",
            ),
        }),
    )

    readonly_fields = ("last_login", "date_joined")

    def get_queryset(self, request):
      return super().get_queryset(request).filter(
        is_staff=True,
        is_superuser=False
    )

    def save_model(self, request, obj, form, change):
        obj.is_staff = True

        super().save_model(request, obj, form, change)

        # Asignar permisos para administrar los contenidos
        # de la aplicación principal de Villa 360.
        permisos = Permission.objects.filter(
            content_type__app_label="principal"
        )

        obj.user_permissions.set(permisos)

    def has_module_permission(self, request):
      return request.user.is_superuser
    
    def has_view_permission(self, request, obj=None):
       return request.user.is_superuser

    def has_add_permission(self, request):
        return request.user.is_superuser

    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser

# ==========================================
# ORGANIZAR USUARIOS Y ADMINISTRADORES
# DENTRO DE AUTENTICACIÓN Y AUTORIZACIÓN
# ==========================================

_get_app_list_original = admin.site.get_app_list


def villa360_get_app_list(request, app_label=None):

    aplicaciones = _get_app_list_original(request)

    autenticacion = next(
        (app for app in aplicaciones if app["app_label"] == "auth"),
        None
    )

    principal = next(
        (app for app in aplicaciones if app["app_label"] == "principal"),
        None
    )

    if autenticacion and principal:

        administradores = [
            modelo for modelo in principal["models"]
            if modelo["object_name"] == "Administrador"
        ]

        principal["models"] = [
            modelo for modelo in principal["models"]
            if modelo["object_name"] != "Administrador"
        ]

        autenticacion["models"].extend(administradores)

        autenticacion["models"].sort(
            key=lambda modelo: modelo["name"].lower()
        )

    if app_label is not None:
        return [
            app for app in aplicaciones
            if app["app_label"] == app_label
        ]

    return aplicaciones


admin.site.get_app_list = villa360_get_app_list