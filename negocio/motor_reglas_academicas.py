"""
Componente: MotorReglasAcademicas
Capa: Negocio
Responsabilidad: Valida prerrequisitos, materias disponibles y avance académico del estudiante.
Quién lo usa: GestorMatriculas
"""

from datos.base_datos_academica import BaseDatosAcademica


class MotorReglasAcademicas:

    def __init__(self, base_datos: BaseDatosAcademica):
        self.base_datos = base_datos

    def validar_prerrequisitos(self, id_estudiante: str, id_materia: str) -> dict:
        """
        Verifica que el estudiante haya aprobado todos los prerrequisitos
        de la materia solicitada.
        Retorna: {'aprobado': bool, 'prerrequisitos_faltantes': list}
        """
        pass

    def obtener_materias_disponibles(self, id_estudiante: str) -> list:
        """
        Retorna la lista de materias que el estudiante puede cursar en el
        período actual, según su plan de estudios y su historial académico.
        """
        pass

    def calcular_avance_academico(self, id_estudiante: str) -> dict:
        """
        Calcula el porcentaje de avance del estudiante en su programa.
        Retorna créditos aprobados, créditos totales del programa y porcentaje.
        """
        pass

    def verificar_estado_academico(self, id_estudiante: str) -> dict:
        """
        Determina si el estudiante está en condiciones normales, en riesgo
        de pérdida de cupo o suspendido.
        Retorna: {'estado': str, 'detalle': str}
        """
        pass
