# Definimos la excepción base del sistema heredando de la clase nativa Exception
class ErrorSoftwareFJ(Exception):
    """Excepción base para todos los errores controlados dentro de Software FJ."""

    def __init__(self, mensaje: str, codigo_error: str = "ERR-GENERAL"):
        # Almacenamos el mensaje descriptivo del fallo
        self.mensaje = mensaje
        # Almacenamos un código interno para facilitar la trazabilidad en los logs
        self.codigo_error = codigo_error
        # Llamamos al constructor de la clase padre Exception con el mensaje formateado
        super().__init__(f"[{self.codigo_error}] {self.mensaje}")


# Excepción para datos que no cumplen con el formato, tipo o rango esperado
class DatoInvalidoError(ErrorSoftwareFJ):
    """Se lanza cuando un atributo recibe un valor inválido (ej. correo mal formado, edad negativa)."""

    def __init__(self, mensaje: str):
        # Inicializamos la clase padre con el código específico de validación de datos
        super().__init__(mensaje, codigo_error="ERR-DATO-INVALIDO")


# Excepción para parámetros obligatorios nulos o vacíos
class ParametroFaltanteError(ErrorSoftwareFJ):
    """Se lanza cuando falta un parámetro requerido para crear una entidad u operación."""

    def __init__(self, mensaje: str):
        # Inicializamos la clase padre con el código de parámetro faltante
        super().__init__(mensaje, codigo_error="ERR-PARAM-FALTANTE")


# Excepción cuando un servicio está inactivo, ocupado o fuera de capacidad
class ServicioNoDisponibleError(ErrorSoftwareFJ):
    """Se lanza al intentar reservar un servicio inactivo o sin cupo disponible."""

    def __init__(self, mensaje: str):
        # Inicializamos la clase padre con el código de indisponibilidad
        super().__init__(mensaje, codigo_error="ERR-SERVICIO-NO-DISP")


# Excepción para operaciones lógicas inválidas sobre una reserva (ej. cancelar una ya cancelada)
class ReservaInvalidaError(ErrorSoftwareFJ):
    """Se lanza cuando una operación de reserva viola las reglas de estado o duración."""

    def __init__(self, mensaje: str):
        # Inicializamos la clase padre con el código de error de reserva
        super().__init__(mensaje, codigo_error="ERR-RESERVA-INVALIDA")


# Excepción para resultados financieros negativos, nulos o incoherentes
class CalculoInconsistenteError(ErrorSoftwareFJ):
    """Se lanza cuando el cálculo de tarifas, impuestos o descuentos arroja un valor inválido."""

    def __init__(self, mensaje: str):
        # Inicializamos la clase padre con el código de error de cálculo
        super().__init__(mensaje, codigo_error="ERR-CALCULO")
