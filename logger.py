# Importamos el módulo estándar logging para gestionar el registro de eventos y errores
import logging
# Importamos os para manejar rutas de archivos de forma compatible con cualquier sistema operativo
import os

def configurar_logger(nombre_archivo: str = "sistema_fj.log") -> logging.Logger:
    """
    Configura y retorna una instancia de Logger para registrar eventos y errores
    del sistema Software FJ en un archivo de texto plano y en consola.
    """
    # Creamos o recuperamos el logger principal identificado como 'SoftwareFJ'
    logger = logging.getLogger("SoftwareFJ")
    # Establecemos el nivel mínimo de captura en INFO (captura INFO, WARNING, ERROR y CRITICAL)
    logger.setLevel(logging.INFO)

    # Verificamos si el logger ya tiene manejadores asociados para evitar duplicar mensajes
    if not logger.handlers:
        # Definimos el formato detallado: Fecha/Hora | Nivel | Módulo | Mensaje
        formato = logging.Formatter(
            fmt="%(asctime)s | %(levelname)-8s | %(module)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )

        # Configuramos el manejador de archivo en modo 'a' (append) con codificación UTF-8
        manejador_archivo = logging.FileHandler(nombre_archivo, mode="a", encoding="utf-8")
        # Asignamos el formato definido al manejador de archivo
        manejador_archivo.setFormatter(formato)
        # Agregamos el manejador de archivo al logger
        logger.addHandler(manejador_archivo)

        # Configuramos también un manejador de consola para visualizar la ejecución en tiempo real
        manejador_consola = logging.StreamHandler()
        # Asignamos el mismo formato al manejador de consola
        manejador_consola.setFormatter(formato)
        # Agregamos el manejador de consola al logger
        logger.addHandler(manejador_consola)

    # Retornamos el objeto logger listo para ser utilizado en todo el proyecto
    return logger

# Instancia global compartida para que todos los módulos registren en el mismo archivo de logs
bitacora = configurar_logger()
