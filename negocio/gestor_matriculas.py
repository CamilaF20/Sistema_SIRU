"""
Componente: GestorMatriculas
Capa: Negocio
Responsabilidad: Controla la apertura, validación y cierre de los procesos de matrícula académica.
Quién lo usa: Estudiantes y Registro Académico
"""

from negocio.motor_reglas_academicas import MotorReglasAcademicas
from negocio.modulo_pagos import ModuloPagos


class GestorMatriculas:

    def __init__(self, motor_reglas: MotorReglasAcademicas, modulo_pagos: ModuloPagos):
        self.motor_reglas = motor_reglas
        self.modulo_pagos = modulo_pagos

    def abrir_periodo(self, fecha_inicio: str, fecha_cierre: str) -> dict:
        """
        Abre el período de matrícula con las fechas de inicio y cierre indicadas.
        Retorna confirmación o error si ya existe un período activo.
        Solo puede ser invocado por Registro Académico.
        """
        pass

    def matricular_estudiante(self, id_estudiante: str, id_materia: str) -> dict:
        """
        Matricula a un estudiante en una materia específica.
        Antes de proceder, valida prerrequisitos con MotorReglasAcademicas.
        Retorna resultado de la operación: éxito, error de prerrequisito o cupo lleno.
        """
        pass

    def consultar_estado_matricula(self, id_estudiante: str) -> dict:
        """
        Retorna el estado actual de la matrícula del estudiante:
        materias inscritas, estado de pago y período activo.
        """
        pass

    def cerrar_periodo(self) -> dict:
        """
        Cierra el período de matrícula activo.
        Retorna un resumen con número de estudiantes matriculados y materias inscritas.
        Solo puede ser invocado por Registro Académico.
        """
        pass

    def cancelar_materia(self, id_estudiante: str, id_materia: str) -> dict:
        """
        Cancela la inscripción de una materia para un estudiante dentro del período permitido.
        Retorna confirmación o error si el período de cancelación ya cerró.
        """
        pass
