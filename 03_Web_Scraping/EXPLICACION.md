# 🕷️ Explicación del Proyecto — Web Scraping con Selenium y BeautifulSoup
> Para desarrolladores trainees 🐣

---

## ¿Qué hace este proyecto?

Este script **navega automáticamente** por una web de empleos, detecta los avisos publicados **hoy**, y extrae información de cada uno (título y email de contacto) para guardarla en un archivo Excel.

Es el uso más completo de RPA que vimos hasta ahora:
- Controla un navegador (**Selenium**).
- Analiza el HTML (**BeautifulSoup**).
- Genera un archivo de datos (**openpyxl**).

---

## 🗂️ Estructura de archivos

```
03_Web_Scraping/
├── main.py        ← Script principal con toda la lógica
├── config.py      ← Lee la URL base del .env
├── .env           ← Configuración (no va al repo)
├── .env.example   ← Plantilla
└── README.md
```

---

## 📄 Archivo por archivo

### `config.py`

```python
load_dotenv()
BASE_URL = os.getenv("BASE_URL", "https://www.revistaempleo.com/todos-los-trabajos/")
```

Igual que en los proyectos anteriores: la URL base viene del `.env`.
El segundo argumento de `os.getenv()` es el valor por defecto si la variable no existe.

---

### `main.py` — Función a función

#### `iniciar_driver()`

```python
opciones.add_argument("--disable-notifications")
```

Además de la configuración que ya conocés del proyecto anterior, agregamos
`--disable-notifications` para que Chrome no pida permisos de notificación
mientras navega (algo muy común en sitios de noticias o empleo).

---

#### `obtener_links_de_hoy(driver)`

Esta es la función más compleja. Su objetivo es recorrer el listado de empleos
página por página y quedarse solo con los links de los avisos de **hoy**.

**¿Cómo sabe cuáles son de hoy?**

El sitio publica la fecha como un link dentro de cada aviso con un `href` del tipo:
```
https://www.revistaempleo.com/2026/03/16/
```
Entonces comparamos ese fragmento `/2026/03/16/` con la fecha de hoy:

```python
HOY_URL_FRAGMENT = date.today().strftime("/%Y/%m/%d/")  # ej: /2026/03/16/
```

Si el `href` de la fecha **contiene** ese fragmento → el aviso es de hoy ✅.
Si no → es anterior → paramos de paginar 🛑 (el listado va del más nuevo al más viejo).

**Paginación:**

El sitio tiene URLs paginadas:
- Página 1: `/todos-los-trabajos/`
- Página 2: `/todos-los-trabajos/2/`
- etc.

Iteramos con un contador y una variable `seguir_paginando = True/False`.

---

#### ¿Por qué usamos `BeautifulSoup` si ya tenemos Selenium?

**Selenium** controla el navegador (navegar, hacer clic, esperar que cargue).
**BeautifulSoup** analiza el HTML de forma eficiente una vez que ya está cargado.

```python
soup = BeautifulSoup(driver.page_source, "html.parser")
cards = soup.select("a.elementor-post__read-more")
```

`driver.page_source` devuelve el HTML completo de la página que está viendo Chrome.
`BeautifulSoup` lo parsea y nos permite hacer búsquedas con selectores CSS o por atributos.

> 💡 Combinar Selenium + BeautifulSoup es una práctica muy común en web scraping:
> Selenium se encarga de la interacción, BeautifulSoup de la extracción de datos.

---

#### `soup.select("a.elementor-post__read-more")`

Selecciona todos los elementos `<a>` que tengan la clase `elementor-post__read-more`.

Equivalente CSS: `a.elementor-post__read-more`

Esto es lo mismo que `By.CSS_SELECTOR` en Selenium, pero en BeautifulSoup.

---

#### Expresiones regulares con `re`

```python
fecha_link = soup.find("a", href=re.compile(r"/\d{4}/\d{2}/\d{2}/"))
```

`re.compile(r"/\d{4}/\d{2}/\d{2}/")` crea un patrón que busca cualquier href con
4 dígitos, 2 dígitos, 2 dígitos separados por `/`. Ejemplos que matchean:
- `/2026/03/16/` ✅
- `/2025/12/01/` ✅

**¿Qué es `\d`?** En regex, `\d` significa "cualquier dígito (0-9)".

```python
for a_tag in soup.find_all("a", href=re.compile(r"^mailto:")):
    direccion = a_tag["href"].replace("mailto:", "").strip()
```

Busca todos los `<a>` cuyo href **empieza** (`^`) con `mailto:`.
Así encontramos los emails de contacto del aviso.

---

#### `extraer_datos(driver, url)`

Abre el aviso, busca:
1. El `<h1>` → título del puesto.
2. El primer `<a href="mailto:...">` que no sea el email de la revista → email de la empresa.

```python
EMAIL_PROPIO = "contacto@revistaempleo.com"
for a_tag in soup.find_all("a", href=re.compile(r"^mailto:")):
    direccion = a_tag["href"].replace("mailto:", "").strip()
    if direccion and direccion.lower() != EMAIL_PROPIO:
        email = direccion
        break
```

El `break` hace que nos quedemos con el **primer email válido** (el de la empresa)
y no sigamos buscando.

---

#### `exportar_excel(datos)`

```python
wb = openpyxl.Workbook()
ws = wb.active
ws.append(["Título", "Email", "URL"])   # Encabezados
for fila in datos:
    ws.append([fila["titulo"], fila["email"], fila["url"]])
wb.save(ruta)
```

`openpyxl` es la librería estándar para crear archivos `.xlsx` en Python.
- `Workbook()` → crea un libro nuevo.
- `wb.active` → la hoja activa (primera hoja).
- `ws.append([...])` → agrega una fila con los valores de la lista.
- `wb.save(ruta)` → guarda el archivo en disco.

También aplicamos estilos básicos (negrita, color de fondo) para que el encabezado
sea más legible. Esto usa `Font` y `PatternFill` de `openpyxl.styles`.

---

#### El bloque `__main__` y el flujo completo

```
PASO 1: Navegar listado → detectar qué avisos son de hoy → lista de URLs
PASO 2: Para cada URL → extraer título + email → lista de dicts
PASO 3: Exportar la lista de dicts al Excel
```

Todo dentro de un `try / finally` para garantizar que `driver.quit()` se ejecute
aunque el script falle a la mitad.

---

## 🚀 Cómo usar el proyecto

### 1. Instalar dependencias

```bash
pip install selenium webdriver-manager python-dotenv openpyxl beautifulsoup4
```

### 2. Crear el `.env`

```bash
copy .env.example .env
```

No hace falta cambiar nada, ya viene la URL configurada.

### 3. Ejecutar

```bash
cd 03_Web_Scraping
python main.py
```

**Salida en consola esperada:**
```
🌐 Iniciando scraping de Revista Empleo
📅 Fecha de hoy: 2026-03-16
🔗 URL base: https://www.revistaempleo.com/todos-los-trabajos/
────────────────────────────────────────────────────────────

🔍 Procesando página 1: https://www.revistaempleo.com/todos-los-trabajos/
  📋 12 tarjetas encontradas.
  ✅ [HOY] Analista de Facturación para Empresa Gastronómica
  ✅ [HOY] Personal para Prestación a Domicilio – VARIOS PUESTOS A CUBRIR
  ...
  🛑 Aviso anterior a hoy encontrado → deteniendo búsqueda.

📌 5 aviso(s) de hoy encontrado(s). Extrayendo datos...
────────────────────────────────────────────────────────────
  [1/5] Analista de Facturación... → rrhh@grupodgsa.com
  [2/5] Personal para Prestación... → No hay mail
  ...

📊 Exportando a Excel...
✅ Archivo guardado en: C:\...\resultados_2026-03-16.xlsx

🔒 Navegador cerrado.
```

---

## 🔕 Modo sin ventana (headless)

Si no querés ver Chrome abrirse, descomentá esta línea en `iniciar_driver()`:

```python
opciones.add_argument("--headless")
```

---

## ❓ Errores comunes y soluciones

| Error | Causa probable | Solución |
|---|---|---|
| `SessionNotCreatedException` | Versión de ChromeDriver incorrecta | `webdriver-manager` lo resuelve solo |
| `TimeoutException` al esperar cards | Página tardó en cargar | Aumentar el `15` en `WebDriverWait(driver, 15)` |
| Excel vacío / 0 avisos | No hay avisos de hoy | Normal si el script corre un feriado o fin de semana |
| `ModuleNotFoundError` | Librería no instalada | `pip install selenium webdriver-manager python-dotenv openpyxl beautifulsoup4` |

---

## 🧠 Conceptos clave que aprendiste con este proyecto

- **Web Scraping**: técnica para extraer información de sitios web de forma automatizada.
- **BeautifulSoup**: librería para parsear y buscar dentro del HTML de una página.
- **`soup.select()` / `soup.find()`**: búsqueda de elementos por selectores CSS o atributos.
- **Expresiones regulares (`re`)**: patrones para buscar texto con formato específico.
- **Paginación web**: cómo recorrer múltiples páginas de un listado.
- **openpyxl**: creación y edición de archivos Excel desde Python.
- **Combinar Selenium + BeautifulSoup**: patrón profesional de web scraping.
- **`try / finally`** (repaso): garantiza cerrar recursos aunque haya errores.
