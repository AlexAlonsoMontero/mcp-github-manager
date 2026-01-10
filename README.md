# GitHub Total Manager MCP

> **Gestor integral de GitHub para Agentes de IA mediante el Model Context Protocol (MCP)**

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![MCP Compatible](https://img.shields.io/badge/MCP-Compatible-purple.svg)](https://modelcontextprotocol.io)
[![Code Style: Black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

## 📋 Descripción

**GitHub Total Manager** es un servidor MCP (Model Context Protocol) robusto y eficiente diseñado para dotar a tus asistentes de IA (como Claude Desktop, OpenCode, etc.) de capacidades avanzadas para interactuar con la plataforma GitHub.

Este servidor permite realizar operaciones de lectura y escritura de forma segura, desde consultar el estado de tus repositorios hasta gestionar el ciclo de vida completo de issues, ramas y pull requests, todo a través de una interfaz de lenguaje natural.

## ✨ Características Principales

- **🔍 Visibilidad Completa**: Consulta repositorios, ramas, milestones e issues con filtros inteligentes.
- **🛠️ Gestión de Issues**: Ciclo completo de creación, actualización, etiquetado y búsqueda semántica de issues.
- **🛡️ Gestión Segura de Ramas**: Creación y eliminación de ramas con protección integrada para ramas críticas (main, develop, etc.).
- **🔀 Pull Requests**: Automatización de la creación de PRs para agilizar el flujo de trabajo.
- **🔐 Seguridad Primero**: Manejo de credenciales mediante variables de entorno y validaciones de permisos.

## 🛠️ Catálogo de Herramientas (Tools)

Este servidor expone las siguientes herramientas para el modelo:

### 1. Consultas y Búsqueda

| Herramienta            | Descripción                                                                                                |
| :--------------------- | :--------------------------------------------------------------------------------------------------------- |
| `list_my_repositories` | Obtiene una lista de todos los repositorios a los que el usuario autenticado tiene acceso.                 |
| `get_issues`           | Recupera las últimas issues de un repositorio. Permite filtrar por estado (`open`, `closed`).              |
| `search_issue`         | Realiza una búsqueda avanzada de issues por texto en título o descripción, devolviendo detalles completos. |
| `list_milestones`      | Lista los hitos (milestones) disponibles en un repositorio.                                                |
| `list_branches`        | Muestra todas las ramas existentes en un repositorio.                                                      |

### 2. Gestión de Issues

| Herramienta                | Descripción                                                                          | Argumentos Clave                                      |
| :------------------------- | :----------------------------------------------------------------------------------- | :---------------------------------------------------- |
| `create_issue`             | Crea una nueva issue simple.                                                         | `title`, `body`, `milestone_number`                   |
| `create_issue_with_labels` | Crea una issue asignando etiquetas desde el inicio.                                  | `title`, `labels` (string separado por comas), `body` |
| `update_issue`             | Actualiza una issue existente. Permite modificar título, cuerpo, estado y etiquetas. | `issue_number`, `state`, `labels` (lista)             |

### 3. Gestión de Ramas y PRs

| Herramienta           | Descripción                                                                                       | Argumentos Clave                |
| :-------------------- | :------------------------------------------------------------------------------------------------ | :------------------------------ |
| `delete_branch`       | Elimina una rama remota. Incluye protecciones para evitar borrar ramas principales por accidente. | `repo_name`, `branch_name`      |
| `create_test_branch`  | Crea una rama nueva basada en otra (por defecto `main`), útil para pruebas rápidas.               | `branch_name`, `base_branch`    |
| `manage_pull_request` | Crea un Pull Request entre dos ramas.                                                             | `title`, `head`, `base`, `body` |

## 🚀 Instalación y Configuración

Sigue estos pasos para poner en marcha tu servidor MCP.

### Prerrequisitos

- Python 3.8 o superior.
- Una cuenta de GitHub y un [Personal Access Token (Classic)](https://github.com/settings/tokens) con permisos de `repo`.
- Un cliente MCP compatible (Claude Desktop, VS Code con extensión MCP, etc.).

### 1. Clonar el repositorio

```bash
git clone https://github.com/TU_USUARIO/mcp-py-github.git
cd mcp-py-github
```

### 2. Configurar el entorno virtual

Es una buena práctica aislar las dependencias del proyecto.

```bash
python3 -m venv .venv
source .venv/bin/activate  # En Linux/macOS
# .venv\Scripts\activate   # En Windows
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configuración de Credenciales

Crea un archivo `.env` en la raíz del proyecto basándote en el siguiente ejemplo. **Nunca compartas este archivo.**

```env
GITHUB_TOKEN=ghp_tustringSuperSecretoDeGithub...
```

## ⚙️ Integración con Clientes MCP

### Claude Desktop

Edita tu archivo de configuración `claude_desktop_config.json`:

- **macOS/Linux**: `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

```json
{
  "mcpServers": {
    "github-manager": {
      "command": "/rut/absoluta/a/mcp-py-github/.venv/bin/python",
      "args": ["/ruta/absoluta/a/mcp-py-github/src/main.py"]
    }
  }
}
```

### OpenCode / Otros

Asegúrate de apuntar siempre al ejecutable de Python dentro de tu entorno virtual (`.venv`) y pasar la ruta absoluta a `src/main.py`.

```json
{
  "mcp": {
    "github-manager": {
      "type": "local",
      "command": [
        "/ruta/a/mcp-py-github/.venv/bin/python",
        "/ruta/a/mcp-py-github/src/main.py"
      ],
      "enabled": true
    }
  }
}
```

## 📖 Ejemplos de Uso

Una vez conectado, puedes pedirle a tu asistente cosas como:

- _"Lista mis repositorios y búscame las issues abiertas en el proyecto 'mi-webapp'."_
- _"Crea una rama llamada 'fix/login-error' basada en main en el repo 'mi-webapp'."_
- _"Busca issues que hablen de 'autenticación' y resúmemelas."_
- _"Crea una issue titulada 'Error 500 en endpoint /api/users' con la etiqueta 'bug' y asígnala al milestone actual."_
- _"Genera un Pull Request de 'feature/nueva-ui' a 'main' con el título 'Rediseño del Dashboard'."_

## 🤝 Contribuciones

¡Las contribuciones son bienvenidas! Si deseas mejorar este proyecto:

1.  Haz un Fork del repositorio.
2.  Crea una rama para tu funcionalidad (`git checkout -b feature/nueva-feature`).
3.  Haz tus cambios y realiza commit (`git commit -m 'feat: agrega nueva capacidad'`).
4.  Haz Push a la rama (`git push origin feature/nueva-feature`).
5.  Abre un Pull Request.

## 📄 Licencia

Este proyecto está bajo la Licencia [MIT](LICENSE).

## 📬 Contacto

Si tienes dudas, sugerencias o necesitas más información sobre el desarrollo de este MCP, no dudes en escribirme:

📧 **Email**: [lxalonso@gmail.com]

---

_Desarrollado con ❤️ usando [FastMCP](https://github.com/jlowin/fastmcp) y la API de GitHub._
