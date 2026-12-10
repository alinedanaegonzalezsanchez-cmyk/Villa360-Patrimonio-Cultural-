from .models import LogotipoSitio


def logotipo_sitio(request):
    return {
        "logotipo_sitio": LogotipoSitio.objects.filter(
            activo=True
        ).first()
    }