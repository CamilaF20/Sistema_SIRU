"""
Componente: ModuloAutenticacionSeguridad
Capa: Infraestructura
Responsabilidad: Gestiona autenticación, sesiones activas y control de permisos de usuarios.
Dependencias: BaseDatosAcademica, excepciones_autenticacion
Quién lo usa: Controladores de presentación, MotorReglasAcademicas
"""

import secrets
from datetime import datetime
from datos.base_datos_academica import BaseDatosAcademica
from infraestructura.excepciones_autenticacion import (
    CredencialesInvalidasException,
    UsuarioNoEncontradoException,
    TokenInvalidoException,
    TokenExpiradoException,
    PermisoInsuficienteException
)


class ModuloAutenticacionSeguridad:
    """
    Gestiona autenticación de usuarios, mantiene sesiones activas y controla permisos de acceso.
    Implementa control de acceso basado en roles (RBAC) con 5 roles: estudiante, docente,
    docente_tutor, registro_academico, vicerrectoria.
    """

    # 1. Constantes de clase
    TOKEN_LENGTH = 32
    MAX_SESIONES = 100
    TIMEOUT_SEGUNDOS = 3600

    ROLES_VALIDOS = {
        'estudiante',
        'docente',
        'docente_tutor',
        'registro_academico',
        'vicerrectoria'
    }

    def __init__(self, base_datos: BaseDatosAcademica):
        """
        Inicializa el módulo de autenticación.

        Args:
            base_datos (BaseDatosAcademica): Conexión a la base de datos académica.

        Raises:
            ValueError: Si base_datos es None.
        """
        if base_datos is None:
            raise ValueError("base_datos no puede ser None")

        # 2. Atributos privados
        self._base_datos = base_datos
        self._sesiones_activas = {}
        self._permisos_rol = {}
        self._inicializar_permisos()

    def iniciar_sesion(self, usuario: str, contrasena: str) -> dict:
        """
        Autentica un usuario y crea una sesión activa con token.

        Args:
            usuario (str): Email o ID del usuario. No puede ser nulo ni vacío.
            contrasena (str): Contraseña del usuario en texto plano. No puede ser nula.

        Returns:
            dict: {
                'exito': True,
                'token': str (token de sesión de 32 caracteres),
                'rol': str (uno de los roles válidos),
                'mensaje': str
            }

        Raises:
            ValueError: Si usuario o contrasena son nulos/vacíos.
            UsuarioNoEncontradoException: Si el usuario no existe en base de datos.
            CredencialesInvalidasException: Si la contraseña no coincide.
        """
        # Validar precondiciones
        self._validar_parametros_sesion(usuario, contrasena)

        # Buscar usuario en base de datos
        usuario_data = self._base_datos.obtener_usuario(usuario)
        if usuario_data is None:
            raise UsuarioNoEncontradoException(
                f"Usuario '{usuario}' no existe en el sistema"
            )

        # Validar contraseña
        if usuario_data.get('contrasena') != contrasena:
            raise CredencialesInvalidasException(
                f"Las credenciales para '{usuario}' son inválidas"
            )

        # Obtener rol del usuario
        rol = usuario_data.get('rol')
        if rol not in self.ROLES_VALIDOS:
            raise ValueError(
                f"Rol inválido '{rol}' para usuario '{usuario}'"
            )

        # Generar token y crear sesión
        token = self._generar_token()
        self._sesiones_activas[token] = {
            'usuario': usuario,
            'rol': rol,
            'fecha_inicio': datetime.now()
        }

        return {
            'exito': True,
            'token': token,
            'rol': rol,
            'mensaje': f'Sesión iniciada para {usuario} ({rol})'
        }

    def cerrar_sesion(self, token: str) -> dict:
        """
        Invalida el token de sesión activo y cierra la sesión del usuario.

        Args:
            token (str): Token de sesión activa. No puede ser nulo ni vacío.

        Returns:
            dict: {
                'exito': True,
                'mensaje': str
            }

        Raises:
            ValueError: Si token es nulo o vacío.
            TokenInvalidoException: Si el token no existe en sesiones activas.
        """
        # Validar precondiciones
        if token is None or token.strip() == "":
            raise ValueError("token no puede ser nulo ni vacío")

        # Verificar que el token existe
        if token not in self._sesiones_activas:
            raise TokenInvalidoException(
                f"Token no válido o ya ha sido cerrado"
            )

        # Eliminar sesión
        usuario = self._sesiones_activas[token]['usuario']
        del self._sesiones_activas[token]

        return {
            'exito': True,
            'mensaje': f'Sesión de {usuario} cerrada correctamente'
        }

    def verificar_permiso(self, token: str, recurso: str, accion: str) -> bool:
        """
        Verifica si el usuario asociado al token tiene permiso para una acción en un recurso.

        Args:
            token (str): Token de sesión activa. No puede ser nulo.
            recurso (str): Nombre del recurso (ej: 'calificaciones'). No puede ser nulo.
            accion (str): Acción a realizar (ej: 'leer'). No puede ser nulo.

        Returns:
            bool: True si el usuario tiene permiso, False en caso contrario.

        Raises:
            ValueError: Si algún parámetro es nulo o vacío.
            TokenInvalidoException: Si el token no es válido.
        """
        # Validar precondiciones
        if token is None or token.strip() == "":
            raise ValueError("token no puede ser nulo ni vacío")
        if recurso is None or recurso.strip() == "":
            raise ValueError("recurso no puede ser nulo ni vacío")
        if accion is None or accion.strip() == "":
            raise ValueError("accion no puede ser nulo ni vacío")

        # Verificar que el token es válido
        if not self._token_es_valido(token):
            raise TokenInvalidoException(
                f"Token no válido o ha expirado"
            )

        # Obtener rol del usuario
        rol = self._sesiones_activas[token]['rol']

        # Obtener permisos del rol
        permisos = self._permisos_rol.get(rol, [])

        # Buscar el permiso en la lista
        permiso_solicitado = (recurso, accion)
        return permiso_solicitado in permisos

    def obtener_rol_usuario(self, token: str) -> str:
        """
        Obtiene el rol del usuario asociado al token de sesión.

        Args:
            token (str): Token de sesión activa. No puede ser nulo ni vacío.

        Returns:
            str: Rol del usuario (estudiante, docente, docente_tutor, registro_academico, vicerrectoria).

        Raises:
            ValueError: Si token es nulo o vacío.
            TokenInvalidoException: Si el token no es válido o ha expirado.
        """
        # Validar precondiciones
        if token is None or token.strip() == "":
            raise ValueError("token no puede ser nulo ni vacío")

        # Verificar que el token es válido
        if not self._token_es_valido(token):
            raise TokenInvalidoException(
                f"Token no válido o ha expirado"
            )

        # Retornar rol
        return self._sesiones_activas[token]['rol']

    # 3. Métodos privados y de utilidad

    def _validar_parametros_sesion(self, usuario: str, contrasena: str) -> None:
        """
        Valida que los parámetros de sesión no sean nulos ni vacíos.

        Args:
            usuario (str): Usuario a validar.
            contrasena (str): Contraseña a validar.

        Raises:
            ValueError: Si alguno de los parámetros es nulo o vacío.
        """
        if usuario is None or usuario.strip() == "":
            raise ValueError("usuario no puede ser nulo ni vacío")
        if contrasena is None or contrasena.strip() == "":
            raise ValueError("contrasena no puede ser nula ni vacía")

    def _generar_token(self) -> str:
        """
        Genera un token de sesión único y criptográficamente seguro.

        Returns:
            str: Token de 32 caracteres en hexadecimal.
        """
        return secrets.token_hex(self.TOKEN_LENGTH // 2)

    def _token_es_valido(self, token: str) -> bool:
        """
        Verifica que el token exista y no haya expirado.

        Args:
            token (str): Token a validar.

        Returns:
            bool: True si el token es válido y no ha expirado, False en caso contrario.
        """
        if token not in self._sesiones_activas:
            return False

        fecha_inicio = self._sesiones_activas[token]['fecha_inicio']
        tiempo_transcurrido = (datetime.now() - fecha_inicio).total_seconds()

        return tiempo_transcurrido < self.TIMEOUT_SEGUNDOS

    def _inicializar_permisos(self) -> None:
        """
        Inicializa la matriz de permisos por rol. Define qué acciones puede
        realizar cada rol sobre cada recurso.
        """
        self._permisos_rol = {
            'estudiante': [
                ('calificaciones', 'leer'),
                ('matriculas', 'consultar'),
                ('reportes', 'generar'),
                ('horario', 'leer'),
                ('perfil', 'leer'),
                ('perfil', 'actualizar')
            ],
            'docente': [
                ('calificaciones', 'leer'),
                ('calificaciones', 'escribir'),
                ('estudiantes', 'consultar'),
                ('reportes', 'leer'),
                ('asignaciones', 'leer'),
                ('asignaciones', 'escribir'),
                ('perfil', 'leer'),
                ('perfil', 'actualizar')
            ],
            'docente_tutor': [
                ('calificaciones', 'leer'),
                ('historial_sensible', 'leer'),
                ('estudiantes', 'consultar'),
                ('estudiantes', 'editar_notas'),
                ('reportes', 'leer'),
                ('reportes', 'generar'),
                ('perfil', 'leer'),
                ('perfil', 'actualizar'),
                ('tutorias', 'leer'),
                ('tutorias', 'escribir')
            ],
            'registro_academico': [
                ('matriculas', 'leer'),
                ('matriculas', 'escribir'),
                ('matriculas', 'eliminar'),
                ('estudiantes', 'leer'),
                ('estudiantes', 'escribir'),
                ('reportes', 'leer'),
                ('reportes', 'generar'),
                ('periodos', 'leer'),
                ('periodos', 'escribir'),
                ('perfil', 'leer'),
                ('perfil', 'actualizar')
            ],
            'vicerrectoria': [
                ('matriculas', 'leer'),
                ('calificaciones', 'leer'),
                ('estudiantes', 'leer'),
                ('docentes', 'leer'),
                ('reportes', 'leer'),
                ('reportes', 'generar'),
                ('reportes', 'escribir'),
                ('presupuesto', 'leer'),
                ('periodos', 'leer'),
                ('periodos', 'escribir'),
                ('auditoria', 'leer'),
                ('sistema', 'leer'),
                ('perfil', 'leer'),
                ('perfil', 'actualizar')
            ]
        }
