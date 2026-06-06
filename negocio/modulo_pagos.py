"""
Componente: ModuloPagos
Capa: Negocio
Responsabilidad: Gestiona pagos de matrícula mediante integración con pasarelas de pago.
Quién lo usa: Estudiantes
"""

from datos.base_datos_academica import BaseDatosAcademica


class ModuloPagos:

    def __init__(self, base_datos: BaseDatosAcademica):
        self.base_datos = base_datos

    def iniciar_pago(self, id_estudiante: str, id_periodo: str,
                     metodo_pago: str) -> dict:
        """
        Inicia el proceso de pago de matrícula financiera para un estudiante.
        Se comunica con la pasarela de pago externa correspondiente.
        Retorna la URL de redirección o los datos necesarios para completar el pago.
        """
        pass

    def confirmar_pago(self, id_transaccion: str, referencia_pasarela: str) -> dict:
        """
        Confirma y registra el pago completado, una vez la pasarela notifica el resultado.
        Actualiza el estado financiero del estudiante en la base de datos.
        Retorna confirmación con número de recibo y estado de la matrícula financiera.
        """
        pass

    def consultar_estado_pago(self, id_estudiante: str, id_periodo: str) -> dict:
        """
        Consulta el estado de pago de matrícula de un estudiante para un período.
        Retorna: {'estado': str, 'fecha_pago': str, 'valor': float, 'recibo': str}
        """
        pass

    def generar_recibo(self, id_transaccion: str) -> dict:
        """
        Genera el recibo de pago oficial de matrícula financiera.
        Retorna el documento con datos del estudiante, valor pagado y fecha.
        """
        pass
