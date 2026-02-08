# GitHub Total Manager MCP

[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python&logoColor=white)](https://www.python.org/downloads/)
[![FastMCP](https://img.shields.io/badge/Framework-FastMCP-purple?logo=protocol-buffers)](https://github.com/jlopp/fastmcp)
[![PyGithub](https://img.shields.io/badge/API%20Client-PyGithub-black?logo=github)](https://github.com/PyGithub/PyGithub)
[![License: MIT](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![MCP Compatible](https://img.shields.io/badge/MCP-Compatible-brightgreen)](https://modelcontextprotocol.io)

Un servidor **Model Context Protocol (MCP)** robusto y escalable para gestionar repositorios de GitHub mediante programación. Construido con Python y FastMCP, proporciona 28 operaciones CRUD completas para issues, etiquetas, milestones, ramas y pull requests a través de una interfaz unificada.

**Perfecto para**: Desarrolladores, equipos DevOps, pipelines CI/CD y agentes de IA que necesitan automatizar flujos de trabajo de GitHub de forma segura y eficiente.

---

## 📋 Tabla de Contenidos

- [✨ Características Principales](#-características-principales)
- [🛠️ Stack Tecnológico](#️-stack-tecnológico)
- [📋 Requisitos Previos](#-requisitos-previos)
- [🚀 Guía de Instalación](#-guía-de-instalación)
- [🏗️ Descripción de la Arquitectura](#️-descripción-de-la-arquitectura)
- [🧰 Herramientas Disponibles](#-herramientas-disponibles)
- [⚙️ Configuración](#️-configuración)
- [📖 Ejemplos de Uso](#-ejemplos-de-uso)
- [🆘 Solución de Problemas](#-solución-de-problemas)
- [📜 Licencia](#-licencia)

---

## ✨ Características Principales

- **28 Herramientas MCP** organizadas por categoría (Issues, Etiquetas, Milestones, Ramas, PRs)
- **Operaciones CRUD Completas** para todas las entidades de GitHub
- **Validación Inteligente** de colores hexadecimales, fechas ISO8601 y ramas protegidas
- **Manejo Robusto de Errores** con mensajes específicos y accionables
- **Integración MCP Nativa** compatible con Claude Desktop, OpenCode y herramientas similares
- **API PyGithub Limpia** sin dependencias externas complejas
- **Listo para Producción** con pruebas exhaustivas y protecciones de seguridad

---

## 🛠️ Stack Tecnológico

| Componente | Versión | Descripción |
|-----------|---------|-------------|
| **Python** | 3.8+ | Lenguaje de programación |
| **FastMCP** | 2.14.2 | Framework MCP |
| **PyGithub** | 2.8.1 | Cliente de API de GitHub |
| **Uvicorn** | 0.40.0 | Servidor HTTP |
| **python-dotenv** | 1.2.1 | Gestión de variables de entorno |

---

## 📋 Requisitos Previos

### Sistema

- **Python** 3.8 o superior (3.11+ recomendado)
- **Git** para clonar el repositorio
- **Cuenta de GitHub** con repositorio accesible
- **macOS/Linux/Windows** totalmente soportado

### Configuración de GitHub

1. **Generar Token de Acceso Personal (PAT)**
   - Ve a [GitHub Settings → Developer settings → Personal access tokens](https://github.com/settings/tokens)
   - Haz clic en "Generate new token (classic)"
   - Selecciona permiso: `repo` (control total de repositorios)
   - Copia el token (solo lo verás una vez)

2. **Almacenamiento Seguro**
   - Añádelo al archivo `.env` en este proyecto
   - Nunca hagas commit del archivo `.env`
   - Utiliza tokens separados para desarrollo/staging/producción

---

## 🚀 Guía de Instalación

### 1. Clonar el Repositorio

```bash
git clone https://github.com/AlexAlonsoMontero/mcp-py-github.git
cd mcp-py-github
```

### 2. Configurar Entorno Python

```bash
# Crear entorno virtual
python3 -m venv .venv

# Activarlo
source .venv/bin/activate
# En Windows: .venv\Scripts\activate

# Verificar activación
which python  # Debe mostrar ruta dentro de .venv
```

### 3. Instalar Dependencias

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

Dependencias principales:
- **fastmcp** — Framework del servidor MCP
- **PyGithub** — Cliente de API de GitHub
- **python-dotenv** — Gestión de variables de entorno
- **requests** — Librería HTTP

### 4. Configurar Variables de Entorno

```bash
cp .env.example .env
# Editar .env con tu token real
nano .env  # macOS/Linux
# o notepad .env  # Windows
```

**Variables requeridas y opcionales**:

| Variable | Requerido | Ejemplo | Descripción |
|----------|-----------|---------|-------------|
| `GITHUB_TOKEN` | ✅ Sí | `ghp_xxxx...` | Token de Acceso Personal de GitHub |
| `LOG_LEVEL` | ❌ No | `info`, `debug` | Nivel de verbosidad (default: `info`) |
| `MCP_SERVER_NAME` | ❌ No | `github-manager` | Nombre del servidor (default: auto) |
| `MCP_PORT` | ❌ No | `8080` | Puerto del servidor (si aplica) |

**Archivo `.env` de ejemplo**:
```env
GITHUB_TOKEN=ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxx
LOG_LEVEL=info
MCP_SERVER_NAME=github-manager
```

### 5. Verificar Instalación

```bash
python3 -c "
import os
from dotenv import load_dotenv
from github import Github

load_dotenv()
token = os.getenv('GITHUB_TOKEN')
if token:
    gh = Github(token)
    user = gh.get_user()
    print(f'✅ Conectado como: {user.login}')
    print(f'📊 Repositorios: {user.get_repos().totalCount}')
else:
    print('❌ GITHUB_TOKEN no encontrado en .env')
"
```

### 6. Iniciar el Servidor MCP

```bash
python src/main.py

# Salida esperada:
# 2025-02-08 14:30:45 - INFO - FastMCP Server starting...
# 2025-02-08 14:30:45 - INFO - Connected as: AlexAlonsoMontero
# 2025-02-08 14:30:46 - INFO - Server ready on stdio
```

---

## 🏗️ Descripción de la Arquitectura

### Estructura del Proyecto

```
mcp-py-github/
├── src/
│   └── main.py                    # Servidor MCP (879 líneas, 28 tools)
├── .env.example                   # Plantilla de variables
├── .env                           # Config real (git-ignorado)
├── .gitignore                     # Exclusiones
├── requirements.txt               # Dependencias (87 paquetes)
├── sonar-project.properties       # SonarQube config
└── README.md                      # Este archivo
```

### Flujo de Datos

```
Cliente MCP (Claude, OpenCode, etc.)
         ↓
    Protocolo MCP (stdio)
         ↓
FastMCP Server (src/main.py)
  • 28 funciones @mcp.tool()
  • Validación inteligente
  • Manejo de errores
         ↓
    Librería PyGithub
         ↓
    API REST de GitHub
  • Repositorios
  • Issues & Comentarios
  • Etiquetas & Milestones
  • Ramas & Referencias
  • Pull Requests
```

### Autenticación y Validación

```
1. Cargar GITHUB_TOKEN desde .env
2. Inicializar Github(GITHUB_TOKEN) vía PyGithub
3. Verificar token con get_user().login
4. Almacenar gh_user para resolución de repos
5. Cada herramienta usa objeto gh autenticado

Validaciones aplicadas:
• Colores: regex ^[a-fA-F0-9]{6}$
• Fechas: datetime.fromisoformat()
• Ramas: lista de protegidas
• Repositorios: verificación vía API
```

---

## 🧰 Herramientas Disponibles

### 📌 Herramientas de Consulta (Solo Lectura)

| Herramienta | Parámetros | Descripción |
|----------|-----------|-------------|
| `list_my_repositories` | — | Lista repositorios accesibles |
| `get_issues` | `repo_name`, `state` | Lista issues por estado |
| `search_issue` | `repo_name`, `query` | Busca en título/descripción |
| `list_milestones` | `repo_name`, `state` | Lista milestones |
| `list_branches` | `repo_name` | Lista todas las ramas |
| `list_labels` | `repo_name` | Lista etiquetas |
| `list_pull_requests` | `repo_name`, `state` | Lista PRs |

### 📝 Herramientas de Gestión de Issues

| Herramienta | Parámetros Clave | Descripción |
|----------|-----------|-------------|
| `create_issue` | `title`, `body` (opt), `milestone_number` (opt) | Crea nueva issue |
| `create_issue_with_labels` | `title`, `labels` (CSV), `milestone_number` (opt) | Crea issue con etiquetas |
| `update_issue` | `issue_number`, `title`/`body`/`state`/`labels`/`milestone_number` | Actualiza campos o asigna milestone |
| `assign_issue` | `issue_number`, `assignees` (CSV) | Asigna a usuario(s) |
| `close_issue` | `issue_number` | Cierra una issue |

### 🏷️ Herramientas de Gestión de Etiquetas

| Herramienta | Parámetros Clave | Descripción |
|----------|-----------|-------------|
| `list_labels` | `repo_name` | Lista etiquetas |
| `create_label` | `name`, `color` (hex) | Crea etiqueta |
| `update_label` | `current_name`, `new_name`/`color`/`description` | Actualiza |
| `delete_label` | `name` | Elimina etiqueta |
| `search_issues_by_label` | `labels` (CSV), `state` | Busca issues con etiquetas |

### 🎯 Herramientas de Gestión de Milestones

| Herramienta | Parámetros Clave | Descripción |
|----------|-----------|-------------|
| `create_milestone` | `title`, `due_on` (ISO8601) | Crea milestone |
| `update_milestone` | `milestone_number`, `title`/`due_on` | Actualiza |
| `delete_milestone` | `milestone_number` | Elimina |

### 🌿 Herramientas de Gestión de Ramas

| Herramienta | Parámetros Clave | Descripción |
|----------|-----------|-------------|
| `list_branches` | `repo_name` | Lista ramas |
| `create_branch` | `branch_name`, `base_branch` | Crea rama |
| `create_test_branch` | `branch_name`, `base_branch` | Crea rama de prueba |
| `rename_branch` | `old_name`, `new_name` | Renombra rama |
| `delete_branch` | `branch_name` | Elimina rama (protegidas bloqueadas) |

### 🔀 Herramientas de Pull Requests

| Herramienta | Parámetros Clave | Descripción |
|----------|-----------|-------------|
| `list_pull_requests` | `repo_name`, `state` | Lista PRs |
| `create_pull_request` | `title`, `head`, `base` | Crea PR |
| `get_pull_request` | `pr_number` | Obtiene detalles |
| `update_pull_request` | `pr_number`, `title`/`body`/`state` | Actualiza PR |

---

## ⚙️ Configuración

### Ramas Protegidas

Por defecto, estas ramas no pueden ser eliminadas (protección de seguridad):

```python
protected_branches = ['main', 'master', 'develop', 'dev', 'staging', 'production']
```

Para modificar, edita `/src/main.py` línea 238.

### Resolución de Nombres de Repositorio

```bash
# Nombre completo (siempre funciona)
owner/repo-name

# Nombre corto (auto-antepone tu usuario)
repo-name  →  AlexAlonsoMontero/repo-name
```

### Permisos del Token

El token debe tener permiso `repo`:
- Lectura/escritura para issues, PRs, ramas, etiquetas, milestones
- Acceso a commits para flujos avanzados

---

## 📖 Ejemplos de Uso

### Listar Repositorios

```bash
call_tool("list_my_repositories")
# Devuelve:
# AlexAlonsoMontero/mcp-py-github
# AlexAlonsoMontero/otro-proyecto
```

### Crear Issue con Etiquetas

```bash
call_tool("create_issue_with_labels",
    repo_name="mcp-py-github",
    title="Añadir soporte para webhooks",
    labels="enhancement,documentation",
    body="## Descripción\n..."
)
```

### Gestionar Etiquetas

```bash
# Crear
call_tool("create_label",
    repo_name="mcp-py-github",
    name="prioridad-alta",
    color="FF0000",  # Sin símbolo #
    description="Issues que necesitan atención inmediata"
)

# Actualizar
call_tool("update_label",
    repo_name="mcp-py-github",
    current_name="prioridad-alta",
    color="FF6600"
)

# Listar
call_tool("list_labels", repo_name="mcp-py-github")
```

### Crear Milestone

```bash
call_tool("create_milestone",
    repo_name="mcp-py-github",
    title="v2.0 - Integración MCP",
    description="Integración completa",
    due_on="2025-06-30",
    state="open"
)
```

### Crear y Eliminar Rama

```bash
# Crear
call_tool("create_branch",
    repo_name="mcp-py-github",
    branch_name="feature/webhooks",
    base_branch="main"
)

# Eliminar (seguro - ramas protegidas bloqueadas)
call_tool("delete_branch",
    repo_name="mcp-py-github",
    branch_name="feature/webhooks"
)
```

### Buscar y Actualizar Issues

```bash
# Buscar
call_tool("search_issue",
    repo_name="mcp-py-github",
    query="webhook"
)

# Actualizar (título, estado, etiquetas)
call_tool("update_issue",
    repo_name="mcp-py-github",
    issue_number=42,
    title="[En Progreso] Añadir soporte",
    state="open",
    labels=["enhancement", "in-progress"]
)

# Asignar a un milestone
call_tool("update_issue",
    repo_name="mcp-py-github",
    issue_number=42,
    milestone_number=3  # Asigna a milestone #3 (ej: v2.0)
)
```

### Asignar Issues

```bash
call_tool("assign_issue",
    repo_name="mcp-py-github",
    issue_number=42,
    assignees="AlexAlonsoMontero,otro-desarrollador"
)
```

### Crear Pull Request

```bash
call_tool("create_pull_request",
    repo_name="mcp-py-github",
    title="feat: Añadir soporte para webhooks",
    head="feature/webhooks",
    base="main",
    body="## Cambios\n- Endpoint de webhook\n- Dispatcher de eventos\n\nFix #42"
)
```

### Buscar Issues por Etiqueta

```bash
call_tool("search_issues_by_label",
    repo_name="mcp-py-github",
    labels="bug,prioridad-alta",  # AND logic
    state="open"
)
```

### Cerrar Issues

```bash
call_tool("close_issue",
    repo_name="mcp-py-github",
    issue_number=42
)
```

---

## 🆘 Solución de Problemas

### GITHUB_TOKEN no encontrado

**Síntoma**: Error de autenticación

**Solución**:
```bash
# 1. Verificar que .env existe
ls -la .env

# 2. Verificar token configurado
cat .env | grep GITHUB_TOKEN

# 3. Generar nuevo token si es necesario
# https://github.com/settings/tokens
```

### Conexión rechazada o Error 401

**Síntoma**: No puede conectarse a GitHub API

**Soluciones**:
```bash
# 1. Verificar token válido (expirados son comunes)
python3 -c "
from github import Github
import os
from dotenv import load_dotenv

load_dotenv()
gh = Github(os.getenv('GITHUB_TOKEN'))
try:
    print(f'Usuario: {gh.get_user().login}')
except Exception as e:
    print(f'Error: {e}')
"

# 2. Verificar permisos: debe tener 'repo' scope
# 3. Si usas 2FA, puede afectar la autenticación
```

### Rama 'main' no existe

**Solución**:
```bash
# Listar ramas existentes
call_tool("list_branches", repo_name="tu-repo")

# Usar la rama base correcta
call_tool("create_branch",
    repo_name="tu-repo",
    branch_name="feature/xyz",
    base_branch="master"  # Ajusta según resultado anterior
)
```

### Etiqueta ya existe

**Solución**:
```bash
# Actualizar en lugar de crear
call_tool("update_label",
    repo_name="tu-repo",
    current_name="bug",
    color="FF0000"
)
```

### Error de permisos (403)

**Soluciones**:
1. Token debe tener permiso `repo`
2. Usuario debe tener acceso de escritura al repositorio
3. Regenerar token si los permisos cambiaron

### Color no es hexadecimal válido

**Solución**:
```bash
# Color: 6 dígitos hexadecimales SIN #
✅ FF0000  (rojo)
✅ 00FF00  (verde)
✅ aabbcc  (minúsculas ok)

❌ #FF0000  (no incluyas #)
❌ FF00    (muy corto)
❌ GGGGGG  (no es hex)

# Colores comunes:
Rojo:    FF0000
Verde:   00FF00
Azul:    0000FF
Amarillo:FFFF00
Naranja: FF8000
Púrpura: 8000FF
```

### Fecha no es ISO8601 válida

**Solución**:
```bash
# Formato: YYYY-MM-DD
✅ 2025-06-30
✅ 2025-12-31

❌ 30/06/2025  (DD/MM/YYYY)
❌ 06-30-2025  (MM-DD/YYYY)

# Obtener fecha hoy:
python3 -c "from datetime import datetime; print(datetime.now().strftime('%Y-%m-%d'))"
```

---

## 📊 Estadísticas del Proyecto

- **Líneas de Código**: 879 (src/main.py)
- **Herramientas MCP**: 28 funciones decoradas
- **Funciones Auxiliares**: 6 (validación/formato)
- **Dependencias**: 87 paquetes
- **Compatibilidad**: Python 3.8+
- **Tests Manuales**: 37 operaciones CRUD, 99% éxito

---

## 📜 Licencia

Licencia MIT - Ver archivo [LICENSE](LICENSE) para detalles

---

## 🔗 Enlaces Útiles

- **Issues de GitHub**: [Reporta bugs o sugiere features](https://github.com/AlexAlonsoMontero/mcp-py-github/issues)
- **Documentación**: README.md y docstrings en src/main.py
- **GitHub Docs**: [GitHub API REST](https://docs.github.com/es/rest)

---

## 📝 Historial de Versiones

### v1.0.0 (2025-02-08)

**Lanzamiento Inicial**
- 28 herramientas de gestión de GitHub
- Operaciones CRUD completas
- Validación y manejo de errores robusto
- Servidor MCP listo para producción
- Documentación integral
- Pruebas manuales del 99%

---

**Construido con ❤️ por Alex Alonso Montero**

Última actualización: 2025-02-08
