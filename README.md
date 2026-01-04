# GitHub Total Manager MCP

> MCP server para gestionar repositorios GitHub mediante el Model Context Protocol

[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![MCP](https://img.shields.io/badge/MCP-Compatible-purple.svg)](https://modelcontextprotocol.io)

## 📋 Descripción

**GitHub Total Manager** es un servidor MCP (Model Context Protocol) que permite interactuar con repositorios de GitHub a través de herramientas conversacionales. Proporciona funcionalidades para consultar issues, crear pull requests, gestionar ramas y más, todo desde tu asistente de IA favorito.

## ✨ Características

- 🔍 **Consultas de repositorios**: Lista tus repos, issues, milestones y ramas
- 🎯 **Búsqueda avanzada**: Encuentra issues específicas por contenido o título
- ✏️ **Gestión de issues**: Crea, actualiza y gestiona issues con etiquetas
- 🌿 **Control de ramas**: Lista y elimina ramas remotas
- 🔀 **Pull Requests**: Crea PRs directamente desde el MCP
- 🔐 **Autenticación segura**: Usa tokens de GitHub almacenados en `.env`

## 🚀 Instalación

### Prerrequisitos

- Python 3.8 o superior
- Token de acceso personal de GitHub ([crear aquí](https://github.com/settings/tokens))
- Cliente MCP compatible (Claude Desktop, etc.)

### Paso 1: Clonar el repositorio

```bash
git clone https://github.com/TU_USUARIO/mcp-py-github.git
cd mcp-py-github
```

### Paso 2: Crear entorno virtual

```bash
python -m venv .venv
source .venv/bin/activate  # En Windows: .venv\Scripts\activate
```

### Paso 3: Instalar dependencias

```bash
pip install -r requirements.txt
```

### Paso 4: Configurar variables de entorno

Crea un archivo `.env` en la raíz del proyecto:

```env
GITHUB_TOKEN=ghp_tu_token_aqui
```

> ⚠️ **Importante**: Nunca compartas tu token de GitHub. El archivo `.env` está en `.gitignore` por seguridad.

## ⚙️ Configuración

### Configuración para Claude Desktop

Edita el archivo de configuración de Claude Desktop:

**macOS/Linux**: `~/Library/Application Support/Claude/claude_desktop_config.json`  
**Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

Añade la siguiente configuración:

```json
{
  "mcpServers": {
    "github-manager": {
      "command": "python",
      "args": ["/ruta/absoluta/a/mcp-py-github/src/main.py"],
      "env": {
        "GITHUB_TOKEN": "ghp_tu_token_aqui"
      }
    }
  }
}
```

### Configuración para otros clientes MCP

Consulta la documentación de tu cliente MCP específico. Generalmente necesitarás:

- **Comando**: `python /ruta/a/src/main.py`
- **Variable de entorno**: `GITHUB_TOKEN`

## 📖 Uso

Una vez configurado, puedes usar las siguientes herramientas desde tu asistente:

### Consultar repositorios

```
"Lista mis repositorios de GitHub"
```

### Ver issues

```
"Muestra las issues abiertas del repo mcp-py-github"
```

### Buscar issues

```
"Busca issues que mencionen 'authentication' en mi-repo"
```

### Crear issue

```
"Crea una issue en mi-repo con título 'Bug en login' y etiqueta 'bug'"
```

### Actualizar issue

```
"Actualiza la issue #15 de mi-repo, cambia el estado a 'closed'"
```

### Gestionar ramas

```
"Lista las ramas del repositorio mi-repo"
"Elimina la rama feature/old-code de mi-repo"
```

### Crear Pull Request

```
"Crea un PR en mi-repo desde feature/nueva-funcionalidad hacia main"
```

## 🛠️ Herramientas disponibles

| Herramienta | Descripción |
|------------|-------------|
| `list_my_repositories` | Lista todos tus repositorios |
| `get_issues` | Consulta issues (open/closed/all) |
| `search_issue` | Busca issues por texto |
| `list_milestones` | Lista milestones del repo |
| `list_branches` | Lista ramas del repositorio |
| `create_issue` | Crea una nueva issue |
| `update_issue` | Actualiza issue existente |
| `delete_branch` | Elimina una rama remota |
| `manage_pull_request` | Crea un Pull Request |

## 🔒 Seguridad

- **Nunca** commitees tu archivo `.env`
- Usa tokens con los permisos mínimos necesarios
- Revoca tokens antiguos o no utilizados
- Considera usar tokens con expiración

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Por favor:

1. Haz fork del proyecto
2. Crea una rama para tu feature (`git checkout -b feature/amazing-feature`)
3. Commit tus cambios (`git commit -m 'Add amazing feature'`)
4. Push a la rama (`git push origin feature/amazing-feature`)
5. Abre un Pull Request

## 📝 Licencia

Este proyecto está bajo la Licencia MIT. Ver archivo `LICENSE` para más detalles.

## 🐛 Reportar problemas

Si encuentras algún bug o tienes sugerencias, por favor [abre una issue](../../issues/new).

## 📚 Recursos

- [Documentación de MCP](https://modelcontextprotocol.io)
- [FastMCP Documentation](https://github.com/jlowin/fastmcp)
- [PyGithub Documentation](https://pygithub.readthedocs.io)
- [GitHub API Reference](https://docs.github.com/rest)

---

Desarrollado con ❤️ usando [FastMCP](https://github.com/jlowin/fastmcp)
