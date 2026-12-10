from django.db import models
from django.contrib.auth.models import User


class PerfilUsuario(models.Model):
    usuario = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='perfil'
    )
    telefono = models.CharField(
        max_length=10,
        verbose_name='Teléfono'
    )

    class Meta:
        verbose_name = "Perfil de usuario"
        verbose_name_plural = "Perfiles de usuario"

    def __str__(self):
        return self.usuario.username


class Tradicion(models.Model):
    nombre = models.CharField(max_length=150, verbose_name='Nombre de la tradición')
    descripcion = models.TextField(verbose_name='Descripción')
    fecha = models.CharField(max_length=100, blank=True, verbose_name='Fecha de celebración')
    imagen = models.ImageField(upload_to='tradiciones/', blank=True, null=True, verbose_name='Fotografía')

    class Meta:
        verbose_name = "Tradición"
        verbose_name_plural = "Tradiciones"

    def __str__(self):
        return self.nombre


class Audio(models.Model):
    nombre = models.CharField(max_length=150, verbose_name='Nombre del audio')
    descripcion = models.TextField(blank=True, verbose_name='Descripción')
    archivo = models.FileField(upload_to='audios/', blank=True, null=True, verbose_name='Archivo de audio')
    url = models.URLField(blank=True, null=True, verbose_name='Enlace del audio')
    fecha_subida = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de subida')

    class Meta:
        verbose_name = "Audio"
        verbose_name_plural = "Audios"

    def __str__(self):
        return self.nombre


class Video(models.Model):
    nombre = models.CharField(max_length=150, verbose_name='Nombre del video')
    descripcion = models.TextField(blank=True, verbose_name='Descripción')
    archivo = models.FileField(upload_to='videos/', blank=True, null=True, verbose_name='Archivo del video')
    url = models.URLField(blank=True, null=True, verbose_name='Enlace del video')
    fecha_subida = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de subida')

    class Meta:
        verbose_name = "Video"
        verbose_name_plural = "Videos"

    def __str__(self):
        return self.nombre


class Gastronomia(models.Model):
    CATEGORIAS = [
        ('bebidas', 'Bebidas'),
        ('postres', 'Postres'),
        ('platillos', 'Platillos'),
    ]

    nombre = models.CharField(max_length=150, verbose_name='Nombre del alimento')
    categoria = models.CharField(max_length=20, choices=CATEGORIAS, verbose_name='Categoría')
    descripcion = models.TextField(verbose_name='Descripción')
    imagen = models.ImageField(upload_to='gastronomia/', blank=True, null=True, verbose_name='Fotografía')

    class Meta:
        verbose_name = "Platillo de gastronomía"
        verbose_name_plural = "Gastronomía"

    def __str__(self):
        return self.nombre


class Textil(models.Model):
    nombre = models.CharField(max_length=150, verbose_name='Nombre del textil')
    descripcion = models.TextField(verbose_name='Descripción')
    imagen = models.ImageField(upload_to='textiles/', blank=True, null=True, verbose_name='Fotografía')

    class Meta:
        verbose_name = "Textil"
        verbose_name_plural = "Textiles"

    def __str__(self):
        return self.nombre


class FondoPagina(models.Model):
    PAGINAS = [
        ('inicio', 'Inicio'),
        ('tradiciones', 'Tradiciones'),
        ('textiles', 'Textiles'),
        ('gastronomia', 'Gastronomía'),
        ('artesanias', 'Artesanías'),
        ('turismo', 'Turismo'),
        ('artesanos', 'Artesanos'),
        ('ubicacion', 'Ubicación'),
        ('contacto', 'Contacto'),
    ]

    pagina = models.CharField(max_length=30, choices=PAGINAS, unique=True, verbose_name='Página')
    imagen = models.ImageField(upload_to='fondos/', verbose_name='Imagen de portada')
    descripcion = models.CharField(max_length=200, blank=True, verbose_name='Descripción')

    class Meta:
        verbose_name = 'Fondo de página'
        verbose_name_plural = 'Fondos de páginas'

    def __str__(self):
        return self.get_pagina_display()


class Artesania(models.Model):
    CATEGORIAS = [
        ('ceramica', 'Cerámica'),
        ('figuras', 'Figuras'),
        ('accesorios', 'Accesorios'),
        ('cesteria', 'Cestería'),
    ]

    nombre = models.CharField(max_length=150, verbose_name='Nombre de la artesanía')
    categoria = models.CharField(max_length=20, choices=CATEGORIAS, verbose_name='Categoría')
    descripcion = models.TextField(verbose_name='Descripción')
    representa = models.TextField(blank=True, verbose_name='¿Qué representa?')
    imagen = models.ImageField(upload_to='artesanias/', blank=True, null=True, verbose_name='Fotografía')
    imagen_estatica = models.CharField(max_length=255, blank=True, verbose_name='Imagen original del sitio')

    class Meta:
        verbose_name = 'Artesanía'
        verbose_name_plural = 'Artesanías'
        ordering = ['categoria', 'nombre']

    def __str__(self):
        return self.nombre


class Turismo(models.Model):
    nombre = models.CharField(max_length=150, verbose_name='Nombre del lugar')
    descripcion = models.TextField(verbose_name='Descripción')
    ubicacion = models.CharField(max_length=255, verbose_name='Ubicación')
    mapa = models.URLField(blank=True, verbose_name='Enlace de Google Maps')
    imagen = models.ImageField(upload_to='turismo/', blank=True, null=True, verbose_name='Imagen principal')
    imagen_estatica = models.CharField(max_length=255, blank=True, verbose_name='Imagen original del sitio')
    orden = models.PositiveIntegerField(default=0, verbose_name='Orden de aparición')

    class Meta:
        verbose_name = 'Lugar turístico'
        verbose_name_plural = 'Lugares turísticos'
        ordering = ['orden', 'nombre']

    def __str__(self):
        return self.nombre


class ImagenTurismo(models.Model):
    turismo = models.ForeignKey(
        Turismo,
        on_delete=models.CASCADE,
        related_name='imagenes_galeria',
        verbose_name='Lugar turístico'
    )
    imagen = models.ImageField(upload_to='turismo/galerias/', blank=True, null=True, verbose_name='Fotografía')
    imagen_estatica = models.CharField(max_length=255, blank=True, verbose_name='Imagen original del sitio')
    orden = models.PositiveIntegerField(default=0, verbose_name='Orden de aparición')

    class Meta:
        verbose_name = 'Imagen de galería'
        verbose_name_plural = 'Imágenes de galerías'
        ordering = ['orden', 'id']

    def __str__(self):
        return f'{self.turismo.nombre} - Imagen {self.orden}'


class CargaInicial(models.Model):
    SECCIONES = [
        ('tradiciones', 'Tradiciones'),
        ('gastronomia', 'Gastronomía'),
        ('textiles', 'Textiles'),
        ('artesanias', 'Artesanías'),
        ('turismo', 'Turismo'),
    ]

    seccion = models.CharField(
        max_length=30,
        choices=SECCIONES,
        unique=True,
        verbose_name='Sección cargada'
    )
    fecha = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Fecha de carga'
    )

    class Meta:
        verbose_name = 'Registro de carga inicial'
        verbose_name_plural = 'Registros de cargas iniciales'

    def __str__(self):
        return self.get_seccion_display()

class Artesano(models.Model):

    CATEGORIAS = [
        ('Ropa Mazahua', 'Ropa Mazahua'),
        ('Textiles y Bordados', 'Textiles y Bordados'),
        ('Tejidos y Manualidades', 'Tejidos y Manualidades'),
        ('Alfarería y Cerámica', 'Alfarería y Cerámica'),
        ('Artesanias de Madera', 'Artesanias de Madera'),
        ('Cestería', 'Cestería'),
        ('Accesorios', 'Accesorios'),
        ('Figuras y Adornos', 'Figuras y Adornos'),
        ('Gastronomía', 'Gastronomía'),
    ]

    nombre = models.CharField(
        max_length=150,
        verbose_name='Nombre completo'
    )

    telefono = models.CharField(
        max_length=10,
        verbose_name='Teléfono'
    )

    comunidad = models.CharField(
        max_length=150,
        verbose_name='Comunidad'
    )

    producto = models.CharField(
        max_length=30,
        choices=CATEGORIAS,
        verbose_name='Producto artesanal'
    )

    correo = models.EmailField(
        max_length=254,
        verbose_name='Correo electrónico',
        blank=True
    )

    comentario = models.TextField(
        verbose_name='Comentario o descripción'
    )

    class Meta:
        verbose_name = 'Artesano'
        verbose_name_plural = 'Artesanos'
        ordering = ['nombre']

    def __str__(self):
        return self.nombre

# ==========================================
# OPINIONES Y CALIFICACIONES DE VILLA 360
# ==========================================

class Opinion(models.Model):

    nombre = models.CharField(
        max_length=150,
        verbose_name='Nombre de la persona'
    )

    correo = models.EmailField(
        max_length=254,
        blank=True,
        verbose_name='Correo electrónico (opcional)'
    )

    calificacion = models.DecimalField(
        max_digits=2,
        decimal_places=1,
        verbose_name='Calificación en estrellas'
    )

    comentario = models.TextField(
        verbose_name='Opinión o comentario'
    )

    fecha = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Fecha de publicación'
    )

    class Meta:
        verbose_name = 'Opinión'
        verbose_name_plural = 'Opiniones'
        ordering = ['-fecha']

    def __str__(self):
        return f'{self.nombre} - {self.calificacion} estrellas'

# ==========================================
# LOGOTIPO PRINCIPAL DE VILLA 360
# ==========================================

class LogotipoSitio(models.Model):

    nombre = models.CharField(
        max_length=100,
        default='Logotipo de Villa 360',
        verbose_name='Nombre'
    )

    imagen = models.ImageField(
        upload_to='logotipos/',
        verbose_name='Imagen del logotipo'
    )

    activo = models.BooleanField(
        default=True,
        verbose_name='Logotipo activo'
    )

    fecha_actualizacion = models.DateTimeField(
        auto_now=True,
        verbose_name='Última actualización'
    )

    class Meta:
        verbose_name = 'Logotipo del sitio'
        verbose_name_plural = 'Logotipo del sitio'

    def __str__(self):
        return self.nombre

    def save(self, *args, **kwargs):
        if self.activo:
            LogotipoSitio.objects.exclude(pk=self.pk).update(activo=False)

        super().save(*args, **kwargs)

# ==========================================
# ADMINISTRADORES DE VILLA 360
# ==========================================

class Administrador(User):

    class Meta:
        proxy = True
        verbose_name = "Administrador"
        verbose_name_plural = "Administradores"