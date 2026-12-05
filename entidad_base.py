# Importamos ABC y abstractmethod para definir clases y métodos abstractos en Python
from abc import ABC, abstractmethod
# Importamos datetime para registrar la marca de tiempo exacta en que se crea cada entidad
from datetime import datetime
# Importamos nuestras excepciones personalizadas para validar datos y parámetros obligatorios
from excepciones import ParametroFaltanteError, DatoInvalidoError
# Importamos la bitácora global para registrar eventos de estado en el archivo de logs
from logger import bitacora


class EntidadBase(ABC):
    """
    Clase abstracta base que representa las entidades generales del sistema Software FJ.
    Define atributos comunes encapsulados y obliga a las clases hijas a implementar
    métodos de validación y representación.
    """

    def __init__(self, id_entidad: str):
        # Validamos que el identificador no sea None ni una cadena vacía
        if id_entidad is None or (isinstance(id_entidad, str) and not id_entidad.strip()):
            # Lanzamos ParametroFaltanteError si no se proporcionó un identificador
            raise ParametroFaltanteError("El identificador de la entidad es obligatorio.")
        # Validamos que el identificador sea estrictamente de tipo cadena de texto (str)
        if not isinstance(id_entidad, str):
            # Lanzamos DatoInvalidoError si el tipo de dato recibido no es texto
            raise DatoInvalidoError("El identificador de la entidad debe ser una cadena de texto.")

        # Encapsulamos el identificador limpio de espacios en un atributo privado
        self.__id_entidad: str = id_entidad.strip()
        # Encapsulamos la fecha y hora actual de creación en un atributo privado
        self.__fecha_registro: datetime = datetime.now()
        # Encapsulamos el estado lógico de la entidad (True = activa por defecto)
        self.__activo: bool = True

    @property
    def id_entidad(self) -> str:
        """Retorna el identificador único de la entidad (solo lectura)."""
        # Devolvemos el valor del atributo privado __id_entidad
        return self.__id_entidad

    @property
    def fecha_registro(self) -> str:
        """Retorna la fecha y hora de creación formateada (solo lectura)."""
        # Formateamos el objeto datetime a texto legible Año-Mes-Día Hora:Minuto:Segundo
        return self.__fecha_registro.strftime("%Y-%m-%d %H:%M:%S")

    @property
    def activo(self) -> bool:
        """Retorna True si la entidad está activa o False si fue desactivada."""
        # Devolvemos el estado booleano actual de la entidad
        return self.__activo

    @activo.setter
    def activo(self, estado: bool) -> None:
        """Modifica el estado activo validando que el valor asignado sea booleano."""
        # Verificamos que el nuevo estado sea exactamente de tipo bool
        if not isinstance(estado, bool):
            # Si no es booleano, lanzamos una excepción controlada
            raise DatoInvalidoError("El estado 'activo' debe ser un valor booleano (True o False).")
        # Actualizamos el atributo privado con el nuevo estado validado
        self.__activo = estado

    def desactivar(self) -> None:
        """Desactiva lógicamente la entidad y registra el evento en el log."""
        # Cambiamos el estado a False usando la propiedad validada
        self.activo = False
        # Registramos la acción en la bitácora del sistema
        bitacora.info(f"Entidad '{self.__id_entidad}' desactivada correctamente.")

    @abstractmethod
    def validar(self) -> bool:
        """Método abstracto que cada subclase debe implementar para validar su integridad."""
        # Indicamos que la implementación queda delegada a las clases derivadas
        pass

    @abstractmethod
    def obtener_resumen(self) -> str:
        """Método abstracto que retorna una descripción textual de la entidad."""
        # Indicamos que cada subclase definirá su propio formato de resumen
        pass
