# 🕷️ Mini-Proyecto 03 — Web Scraping (Revista Empleo)

Automatización que navega [Revista Empleo](https://www.revistaempleo.com/), detecta los avisos publicados **hoy**, extrae el **título** y el **email de contacto** de cada uno, y genera un archivo Excel con los resultados.

---

## 📦 Dependencias

```bash
pip install selenium webdriver-manager python-dotenv openpyxl beautifulsoup4
```

| Librería | Para qué |
|---|---|
| `selenium` | Controla el navegador Chrome |
| `webdriver-manager` | Descarga ChromeDriver automáticamente |
| `python-dotenv` | Lee el archivo `.env` |
| `openpyxl` | Crea y escribe archivos Excel |
| `beautifulsoup4` | Parsea el HTML de las páginas |

---

## 🚀 Cómo usar

### 1. Crear el `.env`

```bash
copy .env.example .env
```

No es necesario modificar nada, la URL ya viene configurada.

### 2. Ejecutar

```bash
cd 03_Web_Scraping
python main.py
```

### 3. Resultado

Se genera un archivo `resultados_YYYY-MM-DD.xlsx` en la misma carpeta con tres columnas:

| Título | Email | URL |
|---|---|---|
| Analista de Facturación... | rrhh@empresa.com | https://... |
| Personal para Granja... | No hay mail | https://... |

---

## 🗂️ Estructura

```
03_Web_Scraping/
├── main.py          ← Script principal
├── config.py        ← Variables de entorno
├── .env             ← Configuración real (no subir al repo)
├── .env.example     ← Plantilla
└── README.md        ← Este archivo
```

---

## ⚠️ Notas

- El script filtra solo avisos **publicados el día en que se ejecuta**.
- Algunos avisos no tienen email y usan WhatsApp como contacto → aparecen como `No hay mail`.
- Chrome se abre visualmente. Para ejecutar sin ventana (headless), descomentá la línea en `main.py`.
