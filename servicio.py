# Importamos ABC y abstractmethod para definir la clase abstracta Servicio y sus métodos obligatorios
from abc import ABC, abstractmethod
# Importamos la clase base abstracta del sistema para heredar ID, fecha de registro y estado activo
from entidad_base import EntidadBase
# Importamos las excepciones personalizadas para validar parámetros, disponibilidad y cálculos
from excepciones import (
    ParametroFaltanteError,
    DatoInvalidoError,
    CalculoInconsistenteError,
    ServicioNoDisponibleError,
)
# Importamos la bitácora global para registrar la creación y validación de servicios en el log
from logger import bitacora


class Servicio(EntidadBase, ABC):
    """
    Clase abstracta que representa un servicio general ofrecido por Software FJ.
    Define la tarifa base, disponibilidad, cálculo polimórfico de costos y
    sobrecarga de métodos para aplicar impuestos, descuentos y recargos.
    """

    def __init__(self, id_servicio: str, nombre_servicio: str, tarifa_base: float, disponible: bool = True):
        # Inicializamos los atributos comunes en la clase padre EntidadBase
        super().__init__(id_servicio)
        # Asignamos los atributos mediante sus propiedades setter para ejecutar validaciones estrictas
        self.nombre_servicio = nombre_servicio
        self.tarifa_base = tarifa_base
        self.disponible = disponible

    @property
    def nombre_servicio(self) -> str:
        """Retorna el nombre comercial del servicio."""
        # Devolvemos el atributo privado __nombre_servicio
        return self.__nombre_servicio

    @nombre_servicio.setter
    def nombre_servicio(self, valor: str) -> None:
        """Valida y asigna el nombre del servicio."""
        # Verificamos que el nombre no sea nulo ni una cadena vacía
        if valor is None or (isinstance(valor, str) and not valor.strip()):
            raise ParametroFaltanteError("El nombre del servicio es obligatorio.")
        # Validamos que sea un texto con longitud mínima de 4 caracteres
        if not isinstance(valor, str) or len(valor.strip()) < 4:
            raise DatoInvalidoError("El nombre del servicio debe tener al menos 4 caracteres.")
        # Almacenamos el nombre limpio en el atributo privado
        self.__nombre_servicio: str = valor.strip()

    @property
    def tarifa_base(self) -> float:
        """Retorna la tarifa base por hora del servicio."""
        # Devolvemos el atributo privado __tarifa_base
        return self.__tarifa_base

    @tarifa_base.setter
    def tarifa_base(self, valor: float) -> None:
        """Valida y asigna la tarifa base asegurando que sea un número positivo."""
        # Verificamos que el valor sea numérico (int o float) y no booleano
        if isinstance(valor, bool) or not isinstance(valor, (int, float)):
            raise DatoInvalidoError("La tarifa base del servicio debe ser un valor numérico.")
        # Verificamos que la tarifa sea estrictamente mayor que cero
        if valor <= 0:
            raise DatoInvalidoError(f"La tarifa base ({valor}) debe ser mayor a cero.")
        # Guardamos la tarifa convertida a flotante en el atributo privado
        self.__tarifa_base: float = float(valor)

    @property
    def disponible(self) -> bool:
        """Indica si el servicio se encuentra disponible para ser reservado."""
        # Devolvemos el estado booleano de disponibilidad
        return self.__disponible

    @disponible.setter
    def disponible(self, valor: bool) -> None:
        """Valida y actualiza la disponibilidad del servicio."""
        # Confirmamos que el valor asignado sea estrictamente booleano
        if not isinstance(valor, bool):
            raise DatoInvalidoError("La disponibilidad del servicio debe ser True o False.")
        # Actualizamos el atributo privado __disponible
        self.__disponible: bool = valor

    def verificar_disponibilidad(self) -> None:
        """Comprueba que el servicio esté activo y disponible; lanza excepción si no lo está."""
        # Si la entidad fue desactivada o marcada como no disponible, impedimos su uso
        if not self.activo or not self.__disponible:
            raise ServicioNoDisponibleError(
                f"El servicio '{self.__nombre_servicio}' [{self.id_entidad}] no está disponible actualmente."
            )

    @abstractmethod
    def calcular_costo_base(self, duracion_horas: int) -> float:
        """
        Método abstracto polimórfico: cada subclase calcula su costo subtotal
        según sus propias reglas (capacidad, equipos, nivel técnico, etc.).
        """
        # Delegamos la implementación exacta a cada clase hija
        pass

    @abstractmethod
    def obtener_detalles_tecnicos(self) -> str:
        """Método abstracto polimórfico que describe las especificaciones del servicio."""
        # Delegamos la descripción específica a cada clase derivada
        pass

    def calcular_total(
        self,
        duracion_horas: int,
        porcentaje_descuento: float = 0.0,
        porcentaje_impuesto: float = 0.19,
        cargo_adicional: float = 0.0,
    ) -> float:
        """
        Método sobrecargado mediante parámetros opcionales para calcular el costo final:
        - Variante 1: calcular_total(horas) -> aplica IVA estándar del 19% sin descuento.
        - Variante 2: calcular_total(horas, descuento) -> aplica descuento e IVA estándar.
        - Variante 3: calcular_total(horas, descuento, impuesto, cargo_adicional) -> cálculo completo.
        """
        # Validamos que la duración en horas sea un entero positivo mayor a cero
        if isinstance(duracion_horas, bool) or not isinstance(duracion_horas, int) or duracion_horas <= 0:
            raise DatoInvalidoError("La duración del servicio debe ser un número entero mayor a 0 horas.")
        # Validamos que el porcentaje de descuento esté en el rango válido [0.0, 0.80]
        if not isinstance(porcentaje_descuento, (int, float)) or not (0.0 <= porcentaje_descuento <= 0.80):
            raise CalculoInconsistenteError(
                f"El porcentaje de descuento ({porcentaje_descuento}) debe estar entre 0.0 (0%) y 0.80 (80%)."
            )
        # Validamos que el impuesto no sea negativo ni superior al 100%
        if not isinstance(porcentaje_impuesto, (int, float)) or not (0.0 <= porcentaje_impuesto <= 1.0):
            raise CalculoInconsistenteError(
                f"El porcentaje de impuesto ({porcentaje_impuesto}) debe estar entre 0.0 y 1.0."
            )
        # Validamos que el cargo adicional no sea negativo
        if not isinstance(cargo_adicional, (int, float)) or cargo_adicional < 0:
            raise CalculoInconsistenteError("El cargo adicional no puede ser un valor negativo.")

        # Calculamos el subtotal invocando el método polimórfico de la subclase correspondiente
        subtotal = self.calcular_costo_base(duracion_horas)
        # Verificamos que el subtotal obtenido sea coherente y positivo
        if subtotal <= 0:
            raise CalculoInconsistenteError("El subtotal calculado para el servicio es inválido (<= 0).")

        # Calculamos el monto de descuento sobre el subtotal
        valor_descuento = subtotal * porcentaje_descuento
        # Calculamos la base gravable restando el descuento y sumando cargos adicionales
        base_gravable = (subtotal - valor_descuento) + cargo_adicional
        # Calculamos el valor del impuesto (IVA) sobre la base gravable
        valor_impuesto = base_gravable * porcentaje_impuesto
        # Obtenemos el total redondeado a dos decimales
        total_final = round(base_gravable + valor_impuesto, 2)

        # Verificamos por seguridad financiera que el total final sea mayor a cero
        if total_final <= 0:
            raise CalculoInconsistenteError("Inconsistencia financiera: el total final resultó menor o igual a cero.")

        # Retornamos el valor total listo para facturar en la reserva
        return total_final

    def validar(self) -> bool:
        """Valida los atributos comunes de todo servicio."""
        # Comprobamos que exista nombre y que la tarifa base sea positiva
        if not self.__nombre_servicio or self.__tarifa_base <= 0:
            raise DatoInvalidoError("Los parámetros generales del servicio son inconsistentes.")
        # Retornamos True si la validación base es correcta
        return True

    def obtener_resumen(self) -> str:
        """Retorna una descripción completa combinando datos base y detalles polimórficos."""
        # Definimos una etiqueta textual según la disponibilidad actual
        estado_disp = "Disponible" if self.__disponible else "No disponible"
        # Construimos y retornamos la ficha resumida del servicio
        return (
            f"Servicio [{self.id_entidad}] | {self.__nombre_servicio} | "
            f"Tarifa base: ${self.__tarifa_base:,.2f}/h | Estado: {estado_disp} | "
            f"{self.obtener_detalles_tecnicos()}"
        )

    def __str__(self) -> str:
        """Representación en texto al imprimir cualquier objeto de tipo Servicio."""
        # Reutilizamos el resumen estructurado
        return self.obtener_resumen()


# ==============================================================================
# SERVICIO ESPECIALIZADO 1: RESERVA DE SALAS
# ==============================================================================
class ReservaSala(Servicio):
    """
    Servicio especializado para el alquiler de salas de reuniones o capacitación.
    Incluye validación de aforo y recargo opcional por equipo audiovisual (proyector).
    """

    def __init__(
        self,
        id_servicio: str,
        nombre_servicio: str,
        tarifa_base: float,
        capacidad_personas: int,
        tiene_proyector: bool = False,
        disponible: bool = True,
    ):
        # Inicializamos los atributos heredados de Servicio
        super().__init__(id_servicio, nombre_servicio, tarifa_base, disponible)
        # Asignamos los atributos propios mediante sus setters validados
        self.capacidad_personas = capacidad_personas
        self.tiene_proyector = tiene_proyector
        # Ejecutamos la validación completa de la sala
        self.validar()
        # Registramos la creación del servicio en el archivo de logs
        bitacora.info(f"Servicio ReservaSala creado: {self.id_entidad} - {self.nombre_servicio}")

    @property
    def capacidad_personas(self) -> int:
        """Retorna el aforo máximo permitido de la sala."""
        return self.__capacidad_personas

    @capacidad_personas.setter
    def capacidad_personas(self, valor: int) -> None:
        """Valida que la capacidad sea un entero entre 2 y 200 personas."""
        if isinstance(valor, bool) or not isinstance(valor, int) or not (2 <= valor <= 200):
            raise DatoInvalidoError("La capacidad de la sala debe ser un entero entre 2 y 200 personas.")
        self.__capacidad_personas: int = valor

    @property
    def tiene_proyector(self) -> bool:
        """Indica si la sala cuenta con proyector y sistema de audio."""
        return self.__tiene_proyector

    @tiene_proyector.setter
    def tiene_proyector(self, valor: bool) -> None:
        """Valida que el indicador de proyector sea booleano."""
        if not isinstance(valor, bool):
            raise DatoInvalidoError("El atributo 'tiene_proyector' debe ser True o False.")
        self.__tiene_proyector: bool = valor

    def calcular_costo_base(self, duracion_horas: int) -> float:
        """Calcula el subtotal multiplicando tarifa por horas más $15,000/h si incluye proyector."""
        # Validamos la duración antes de operar
        if isinstance(duracion_horas, bool) or not isinstance(duracion_horas, int) or duracion_horas <= 0:
            raise DatoInvalidoError("La duración en horas para reservar una sala debe ser mayor a cero.")
        # Calculamos el costo base por el tiempo solicitado
        costo = self.tarifa_base * duracion_horas
        # Si la sala incluye proyector, sumamos un recargo fijo de $15,000 por cada hora
        if self.__tiene_proyector:
            costo += 15000.0 * duracion_horas
        # Retornamos el subtotal calculado
        return costo

    def obtener_detalles_tecnicos(self) -> str:
        """Describe el aforo y equipamiento audiovisual de la sala."""
        proyector_txt = "Con proyector HD" if self.__tiene_proyector else "Sin proyector"
        return f"Tipo: Sala | Capacidad: {self.__capacidad_personas} personas | {proyector_txt}"

    def validar(self) -> bool:
        """Valida tanto los atributos generales como las restricciones propias de la sala."""
        super().validar()
        if self.__capacidad_personas < 2:
            raise DatoInvalidoError("Una sala debe tener capacidad mínima para 2 personas.")
        return True


# ==============================================================================
# SERVICIO ESPECIALIZADO 2: ALQUILER DE EQUIPOS
# ==============================================================================
class AlquilerEquipo(Servicio):
    """
    Servicio especializado para el préstamo de hardware (portátiles, servidores, proyectores).
    Calcula el costo según la cantidad de unidades y aplica seguro opcional contra daños.
    """

    def __init__(
        self,
        id_servicio: str,
        nombre_servicio: str,
        tarifa_base: float,
        tipo_equipo: str,
        cantidad_equipos: int,
        garantia_incluida: bool = True,
        disponible: bool = True,
    ):
        # Inicializamos la clase padre Servicio
        super().__init__(id_servicio, nombre_servicio, tarifa_base, disponible)
        # Asignamos los atributos específicos del alquiler de equipos
        self.tipo_equipo = tipo_equipo
        self.cantidad_equipos = cantidad_equipos
        self.garantia_incluida = garantia_incluida
        # Validamos la integridad completa del objeto
        self.validar()
        # Registramos el evento en el archivo de logs
        bitacora.info(f"Servicio AlquilerEquipo creado: {self.id_entidad} - {self.nombre_servicio}")

    @property
    def tipo_equipo(self) -> str:
        """Retorna la categoría o referencia del hardware."""
        return self.__tipo_equipo

    @tipo_equipo.setter
    def tipo_equipo(self, valor: str) -> None:
        """Valida que el tipo de equipo no esté vacío."""
        if valor is None or (isinstance(valor, str) and not valor.strip()):
            raise ParametroFaltanteError("El tipo de equipo es obligatorio.")
        if not isinstance(valor, str) or len(valor.strip()) < 3:
            raise DatoInvalidoError("El tipo de equipo debe tener al menos 3 caracteres.")
        self.__tipo_equipo: str = valor.strip()

    @property
    def cantidad_equipos(self) -> int:
        """Retorna la cantidad de unidades incluidas en el paquete de alquiler."""
        return self.__cantidad_equipos

    @cantidad_equipos.setter
    def cantidad_equipos(self, valor: int) -> None:
        """Valida que la cantidad de equipos esté entre 1 y 50 unidades."""
        if isinstance(valor, bool) or not isinstance(valor, int) or not (1 <= valor <= 50):
            raise DatoInvalidoError("La cantidad de equipos debe ser un entero entre 1 y 50.")
        self.__cantidad_equipos: int = valor

    @property
    def garantia_incluida(self) -> bool:
        """Indica si el alquiler incluye póliza de garantía contra daños."""
        return self.__garantia_incluida

    @garantia_incluida.setter
    def garantia_incluida(self, valor: bool) -> None:
        """Valida que la garantía sea un valor booleano."""
        if not isinstance(valor, bool):
            raise DatoInvalidoError("El atributo 'garantia_incluida' debe ser True o False.")
        self.__garantia_incluida: bool = valor

    def calcular_costo_base(self, duracion_horas: int) -> float:
        """Calcula el subtotal multiplicando tarifa, horas y cantidad de equipos (+10% si lleva garantía)."""
        if isinstance(duracion_horas, bool) or not isinstance(duracion_horas, int) or duracion_horas <= 0:
            raise DatoInvalidoError("La duración en horas para alquilar equipos debe ser mayor a cero.")
        # Calculamos el valor base proporcional a la cantidad de unidades y horas
        costo = self.tarifa_base * duracion_horas * self.__cantidad_equipos
        # Si incluye póliza de garantía, aplicamos un incremento del 10% sobre el subtotal
        if self.__garantia_incluida:
            costo *= 1.10
        return round(costo, 2)

    def obtener_detalles_tecnicos(self) -> str:
        """Describe el tipo de equipo, cantidad y cobertura de garantía."""
        garantia_txt = "Con póliza de garantía" if self.__garantia_incluida else "Sin garantía"
        return f"Tipo: Equipo ({self.__tipo_equipo}) | Cantidad: {self.__cantidad_equipos} und | {garantia_txt}"

    def validar(self) -> bool:
        """Valida las reglas de negocio del alquiler de equipos."""
        super().validar()
        if not self.__tipo_equipo or self.__cantidad_equipos < 1:
            raise DatoInvalidoError("Los parámetros del equipo a alquilar son inválidos.")
        return True


# ==============================================================================
# SERVICIO ESPECIALIZADO 3: ASESORÍAS ESPECIALIZADAS
# ==============================================================================
class AsesoriaEspecializada(Servicio):
    """
    Servicio especializado de consultoría técnica (arquitectura, seguridad, desarrollo).
    Aplica un factor diferencial si el consultor asignado tiene nivel Senior.
    """

    def __init__(
        self,
        id_servicio: str,
        nombre_servicio: str,
        tarifa_base: float,
        especialidad: str,
        nivel_senior: bool = True,
        disponible: bool = True,
    ):
        # Inicializamos la clase padre Servicio
        super().__init__(id_servicio, nombre_servicio, tarifa_base, disponible)
        # Asignamos los atributos propios de la asesoría
        self.especialidad = especialidad
        self.nivel_senior = nivel_senior
        # Validamos la entidad completa
        self.validar()
        # Registramos la creación en la bitácora
        bitacora.info(f"Servicio AsesoriaEspecializada creado: {self.id_entidad} - {self.nombre_servicio}")

    @property
    def especialidad(self) -> str:
        """Retorna el área de conocimiento de la asesoría."""
        return self.__especialidad

    @especialidad.setter
    def especialidad(self, valor: str) -> None:
        """Valida que la especialidad sea un texto válido."""
        if valor is None or (isinstance(valor, str) and not valor.strip()):
            raise ParametroFaltanteError("La especialidad de la asesoría es obligatoria.")
        if not isinstance(valor, str) or len(valor.strip()) < 4:
            raise DatoInvalidoError("La especialidad debe tener al menos 4 caracteres.")
        self.__especialidad: str = valor.strip()

    @property
    def nivel_senior(self) -> bool:
        """Indica si la asesoría es impartida por un consultor Senior."""
        return self.__nivel_senior

    @nivel_senior.setter
    def nivel_senior(self, valor: bool) -> None:
        """Valida que el nivel senior sea booleano."""
        if not isinstance(valor, bool):
            raise DatoInvalidoError("El atributo 'nivel_senior' debe ser True o False.")
        self.__nivel_senior: bool = valor

    def calcular_costo_base(self, duracion_horas: int) -> float:
        """Calcula el subtotal aplicando un incremento del 25% si el consultor es Senior."""
        if isinstance(duracion_horas, bool) or not isinstance(duracion_horas, int) or duracion_horas <= 0:
            raise DatoInvalidoError("La duración en horas de la asesoría debe ser mayor a cero.")
        # Calculamos el costo base por las horas de consultoría
        costo = self.tarifa_base * duracion_horas
        # Si es nivel Senior, aplicamos un factor del 25% adicional por especialización
        if self.__nivel_senior:
            costo *= 1.25
        return round(costo, 2)

    def obtener_detalles_tecnicos(self) -> str:
        """Describe el área de especialidad y el nivel del consultor."""
        nivel_txt = "Consultor Senior" if self.__nivel_senior else "Consultor Semi-Senior"
        return f"Tipo: Asesoría | Área: {self.__especialidad} | Nivel: {nivel_txt}"

    def validar(self) -> bool:
        """Valida los parámetros específicos de la asesoría."""
        super().validar()
        if not self.__especialidad:
            raise ParametroFaltanteError("La asesoría requiere una especialidad definida.")
        return True
