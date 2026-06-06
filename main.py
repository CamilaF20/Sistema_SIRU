"""
SIRU — Sistema de Información de Registro Universitario
Universidad Regional del Norte

Punto de entrada principal del sistema.
Aquí se instancian todos los componentes y se conectan sus dependencias
siguiendo la arquitectura de capas (cliente-servidor):

  Presentación → Negocio → Datos
                    ↑
              Infraestructura (seguridad, transversal a todas las capas)

Regla de dependencia: cada capa solo puede importar de la capa inmediatamente inferior.
La capa de Presentación NO importa directamente de Datos.
"""

# ── Capa de Datos ─────────────────────────────────────────────────────────────
from datos.base_datos_academica import BaseDatosAcademica

# ── Capa de Infraestructura ───────────────────────────────────────────────────
from infraestructura.modulo_autenticacion_seguridad import ModuloAutenticacionSeguridad

# ── Capa de Negocio ───────────────────────────────────────────────────────────
from negocio.motor_reglas_academicas import MotorReglasAcademicas
from negocio.modulo_pagos import ModuloPagos
from negocio.gestor_matriculas import GestorMatriculas
from negocio.gestor_calificaciones import GestorCalificaciones
from negocio.modulo_reportes_academicos import ModuloReportesAcademicos
from negocio.modulo_grados_diplomas import ModuloGradosDiplomas

# ── Capa de Presentación ──────────────────────────────────────────────────────
from presentacion.controladores import (
    ControladorEstudiante,
    ControladorDocente,
    ControladorDocenteTutor,
    ControladorRegistroAcademico,
    ControladorVicerrectoria,
)


def construir_sistema(cadena_conexion: str) -> dict:
    """
    Ensambla todos los componentes del sistema respetando el orden de capas.
    Retorna un diccionario con los controladores listos para recibir solicitudes.

    En producción, esta función sería reemplazada por un contenedor de
    inyección de dependencias o por el framework web elegido (Flask, FastAPI, etc.).
    """

    # 1. Capa de datos
    base_datos = BaseDatosAcademica(cadena_conexion)

    # 2. Infraestructura (transversal)
    autenticacion = ModuloAutenticacionSeguridad(base_datos)

    # 3. Capa de negocio (el orden importa: primero los que no tienen dependencias entre sí)
    motor_reglas = MotorReglasAcademicas(base_datos)
    modulo_pagos = ModuloPagos(base_datos)
    gestor_matriculas = GestorMatriculas(motor_reglas, modulo_pagos)
    gestor_calificaciones = GestorCalificaciones(base_datos)
    modulo_reportes = ModuloReportesAcademicos(base_datos)
    modulo_grados = ModuloGradosDiplomas(motor_reglas, base_datos)

    # 4. Capa de presentación: un controlador por actor externo
    controladores = {
        "estudiante": ControladorEstudiante(
            autenticacion, gestor_matriculas, modulo_pagos, gestor_calificaciones
        ),
        "docente": ControladorDocente(
            autenticacion, gestor_calificaciones
        ),
        "docente_tutor": ControladorDocenteTutor(
            autenticacion, gestor_calificaciones, modulo_reportes
        ),
        "registro_academico": ControladorRegistroAcademico(
            autenticacion, gestor_matriculas, modulo_grados
        ),
        "vicerrectoria": ControladorVicerrectoria(
            autenticacion, modulo_reportes
        ),
    }

    return controladores


if __name__ == "__main__":
    # Verificación mínima: el sistema se construye sin errores de importación.
    print("Iniciando SIRU...")
    sistema = construir_sistema(cadena_conexion="postgresql://localhost/siru_db")
    print("Sistema construido correctamente. Componentes activos:")
    for actor, controlador in sistema.items():
        print(f"  ✓ {actor}: {controlador.__class__.__name__}")
    print("\nEsqueleto listo. Las operaciones están pendientes de implementación.")
