# Importamos el módulo os para verificar la generación del archivo de logs al finalizar
import os
# Importamos la clase Cliente para instanciar usuarios válidos e inválidos
from cliente import Cliente
# Importamos las tres clases especializadas de Servicio para probar herencia y polimorfismo
from servicio import ReservaSala, AlquilerEquipo, AsesoriaEspecializada
# Importamos el controlador central en memoria de Software FJ
from gestor_sistema import GestorSoftwareFJ
# Importamos toda la jerarquía de excepciones personalizadas del sistema
from excepciones import (
    ErrorSoftwareFJ,
    DatoInvalidoError,
    ParametroFaltanteError,
    ServicioNoDisponibleError,
    ReservaInvalidaError,
    CalculoInconsistenteError,
)
# Importamos la bitácora compartida para registrar el inicio, fallos y cierre de la simulación
from logger import bitacora


def ejecutar_simulacion() -> None:
    """
    Ejecuta 12 escenarios completos de prueba sobre Software FJ sin bases de datos,
    demostrando manejo robusto de excepciones, encadenamiento de errores y continuidad
    operativa del sistema.
    """
    # Registramos en el log el arranque oficial de la batería de pruebas
    bitacora.info("=== INICIO DE SIMULACIÓN INTEGRAL - SOFTWARE FJ ===")
    # Instanciamos el gestor principal que administrará las listas en memoria
    gestor = GestorSoftwareFJ()

    # ==========================================================================
    # OPERACIÓN 1 (VÁLIDA - try/except/else): Registro de clientes válidos
    # ==========================================================================
    print("\n>>> [OPERACIÓN 1] Registro de clientes válidos en memoria...")
    try:
        # Creamos un cliente con categoría frecuente (accede a 10% de descuento automático)
        cliente_1 = Cliente(
            id_cliente="CLI-001",
            nombre="Laura Mendoza",
            documento="1085234987",
            correo="laura.mendoza@correo.com",
            telefono="3104567890",
            es_frecuente=True,
        )
        # Creamos un segundo cliente de categoría estándar
        cliente_2 = Cliente(
            id_cliente="CLI-002",
            nombre="Andrés Felipe Gómez",
            documento="79654321",
            correo="andres.gomez@empresa.co",
            telefono="3209876543",
            es_frecuente=False,
        )
        # Almacenamos ambos clientes en la lista interna del gestor
        gestor.registrar_cliente(cliente_1)
        gestor.registrar_cliente(cliente_2)
    except ErrorSoftwareFJ as error:
        # Si ocurriera un error inesperado, lo registramos sin detener el programa
        bitacora.error(f"Operación 1 fallida: {error}")
    else:
        # El bloque else se ejecuta únicamente si no se lanzó ninguna excepción
        print("OK -> Clientes CLI-001 y CLI-002 registrados correctamente.")

    # ==========================================================================
    # OPERACIÓN 2 (FALLIDA - try/except): Cliente con correo y documento inválidos
    # ==========================================================================
    print("\n>>> [OPERACIÓN 2] Intento de registro de cliente con formato de datos inválido...")
    try:
        # Intentamos crear un cliente con correo sin arroba y documento con letras
        cliente_invalido = Cliente(
            id_cliente="CLI-003",
            nombre="Carlos 123",
            documento="ABC12",
            correo="correo_sin_formato.com",
            telefono="123",
        )
        gestor.registrar_cliente(cliente_invalido)
    except DatoInvalidoError as error:
        # Capturamos la excepción específica de validación y la escribimos en el log
        bitacora.error(f"Operación 2 controlada (DatoInvalidoError): {error}")
        print(f"CONTROLADO -> El sistema rechazó el cliente inválido: {error}")

    # ==========================================================================
    # OPERACIÓN 3 (FALLIDA - try/except): Parámetro faltante y cliente duplicado
    # ==========================================================================
    print("\n>>> [OPERACIÓN 3] Intento de registro con parámetro vacío y documento duplicado...")
    try:
        # Intentamos instanciar un cliente omitiendo el nombre obligatorio
        Cliente(
            id_cliente="CLI-004",
            nombre="   ",
            documento="1144098765",
            correo="valido@dominio.com",
            telefono="3156789012",
        )
    except ParametroFaltanteError as error:
        # Registramos el fallo por parámetro vacío en el archivo de logs
        bitacora.error(f"Operación 3A controlada (ParametroFaltanteError): {error}")
        print(f"CONTROLADO -> Parámetro obligatorio detectado: {error}")

    try:
        # Intentamos registrar un cliente nuevo pero con el mismo documento de CLI-001
        cliente_duplicado = Cliente(
            id_cliente="CLI-005",
            nombre="Mariana Torres",
            documento="1085234987",
            correo="mariana.t@correo.com",
            telefono="3123456789",
        )
        gestor.registrar_cliente(cliente_duplicado)
    except DatoInvalidoError as error:
        # Registramos el bloqueo de duplicidad en la bitácora
        bitacora.error(f"Operación 3B controlada (Duplicidad): {error}")
        print(f"CONTROLADO -> Duplicidad bloqueada: {error}")

    # ==========================================================================
    # OPERACIÓN 4 (VÁLIDA - try/except/else): Creación de los 3 servicios especializados
    # ==========================================================================
    print("\n>>> [OPERACIÓN 4] Creación de servicios especializados (Salas, Equipos, Asesorías)...")
    try:
        # Instanciamos el servicio especializado 1: Reserva de Sala con proyector
        sala_juntas = ReservaSala(
            id_servicio="SRV-SALA-01",
            nombre_servicio="Sala Ejecutiva Innovación",
            tarifa_base=80000.0,
            capacidad_personas=20,
            tiene_proyector=True,
            disponible=True,
        )
        # Instanciamos el servicio especializado 2: Alquiler de Equipos con garantía
        pack_portatiles = AlquilerEquipo(
            id_servicio="SRV-EQP-01",
            nombre_servicio="Pack Workstations Desarrollo",
            tarifa_base=25000.0,
            tipo_equipo="Portátil Core i7 32GB RAM",
            cantidad_equipos=5,
            garantia_incluida=True,
            disponible=True,
        )
        # Instanciamos el servicio especializado 3: Asesoría Especializada Senior
        asesoria_arq = AsesoriaEspecializada(
            id_servicio="SRV-ASE-01",
            nombre_servicio="Consultoría Arquitectura Cloud",
            tarifa_base=120000.0,
            especialidad="Arquitectura de Software y Nube",
            nivel_senior=True,
            disponible=True,
        )
        # Instanciamos una cuarta sala marcada como NO DISPONIBLE (en mantenimiento)
        sala_mantenimiento = ReservaSala(
            id_servicio="SRV-SALA-02",
            nombre_servicio="Auditorio Principal",
            tarifa_base=150000.0,
            capacidad_personas=80,
            tiene_proyector=True,
            disponible=False,
        )
        # Registramos los cuatro servicios en el catálogo en memoria
        gestor.registrar_servicio(sala_juntas)
        gestor.registrar_servicio(pack_portatiles)
        gestor.registrar_servicio(asesoria_arq)
        gestor.registrar_servicio(sala_mantenimiento)
    except ErrorSoftwareFJ as error:
        bitacora.error(f"Operación 4 fallida: {error}")
    else:
        print("OK -> Catálogo de servicios especializados cargado correctamente.")

    # ==========================================================================
    # OPERACIÓN 5 (FALLIDA - try/except): Creación incorrecta de servicios
    # ==========================================================================
    print("\n>>> [OPERACIÓN 5] Intento de creación de servicios con tarifa y aforo inválidos...")
    try:
        # Intentamos crear un servicio con tarifa base negativa (-50000)
        AlquilerEquipo(
            id_servicio="SRV-ERR-01",
            nombre_servicio="Servidor Rack",
            tarifa_base=-50000.0,
            tipo_equipo="Servidor Dell",
            cantidad_equipos=2,
        )
    except DatoInvalidoError as error:
        bitacora.error(f"Operación 5A controlada (Tarifa negativa): {error}")
        print(f"CONTROLADO -> Tarifa inválida detectada: {error}")

    try:
        # Intentamos crear una sala con capacidad de 1 persona (mínimo permitido: 2)
        ReservaSala(
            id_servicio="SRV-ERR-02",
            nombre_servicio="Cabina Individual",
            tarifa_base=30000.0,
            capacidad_personas=1,
        )
    except DatoInvalidoError as error:
        bitacora.error(f"Operación 5B controlada (Aforo inválido): {error}")
        print(f"CONTROLADO -> Capacidad de sala inválida detectada: {error}")

    # ==========================================================================
    # OPERACIÓN 6 (SOBRECARGA Y CÁLCULO INCONSISTENTE): Variantes de calcular_total()
    # ==========================================================================
    print("\n>>> [OPERACIÓN 6] Prueba de sobrecarga de métodos y validación financiera...")
    try:
        # Variante 1: solo duración (aplica IVA del 19% por defecto)
        total_v1 = sala_juntas.calcular_total(2)
        # Variante 2: duración + descuento del 15%
        total_v2 = sala_juntas.calcular_total(2, porcentaje_descuento=0.15)
        # Variante 3: duración + descuento + impuesto personalizado + cargo adicional de cafetería
        total_v3 = sala_juntas.calcular_total(
            duracion_horas=2,
            porcentaje_descuento=0.10,
            porcentaje_impuesto=0.19,
            cargo_adicional=25000.0,
        )
        print(
            f"OK -> Sobrecarga calcular_total(): V1=${total_v1:,.2f} | "
            f"V2=${total_v2:,.2f} | V3=${total_v3:,.2f}"
        )
        # Provocamos intencionalmente un cálculo inconsistente con descuento del 95% (máximo 80%)
        sala_juntas.calcular_total(2, porcentaje_descuento=0.95)
    except CalculoInconsistenteError as error:
        bitacora.error(f"Operación 6 controlada (CalculoInconsistenteError): {error}")
        print(f"CONTROLADO -> Inconsistencia financiera bloqueada: {error}")

    # ==========================================================================
    # OPERACIÓN 7 (VÁLIDA - try/except/else/finally): Ciclo completo de reserva exitosa
    # ==========================================================================
    print("\n>>> [OPERACIÓN 7] Creación, confirmación y procesamiento de reserva exitosa...")
    try:
        # Creamos una reserva de 3 horas de la Sala Ejecutiva para cliente frecuente CLI-001
        res_1 = gestor.crear_reserva(
            id_reserva="RES-001",
            id_cliente="CLI-001",
            id_servicio="SRV-SALA-01",
            duracion_horas=3,
        )
        # Confirmamos la reserva (bloquea temporalmente la sala)
        gestor.confirmar_reserva("RES-001")
        # Procesamos la reserva (factura el servicio y vuelve a liberar la sala)
        gestor.procesar_reserva("RES-001")
    except ErrorSoftwareFJ as error:
        bitacora.error(f"Operación 7 fallida: {error}")
    else:
        print(f"OK -> Reserva completada: {res_1}")
    finally:
        # El bloque finally siempre se ejecuta para auditar el estado del recurso
        bitacora.info(
            f"Auditoría finally Operación 7: Disponibilidad de '{sala_juntas.id_entidad}' = {sala_juntas.disponible}"
        )

    # ==========================================================================
    # OPERACIÓN 8 (FALLIDA - Encadenamiento de excepciones): Servicio no disponible
    # ==========================================================================
    print("\n>>> [OPERACIÓN 8] Intento de reservar servicio en mantenimiento (encadenamiento)...")
    try:
        # Intentamos reservar SRV-SALA-02 que tiene disponible=False
        gestor.crear_reserva(
            id_reserva="RES-002",
            id_cliente="CLI-002",
            id_servicio="SRV-SALA-02",
            duracion_horas=4,
        )
    except ReservaInvalidaError as error:
        # Extraemos la causa raíz encadenada mediante el atributo __cause__
        causa = type(error.__cause__).__name__ if error.__cause__ else "Ninguna"
        bitacora.error(f"Operación 8 controlada | Excepción: {error} | Causa raíz: {causa}")
        print(f"CONTROLADO -> Reserva rechazada: {error} (Causa raíz: {causa})")

    # ==========================================================================
    # OPERACIÓN 9 (FALLIDA - Encadenamiento de excepciones): Cliente inexistente
    # ==========================================================================
    print("\n>>> [OPERACIÓN 9] Intento de reservar con un cliente inexistente...")
    try:
        # Pasamos el ID 'CLI-999' que no existe en la lista en memoria
        gestor.crear_reserva(
            id_reserva="RES-003",
            id_cliente="CLI-999",
            id_servicio="SRV-EQP-01",
            duracion_horas=2,
        )
    except ReservaInvalidaError as error:
        causa = type(error.__cause__).__name__ if error.__cause__ else "Ninguna"
        bitacora.error(f"Operación 9 controlada | Excepción: {error} | Causa raíz: {causa}")
        print(f"CONTROLADO -> Reserva rechazada por cliente inexistente: {error} (Causa: {causa})")

    # ==========================================================================
    # OPERACIÓN 10 (VÁLIDA - try/except/else/finally): Reserva confirmada y cancelada
    # ==========================================================================
    print("\n>>> [OPERACIÓN 10] Creación, confirmación y cancelación controlada de reserva...")
    try:
        # Creamos reserva de equipos para CLI-002
        gestor.crear_reserva(
            id_reserva="RES-004",
            id_cliente="CLI-002",
            id_servicio="SRV-EQP-01",
            duracion_horas=5,
        )
        # Confirmamos la reserva (el pack de equipos pasa a disponible=False)
        gestor.confirmar_reserva("RES-004")
        # Cancelamos la reserva antes de su ejecución (debe liberar el pack de equipos)
        gestor.cancelar_reserva("RES-004", motivo="Reprogramación de cronograma del cliente")
    except ErrorSoftwareFJ as error:
        bitacora.error(f"Operación 10 fallida: {error}")
    else:
        print("OK -> Reserva RES-004 cancelada correctamente y equipos liberados.")
    finally:
        bitacora.info(
            f"Auditoría finally Operación 10: Disponibilidad de '{pack_portatiles.id_entidad}' = {pack_portatiles.disponible}"
        )

    # ==========================================================================
    # OPERACIÓN 11 (FALLIDA - try/except): Cancelar una reserva ya PROCESADA
    # ==========================================================================
    print("\n>>> [OPERACIÓN 11] Intento de cancelar una reserva ya procesada (RES-001)...")
    try:
        # Intentamos cancelar RES-001 que ya fue facturada y procesada en la Operación 7
        gestor.cancelar_reserva("RES-001", motivo="Intento indebido de anulación")
    except ReservaInvalidaError as error:
        bitacora.error(f"Operación 11 controlada (Regla de estado): {error}")
        print(f"CONTROLADO -> Operación no permitida: {error}")

    # ==========================================================================
    # OPERACIÓN 12 (VÁLIDA - try/except/finally): Asesoría Senior con cargo adicional
    # ==========================================================================
    print("\n>>> [OPERACIÓN 12] Reserva de Asesoría Especializada Senior con soporte extendido...")
    try:
        # Creamos y confirmamos una reserva de asesoría con cargo adicional por entregable
        res_5 = gestor.crear_reserva(
            id_reserva="RES-005",
            id_cliente="CLI-001",
            id_servicio="SRV-ASE-01",
            duracion_horas=4,
            cargo_adicional=50000.0,
        )
        gestor.confirmar_reserva("RES-005")
        print(f"OK -> Asesoría confirmada: {res_5}")
    except ErrorSoftwareFJ as error:
        bitacora.error(f"Operación 12 fallida: {error}")
    finally:
        # Mostramos el estado final de todas las estructuras en memoria
        gestor.mostrar_resumen_general()
        # Verificamos que el archivo físico de logs exista y tenga registros
        if os.path.exists("sistema_fj.log"):
            tamano_bytes = os.path.getsize("sistema_fj.log")
            print(f"Archivo de auditoría 'sistema_fj.log' generado exitosamente ({tamano_bytes} bytes).")
        bitacora.info("=== FIN DE SIMULACIÓN INTEGRAL - SOFTWARE FJ (SIN INTERRUPCIONES) ===")


# Punto de entrada estándar del programa en Python
if __name__ == "__main__":
    ejecutar_simulacion()
