import sys
import os
from PyQt6.QtWidgets import (
    QApplication,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QFileDialog,
    QTextEdit,
    QLineEdit,
    QLabel,
    QTabWidget,
    QMessageBox,
    QTextBrowser,
)

from jira_client import JiraClient
from html_utils import load_template, save_html, replace_table_content



class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Jira HTML Updater - Reporte RFA")
        self.resize(900, 700)
        
        self.jira = None
        
        main_layout = QVBoxLayout()
        
        # Credentials section
        cred_layout = QHBoxLayout()
        cred_layout.addWidget(QLabel("URL Jira:"))
        self.url_input = QLineEdit()
        self.url_input.setText("https://jira.tid.es")  # Default URL
        cred_layout.addWidget(self.url_input)
        
        cred_layout.addWidget(QLabel("Token API:"))
        self.token_input = QLineEdit()
        self.token_input.setText("OTU4NTE0NDg2NjYzOvUDq136QliNvZ0FihoZz4vZH+Y3")  # Default token
        self.token_input.setEchoMode(QLineEdit.EchoMode.Password)
        cred_layout.addWidget(self.token_input)
        
        connect_btn = QPushButton("Conectar")
        connect_btn.clicked.connect(self.connect_jira)
        cred_layout.addWidget(connect_btn)
        
        main_layout.addLayout(cred_layout)
        
        # Template selection
        template_layout = QHBoxLayout()
        template_layout.addWidget(QLabel("Plantilla HTML:"))
        self.template_path_input = QLineEdit(os.path.join(os.path.dirname(__file__), "sample_template.html"))
        template_layout.addWidget(self.template_path_input)
        browse_btn = QPushButton("Seleccionar")
        browse_btn.clicked.connect(self.choose_template)
        template_layout.addWidget(browse_btn)
        main_layout.addLayout(template_layout)
        
        # Tabs for different queries
        tabs = QTabWidget()
        
        # Tab 1: Scope (1.1)
        scope_widget = QWidget()
        scope_layout = QVBoxLayout()
        scope_layout.addWidget(QLabel("1.1 Scope for this RFA\nColumns: Issue Type, Key, Summary"))
        self.scope_jql = QTextEdit()
        self.scope_jql.setPlaceholderText("project = XYZ AND type in (Feature, Task)")
        self.scope_jql.setMaximumHeight(80)
        scope_layout.addWidget(self.scope_jql)
        scope_layout.addStretch()
        scope_widget.setLayout(scope_layout)
        tabs.addTab(scope_widget, "1.1 Scope")
        
        # Tab 2: Known Issues - Current
        current_widget = QWidget()
        current_layout = QVBoxLayout()
        current_layout.addWidget(QLabel("1.5 Known Issues - Versión Actual\nColumns: Severity, Count\n(Grouping by severity)"))
        self.current_jql = QTextEdit()
        self.current_jql.setPlaceholderText("project = XYZ AND type = Bug AND affectedVersion = \"Current Version\"")
        self.current_jql.setMaximumHeight(80)
        current_layout.addWidget(self.current_jql)
        current_layout.addStretch()
        current_widget.setLayout(current_layout)
        tabs.addTab(current_widget, "1.5 Current")
        
        # Tab 3: Known Issues - Legacy
        legacy_widget = QWidget()
        legacy_layout = QVBoxLayout()
        legacy_layout.addWidget(QLabel("1.5 Known Issues - Legacy\nColumns: Severity, Count\n(Grouping by severity)"))
        self.legacy_jql = QTextEdit()
        self.legacy_jql.setPlaceholderText("project = XYZ AND type = Bug AND affectedVersion = \"Legacy\"")
        self.legacy_jql.setMaximumHeight(80)
        legacy_layout.addWidget(self.legacy_jql)
        legacy_layout.addStretch()
        legacy_widget.setLayout(legacy_layout)
        tabs.addTab(legacy_widget, "1.5 Legacy")
        
        main_layout.addWidget(tabs)
        
        # Generate button
        gen_layout = QHBoxLayout()
        gen_layout.addStretch()
        self.generate_button = QPushButton("Generar HTML para Confluence")
        self.generate_button.setStyleSheet("background-color: #0052CC; color: white; font-weight: bold; padding: 10px; font-size: 14px;")
        self.generate_button.clicked.connect(self.generate)
        gen_layout.addWidget(self.generate_button)
        
        self.copy_button = QPushButton("Copiar HTML al Portapapeles")
        self.copy_button.setStyleSheet("background-color: #36B37E; color: white; font-weight: bold; padding: 10px; font-size: 14px;")
        self.copy_button.clicked.connect(self.copy_html)
        self.copy_button.setEnabled(False)
        gen_layout.addWidget(self.copy_button)
        
        main_layout.addLayout(gen_layout)
        
        # HTML preview
        self.html_preview = QTextBrowser()
        self.html_preview.setMaximumHeight(200)
        self.html_preview.setPlaceholderText("Aquí se mostrará el HTML generado para copiar a Confluence...")
        main_layout.addWidget(QLabel("Vista previa HTML (para copiar a Confluence):"))
        main_layout.addWidget(self.html_preview)
        
        self.setLayout(main_layout)
    
    def connect_jira(self):
        url = self.url_input.text().strip()
        token = self.token_input.text().strip()
        
        if not all([url, token]):
            QMessageBox.warning(self, "Error", "Completa URL y Token API")
            return
        
        # Validate URL format
        if not url.startswith(('http://', 'https://')):
            QMessageBox.warning(self, "Error", "La URL debe comenzar con http:// o https://")
            return
        
        try:
            self.jira = JiraClient(url, token)
            QMessageBox.information(self, "Éxito", "Conectado a Jira exitosamente")
        except Exception as e:
            QMessageBox.critical(self, "Error de Autenticación", str(e))
            self.jira = None
    
    def choose_template(self):
        """Open file dialog to select HTML template."""
        file_path, _ = QFileDialog.getOpenFileName(self, "Seleccionar Plantilla HTML", "", "HTML Files (*.html)")
        if file_path:
            self.template_path_input.setText(file_path)
    
    def copy_html(self):
        """Copy the generated HTML to clipboard."""
        html_content = self.html_preview.toPlainText()
        if html_content:
            clipboard = QApplication.clipboard()
            clipboard.setText(html_content)
            QMessageBox.information(self, "Copiado", "HTML copiado al portapapeles. Ya puedes pegarlo en Confluence.")
        else:
            QMessageBox.warning(self, "Error", "No hay HTML para copiar. Genera el reporte primero.")

    # helper methods -------------------------------------------------------
    def _process_scope(self, soup, txt_output):
        scope_jql = self.scope_jql.toPlainText().strip()
        if not scope_jql:
            return
        scope_issues = self.jira.run_jql(scope_jql)
        # sort by issue type User Story > Task > Bug
        issuetype_order = {"User Story": 0, "Task": 1, "Bug": 2}
        scope_issues = sorted(scope_issues, key=lambda x: issuetype_order.get(x.get("issuetype", "Other"), 3))
        txt_output.append("1.1 SCOPE FOR THIS RFA\n")
        txt_output.append(f"JQL: {scope_jql}\n")
        txt_output.append(f"Total issues: {len(scope_issues)}\n")
        txt_output.append("Columns: Issue Type, Key, Summary\n")
        txt_output.append("-" * 80 + "\n")
        for i, issue in enumerate(scope_issues[:10]):
            txt_output.append(f"{i+1}. {issue.get('issuetype','N/A')} - {issue.get('key','N/A')} - {issue.get('summary','N/A')}\n")
        if len(scope_issues) > 10:
            txt_output.append(f"... y {len(scope_issues) - 10} más\n")
        txt_output.append("\n")
        replace_table_content(soup, "scope-table", scope_issues, ["issuetype", "key", "summary"], self.jira.base_url)

    def _process_known_issues(self, soup, txt_output):
        current_jql = self.current_jql.toPlainText().strip()
        legacy_jql = self.legacy_jql.toPlainText().strip()
        if not (current_jql or legacy_jql):
            return
        current_severity_dict = {}
        legacy_severity_dict = {}
        if current_jql:
            current_severity = self.jira.count_by_severity(current_jql)
            for item in current_severity:
                current_severity_dict[item['severity']] = item['count']
        if legacy_jql:
            legacy_severity = self.jira.count_by_severity(legacy_jql)
            for item in legacy_severity:
                legacy_severity_dict[item['severity']] = item['count']
        severity_order = ["Blocker", "Critical", "Major", "Minor", "Minor (Low)", "Trivial", "Trivial (Low)"]
        all_severities = set(current_severity_dict.keys()) | set(legacy_severity_dict.keys())
        summary_rows = []
        txt_output.append("1.5 KNOWN ISSUES - SUMMARY\n")
        txt_output.append("-" * 80 + "\n")
        txt_output.append(f"{'Severity':<20} {'Current':<15} {'Legacy':<15} {'Total':<15}\n")
        txt_output.append("-" * 80 + "\n")
        sorted_severities = sorted(all_severities, key=lambda x: severity_order.index(x) if x in severity_order else 999)
        for severity in sorted_severities:
            curr = current_severity_dict.get(severity, 0)
            leg = legacy_severity_dict.get(severity, 0)
            tot = curr + leg
            summary_rows.append({"severity": severity, "current": curr, "legacy": leg, "total": tot})
            txt_output.append(f"{severity:<20} {curr:<15} {leg:<15} {tot:<15}\n")
        txt_output.append("\n")
        replace_table_content(soup, "known-issues-summary", summary_rows, ["severity", "current", "legacy", "total"], self.jira.base_url)

    def _process_detailed(self, soup, txt_output):
        current_jql = self.current_jql.toPlainText().strip()
        legacy_jql = self.legacy_jql.toPlainText().strip()
        detailed_issues = []
        if current_jql:
            detailed_issues.extend(self.jira.run_jql(current_jql))
            txt_output.append(f"3.1 DETAILED ISSUES - Current issues added: {len(detailed_issues)}\n")
        if legacy_jql:
            detailed_issues.extend(self.jira.run_jql(legacy_jql))
            txt_output.append(f"3.1 DETAILED ISSUES - Legacy issues added: {len(detailed_issues)}\n")
        if not detailed_issues:
            return
        priority_order = {"Critical": 0, "Highest": 0, "High": 1, "Medium": 2, "Low": 3}
        detailed_issues = sorted(detailed_issues, key=lambda x: priority_order.get(x.get("priority", "Low"), 5))
        txt_output.append(f"3.1 DETAILED ISSUES - TOTAL COMBINED: {len(detailed_issues)}\n")
        txt_output.append("Columns: Key, Summary, Priority, Affected Versions\n")
        txt_output.append("-" * 80 + "\n")
        for i, issue in enumerate(detailed_issues[:20]):
            txt_output.append(f"{i+1}. {issue.get('key','N/A')} - {issue.get('summary','N/A')[:50]}... - {issue.get('priority','N/A')} - {issue.get('affectedVersions','N/A')}\n")
        if len(detailed_issues) > 20:
            txt_output.append(f"... y {len(detailed_issues) - 20} más\n")
        txt_output.append("\n")
        replace_table_content(soup, "detailed-issues", detailed_issues, ["key", "summary", "priority", "affectedVersions"], self.jira.base_url)
    
    def generate(self):
        if not self.jira:
            QMessageBox.warning(self, "Error", "Conecta a Jira primero")
            return
        
        tpl = self.template_path_input.text().strip()
        if not tpl:
            QMessageBox.warning(self, "Error", "Selecciona una plantilla HTML")
            return
        
        try:
            soup = load_template(tpl)
            txt_output = []
            txt_output.append("=== DATOS DE QUERIES JIRA ===\n")
            
            # process each section via helper methods
            self._process_scope(soup, txt_output)
            self._process_known_issues(soup, txt_output)
            self._process_detailed(soup, txt_output)
            
            # Save HTML
            out_path, _ = QFileDialog.getSaveFileName(self, "Guardar HTML", "", "HTML Files (*.html)")
            if out_path:
                save_html(soup, out_path)
                txt_path = out_path.replace('.html', '_data.txt')
                with open(txt_path, 'w', encoding='utf-8') as f:
                    f.writelines(txt_output)
                html_content = str(soup)
                self.html_preview.setHtml(html_content)
                self.copy_button.setEnabled(True)
                QMessageBox.information(self, "Éxito", f"Archivos generados:\nHTML: {out_path}\nTXT: {txt_path}\n\nHTML también disponible en la pestaña 'Preview' para copiar y pegar en Confluence.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al generar: {str(e)}")


def main():
    app = QApplication(sys.argv)
    w = MainWindow()
    w.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
