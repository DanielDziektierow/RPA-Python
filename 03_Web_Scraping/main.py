import time
import re
from datetime import date
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import openpyxl

from config import BASE_URL

# ─────────────────────────────────────────────
# Fecha de hoy en el formato que usa el sitio
# El sitio publica la fecha como href="/YYYY/MM/DD/"
# ─────────────────────────────────────────────
HOY = date.today()
HOY_URL_FRAGMENT = HOY.strftime("/%Y/%m/%d/")   # ej: /2026/03/16/
HOY_LABEL = HOY.strftime("%Y-%m-%d")             # ej: 2026-03-16


# ──────────────────────────────
# 1. Iniciar el navegador Chrome
# ──────────────────────────────
def iniciar_driver() -> webdriver.Chrome:
    opciones = webdriver.ChromeOptions()
    # opciones.add_argument("--headless")   # Sin ventana visible (descomentá si lo querés)
    opciones.add_argument("--start-maximized")
    opciones.add_argument("--disable-notifications")

    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=opciones,
    )
    return driver


# ────────────────────────────────────────────────────────────────────────────
# 2. Recorrer páginas y recolectar los links de los avisos publicados hoy
# ────────────────────────────────────────────────────────────────────────────
def obtener_links_de_hoy(driver: webdriver.Chrome) -> list[str]:
    """
    Navega por las páginas de listado de empleos y devuelve
    las URLs de los avisos publicados hoy.

    La estrategia:
      1. Entra a cada tarjeta (link 'Me Interesa' / elementor-post__read-more).
      2. En la página de detalle busca un <a> cuyo href contiene /YYYY/MM/DD/.
      3. Si coincide con hoy → guarda la URL.
      4. Si el aviso ya es de antes de hoy → deja de paginar (el listado está
         ordenado del más nuevo al más viejo).
    """
    links_de_hoy = []
    pagina = 1
    seguir_paginando = True

    while seguir_paginando:
        # Construir la URL de la página de listado
        if pagina == 1:
            url_listado = BASE_URL
        else:
            url_listado = BASE_URL.rstrip("/") + f"/{pagina}/"

        print(f"\n🔍 Procesando página {pagina}: {url_listado}")
        driver.get(url_listado)

        # Esperar a que se carguen las tarjetas
        wait = WebDriverWait(driver, 15)
        try:
            wait.until(EC.presence_of_element_located(
                (By.CSS_SELECTOR, "a.elementor-post__read-more")
            ))
        except Exception:
            print(f"  ⚠️  No se encontraron tarjetas en la página {pagina}. Fin de la paginación.")
            break

        # Extraer todos los links "Me Interesa" de esta página
        soup = BeautifulSoup(driver.page_source, "html.parser")
        cards = soup.select("a.elementor-post__read-more")

        if not cards:
            print(f"  ⚠️  Sin tarjetas en página {pagina}. Fin.")
            break

        print(f"  📋 {len(cards)} tarjetas encontradas.")

        for card in cards:
            url_aviso = card.get("href", "")
            if not url_aviso:
                continue

            # Abrir la página de detalle para leer la fecha
            driver.get(url_aviso)
            time.sleep(1.5)  # Pequeña pausa para que cargue el contenido

            soup_detalle = BeautifulSoup(driver.page_source, "html.parser")

            # Buscar el link de fecha (href contiene /YYYY/MM/DD/)
            fecha_link = soup_detalle.find(
                "a", href=re.compile(r"/\d{4}/\d{2}/\d{2}/")
            )

            if fecha_link:
                href_fecha = fecha_link.get("href", "")
                if HOY_URL_FRAGMENT in href_fecha:
                    print(f"  ✅ [HOY] {soup_detalle.find('h1').get_text(strip=True) if soup_detalle.find('h1') else url_aviso}")
                    links_de_hoy.append(url_aviso)
                else:
                    # El aviso es anterior a hoy → dejar de paginar
                    print(f"  🛑 Aviso anterior a hoy encontrado → deteniendo búsqueda.")
                    seguir_paginando = False
                    break
            else:
                # No se encontró fecha, incluirlo por si acaso
                print(f"  ❓ Sin fecha visible: {url_aviso}")
                links_de_hoy.append(url_aviso)

            # Volver al listado para continuar con la próxima tarjeta
            driver.back()
            time.sleep(1)

        if seguir_paginando:
            pagina += 1

    return links_de_hoy


# ─────────────────────────────────────────────────────────────
# 3. Entrar a cada aviso de hoy y extraer Título + Email
# ─────────────────────────────────────────────────────────────
def extraer_datos(driver: webdriver.Chrome, url: str) -> dict:
    """
    Abre la URL del aviso y extrae:
      - titulo: texto del <h1>
      - email: primer mailto: que no sea el de contacto@revistaempleo.com
      - url: la URL del aviso
    """
    driver.get(url)
    time.sleep(1.5)

    soup = BeautifulSoup(driver.page_source, "html.parser")

    # Título
    h1 = soup.find("h1")
    titulo = h1.get_text(strip=True) if h1 else "Sin título"

    # Email: buscar todos los <a href="mailto:...">
    EMAIL_PROPIO = "contacto@revistaempleo.com"
    email = "No hay mail"

    for a_tag in soup.find_all("a", href=re.compile(r"^mailto:")):
        direccion = a_tag["href"].replace("mailto:", "").strip()
        if direccion and direccion.lower() != EMAIL_PROPIO:
            email = direccion
            break

    return {"titulo": titulo, "email": email, "url": url}


# ────────────────────────────────────────────
# 4. Exportar los resultados a un archivo Excel
# ────────────────────────────────────────────
def exportar_excel(datos: list[dict]) -> str:
    """
    Crea (o sobreescribe) el archivo resultados_YYYY-MM-DD.xlsx
    con columnas: Título | Email | URL
    """
    nombre_archivo = f"resultados_{HOY_LABEL}.xlsx"
    carpeta_destino = Path(r"C:\Users")
    carpeta_destino.mkdir(parents=True, exist_ok=True)
    ruta = carpeta_destino / nombre_archivo

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = f"Empleos {HOY_LABEL}"

    # Encabezados
    ws.append(["Título", "Email", "URL"])

    # Estilo simple para la fila de encabezado
    from openpyxl.styles import Font, PatternFill, Alignment
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill("solid", fgColor="2E7D32")  # Verde oscuro

    for col in range(1, 4):
        cell = ws.cell(row=1, column=col)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center")

    # Datos
    for fila in datos:
        ws.append([fila["titulo"], fila["email"], fila["url"]])

    # Ajustar ancho de columnas
    ws.column_dimensions["A"].width = 55
    ws.column_dimensions["B"].width = 35
    ws.column_dimensions["C"].width = 75

    wb.save(ruta)
    return str(ruta)


# ─────────────────────────────────────────────────────────────
# 5. Punto de entrada principal
# ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print(f"🌐 Iniciando scraping de Revista Empleo")
    print(f"📅 Fecha de hoy: {HOY_LABEL}")
    print(f"🔗 URL base: {BASE_URL}")
    print("─" * 60)

    driver = iniciar_driver()

    try:
        # PASO 1: Obtener todos los links de avisos de hoy
        links = obtener_links_de_hoy(driver)

        if not links:
            print("\n⚠️  No se encontraron avisos publicados hoy.")
        else:
            print(f"\n📌 {len(links)} aviso(s) de hoy encontrado(s). Extrayendo datos...")
            print("─" * 60)

            # PASO 2: Extraer título y email de cada aviso
            resultados = []
            for i, url in enumerate(links, 1):
                datos = extraer_datos(driver, url)
                resultados.append(datos)
                print(f"  [{i}/{len(links)}] {datos['titulo']} → {datos['email']}")

            # PASO 3: Exportar a Excel
            print("\n📊 Exportando a Excel...")
            ruta_excel = exportar_excel(resultados)
            print(f"✅ Archivo guardado en: {ruta_excel}")

    finally:
        driver.quit()
        print("\n🔒 Navegador cerrado.")
