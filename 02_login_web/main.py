from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

from config import LOGIN_URL, USERNAME, PASSWORD


def iniciar_driver() -> webdriver.Chrome:
    """Inicializa y retorna el driver de Chrome."""
    opciones = webdriver.ChromeOptions()
    # opciones.add_argument("--headless")  # Descomentá para correr sin ventana visible
    opciones.add_argument("--start-maximized")

    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=opciones,
    )
    return driver


def hacer_login(driver: webdriver.Chrome) -> bool:
    """
    Navega a la página de login, completa el formulario y retorna
    True si el login fue exitoso, False si falló.
    """
    print(f"🌐 Abriendo: {LOGIN_URL}")
    driver.get(LOGIN_URL)

    # Esperamos hasta 10 segundos a que el campo de usuario esté disponible
    wait = WebDriverWait(driver, 10)
    campo_usuario   = wait.until(EC.presence_of_element_located((By.ID, "username")))
    campo_password  = driver.find_element(By.ID, "password")
    boton_login     = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")

    # Completamos el formulario
    print(f"✏️  Ingresando usuario: {USERNAME}")
    campo_usuario.clear()
    campo_usuario.send_keys(USERNAME)

    print("✏️  Ingresando contraseña...")
    campo_password.clear()
    campo_password.send_keys(PASSWORD)

    # Hacemos clic en el botón de login
    print("🖱️  Haciendo clic en Login...")
    boton_login.click()

    # Verificamos si el login fue exitoso buscando el mensaje de éxito
    try:
        wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, ".flash.success")))
        return True
    except Exception:
        return False


#============================================================================
#                                MAIN
#============================================================================
if __name__ == "__main__":
    driver = iniciar_driver()

    try:
        exito = hacer_login(driver)

        if exito:
            print("✅ Login exitoso! Sesión iniciada correctamente.")
        else:
            print("❌ El login falló. Verificá las credenciales.")

        input("\n⏸️  Presioná ENTER para cerrar el navegador...")

    finally:
        driver.quit()  # Siempre cerramos el navegador, incluso si hay error
        print("🔒 Navegador cerrado.")
