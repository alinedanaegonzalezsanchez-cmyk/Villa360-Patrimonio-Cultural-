from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth import logout
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.views.decorators.http import require_http_methods

from .models import (
    PerfilUsuario,
    Tradicion,
    Audio,
    Video,
    Gastronomia,
    Textil,
    Artesania,
    FondoPagina,
    Turismo,
    ImagenTurismo,
    CargaInicial,
    Artesano,
    Opinion
)

import re


# ==========================================
# CARGA INICIAL: SOLAMENTE UNA VEZ
# ==========================================

def cargar_datos_una_vez(seccion, funcion_carga):

    if CargaInicial.objects.filter(seccion=seccion).exists():
        return

    with transaction.atomic():

        if CargaInicial.objects.filter(seccion=seccion).exists():
            return

        funcion_carga()

        CargaInicial.objects.create(
            seccion=seccion
        )


# ==========================================
# INICIAR SESIÓN
# ==========================================

@require_http_methods(["GET", "POST"])
def login(request):

    if request.method == "POST":

        identificador = request.POST.get("usuario", "").strip()
        contrasena = request.POST.get("contrasena", "")

        usuario_bd = User.objects.filter(
            username__iexact=identificador
        ).first()

        if usuario_bd is None:
            usuario_bd = User.objects.filter(
                email__iexact=identificador
            ).first()

        if usuario_bd:
            usuario_autenticado = authenticate(
                request,
                username=usuario_bd.username,
                password=contrasena
            )
        else:
            usuario_autenticado = None

        if usuario_autenticado is not None:
            auth_login(request, usuario_autenticado)
            return redirect("inicio")

        messages.error(
            request,
            "El usuario, correo o contraseña son incorrectos."
        )

    return render(request, "index.html")


# ==========================================
# REGISTRAR CLIENTE
# ==========================================

@require_http_methods(["GET", "POST"])
def registro(request):

    if request.method == "POST":

        nombre = request.POST.get("nombre", "").strip()
        usuario = request.POST.get("usuario", "").strip()
        correo = request.POST.get("correo", "").strip().lower()
        telefono = request.POST.get("telefono", "").strip()
        contrasena = request.POST.get("contrasena", "")
        confirmar = request.POST.get("confirmarContrasena", "")

        if not all([
            nombre, usuario, correo, telefono,
            contrasena, confirmar
        ]):
            messages.error(
                request,
                "Todos los campos son obligatorios."
            )
            return render(request, "registro_login.html")

        if len(nombre.split()) < 2:
            messages.error(
                request,
                "Escribe tu nombre y al menos un apellido."
            )
            return render(request, "registro_login.html")

        if not re.fullmatch(r"[0-9]{10}", telefono):
            messages.error(
                request,
                "El teléfono debe contener exactamente 10 dígitos."
            )
            return render(request, "registro_login.html")

        if contrasena != confirmar:
            messages.error(
                request,
                "Las contraseñas no coinciden."
            )
            return render(request, "registro_login.html")

        segura = (
            len(contrasena) >= 8
            and re.search(r"[A-Z]", contrasena)
            and re.search(r"[a-z]", contrasena)
            and re.search(r"[0-9]", contrasena)
            and re.search(r"[^A-Za-z0-9]", contrasena)
        )

        if not segura:
            messages.error(
                request,
                "La contraseña debe tener al menos 8 caracteres, "
                "una mayúscula, una minúscula, un número "
                "y un carácter especial."
            )
            return render(request, "registro_login.html")

        if User.objects.filter(username__iexact=usuario).exists():
            messages.error(
                request,
                "Ese nombre de usuario ya está registrado."
            )
            return render(request, "registro_login.html")

        if User.objects.filter(email__iexact=correo).exists():
            messages.error(
                request,
                "Ese correo electrónico ya está registrado."
            )
            return render(request, "registro_login.html")

        try:
            validate_password(contrasena)

            with transaction.atomic():

                nuevo_usuario = User.objects.create_user(
                    username=usuario,
                    email=correo,
                    password=contrasena,
                    first_name=nombre
                )

                PerfilUsuario.objects.create(
                    usuario=nuevo_usuario,
                    telefono=telefono
                )

            messages.success(
                request,
                "¡Tu registro se realizó correctamente! "
                "Ahora puedes iniciar sesión."
            )

            return redirect("login")

        except ValidationError as error:
            for mensaje in error.messages:
                messages.error(request, mensaje)

        except IntegrityError:
            messages.error(
                request,
                "No se pudo completar el registro. "
                "Verifica tus datos."
            )

    return render(request, "registro_login.html")


# ==========================================
# PÁGINA PRINCIPAL
# ==========================================

def inicio(request):

    if not request.user.is_authenticated:
        messages.warning(
            request,
            "Debes iniciar sesión para ingresar."
        )
        return redirect("login")

    fondo = FondoPagina.objects.filter(
        pagina="inicio"
    ).first()

    return render(
        request,
        "inicio.html",
        {
            "fondo": fondo
        }
    )


# ==========================================
# CERRAR SESIÓN
# ==========================================

def cerrar_sesion(request):

    logout(request)

    messages.success(
        request,
        "Has cerrado sesión correctamente."
    )

    return redirect("login")


# ==========================================
# TRADICIONES, AUDIOS Y VIDEOS
# ==========================================

def tradiciones(request):

    if not request.user.is_authenticated:
        messages.warning(
            request,
            "Debes iniciar sesión para ingresar."
        )
        return redirect("login")

    # Tradiciones iniciales
    tradiciones_iniciales = [
        {
            "nombre": "Día de Muertos mazahua",
            "descripcion": (
                "El Día de Muertos es una de las celebraciones "
                "más importantes de la cultura mazahua. Las familias "
                "recuerdan a sus seres queridos colocando ofrendas "
                "con alimentos, flores, veladoras y fotografías."
            ),
            "fecha": "1 y 2 de noviembre"
        },
        {
            "nombre": "Día de la Candelaria",
            "descripcion": (
                "El 2 de febrero se celebra el Día de la Candelaria. "
                "Las familias acostumbran preparar tamales y llevar "
                "al Niño Dios a bendecir."
            ),
            "fecha": "2 de febrero"
        },
        {
            "nombre": "Día de la Santa Cruz",
            "descripcion": (
                "El 3 de mayo se celebra el Día de la Santa Cruz. "
                "En algunas comunidades se colocan cruces adornadas "
                "con flores en los terrenos de cultivo."
            ),
            "fecha": "3 de mayo"
        },
        {
            "nombre": "Fiesta de San Isidro Labrador",
            "descripcion": (
                "Esta celebración está relacionada con la agricultura. "
                "Las familias agradecen por las cosechas y piden buenas "
                "lluvias para sus cultivos."
            ),
            "fecha": "15 de mayo"
        },
        {
            "nombre": "Fiestas patronales",
            "descripcion": (
                "Las comunidades de Villa de Allende celebran sus fiestas "
                "patronales con misas, música, danzas, procesiones y "
                "convivencias entre las familias."
            ),
            "fecha": "Durante el año"
        },
        {
            "nombre": "Navidad y posadas",
            "descripcion": (
                "Durante diciembre las familias celebran la Navidad "
                "mediante posadas, cantos, reuniones, alimentos "
                "tradicionales y actividades religiosas."
            ),
            "fecha": "Diciembre"
        }
    ]

    # Registrar los datos iniciales una sola vez
    def cargar_tradiciones():

        for tradicion in tradiciones_iniciales:
            Tradicion.objects.get_or_create(
                nombre=tradicion["nombre"],
                defaults={
                    "descripcion": tradicion["descripcion"],
                    "fecha": tradicion["fecha"]
                }
            )

    cargar_datos_una_vez(
        "tradiciones",
        cargar_tradiciones
    )

    # Consultar tradiciones
    lista_tradiciones = Tradicion.objects.all().order_by("id")

    # Consultar audios
    lista_audios = Audio.objects.all().order_by("id")

    # Consultar videos
    lista_videos = Video.objects.all().order_by("id")

    # Consultar fondo administrado
    fondo = FondoPagina.objects.filter(
        pagina="tradiciones"
    ).first()

    return render(
        request,
        "tradiciones.html",
        {
            "tradiciones": lista_tradiciones,
            "audios": lista_audios,
            "videos": lista_videos,
            "fondo": fondo
        }
    )

# ==========================================
# GASTRONOMÍA
# ==========================================

def gastronomia(request):

    if not request.user.is_authenticated:
        messages.warning(
            request,
            "Debes iniciar sesión para ingresar."
        )
        return redirect("login")

    alimentos_iniciales = [

        # BEBIDAS
        ("Atole de masa", "bebidas",
         "Bebida tradicional preparada a base de maíz."),

        ("Atole agrio", "bebidas",
         "Atole de sabor ligeramente ácido elaborado con maíz."),

        ("Atole de zarzamora", "bebidas",
         "Atole preparado con el sabor de la zarzamora."),

        ("Atole de pinole", "bebidas",
         "Bebida caliente elaborada con pinole."),

        ("Champurrado", "bebidas",
         "Bebida caliente preparada con maíz y chocolate."),

        ("Atole blanco", "bebidas",
         "Atole elaborado principalmente con masa de maíz."),

        ("Agua de frutas", "bebidas",
         "Bebida refrescante preparada con frutas de temporada."),

        ("Sende", "bebidas",
         "Bebida tradicional de maíz mencionada en la gastronomía mazahua."),

        # POSTRES
        ("Chilacayote con pinole", "postres",
         "Preparación dulce elaborada con chilacayote y pinole."),

        ("Dulce de calabaza", "postres",
         "Postre tradicional preparado con calabaza."),

        ("Tamales rosas con pasas", "postres",
         "Tamales dulces de color rosa con pasas."),

        ("Tamales de piña", "postres",
         "Tamales dulces preparados con piña."),

        ("Dulce de higo", "postres",
         "Preparación dulce elaborada con higos."),

        ("Dulce de pera", "postres",
         "Postre preparado con peras."),

        ("Dulce de manzana", "postres",
         "Preparación dulce elaborada con manzanas."),

        ("Dulce de durazno", "postres",
         "Postre preparado con duraznos."),

        # PLATILLOS
        ("Mole rojo con guajolote", "platillos",
         "Preparación de mole rojo acompañada de guajolote."),

        ("Mole verde con pollo", "platillos",
         "Platillo preparado con mole verde y pollo."),

        ("Tamales de carne de puerco", "platillos",
         "Tamales de masa rellenos de carne de puerco."),

        ("Papas con nopales", "platillos",
         "Guiso preparado con papas y nopales."),

        ("Tacos de quelites", "platillos",
         "Tacos preparados con quelites de la región."),

        ("Gorditas de haba", "platillos",
         "Gorditas elaboradas con haba."),

        ("Revoltijo", "platillos",
         "Guiso regional que puede prepararse con romeritos y otros ingredientes."),

        ("Tortillas de maíz", "platillos",
         "Alimento tradicional elaborado con masa de maíz."),
    ]

    def cargar_gastronomia():

        for nombre, categoria, descripcion in alimentos_iniciales:

            Gastronomia.objects.get_or_create(
                nombre=nombre,
                categoria=categoria,
                defaults={
                    "descripcion": descripcion
                }
            )

    cargar_datos_una_vez(
        "gastronomia",
        cargar_gastronomia
    )

    bebidas = Gastronomia.objects.filter(
        categoria="bebidas"
    ).order_by("id")

    postres = Gastronomia.objects.filter(
        categoria="postres"
    ).order_by("id")

    platillos = Gastronomia.objects.filter(
        categoria="platillos"
    ).order_by("id")

    fondo = FondoPagina.objects.filter(
        pagina="gastronomia"
    ).first()

    return render(
        request,
        "gastronomia.html",
        {
            "bebidas": bebidas,
            "postres": postres,
            "platillos": platillos,
            "fondo": fondo
        }
    )
# ==========================================
# TEXTILES MAZAHUAS
# ==========================================

def textiles(request):

    if not request.user.is_authenticated:
        messages.warning(
            request,
            "Debes iniciar sesión para ingresar."
        )
        return redirect("login")

    textiles_iniciales = [
        (
            "Rebozo Mazahua",
            "Prenda tradicional elaborada mediante técnicas de tejido y decorada con diseños representativos de la cultura mazahua."
        ),
        (
            "Falda Mazahua",
            "Prenda tradicional femenina que forma parte de la vestimenta mazahua y destaca por sus colores y diseños."
        ),
        (
            "Huipil",
            "Prenda tradicional confeccionada con telas bordadas que representan parte de la identidad cultural."
        ),
        (
            "Servilletas Bordadas",
            "Textiles elaborados y decorados con bordados que representan flores, figuras y diseños tradicionales."
        ),
        (
            "Faja Mazahua",
            "Pieza textil tejida que se utiliza como parte de la vestimenta tradicional mazahua."
        ),
        (
            "Mandil Bordado",
            "Prenda decorada con bordados y diseños coloridos, elaborada como parte de las tradiciones textiles."
        ),
        (
            "Quechquémitl",
            "Prenda tradicional de forma triangular que se utiliza sobre los hombros y puede llevar bordados."
        ),
        (
            "Morral Mazahua",
            "Bolsa textil elaborada mediante técnicas de tejido y utilizada para transportar objetos."
        ),
        (
            "Cobija de Lana",
            "Textil elaborado con lana, utilizado para protegerse del frío y conservar las técnicas artesanales."
        ),
        (
            "Mantel Bordado",
            "Pieza textil decorativa que puede presentar bordados de flores y figuras tradicionales."
        )
    ]

    def cargar_textiles():

        for nombre, descripcion in textiles_iniciales:

            Textil.objects.get_or_create(
                nombre=nombre,
                defaults={
                    "descripcion": descripcion
                }
            )

    cargar_datos_una_vez(
        "textiles",
        cargar_textiles
    )

    lista_textiles = Textil.objects.all().order_by("id")

    fondo = FondoPagina.objects.filter(
        pagina="textiles"
    ).first()

    return render(
        request,
        "textiles.html",
        {
            "textiles": lista_textiles,
            "fondo": fondo
        }
    )


# ==========================================
# ARTESANÍAS MAZAHUAS
# ==========================================

def artesanias(request):

    if not request.user.is_authenticated:
        messages.warning(
            request,
            "Debes iniciar sesión para ingresar."
        )
        return redirect("login")

    artesanias_iniciales = [

        # CERÁMICA
        (
            "Ollas de barro", "ceramica",
            "Se utilizan para preparar y conservar diferentes alimentos. Su elaboración requiere trabajo manual y conocimientos artesanales.",
            "La tradición y los conocimientos transmitidos entre generaciones.",
            "Imagenes/oyas de barro.jpeg"
        ),
        (
            "Cazuelas de barro", "ceramica",
            "Son recipientes utilizados para preparar diferentes alimentos y forman parte del trabajo tradicional con barro.",
            "La relación entre la artesanía y la vida cotidiana.",
            "Imagenes/cazuelas de barro.jpeg"
        ),
        (
            "Jarrones de barro", "ceramica",
            "Se utilizan como objetos decorativos. Sus formas y diseños muestran la creatividad de quienes trabajan el barro.",
            "La creatividad y el trabajo manual.",
            "Imagenes/Jarrones viejos de barro.jpeg"
        ),
        (
            "Platos de barro", "ceramica",
            "Pueden utilizarse en la vida cotidiana y también como piezas decorativas.",
            "La conservación de técnicas tradicionales.",
            "Imagenes/Platos de barro.jpeg"
        ),
        (
            "Macetas de barro", "ceramica",
            "Son recipientes elaborados artesanalmente que se utilizan para colocar plantas y flores. Sus diseños pueden variar y aportar un toque natural y decorativo a los espacios.",
            "La conexión con la naturaleza y la creatividad de los artesanos.",
            
        ),
        (
            "Tazas de barro", "ceramica",
            "Son piezas artesanales utilizadas para servir bebidas. Se elaboran con barro y pueden tener diferentes formas, tamaños y decoraciones",
            "La tradición, la creatividad y el trabajo artesanal",
            "Imagenes/jarrones-barro.jpg"
        ),

        # FIGURAS
        (
            "Muñecas mazahuas", "figuras",
            "Pueden representar elementos relacionados con la vestimenta y la identidad cultural mazahua.",
            "La identidad y las tradiciones comunitarias.",
            "Imagenes/Muñecas mazahua.jpeg"
        ),
        (
            "Figuras de mujeres mazahuas", "figuras",
            "Representan a mujeres con elementos de la vestimenta tradicional.",
            "La vestimenta y la identidad cultural.",
            "Imagenes/Figuras de mujeres mazahuas.jpeg"
        ),
        (
            "Figuras de animales", "figuras",
            "Son piezas decorativas que muestran la creatividad de las personas artesanas.",
            "La creatividad y la relación con el entorno natural.",
            "Imagenes/Figuras mazahua2.jpeg"
        ),
        (
            "Figuras tradicionales de barro", "figuras",
            "Pueden representar personas, animales y elementos de la vida cotidiana.",
            "El trabajo manual y las expresiones artesanales.",
            "Imagenes/Figuras mazahua.jpeg"
        ),
        (
            "Muñecas artesanales", "figuras",
            "Son figuras elaboradas con diferentes materiales y detalles decorativos.",
            "La creatividad artesanal.",
            "Imagenes/Muñecas mazahua3.jpeg"
        ),
        (
            "Adornos de animales", "figuras",
            "Son figuras que pueden utilizarse para decorar espacios y representar elementos de la naturaleza.",
            "La imaginación y el arte popular.",
            "Imagenes/Figuras mazhaua2.jpeg"
        ),

        # ACCESORIOS
        (
            "Collares", "accesorios",
            "Pueden elaborarse con diferentes materiales, colores y diseños.",
            "La creatividad y el trabajo manual.",
            "Imagenes/Coyares mazahua.jpeg"
        ),
        (
            "Pulseras", "accesorios",
            "Presentan diferentes combinaciones de colores y diseños elaborados artesanalmente.",
            "La creatividad de las personas artesanas.",
            "Imagenes/Pulseras mazahua.jpeg"
        ),
        (
            "Aretes", "accesorios",
            "Pueden incluir diferentes formas, colores y materiales.",
            "La elaboración manual de accesorios.",
            "Imagenes/Aretes mazahua 2.jpeg"
        ),
        (
            "Adornos artesanales", "accesorios",
            "Son accesorios que pueden complementar la vestimenta mediante diferentes diseños.",
            "La expresión artística y personal.",
            "Imagenes/Coyar mazahua.jpeg"
        ),
        (
            "Accesorios decorativos", "accesorios",
            "Son piezas que pueden elaborarse combinando colores y materiales diversos.",
            "La habilidad y creatividad artesanal.",
            "Imagenes/Pulseras mazahua.jpeg"
        ),

        # CESTERÍA
        (
            "Canastas", "cesteria",
            "Son recipientes elaborados mediante técnicas de tejido. Pueden utilizarse para transportar o almacenar productos.",
            "El trabajo artesanal y el aprovechamiento de materiales naturales.",
            "Imagenes/Canastas.jpeg"
        ),
        (
            "Tortilleros", "cesteria",
            "Son recipientes que pueden utilizarse para guardar tortillas y conservarlas durante las comidas.",
            "Las técnicas tradicionales de tejido y la vida cotidiana.",
            "Imagenes/Tortilleros.jpeg"
        ),
        (
            "Chiquihuites", "cesteria",
            "Son recipientes tejidos que pueden utilizarse para guardar o transportar diferentes productos.",
            "El conocimiento artesanal y el uso de materiales naturales.",
            "Imagenes/Chiquihuites.jpeg"
        ),
        (
            "Petates", "cesteria",
            "Son piezas tejidas que pueden tener diferentes usos dentro de la vida cotidiana.",
            "Las técnicas tradicionales de tejido.",
            "Imagenes/Petates mazahuas.jpeg"
        ),
        (
            "Cestos artesanales", "cesteria",
            "Son recipientes tejidos que pueden utilizarse para organizar y guardar objetos.",
            "La utilidad de las técnicas de tejido.",
            "Imagenes/Cestos artesanales.jpeg"
        ),
        (
            "Recipientes tejidos", "cesteria",
            "Son piezas elaboradas con técnicas manuales y materiales apropiados para el tejido.",
            "La conservación de conocimientos artesanales.",
            "Imagenes/2mg.jpeg"
        ),
    ]

    def cargar_artesanias():

        for (
            nombre,
            categoria,
            descripcion,
            representa,
            imagen
        ) in artesanias_iniciales:

            Artesania.objects.get_or_create(
                nombre=nombre,
                categoria=categoria,
                defaults={
                    "descripcion": descripcion,
                    "representa": representa,
                    "imagen_estatica": imagen
                }
            )

    cargar_datos_una_vez(
        "artesanias",
        cargar_artesanias
    )

    lista_artesanias = Artesania.objects.all().order_by("id")

    fondo = FondoPagina.objects.filter(
        pagina="artesanias"
    ).first()

    return render(
        request,
        "artesanias.html",
        {
            "artesanias": lista_artesanias,
            "fondo": fondo
        }
    )


# ==========================================
# TURISMO DE VILLA DE ALLENDE
# ==========================================

def turismo(request):

    if not request.user.is_authenticated:
        messages.warning(
            request,
            "Debes iniciar sesión para ingresar."
        )
        return redirect("login")

    lugares_iniciales = [
        {
            "nombre": "🦋 Parque Nacional Bosencheve",
            "descripcion": (
                "Área natural protegida que destaca por sus bosques, "
                "paisajes y cuerpos de agua. Cuenta con lugares como "
                "la Laguna Verde y la Laguna Seca, además de una gran "
                "variedad de aves y naturaleza."
            ),
            "ubicacion": (
                "Comunidad de Bosencheve, Villa de Allende, "
                "Estado de México."
            ),
            "mapa": (
                "https://www.google.com/maps/search/?api=1&query="
                "Parque+Nacional+Bosencheve+Villa+de+Allende"
            ),
            "imagen_estatica": "Imagenes/Parque bosencheve 5.jpeg",
            "galeria": [
                "Imagenes/Parque bosencheve 1.jpeg",
                "Imagenes/Parque bosencheve 2.jpeg",
                "Imagenes/Parque bosencheve 4.jpeg",
                "Imagenes/Parque bosencheve 3.jpeg",
            ]
        },
        {
            "nombre": "🦋 Mariposa Monarca",
            "descripcion": (
                "La mariposa monarca es una especie migratoria que "
                "llega cada año a los bosques de oyamel y pino del "
                "Estado de México y Michoacán. Villa de Allende forma "
                "parte de la región de la Reserva de la Biosfera "
                "Mariposa Monarca."
            ),
            "ubicacion": (
                "Zona de Cerro Pelón, entre San José Villa de Allende "
                "y Donato Guerra, Estado de México."
            ),
            "mapa": (
                "https://www.google.com/maps/search/?api=1&query="
                "Santuario+Cerro+Pelon+Mariposa+Monarca+Estado+de+Mexico"
            ),
            "imagen_estatica": "Imagenes/mariposa-monarca.jpg",
            "galeria": [
                "Imagenes/mariposa-monarca.jpg",
                "Imagenes/mariposa-monarca2.jpg",
                "Imagenes/mariposa-monarca3.jpg",
                "Imagenes/mariposa-monarca4.jpg",
                "Imagenes/mariposa-monarca5.jpg",
                "Imagenes/mariposa-monarca6.jpg",
                "Imagenes/mariposa-monarca7.jpg",
                "Imagenes/mariposa-monarca8.jpg",
            ]
        },
        {
            "nombre": "🏰 Valle Escondido de la Hacienda",
            "descripcion": (
                "Lugar conocido por su construcción de estilo "
                "castillo, sus jardines y sus paisajes."
            ),
            "ubicacion": (
                "Ampliación Berros, Villa de Allende, Estado de México."
            ),
            "mapa": (
                "https://www.google.com/maps/search/?api=1&query="
                "Valle+Escondido+de+la+Hacienda+Villa+de+Allende"
            ),
            "imagen_estatica": "Imagenes/valle-escondido.jpg",
            "galeria": [
                "Imagenes/valle-escondido.jpg",
                "Imagenes/valle-escondido2.jpg",
                "Imagenes/valle-escondido3.jpg",
            ]
        },
        {
            "nombre": "💧 Chalmita de San Ildefonso",
            "descripcion": (
                "Lugar regional de recreación y convivencia que "
                "destaca por sus alrededores naturales."
            ),
            "ubicacion": (
                "Zona de San Ildefonso, Villa de Allende, "
                "Estado de México."
            ),
            "mapa": (
                "https://www.google.com/maps/search/?api=1&query="
                "Chalmita+San+Ildefonso+Villa+de+Allende"
            ),
            "imagen_estatica": "Imagenes/chalmita.jpg",
            "galeria": [
                "Imagenes/chalmita.jpg",
                "Imagenes/chalmita2.jpg",
                "Imagenes/chalmita3.jpg",
            ]
        },
        {
            "nombre": "🌲 La Charca de Cabecera de Indígenas",
            "descripcion": (
                "Conoce La Charca de Cabecera de Indígenas "
                "y disfruta de su entorno natural."
            ),
            "ubicacion": (
                "Cabecera de Indígenas, Villa de Allende, "
                "Estado de México."
            ),
            "mapa": (
                "https://www.google.com/maps/search/?api=1&query="
                "La+Charca+Cabecera+de+Indigenas+Villa+de+Allende"
            ),
            "imagen_estatica": "Imagenes/Fondo turismo.jpeg",
            "galeria": []
        },
        {
            "nombre": "⛪ Parroquia de San José",
            "descripcion": (
                "Espacio representativo del centro municipal, "
                "relacionado con las celebraciones religiosas "
                "y las tradiciones de la comunidad."
            ),
            "ubicacion": (
                "Centro de San José Villa de Allende, "
                "Estado de México."
            ),
            "mapa": (
                "https://www.google.com/maps/search/?api=1&query="
                "Parroquia+San+Jose+Villa+de+Allende+Estado+de+Mexico"
            ),
            "imagen_estatica": "Imagenes/parroquia-san-jose.jpg",
            "galeria": [
                "Imagenes/parroquia-san-jose.jpg",
                "Imagenes/parroquia-san-jose2.jpg",
                "Imagenes/parroquia-san-jose3.jpg",
            ]
        },
    ]

    def cargar_turismo():

        for datos in lugares_iniciales:

            lugar, creado = Turismo.objects.get_or_create(
                nombre=datos["nombre"],
                defaults={
                    "descripcion": datos["descripcion"],
                    "ubicacion": datos["ubicacion"],
                    "mapa": datos["mapa"],
                    "imagen_estatica": datos["imagen_estatica"]
                }
            )

            # Crear galería únicamente para lugares nuevos.
            # No reponer imágenes eliminadas por el administrador.

            if creado:

                for indice, ruta_imagen in enumerate(
                    datos["galeria"],
                    start=1
                ):

                    ImagenTurismo.objects.create(
                        turismo=lugar,
                        imagen_estatica=ruta_imagen,
                        orden=indice
                    )

    cargar_datos_una_vez(
        "turismo",
        cargar_turismo
    )

    lista_lugares = Turismo.objects.prefetch_related(
        "imagenes_galeria"
    ).all()

    fondo = FondoPagina.objects.filter(
        pagina="turismo"
    ).first()

    return render(
        request,
        "turismo.html",
        {
            "lugares": lista_lugares,
            "fondo": fondo
        }
    )

# ==========================================
# ARTESANOS DE VILLA DE ALLENDE
# ==========================================

def artesanos(request):

    # Verificar que el usuario haya iniciado sesión
    if not request.user.is_authenticated:
        messages.warning(
            request,
            "Debes iniciar sesión para ingresar."
        )
        return redirect("login")

    # Consultar los artesanos registrados desde Django Admin
    lista_artesanos = Artesano.objects.all().order_by("nombre")

    # Obtener el fondo de portada administrado desde Django Admin
    fondo = FondoPagina.objects.filter(
        pagina="artesanos"
    ).first()

    # Mostrar la página pública de artesanos
    return render(
        request,
        "artesanos.html",
        {
            "artesanos": lista_artesanos,
            "fondo": fondo
        }
    )

# ==========================================
# OPINIONES Y CALIFICACIONES DE VILLA 360
# ==========================================

@require_http_methods(["GET", "POST"])
def contacto(request):

    if request.method == "POST":

        nombre = request.POST.get("nombre", "").strip()
        correo = request.POST.get("correo", "").strip()
        calificacion = request.POST.get("calificacion", "").strip()
        comentario = request.POST.get("comentario", "").strip()

        # Verificar campos obligatorios
        if not nombre or not calificacion or not comentario:
            messages.error(
                request,
                "Escribe tu nombre, selecciona una calificación "
                "y agrega tu opinión."
            )

        # Permitir calificaciones de media estrella
        elif calificacion not in [
            "1.0", "1.5",
            "2.0", "2.5",
            "3.0", "3.5",
            "4.0", "4.5",
            "5.0"
        ]:
            messages.error(
                request,
                "Selecciona una calificación válida de 1 a 5 estrellas."
            )

        else:

            nueva_opinion = Opinion(
                nombre=nombre,
                correo=correo,
                calificacion=calificacion,
                comentario=comentario
            )

            try:
                nueva_opinion.full_clean()
                nueva_opinion.save()

                messages.success(
                    request,
                    "¡Gracias por compartir tu opinión sobre Villa 360!"
                )

                return redirect("contacto")

            except ValidationError as error:
                for mensaje in error.messages:
                    messages.error(request, mensaje)

    # Consultar opiniones publicadas
    lista_opiniones = Opinion.objects.all().order_by("-fecha")

    # Consultar fondo de portada
    fondo = FondoPagina.objects.filter(
        pagina="contacto"
    ).first()

    return render(
        request,
        "contacto.html",
        {
            "opiniones": lista_opiniones,
            "fondo": fondo
        }
    )

# ==========================================
# UBICACIÓN DE VILLA DE ALLENDE
# ==========================================

def ubicacion(request):

    if not request.user.is_authenticated:
        messages.warning(
            request,
            "Debes iniciar sesión para ingresar."
        )
        return redirect("login")

    # Consultar el fondo administrado desde Django Admin
    fondo = FondoPagina.objects.filter(
        pagina="ubicacion"
    ).first()

    return render(
        request,
        "ubicacion.html",
        {
            "fondo": fondo
        }
    )