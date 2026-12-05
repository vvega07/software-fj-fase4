# Importamos la clase base abstracta del sistema para heredar ID, fecha y estado activo
from entidad_base import EntidadBase
# Importamos la clase Cliente para validar el tipo y consultar si es cliente frecuente
from cliente import Cliente
# Importamos la clase abstracta Servicio para verificar disponibilidad y calcular costos
from servicio import Servicio
# Importamos las excepciones personalizadas necesarias para controlar el flujo de la reserva
from excepciones import (
    ParametroFaltanteError,
    DatoInvalidoError,
    ReservaInvalidaError,
    ServicioNoDisponibleError,
)
# Importamos la bitácora global para registrar cada cambio de estado en el archivo de logs
from logger import bitacora


class Reserva(EntidadBase):
    """
    Clase que representa una reserva en Software FJ.
    Integra un Cliente y un Servicio, calcula el costo total mediante sobrecarga
    y controla el ciclo de vida: PENDIENTE -> CONFIRMADA -> PROCESADA / CANCELADA.
    """

    # Definimos como constante de clase los estados válidos permitidos para una reserva
    ESTADOS_VALIDOS = ("PENDIENTE", "CONFIRMADA", "PROCESADA", "CANCELADA")

    def __init__(
        self,
        id_reserva: str,
        cliente: Cliente,
        servicio: Servicio,
        duracion_horas: int,
        cargo_adicional: float = 0.0,
    ):
        # Inicializamos los atributos comunes en la clase padre EntidadBase
        super().__init__(id_reserva)
        # Validamos y asignamos el objeto Cliente mediante su setter
        self.cliente = cliente
        # Validamos y asignamos el objeto Servicio mediante su setter
        self.servicio = servicio
        # Validamos y asignamos la duración solicitada en horas
        self.duracion_horas = duracion_horas

        # Inicializamos el estado inicial de toda reserva recién creada como 'PENDIENTE'
        self.__estado: str = "PENDIENTE"

        # Determinamos el descuento automático: 10% (0.10) si el cliente es frecuente, 0% si es estándar
        descuento_aplicable = 0.10 if self.__cliente.es_frecuente else 0.0

        # Calculamos el costo total invocando el método sobrecargado del servicio
        self.__costo_total: float = self.__servicio.calcular_total(
            duracion_horas=self.__duracion_horas,
            porcentaje_descuento=descuento_aplicable,
            cargo_adicional=cargo_adicional,
        )

        # Ejecutamos la validación integral de la reserva
        self.validar()
        # Registramos la creación exitosa de la reserva en el archivo de logs
        bitacora.info(
            f"Reserva creada [{self.id_entidad}] | Cliente: {self.__cliente.nombre} | "
            f"Servicio: {self.__servicio.nombre_servicio} | Total: ${self.__costo_total:,.2f}"
        )

    @property
    def cliente(self) -> Cliente:
        """Retorna el objeto Cliente asociado a la reserva."""
        return self.__cliente

    @cliente.setter
    def cliente(self, valor: Cliente) -> None:
        """Valida que el cliente sea una instancia válida de Cliente y esté activo."""
        if valor is None:
            raise ParametroFaltanteError("Debe asociar un cliente a la reserva.")
        if not isinstance(valor, Cliente):
            raise DatoInvalidoError("El objeto proporcionado no corresponde a un Cliente válido.")
        if not valor.activo:
            raise ReservaInvalidaError(f"El cliente '{valor.nombre}' se encuentra inactivo en el sistema.")
        self.__cliente: Cliente = valor

    @property
    def servicio(self) -> Servicio:
        """Retorna el objeto Servicio asociado a la reserva."""
        return self.__servicio

    @servicio.setter
    def servicio(self, valor: Servicio) -> None:
        """Valida que el servicio sea una instancia de Servicio y esté disponible."""
        if valor is None:
            raise ParametroFaltanteError("Debe asociar un servicio a la reserva.")
        if not isinstance(valor, Servicio):
            raise DatoInvalidoError("El objeto proporcionado no corresponde a un Servicio válido.")
        # Verificamos disponibilidad llamando al método de control del servicio
        valor.verificar_disponibilidad()
        self.__servicio: Servicio = valor

    @property
    def duracion_horas(self) -> int:
        """Retorna la cantidad de horas reservadas."""
        return self.__duracion_horas

    @duracion_horas.setter
    def duracion_horas(self, valor: int) -> None:
        """Valida que la duración sea un entero positivo entre 1 y 100 horas."""
        if isinstance(valor, bool) or not isinstance(valor, int) or not (1 <= valor <= 100):
            raise DatoInvalidoError("La duración de la reserva debe ser un entero entre 1 y 100 horas.")
        self.__duracion_horas: int = valor

    @property
    def estado(self) -> str:
        """Retorna el estado actual de la reserva (PENDIENTE, CONFIRMADA, PROCESADA o CANCELADA)."""
        return self.__estado

    @property
    def costo_total(self) -> float:
        """Retorna el valor total calculado de la reserva con descuentos e impuestos."""
        return self.__costo_total

    def confirmar(self) -> None:
        """
        Cambia el estado de la reserva de PENDIENTE a CONFIRMADA y bloquea la disponibilidad
        del servicio para evitar cruces de agenda.
        """
        # Solo se puede confirmar una reserva que se encuentre en estado PENDIENTE
        if self.__estado != "PENDIENTE":
            raise ReservaInvalidaError(
                f"No se puede confirmar la reserva [{self.id_entidad}] porque su estado actual es '{self.__estado}'."
            )
        # Verificamos nuevamente que el servicio siga disponible al momento de confirmar
        self.__servicio.verificar_disponibilidad()
        # Cambiamos el estado de la reserva a CONFIRMADA
        self.__estado = "CONFIRMADA"
        # Marcamos el servicio como ocupado (no disponible) mientras dura la reserva
        self.__servicio.disponible = False
        # Registramos el evento en el log
        bitacora.info(f"Reserva [{self.id_entidad}] CONFIRMADA exitosamente.")

    def procesar(self) -> None:
        """
        Finaliza y factura la ejecución del servicio. Solo permite procesar reservas CONFIRMADAS.
        Al finalizar, libera nuevamente el servicio para futuros clientes.
        """
        # Verificamos que la reserva haya sido confirmada previamente
        if self.__estado != "CONFIRMADA":
            raise ReservaInvalidaError(
                f"No se puede procesar la reserva [{self.id_entidad}] sin haberla confirmado (estado actual: '{self.__estado}')."
            )
        # Actualizamos el estado a PROCESADA
        self.__estado = "PROCESADA"
        # Liberamos el servicio para que quede disponible nuevamente en el catálogo
        self.__servicio.disponible = True
        # Registramos el procesamiento exitoso en la bitácora
        bitacora.info(
            f"Reserva [{self.id_entidad}] PROCESADA. Valor facturado: ${self.__costo_total:,.2f}"
        )

    def cancelar(self, motivo: str = "Cancelación solicitada por el usuario") -> None:
        """
        Cancela una reserva PENDIENTE o CONFIRMADA y libera el servicio si estaba bloqueado.
        Impide cancelar reservas ya PROCESADAS o previamente CANCELADAS.
        """
        # No se permite cancelar una reserva que ya fue ejecutada y facturada
        if self.__estado == "PROCESADA":
            raise ReservaInvalidaError(
                f"Operación denegada: la reserva [{self.id_entidad}] ya fue PROCESADA y no puede cancelarse."
            )
        # No se permite cancelar dos veces la misma reserva
        if self.__estado == "CANCELADA":
            raise ReservaInvalidaError(
                f"La reserva [{self.id_entidad}] ya se encuentra CANCELADA."
            )
        # Si la reserva estaba confirmada, devolvemos la disponibilidad al servicio
        if self.__estado == "CONFIRMADA":
            self.__servicio.disponible = True

        # Cambiamos el estado a CANCELADA
        self.__estado = "CANCELADA"
        # Registramos la cancelación junto con el motivo en la bitácora
        bitacora.warning(f"Reserva [{self.id_entidad}] CANCELADA. Motivo: {motivo}")

    def validar(self) -> bool:
        """Valida la coherencia integral de la reserva."""
        if self.__estado not in self.ESTADOS_VALIDOS:
            raise ReservaInvalidaError(f"Estado de reserva desconocido: '{self.__estado}'.")
        if self.__costo_total <= 0:
            raise ReservaInvalidaError("El costo total de la reserva debe ser mayor a cero.")
        return True

    def obtener_resumen(self) -> str:
        """Retorna una descripción completa de la reserva."""
        return (
            f"Reserva [{self.id_entidad}] | Estado: {self.__estado} | "
            f"Cliente: {self.__cliente.nombre} ({self.__cliente.id_entidad}) | "
            f"Servicio: {self.__servicio.nombre_servicio} | Duración: {self.__duracion_horas}h | "
            f"Total: ${self.__costo_total:,.2f}"
        )

    def __str__(self) -> str:
        """Representación en cadena de texto al imprimir la reserva."""
        return self.obtener_resumen()
