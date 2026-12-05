# Importamos el módulo re para validar formatos de correo y teléfono con expresiones regulares
import re
# Importamos la clase abstracta padre EntidadBase
from entidad_base import EntidadBase
# Importamos las excepciones personalizadas necesarias para validar los datos del cliente
from excepciones import ParametroFaltanteError, DatoInvalidoError
# Importamos la bitácora compartida para dejar constancia del registro de clientes
from logger import bitacora


class Cliente(EntidadBase):
    """
    Clase que representa a un cliente de Software FJ.
    Hereda de EntidadBase e implementa encapsulación y validaciones estrictas
    sobre sus datos personales.
    """

    def __init__(
        self,
        id_cliente: str,
        nombre: str,
        documento: str,
        correo: str,
        telefono: str,
        es_frecuente: bool = False
    ):
        # Invocamos el constructor de la clase padre para inicializar ID, fecha y estado activo
        super().__init__(id_cliente)
        # Asignamos cada atributo a través de sus propiedades setter para ejecutar las validaciones
        self.nombre = nombre
        self.documento = documento
        self.correo = correo
        self.telefono = telefono
        self.es_frecuente = es_frecuente

        # Ejecutamos la validación integral de la entidad recién construida
        self.validar()
        # Registramos en el archivo de logs la creación exitosa del cliente
        bitacora.info(f"Cliente registrado exitosamente: {self.id_entidad} - {self.nombre}")

    @property
    def nombre(self) -> str:
        """Retorna el nombre completo del cliente."""
        # Devolvemos el atributo privado __nombre
        return self.__nombre

    @nombre.setter
    def nombre(self, valor: str) -> None:
        """Valida y asigna el nombre del cliente."""
        # Verificamos que el nombre no sea nulo ni una cadena vacía
        if valor is None or (isinstance(valor, str) and not valor.strip()):
            raise ParametroFaltanteError("El nombre del cliente es obligatorio.")
        # Comprobamos que el dato recibido sea de tipo texto y tenga al menos 3 caracteres
        if not isinstance(valor, str) or len(valor.strip()) < 3:
            raise DatoInvalidoError("El nombre del cliente debe ser un texto de al menos 3 caracteres.")
        # Verificamos mediante expresión regular que solo contenga letras y espacios (incluyendo tildes y ñ)
        if not re.match(r"^[A-Za-zÁÉÍÓÚáéíóúÑñ\s]+$", valor.strip()):
            raise DatoInvalidoError(f"El nombre '{valor}' contiene caracteres o números no permitidos.")
        # Guardamos el nombre limpio y capitalizado en el atributo privado
        self.__nombre: str = valor.strip().title()

    @property
    def documento(self) -> str:
        """Retorna el número de documento de identidad del cliente."""
        # Devolvemos el atributo privado __documento
        return self.__documento

    @documento.setter
    def documento(self, valor: str) -> None:
        """Valida y asigna el documento de identidad."""
        # Verificamos que el documento no sea nulo ni vacío
        if valor is None or (isinstance(valor, str) and not valor.strip()):
            raise ParametroFaltanteError("El número de documento del cliente es obligatorio.")
        # Comprobamos que el documento sea una cadena numérica de entre 6 y 15 dígitos
        if not isinstance(valor, str) or not re.match(r"^\d{6,15}$", valor.strip()):
            raise DatoInvalidoError(f"El documento '{valor}' debe contener entre 6 y 15 dígitos numéricos.")
        # Almacenamos el documento validado en el atributo privado
        self.__documento: str = valor.strip()

    @property
    def correo(self) -> str:
        """Retorna el correo electrónico del cliente."""
        # Devolvemos el atributo privado __correo
        return self.__correo

    @correo.setter
    def correo(self, valor: str) -> None:
        """Valida y asigna el correo electrónico."""
        # Verificamos que el correo no sea nulo ni vacío
        if valor is None or (isinstance(valor, str) and not valor.strip()):
            raise ParametroFaltanteError("El correo electrónico del cliente es obligatorio.")
        # Validamos que cumpla con la estructura estándar usuario@dominio.extension
        patron_correo = r"^[\w\.-]+@[\w\.-]+\.\w{2,}$"
        if not isinstance(valor, str) or not re.match(patron_correo, valor.strip()):
            raise DatoInvalidoError(f"El correo electrónico '{valor}' no tiene un formato válido.")
        # Guardamos el correo en minúsculas y sin espacios laterales
        self.__correo: str = valor.strip().lower()

    @property
    def telefono(self) -> str:
        """Retorna el número telefónico de contacto del cliente."""
        # Devolvemos el atributo privado __telefono
        return self.__telefono

    @telefono.setter
    def telefono(self, valor: str) -> None:
        """Valida y asigna el número de teléfono."""
        # Verificamos que el teléfono no sea nulo ni vacío
        if valor is None or (isinstance(valor, str) and not valor.strip()):
            raise ParametroFaltanteError("El teléfono del cliente es obligatorio.")
        # Comprobamos que el teléfono tenga entre 7 y 15 dígitos numéricos
        if not isinstance(valor, str) or not re.match(r"^\d{7,15}$", valor.strip()):
            raise DatoInvalidoError(f"El teléfono '{valor}' debe contener entre 7 y 15 dígitos numéricos.")
        # Almacenamos el teléfono validado
        self.__telefono: str = valor.strip()

    @property
    def es_frecuente(self) -> bool:
        """Indica si el cliente tiene categoría de cliente frecuente para descuentos."""
        # Devolvemos el indicador booleano de cliente frecuente
        return self.__es_frecuente

    @es_frecuente.setter
    def es_frecuente(self, valor: bool) -> None:
        """Valida y asigna la categoría de cliente frecuente."""
        # Verificamos que el valor asignado sea estrictamente booleano
        if not isinstance(valor, bool):
            raise DatoInvalidoError("El indicador 'es_frecuente' debe ser True o False.")
        # Guardamos el valor en el atributo privado
        self.__es_frecuente: bool = valor

    def validar(self) -> bool:
        """Implementación del método abstracto para confirmar la integridad del cliente."""
        # Verificamos que todos los atributos esenciales tengan contenido válido
        if not all([self.__nombre, self.__documento, self.__correo, self.__telefono]):
            raise ParametroFaltanteError("Faltan datos obligatorios en la estructura del cliente.")
        # Retornamos True si todas las verificaciones son satisfactorias
        return True

    def obtener_resumen(self) -> str:
        """Implementación del método abstracto para describir al cliente."""
        # Determinamos la etiqueta de categoría según si es cliente frecuente o estándar
        categoria = "Frecuente" if self.__es_frecuente else "Estándar"
        # Retornamos una cadena formateada con los datos principales del cliente
        return (
            f"Cliente [{self.id_entidad}] | Nombre: {self.__nombre} | "
            f"Doc: {self.__documento} | Correo: {self.__correo} | Categoría: {categoria}"
        )

    def __str__(self) -> str:
        """Representación en cadena de texto al imprimir el objeto Cliente."""
        # Reutilizamos el resumen estructurado de la entidad
        return self.obtener_resumen()
