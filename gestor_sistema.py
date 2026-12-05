# Importamos List para tipar las colecciones internas en memoria
from typing import List
# Importamos las clases del dominio de Software FJ
from cliente import Cliente
from servicio import Servicio
from reserva import Reserva
# Importamos las excepciones personalizadas del sistema
from excepciones import (
    ErrorSoftwareFJ,
    DatoInvalidoError,
    ParametroFaltanteError,
    ReservaInvalidaError,
)
# Importamos la bitácora global para dejar trazabilidad de todas las operaciones
from logger import bitacora


class GestorSoftwareFJ:
    """
    Controlador central en memoria de Software FJ (sin bases de datos).
    Administra listas internas encapsuladas de clientes, servicios y reservas,
    garantizando integridad referencial y encadenamiento de excepciones.
    """

    def __init__(self):
        # Inicializamos las listas internas privadas que almacenan los objetos en memoria
        self.__clientes: List[Cliente] = []
        self.__servicios: List[Servicio] = []
        self.__reservas: List[Reserva] = []
        # Registramos el inicio del gestor en la bitácora del sistema
        bitacora.info("Sistema GestorSoftwareFJ inicializado correctamente en memoria.")

    @property
    def clientes(self) -> List[Cliente]:
        """Retorna una copia de la lista de clientes registrados para proteger la encapsulación."""
        return list(self.__clientes)

    @property
    def servicios(self) -> List[Servicio]:
        """Retorna una copia de la lista de servicios registrados."""
        return list(self.__servicios)

    @property
    def reservas(self) -> List[Reserva]:
        """Retorna una copia de la lista de reservas registradas."""
        return list(self.__reservas)

    def registrar_cliente(self, cliente: Cliente) -> None:
        """Valida y agrega un nuevo cliente a la lista interna evitando IDs o documentos duplicados."""
        if not isinstance(cliente, Cliente):
            raise DatoInvalidoError("Solo se pueden registrar instancias válidas de la clase Cliente.")

        # Verificamos que no exista otro cliente con el mismo ID o el mismo número de documento
        for existente in self.__clientes:
            if existente.id_entidad == cliente.id_entidad:
                raise DatoInvalidoError(f"Ya existe un cliente registrado con el ID '{cliente.id_entidad}'.")
            if existente.documento == cliente.documento:
                raise DatoInvalidoError(
                    f"Ya existe un cliente registrado con el documento '{cliente.documento}'."
                )

        # Agregamos el cliente a la lista en memoria
        self.__clientes.append(cliente)
        bitacora.info(f"Gestor: Cliente '{cliente.id_entidad}' agregado al directorio en memoria.")

    def registrar_servicio(self, servicio: Servicio) -> None:
        """Valida y agrega un servicio especializado al catálogo en memoria evitando IDs duplicados."""
        if not isinstance(servicio, Servicio):
            raise DatoInvalidoError("Solo se pueden registrar instancias derivadas de la clase Servicio.")

        # Verificamos que el identificador del servicio sea único
        for existente in self.__servicios:
            if existente.id_entidad == servicio.id_entidad:
                raise DatoInvalidoError(f"Ya existe un servicio registrado con el ID '{servicio.id_entidad}'.")

        # Agregamos el servicio al catálogo en memoria
        self.__servicios.append(servicio)
        bitacora.info(f"Gestor: Servicio '{servicio.id_entidad}' agregado al catálogo en memoria.")

    def buscar_cliente(self, id_cliente: str) -> Cliente:
        """Busca y retorna un cliente por su ID; lanza DatoInvalidoError si no existe."""
        if not id_cliente or not isinstance(id_cliente, str):
            raise ParametroFaltanteError("Debe proporcionar un ID de cliente válido para la búsqueda.")
        for cliente in self.__clientes:
            if cliente.id_entidad == id_cliente.strip():
                return cliente
        raise DatoInvalidoError(f"No se encontró ningún cliente con el ID '{id_cliente}'.")

    def buscar_servicio(self, id_servicio: str) -> Servicio:
        """Busca y retorna un servicio por su ID; lanza DatoInvalidoError si no existe."""
        if not id_servicio or not isinstance(id_servicio, str):
            raise ParametroFaltanteError("Debe proporcionar un ID de servicio válido para la búsqueda.")
        for servicio in self.__servicios:
            if servicio.id_entidad == id_servicio.strip():
                return servicio
        raise DatoInvalidoError(f"No se encontró ningún servicio con el ID '{id_servicio}'.")

    def buscar_reserva(self, id_reserva: str) -> Reserva:
        """Busca y retorna una reserva por su ID; lanza ReservaInvalidaError si no existe."""
        if not id_reserva or not isinstance(id_reserva, str):
            raise ParametroFaltanteError("Debe proporcionar un ID de reserva válido para la búsqueda.")
        for reserva in self.__reservas:
            if reserva.id_entidad == id_reserva.strip():
                return reserva
        raise ReservaInvalidaError(f"No se encontró ninguna reserva con el ID '{id_reserva}'.")

    def crear_reserva(
        self,
        id_reserva: str,
        id_cliente: str,
        id_servicio: str,
        duracion_horas: int,
        cargo_adicional: float = 0.0,
    ) -> Reserva:
        """
        Orquesta la creación de una reserva buscando cliente y servicio en memoria.
        Implementa encadenamiento de excepciones (raise ... from e) para conservar la causa raíz.
        """
        try:
            # Verificamos que el ID de la nueva reserva no esté repetido
            for existente in self.__reservas:
                if existente.id_entidad == id_reserva:
                    raise ReservaInvalidaError(f"Ya existe una reserva registrada con el ID '{id_reserva}'.")

            # Localizamos las entidades requeridas en las listas en memoria
            cliente = self.buscar_cliente(id_cliente)
            servicio = self.buscar_servicio(id_servicio)

            # Construimos la instancia de Reserva
            nueva_reserva = Reserva(
                id_reserva=id_reserva,
                cliente=cliente,
                servicio=servicio,
                duracion_horas=duracion_horas,
                cargo_adicional=cargo_adicional,
            )
            # Almacenamos la reserva en la lista interna
            self.__reservas.append(nueva_reserva)
            return nueva_reserva

        except ErrorSoftwareFJ as error_origen:
            # Encadenamos la excepción original dentro de ReservaInvalidaError para trazabilidad completa
            raise ReservaInvalidaError(
                f"No fue posible crear la reserva '{id_reserva}': {error_origen.mensaje}"
            ) from error_origen

    def confirmar_reserva(self, id_reserva: str) -> None:
        """Busca la reserva por ID y ejecuta su confirmación."""
        reserva = self.buscar_reserva(id_reserva)
        reserva.confirmar()

    def procesar_reserva(self, id_reserva: str) -> None:
        """Busca la reserva por ID y ejecuta su procesamiento final."""
        reserva = self.buscar_reserva(id_reserva)
        reserva.procesar()

    def cancelar_reserva(self, id_reserva: str, motivo: str = "Cancelación administrativa") -> None:
        """Busca la reserva por ID y ejecuta su cancelación controlada."""
        reserva = self.buscar_reserva(id_reserva)
        reserva.cancelar(motivo)

    def mostrar_resumen_general(self) -> None:
        """Imprime en consola el estado consolidado de las listas en memoria."""
        print("\n" + "=" * 80)
        print("RESUMEN GENERAL DEL SISTEMA - SOFTWARE FJ (ALMACENAMIENTO EN MEMORIA)")
        print("=" * 80)
        print(f"\n--- CLIENTES REGISTRADOS ({len(self.__clientes)}) ---")
        for c in self.__clientes:
            print(f"  * {c}")

        print(f"\n--- SERVICIOS EN CATÁLOGO ({len(self.__servicios)}) ---")
        for s in self.__servicios:
            print(f"  * {s}")

        print(f"\n--- RESERVAS REGISTRADAS ({len(self.__reservas)}) ---")
        for r in self.__reservas:
            print(f"  * {r}")
        print("=" * 80 + "\n")
