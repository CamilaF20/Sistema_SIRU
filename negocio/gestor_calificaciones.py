"""
Componente: GestorCalificaciones
Capa: Negocio
Responsabilidad: Permite registrar, consultar y actualizar notas e inasistencias.
Quién lo usa: Docentes y Estudiantes
"""

from datos.base_datos_academica import BaseDatosAcademica


class GestorCalificaciones:

    def __init__(self, base_datos: BaseDatosAcademica):
        self.base_datos = base_datos

    def registrar_calificacion(self, id_docente: str, id_estudiante: str,
                               id_materia: str, nota: float) -> dict:
        """
        Registra la calificación de un estudiante en una materia.
        Solo puede ser invocado por docentes dentro del plazo definido en el calendario académico.
        Retorna confirmación o error si el período de registro ya cerró.
        """
        pass

    def actualizar_calificacion(self, id_docente: str, id_estudiante: str,
                                id_materia: str, nota_nueva: float, justificacion: str) -> dict:
        """
        Actualiza una calificación ya registrada.
        Requiere justificación y solo es posible dentro del plazo de modificaciones.
        Deja trazabilidad del cambio para efectos de auditoría.
        """
        pass

    def consultar_calificaciones(self, id_estudiante: str, id_periodo: str = None) -> list:
        """
        Retorna las calificaciones del estudiante.
        Si se indica un período, filtra por ese semestre; si no, retorna el historial completo.
        """
        pass

    def registrar_inasistencia(self, id_docente: str, id_estudiante: str,
                               id_materia: str, fecha: str) -> dict:
        """
        Registra una inasistencia del estudiante a una sesión de clase.
        Retorna confirmación o error si la fecha no corresponde a una sesión del grupo.
        """
        pass

    def consultar_listado_grupo(self, id_docente: str, id_materia: str) -> list:
        """
        Retorna el listado de estudiantes inscritos en el grupo de una materia.
        Solo accesible por el docente asignado al grupo.
        """
        pass

    def generar_acta_notas(self, id_docente: str, id_materia: str) -> dict:
        """
        Genera el acta de notas oficial del grupo con firma digital.
        El acta tiene valor legal y solo puede generarse al cierre del período.
        Retorna el documento generado con metadatos de firma.
        """
        pass
