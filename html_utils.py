from bs4 import BeautifulSoup
import logging

logger = logging.getLogger(__name__)


def load_template(path: str) -> BeautifulSoup:
    logger.debug(f"Cargando plantilla HTML: {path}")
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()
        logger.debug(f"HTML cargado, longitud: {len(content)} caracteres")
        soup = BeautifulSoup(content, "html.parser")
        
        # Log all tables found
        all_tables = soup.find_all("table")
        logger.debug(f"Total de tablas encontradas: {len(all_tables)}")
        for i, table in enumerate(all_tables):
            table_id = table.get("id")
            logger.debug(f"Tabla {i+1}: id='{table_id}'")
        
        return soup


def save_html(soup: BeautifulSoup, path: str):
    with open(path, "w", encoding="utf-8") as f:
        f.write(str(soup.prettify()))


def replace_table_content(soup: BeautifulSoup, table_id: str, rows: list[dict], columns: list[str], jira_url: str = ""):
    """Replace table content with rows extracted from issues."""
    logger.debug(f"Buscando tabla con id='{table_id}'")
    # Look for tbody with the specific id
    tbody = soup.find("tbody", id=table_id)
    if tbody:
        logger.debug(f"Tabla '{table_id}' encontrada. Reemplazando contenido con {len(rows)} filas")
        # Clear existing tbody content
        tbody.clear()
        
        # Add rows with Confluence-compatible inline styles
        for i, row_data in enumerate(rows):
            tr = soup.new_tag("tr")
            # Alternate row colors
            bg_color = "#FFFFFF" if i % 2 == 0 else "#F4F5F7"
            tr["style"] = f"background-color: {bg_color};"
            
            for col in columns:
                td = soup.new_tag("td")
                td["style"] = "border: 1px solid #DFE1E6; padding: 8px 12px; vertical-align: top;"
                
                value = row_data.get(col, "")
                
                # Create link for Jira keys
                if col == "key" and value and jira_url:
                    a = soup.new_tag("a")
                    a["href"] = f"{jira_url}/browse/{value}"
                    a["target"] = "_blank"
                    a["style"] = "color: #0052CC; text-decoration: none; font-weight: bold;"
                    a.string = str(value)
                    td.append(a)
                else:
                    # Check if value is numeric (current, legacy, total columns)
                    if col in ["current", "legacy", "total", "count"] and isinstance(value, (int, float)):
                        td["style"] += " text-align: right;"
                    
                    td.string = str(value)
                
                tr.append(td)
            tbody.append(tr)
        logger.debug(f"Tabla '{table_id}' actualizada con {len(rows)} filas")
    else:
        logger.debug(f"Tabla con id='{table_id}' NO encontrada en el HTML")
        # Log all tbody IDs found
        all_tbodys = soup.find_all("tbody", id=True)
        tbody_ids = [t.get("id") for t in all_tbodys]
        logger.debug(f"Tablas encontradas en HTML: {tbody_ids}")


def build_table_html(rows: list[dict], columns: list[str] | None = None) -> str:
    if columns is None and rows:
        # use keys of first row
        columns = list(rows[0].keys())
    cols = columns or []
    html = ["<table border=1>", "<thead><tr>"]
    for c in cols:
        html.append(f"<th>{c}</th>")
    html.append("</tr></thead><tbody>")
    for row in rows:
        html.append("<tr>")
        for c in cols:
            html.append(f"<td>{row.get(c, '')}</td>")
        html.append("</tr>")
    html.append("</tbody></table>")
    return "\n".join(html)
