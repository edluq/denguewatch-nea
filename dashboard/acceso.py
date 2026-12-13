"""
Control de acceso del dashboard: pantalla de ingreso con usuario y contraseña.

Las credenciales se leen de variables de entorno (archivo .env del servidor), NUNCA del código
ni del repositorio:
    DASHBOARD_USUARIO=...
    DASHBOARD_PASSWORD=...

Si no están configuradas:
    - en desarrollo (APP_ENV distinto de "production") el dashboard abre sin login y avisa;
    - en producción (APP_ENV=production) el dashboard no abre: así nunca queda expuesto sin clave.
"""

import hmac
import os
import time

import streamlit as st

MAX_INTENTOS = 5          # intentos fallidos permitidos por sesión antes de bloquear el formulario
ESPERA_FALLO_SEG = 1.5    # pausa tras cada fallo: frena a quien pruebe contraseñas en serie


def _credenciales():
    """Devuelve (usuario, contraseña) configurados en el entorno, o (None, None) si faltan."""
    return os.getenv("DASHBOARD_USUARIO"), os.getenv("DASHBOARD_PASSWORD")


def _coinciden(ingresado: str, esperado: str) -> bool:
    """
    Compara dos textos en tiempo constante (hmac.compare_digest).

    Una comparación común (==) termina antes cuanto antes encuentra una diferencia, y midiendo
    esos tiempos se podría ir adivinando la contraseña carácter por carácter.
    """
    return hmac.compare_digest(ingresado.encode("utf-8"), esperado.encode("utf-8"))


def exigir_login() -> None:
    """
    Corta la ejecución de la página (st.stop) hasta que la persona ingrese usuario y
    contraseña correctos. Llamarla al principio de app.py, después de st.set_page_config.
    """
    usuario_ok, password_ok = _credenciales()

    if not usuario_ok or not password_ok:
        if os.getenv("APP_ENV", "development").lower() == "production":
            st.error("El acceso no está configurado: faltan DASHBOARD_USUARIO y DASHBOARD_PASSWORD en el .env.")
            st.stop()
        st.sidebar.warning("Modo desarrollo: login desactivado (faltan las credenciales en el .env).")
        return

    if st.session_state.get("autenticado"):
        return

    intentos = st.session_state.get("intentos_fallidos", 0)

    # Formulario centrado y angosto
    _, centro, _ = st.columns([1, 1.2, 1])
    with centro:
        st.markdown('<p class="titular">DengueWatch NEA</p>', unsafe_allow_html=True)
        st.write("Ingresá con el usuario y la contraseña del equipo.")

        if intentos >= MAX_INTENTOS:
            st.error("Demasiados intentos fallidos. Cerrá esta pestaña y volvé a intentar más tarde.")
            st.stop()

        with st.form("login"):
            usuario = st.text_input("Usuario")
            password = st.text_input("Contraseña", type="password")
            entrar = st.form_submit_button("Ingresar", type="primary", width="stretch")

        if entrar:
            # Se evalúan las dos comparaciones siempre, para no revelar cuál de los dos datos falló
            usuario_bien = _coinciden(usuario, usuario_ok)
            password_bien = _coinciden(password, password_ok)
            if usuario_bien and password_bien:
                st.session_state["autenticado"] = True
                st.session_state["intentos_fallidos"] = 0
                st.rerun()
            else:
                st.session_state["intentos_fallidos"] = intentos + 1
                time.sleep(ESPERA_FALLO_SEG)
                st.error("Usuario o contraseña incorrectos.")

    st.stop()


def boton_salir() -> None:
    """Botón en la barra lateral para cerrar la sesión (solo si el login está activo)."""
    if st.session_state.get("autenticado") and st.sidebar.button("Cerrar sesión"):
        st.session_state.clear()
        st.rerun()
