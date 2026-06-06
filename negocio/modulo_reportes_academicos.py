"""
Componente: ModuloReportesAcademicos
Capa: Negocio
Responsabilidad: Genera indicadores, estadísticas y reportes institucionales.
Quién lo usa: Vicerrectoría Académica
"""

from datos.base_datos_academica import BaseDatosAcademica


class ModuloReportesAcademicos:

    def __init__(self, base_datos: BaseDatosAcademica):
        self.base_datos = base_datos

    def generar_reporte_retencion(self, id_programa: str, id_periodo: str) -> dict:
        """
        Genera el reporte de tasa de retención por programa y período.
        Retorna número de estudiantes activos, desertores y porcentaje de retención.
        """
        pass

    def generar_reporte_rendimiento_cohorte(self, id_cohorte: str) -> dict:
        """
        Calcula el rendimiento académico promedio de una cohorte a lo largo de su historia.
        Retorna promedios por semestre y tendencia general.
        """
        pass

    def identificar_estudiantes_riesgo(self, id_programa: str = None,
                                       id_sede: str = None) -> list:
        """
        Identifica de forma temprana estudiantes con indicadores de riesgo de deserción
        (bajo rendimiento, inasistencias frecuentes, atrasos en pagos).
        Retorna lista con id_estudiante y factores de riesgo detectados.
        """
        pass

    def generar_comparativo_sedes(self, id_periodo: str) -> dict:
        """
        Genera un comparativo de indicadores académicos entre las tres sedes
        (capital, municipio y rural) para el período indicado.
        """
        pass

    def generar_reporte_institucional(self, id_periodo: str) -> dict:
        """
        Genera el reporte consolidado institucional requerido para procesos
        de acreditación ante el Ministerio de Educación.
        Incluye trazabilidad completa de procesos académicos y administrativos.
        """
        pass
