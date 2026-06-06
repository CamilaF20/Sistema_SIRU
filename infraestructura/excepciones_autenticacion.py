"""
Módulo: excepciones_autenticacion
Capa: Infraestructura
Responsabilidad: Define la jerarquía de excepciones para el módulo de autenticación y seguridad.
"""


class SiruException(Exception):
    """Excepción base para todas las excepciones del sistema SIRU."""
    pass


class AutenticacionException(SiruException):
    """Excepción base para errores de autenticación y seguridad."""
    pass


class CredencialesInvalidasException(AutenticacionException):
    """Lanzada cuando las credenciales (usuario/contraseña) no coinciden."""
    pass


class UsuarioNoEncontradoException(AutenticacionException):
    """Lanzada cuando el usuario no existe en la base de datos."""
    pass


class TokenInvalidoException(AutenticacionException):
    """Lanzada cuando el token no es válido o no existe."""
    pass


class TokenExpiradoException(AutenticacionException):
    """Lanzada cuando el token ha expirado."""
    pass


class PermisoInsuficienteException(AutenticacionException):
    """Lanzada cuando el usuario no tiene permiso para la acción solicitada."""
    pass
