# Jira HTML Updater - Reporte RFA

Aplicación Python que genera reportes HTML dinámicos con datos de Jira. Toma una plantilla HTML y reemplaza múltiples tablas con información obtenida de consultas JQL.

## Características

- **Conexión a Jira**: autenticación solo con Token API y URL
- **Múltiples tablas**: actualiza 4 tablas diferentes en una única plantilla
- **Agrupación inteligente**: cuenta automática por severidad y ordenamiento por prioridad
- **Interfaz moderna**: GUI basada en PyQt6 con tabs para cada sección
- **Sin logs en ejecución normal**: la aplicación omite mensajes informativos en pantalla

## Secciones incluidas

1. **1.1 Scope for this RFA**
   - Columnas: Issue Type, Key, Summary
   - JQL personalizado para definir el alcance

2. **1.5 Known Issues - Versión Actual** 
   - Columnas: Severity, Count
   - Agrupa bugs por severidad

3. **1.5 Known Issues - Legacy**
   - Columnas: Severity, Count
   - Agrupa bugs legacy por severidad

4. **3.1 Known Issues (Detallado)**
   - Columnas: Key, Summary, Priority, Affected Versions
   - Se rellena automáticamente combinando las queries 2 y 3 (Actual + Legacy)
   - Ordenado por prioridad (Critical > High > Medium > Low)

## Instalación

```bash
cd my_jira_html_app
python -m venv venv
venv\Scripts\activate  # En Windows
source venv/bin/activate  # En Linux/Mac

pip install -r requirements.txt
```

## Uso

```bash
python main.py
```

### Flujo de ejecución

1. Introduce la **URL de tu instancia Jira** (ej: `https://company.atlassian.net`)
2. Introduce el **Token API** (genéralo en Jira Settings > Security > API tokens)
3. Haz clic en **Conectar** para verificar credenciales
4. Selecciona la **plantilla HTML** base (se proporciona `sample_template.html` como ejemplo)
5. En cada tab, introduce la **consulta JQL** correspondiente:
   - **1.1 Scope**: JQL para determinar el alcance (Feature, Task, etc.)
   - **1.5 Current**: JQL para bugs en versión actual
   - **1.5 Legacy**: JQL para bugs en versiones anteriores
   - *Nota: La tabla 3.1 se genera automáticamente combinando las queries Current y Legacy*
6. Pulsa **Generar HTML** y selecciona dónde guardar

### Ejemplo de JQL

```
project = MYPROJ AND status != Closed
project = MYPROJ AND type = Bug AND fixVersion = "v2.0"
project = MYPROJ AND type = Bug AND priority >= High
```

## Estructura de archivos

```
my_jira_html_app/
├── requirements.txt        # Dependencias Python
├── jira_client.py         # Cliente Jira con métodos JQL (incluye logging)
├── html_utils.py          # Manipulación de HTML con BeautifulSoup
├── main.py                # GUI principal (PyQt6) con logging
├── sample_template.html   # Plantilla HTML de ejemplo
├── README.md              # Este archivo
└── jira_updater_*.log     # Archivos de log (generados al ejecutar)
```

## Configuración de Jira

### Generar Token API

1. Accede a tu cuenta Jira
2. Ve a **Account Settings** → **Security** → **API tokens**
3. Crea un nuevo token
4. Cópialo en la aplicación

### Credenciales mínimas requeridas

El token debe tener permisos para:
- Ejecutar JQL
- Ver los campos: `key`, `summary`, `issuetype`, `status`
- Ver `priority`, `severity` (si está configurado)
- Ver `versions` (affected versions)
- Ver `assignee`


## Notas importantes

- Las tablas en la plantilla deben tener los IDs: `scope-table`, `known-issues-current`, `known-issues-legacy`, `detailed-issues`
- Las JQL se ejecutan con límite de 9999 resultados
- El HTML generado mantiene los estilos de la plantilla original
- La tabla 3.1 combina resultados de ambas queries (Current + Legacy) ordenados por prioridad
- Los campos customizados como "Severity" pueden variar según la configuración de Jira

## Solución de problemas

**Error: "ModuleNotFoundError"**
```bash
pip install -r requirements.txt
```

**Error: "No se puede conectar a Jira" (HTTP 401)**
- Verifica que el token sea válido (no expirado)
- Verifica que la URL sea correcta (sin rutas adicionales)
- Genera un nuevo token en Jira Settings

**Tabla no se actualiza**
- Comprueba que el ID de la tabla en HTML coincide: scope-table, known-issues-current, known-issues-legacy, detailed-issues
- Verifica que la JQL devuelve resultados (ejecuta desde Jira)
- Consulta el archivo de log para detalles del error

**Ver logs para debugging**
```bash
# El nombre del archivo incluye timestamp
cat jira_updater_20260305_143022.log
```

## Autor

Desarrollado como herramienta interna para generación de reportes RFA.
