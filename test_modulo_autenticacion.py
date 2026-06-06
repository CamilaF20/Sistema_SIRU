"""
Módulo: test_modulo_autenticacion
Capa: Pruebas
Responsabilidad: Pruebas unitarias para el módulo de autenticación y seguridad.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from infraestructura.modulo_autenticacion_seguridad import ModuloAutenticacionSeguridad
from infraestructura.excepciones_autenticacion import (
    CredencialesInvalidasException,
    UsuarioNoEncontradoException,
    TokenInvalidoException,
    PermisoInsuficienteException
)
from datos.base_datos_academica import BaseDatosAcademica


class MockBaseDatos:
    """Mock de la base de datos para pruebas."""

    def __init__(self):
        self.usuarios = {
            'estudiante1@siru.edu': {
                'usuario': 'estudiante1@siru.edu',
                'contrasena': '1234',
                'rol': 'estudiante'
            },
            'docente1@siru.edu': {
                'usuario': 'docente1@siru.edu',
                'contrasena': 'pass123',
                'rol': 'docente'
            },
            'tutor1@siru.edu': {
                'usuario': 'tutor1@siru.edu',
                'contrasena': 'tut123',
                'rol': 'docente_tutor'
            },
            'registro1@siru.edu': {
                'usuario': 'registro1@siru.edu',
                'contrasena': 'reg123',
                'rol': 'registro_academico'
            },
            'rector@siru.edu': {
                'usuario': 'rector@siru.edu',
                'contrasena': 'rect123',
                'rol': 'vicerrectoria'
            }
        }

    def obtener_usuario(self, usuario: str):
        """Obtiene los datos de un usuario."""
        return self.usuarios.get(usuario)


def test_iniciar_sesion_exitoso():
    """Prueba: Iniciar sesión con credenciales válidas."""
    print("Test: Iniciar sesión exitoso...")
    base_datos = MockBaseDatos()
    modulo = ModuloAutenticacionSeguridad(base_datos)

    resultado = modulo.iniciar_sesion('estudiante1@siru.edu', '1234')

    assert resultado['exito'] is True
    assert 'token' in resultado
    assert resultado['rol'] == 'estudiante'
    assert len(resultado['token']) == 32  # 16 bytes = 32 caracteres hex
    print("✓ Test pasó")


def test_iniciar_sesion_usuario_no_encontrado():
    """Prueba: Iniciar sesión con usuario inexistente."""
    print("Test: Usuario no encontrado...")
    base_datos = MockBaseDatos()
    modulo = ModuloAutenticacionSeguridad(base_datos)

    try:
        modulo.iniciar_sesion('noexiste@siru.edu', '1234')
        assert False, "Debería lanzar UsuarioNoEncontradoException"
    except UsuarioNoEncontradoException as e:
        assert "no existe" in str(e)
        print("✓ Test pasó")


def test_iniciar_sesion_credenciales_invalidas():
    """Prueba: Iniciar sesión con contraseña incorrecta."""
    print("Test: Credenciales inválidas...")
    base_datos = MockBaseDatos()
    modulo = ModuloAutenticacionSeguridad(base_datos)

    try:
        modulo.iniciar_sesion('estudiante1@siru.edu', 'contrasena_incorrecta')
        assert False, "Debería lanzar CredencialesInvalidasException"
    except CredencialesInvalidasException as e:
        assert "inválidas" in str(e)
        print("✓ Test pasó")


def test_iniciar_sesion_parametros_nulos():
    """Prueba: Iniciar sesión con parámetros nulos."""
    print("Test: Parámetros nulos...")
    base_datos = MockBaseDatos()
    modulo = ModuloAutenticacionSeguridad(base_datos)

    try:
        modulo.iniciar_sesion(None, '1234')
        assert False, "Debería lanzar ValueError"
    except ValueError as e:
        assert "nulo" in str(e).lower()
        print("✓ Test pasó (usuario nulo)")

    try:
        modulo.iniciar_sesion('estudiante1@siru.edu', None)
        assert False, "Debería lanzar ValueError"
    except ValueError as e:
        assert "nul" in str(e).lower()  # Acepta "nulo" o "nula"
        print("✓ Test pasó (contraseña nulo)")


def test_cerrar_sesion_exitoso():
    """Prueba: Cerrar sesión válida."""
    print("Test: Cerrar sesión exitoso...")
    base_datos = MockBaseDatos()
    modulo = ModuloAutenticacionSeguridad(base_datos)

    # Primero iniciar sesión
    resultado_inicio = modulo.iniciar_sesion('estudiante1@siru.edu', '1234')
    token = resultado_inicio['token']

    # Luego cerrar
    resultado_cierre = modulo.cerrar_sesion(token)
    assert resultado_cierre['exito'] is True
    assert "cerrada" in resultado_cierre['mensaje']
    print("✓ Test pasó")


def test_cerrar_sesion_token_invalido():
    """Prueba: Cerrar sesión con token inválido."""
    print("Test: Cerrar sesión con token inválido...")
    base_datos = MockBaseDatos()
    modulo = ModuloAutenticacionSeguridad(base_datos)

    try:
        modulo.cerrar_sesion('token_invalido')
        assert False, "Debería lanzar TokenInvalidoException"
    except TokenInvalidoException as e:
        assert "no válido" in str(e)
        print("✓ Test pasó")


def test_verificar_permiso_exitoso():
    """Prueba: Verificar permiso válido."""
    print("Test: Verificar permiso exitoso...")
    base_datos = MockBaseDatos()
    modulo = ModuloAutenticacionSeguridad(base_datos)

    # Iniciar sesión como docente_tutor
    resultado = modulo.iniciar_sesion('tutor1@siru.edu', 'tut123')
    token = resultado['token']

    # Verificar permiso de docente_tutor: leer historial_sensible
    tiene_permiso = modulo.verificar_permiso(token, 'historial_sensible', 'leer')
    assert tiene_permiso is True
    print("✓ Test pasó - Tutor TIENE permiso para leer historial_sensible")

    # Verificar permiso de docente_tutor: escribir presupuesto (no debería tener)
    tiene_permiso = modulo.verificar_permiso(token, 'presupuesto', 'escribir')
    assert tiene_permiso is False
    print("✓ Test pasó - Tutor NO TIENE permiso para escribir presupuesto")


def test_verificar_permiso_estudiante():
    """Prueba: Verificar que estudiante tiene permisos limitados."""
    print("Test: Permisos de estudiante...")
    base_datos = MockBaseDatos()
    modulo = ModuloAutenticacionSeguridad(base_datos)

    resultado = modulo.iniciar_sesion('estudiante1@siru.edu', '1234')
    token = resultado['token']

    # Estudiante PUEDE leer calificaciones
    tiene_permiso = modulo.verificar_permiso(token, 'calificaciones', 'leer')
    assert tiene_permiso is True
    print("✓ Test pasó - Estudiante PUEDE leer calificaciones")

    # Estudiante NO PUEDE escribir calificaciones
    tiene_permiso = modulo.verificar_permiso(token, 'calificaciones', 'escribir')
    assert tiene_permiso is False
    print("✓ Test pasó - Estudiante NO PUEDE escribir calificaciones")


def test_verificar_permiso_token_invalido():
    """Prueba: Verificar permiso con token inválido."""
    print("Test: Verificar permiso con token inválido...")
    base_datos = MockBaseDatos()
    modulo = ModuloAutenticacionSeguridad(base_datos)

    try:
        modulo.verificar_permiso('token_invalido', 'calificaciones', 'leer')
        assert False, "Debería lanzar TokenInvalidoException"
    except TokenInvalidoException as e:
        assert "no válido" in str(e)
        print("✓ Test pasó")


def test_obtener_rol_usuario():
    """Prueba: Obtener rol del usuario."""
    print("Test: Obtener rol del usuario...")
    base_datos = MockBaseDatos()
    modulo = ModuloAutenticacionSeguridad(base_datos)

    resultado = modulo.iniciar_sesion('docente1@siru.edu', 'pass123')
    token = resultado['token']

    rol = modulo.obtener_rol_usuario(token)
    assert rol == 'docente'
    print("✓ Test pasó")


def test_obtener_rol_token_invalido():
    """Prueba: Obtener rol con token inválido."""
    print("Test: Obtener rol con token inválido...")
    base_datos = MockBaseDatos()
    modulo = ModuloAutenticacionSeguridad(base_datos)

    try:
        modulo.obtener_rol_usuario('token_invalido')
        assert False, "Debería lanzar TokenInvalidoException"
    except TokenInvalidoException as e:
        assert "no válido" in str(e)
        print("✓ Test pasó")


def test_multiples_sesiones():
    """Prueba: Múltiples sesiones simultáneas."""
    print("Test: Múltiples sesiones simultáneas...")
    base_datos = MockBaseDatos()
    modulo = ModuloAutenticacionSeguridad(base_datos)

    # Crear múltiples sesiones
    token1 = modulo.iniciar_sesion('estudiante1@siru.edu', '1234')['token']
    token2 = modulo.iniciar_sesion('docente1@siru.edu', 'pass123')['token']
    token3 = modulo.iniciar_sesion('rector@siru.edu', 'rect123')['token']

    # Verificar que cada token pertenece al usuario correcto
    rol1 = modulo.obtener_rol_usuario(token1)
    rol2 = modulo.obtener_rol_usuario(token2)
    rol3 = modulo.obtener_rol_usuario(token3)

    assert rol1 == 'estudiante'
    assert rol2 == 'docente'
    assert rol3 == 'vicerrectoria'
    print("✓ Test pasó - Todas las sesiones se mantienen independientes")


def test_matriz_permisos_vicerrectoria():
    """Prueba: Vicerrectoría tiene acceso a presupuesto."""
    print("Test: Permisos de vicerrectoría...")
    base_datos = MockBaseDatos()
    modulo = ModuloAutenticacionSeguridad(base_datos)

    resultado = modulo.iniciar_sesion('rector@siru.edu', 'rect123')
    token = resultado['token']

    # Vicerrectoría PUEDE leer presupuesto
    tiene_permiso = modulo.verificar_permiso(token, 'presupuesto', 'leer')
    assert tiene_permiso is True
    print("✓ Test pasó - Vicerrectoría PUEDE leer presupuesto")

    # Vicerrectoría PUEDE escribir reportes
    tiene_permiso = modulo.verificar_permiso(token, 'reportes', 'escribir')
    assert tiene_permiso is True
    print("✓ Test pasó - Vicerrectoría PUEDE escribir reportes")


def ejecutar_todas_las_pruebas():
    """Ejecuta todas las pruebas."""
    print("=" * 60)
    print("INICIANDO SUITE DE PRUEBAS - MÓDULO AUTENTICACIÓN")
    print("=" * 60)

    pruebas = [
        test_iniciar_sesion_exitoso,
        test_iniciar_sesion_usuario_no_encontrado,
        test_iniciar_sesion_credenciales_invalidas,
        test_iniciar_sesion_parametros_nulos,
        test_cerrar_sesion_exitoso,
        test_cerrar_sesion_token_invalido,
        test_verificar_permiso_exitoso,
        test_verificar_permiso_estudiante,
        test_verificar_permiso_token_invalido,
        test_obtener_rol_usuario,
        test_obtener_rol_token_invalido,
        test_multiples_sesiones,
        test_matriz_permisos_vicerrectoria
    ]

    exitosas = 0
    fallidas = 0

    for prueba in pruebas:
        try:
            prueba()
            exitosas += 1
        except Exception as e:
            print(f"✗ FALLO: {str(e)}")
            fallidas += 1
        print()

    print("=" * 60)
    print(f"RESULTADOS: {exitosas} exitosas, {fallidas} fallidas")
    print("=" * 60)

    return fallidas == 0


if __name__ == '__main__':
    exito = ejecutar_todas_las_pruebas()
    sys.exit(0 if exito else 1)
