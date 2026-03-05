import requests
from collections import defaultdict
import logging

logger = logging.getLogger(__name__)


class JiraClient:
    def __init__(self, url: str, token: str):
        """Initialize Jira client with URL and token only.
        
        Args:
            url: Jira server URL (e.g., https://your-domain.atlassian.net)
            token: API token
        """
        # Normalize URL - remove trailing slash
        self.url = url.rstrip('/')
        # store base_url for use in links
        self.base_url = self.url
        self.token = token
        
        logger.debug(f"Conectando a Jira: {self.url}")
        
        try:
            # Test connection with Bearer token
            headers = self._get_headers()
            response = requests.get(
                f"{self.url}/rest/api/3/myself",
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 401:
                logger.debug("Bearer token falló, reintentando con Basic auth...")
                # Try with basic auth (email:token)
                response = requests.get(
                    f"{self.url}/rest/api/2/serverInfo",
                    auth=('api_token', token),
                    timeout=10
                )
            
            if response.status_code >= 400:
                raise Exception(f"HTTP {response.status_code}: {response.text[:200]}")
            
            logger.debug("Conexión a Jira exitosa")
        except Exception as e:
            logger.debug(f"Error al conectar con Jira: {str(e)}")
            raise Exception(
                f"Error de autenticación Jira:\n"
                f"- URL: {self.url}\n"
                f"- Verifica que el token sea válido (no expirado)\n"
                f"- El token debe ser generado en Jira Settings > Security > API tokens\n"
                f"\nDetalle: {str(e)}"
            )
    
    def _get_headers(self):
        """Get authorization headers for requests."""
        return {
            'Authorization': f'Bearer {self.token}',
            'Content-Type': 'application/json'
        }
    
    def run_jql(self, jql: str, max_results: int = 9999):
        """Executes a JQL query and returns a list of issue dictionaries."""
        logger.debug(f"Ejecutando JQL: {jql[:100]}...")
        try:
            params = {
                'jql': jql,
                'maxResults': max_results,
                'fields': 'key,summary,issuetype,status,priority,assignee,versions'
            }
            
            headers = self._get_headers()
            response = requests.get(
                f"{self.url}/rest/api/2/search",
                params=params,
                headers=headers,
                timeout=30
            )
            
            if response.status_code >= 400:
                error_msg = response.text
                logger.debug(f"Error en JQL: {error_msg}")
                raise Exception(f"HTTP {response.status_code}: {error_msg[:200]}")
            
            data = response.json()
            issues = data.get('issues', [])
            logger.debug(f"Se encontraron {len(issues)} issues")
            
            # Convert to simpler dicts
            result = []
            for issue in issues:
                fields = issue.get('fields', {})
                result.append({
                    "key": issue.get('key'),
                    "summary": fields.get('summary'),
                    "status": fields.get('status', {}).get('name') if fields.get('status') else None,
                    "assignee": fields.get('assignee', {}).get('displayName') if fields.get('assignee') else None,
                    "priority": fields.get('priority', {}).get('name') if fields.get('priority') else None,
                    "severity": fields.get('priority', {}).get('name') if fields.get('priority') else None,
                    "issuetype": fields.get('issuetype', {}).get('name') if fields.get('issuetype') else None,
                    "affectedVersions": ", ".join([v.get('name', '') for v in fields.get('versions', [])]) if fields.get('versions') else None,
                })
            return result
        except Exception as e:
            logger.debug(f"Error en JQL: {str(e)}")
            raise

    def count_by_severity(self, jql: str) -> list[dict]:
        """Returns count of issues grouped by severity."""
        logger.debug(f"Contando por severidad")
        try:
            issues = self.run_jql(jql, max_results=9999)
            severity_map = defaultdict(int)
            for issue in issues:
                # Try to get severity from priority as fallback
                severity = issue.get("severity") or issue.get("priority") or "Unknown"
                severity_map[severity] += 1
            
            # Sort by criticality (Critical, High, Medium, Low)
            severity_order = {"Critical": 0, "Highest": 0, "High": 1, "Medium": 2, "Low": 3, "Unknown": 4}
            sorted_items = sorted(severity_map.items(), key=lambda x: severity_order.get(x[0], 5))
            result = [{"severity": sev, "count": count} for sev, count in sorted_items]
            logger.debug(f"Severidades encontradas: {dict(severity_map)}")
            return result
        except Exception as e:
            logger.debug(f"Error al contar por severidad: {str(e)}")
            raise
