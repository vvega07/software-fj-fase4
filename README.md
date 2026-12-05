# Sistema Integral de Gestión de Clientes, Servicios y Reservas - Software FJ

Proyecto desarrollado para la **Fase 4 - Componente Práctico (Prácticas Simuladas)** del curso **Programación (213023)** de la Universidad Nacional Abierta y a Distancia (UNAD).

## Descripción de la Arquitectura
El sistema implementa el paradigma de Programación Orientada a Objetos (POO) en Python sin uso de bases de datos, gestionando la información en memoria mediante listas encapsuladas y registrando trazabilidad en archivos planos (`sistema_fj.log`):

- `logger.py`: Configuración del sistema de auditoría y registro de eventos/errores en `sistema_fj.log`.
- `excepciones.py`: Jerarquía de excepciones personalizadas (`ErrorSoftwareFJ`, `DatoInvalidoError`, `ParametroFaltanteError`, `ServicioNoDisponibleError`, `ReservaInvalidaError`, `CalculoInconsistenteError`).
- `entidad_base.py`: Clase abstracta base (`EntidadBase`) con encapsulación de atributos comunes.
- `cliente.py`: Clase `Cliente` con validaciones mediante expresiones regulares y propiedades privadas.
- `servicio.py`: Clase abstracta `Servicio` y especializaciones polimórficas (`ReservaSala`, `AlquilerEquipo`, `AsesoriaEspecializada`) con sobrecarga en `calcular_total()`.
- `reserva.py`: Clase `Reserva` con control de ciclo de vida (`PENDIENTE`, `CONFIRMADA`, `PROCESADA`, `CANCELADA`).
- `gestor_sistema.py`: Controlador central en memoria con validación de duplicados y encadenamiento de excepciones (`raise ... from`).
- `main.py`: Simulación integral de 12 escenarios operativos (exitosos y fallidos).

## Ejecución
```bash
python main.py
```
