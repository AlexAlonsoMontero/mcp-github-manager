import os
import json
import re
from typing import Optional, List
from datetime import datetime, date
from dotenv import load_dotenv
from fastmcp import FastMCP
from github import Github, GithubException

load_dotenv()
mcp = FastMCP("GitHub-Total-Manager")
gh = Github(os.getenv("GITHUB_TOKEN"))

# Obtenemos el usuario una sola vez al arrancar
try:
    gh_user = gh.get_user().login
except (GithubException, Exception):
    gh_user = None

# --- FUNCIONES AUXILIARES (No son herramientas) ---
def _get_full_repo_name(name: str) -> str:
    """Si no hay '/', le añade el usuario por defecto."""
    if "/" not in name and gh_user:
        return f"{gh_user}/{name}"
    return name

def _validate_hex_color(color: str) -> bool:
    """Valida que el color sea un hexadecimal válido (sin #)."""
    return bool(re.match(r'^[a-fA-F0-9]{6}$', color))

def _validate_iso_date(date_str: str) -> bool:
    """Valida que sea una fecha ISO8601 válida."""
    try:
        datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        return True
    except (ValueError, AttributeError):
        return False

def _format_label(label) -> str:
    """Formatea una etiqueta para visualización."""
    return f"[{label.name}] Color: #{label.color} | Descripción: {label.description or 'N/A'}"

def _format_milestone(milestone) -> str:
    """Formatea un milestone para visualización."""
    due_date = f" | Vence: {milestone.due_on}" if milestone.due_on else ""
    return f"[{milestone.title}] (ID: {milestone.number}, Estado: {milestone.state}){due_date}"

def _format_pr(pr) -> str:
    """Formatea un pull request para visualización."""
    return f"#{pr.number}: {pr.title} [{pr.state}] | {pr.html_url}"

# --- 1. CONSULTAS (READ OPERATIONS) ---

@mcp.tool()
def list_my_repositories() -> List[str]:
    """Lista todos los repositorios accesibles por el usuario."""
    return [repo.full_name for repo in gh.get_user().get_repos()]

@mcp.tool()
def get_issues(repo_name: str, state: str = "open") -> str:
    """Consulta issues de un repo. Puedes usar solo el nombre del repo."""
    try:
        full_name = _get_full_repo_name(repo_name)
        repo = gh.get_repo(full_name)
        issues = repo.get_issues(state=state)
        
        # Convertir PaginatedList a lista y tomar primeros 10
        issues_list = list(issues)[:10]
        output = [f"#{i.number}: {i.title} [{i.state}]" for i in issues_list]
        return "\n".join(output) if output else f"🔎 No hay issues en {full_name}"
    except Exception as e:
        return f"❌ Error: {str(e)}"

@mcp.tool()
def search_issue(repo_name: str, query: str) -> str:
    """Busca una issue específica y devuelve detalles completos (título, descripción, labels)."""
    try:
        repo = gh.get_repo(_get_full_repo_name(repo_name))
        issues = repo.get_issues(state='all')
        
        results = []
        for i in issues:
            # Buscamos en título o en el cuerpo de la issue
            if query.lower() in i.title.lower() or (i.body and query.lower() in i.body.lower()):
                labels = ", ".join([l.name for l in i.get_labels()]) or "Sin etiquetas"
                
                # Bloque de información detallada
                detail = (
                    f"--- ISSUE #{i.number} ---\n"
                    f"Título: {i.title}\n"
                    f"Estado: {i.state}\n"
                    f"Etiquetas: {labels}\n"
                    f"Descripción: {i.body[:200]}..." if i.body else "Sin descripción"
                )
                results.append(detail)
        
        return "\n\n".join(results) if results else f"🔎 No se encontró nada con '{query}'."
    except Exception as e:
        return f"❌ Error en la búsqueda: {str(e)}"

@mcp.tool()
def list_milestones(repo_name: str, state: str = "open") -> str:
    """Lista milestones (hitos)."""
    repo = gh.get_repo(_get_full_repo_name(repo_name))
    mstones = repo.get_milestones(state=state)
    return "\n".join([f"{m.title} (ID: {m.number})" for m in mstones])

@mcp.tool()
def list_branches(repo_name: str) -> List[str]:
    """Lista todas las ramas."""
    repo = gh.get_repo(_get_full_repo_name(repo_name))
    return [b.name for b in repo.get_branches()]

# --- 2. EDICIÓN Y ESCRITURA ---

@mcp.tool()
def update_issue(
    repo_name: str, 
    issue_number: int, 
    title: Optional[str] = None, 
    body: Optional[str] = None, 
    state: Optional[str] = None,
    labels: Optional[List[str]] = None,
    milestone_number: Optional[int] = None
) -> str:
    """
    Actualiza cualquier campo de una issue: título, descripción, estado, etiquetas o milestone.
    :param labels: Lista de nombres de etiquetas, ej: ["bug", "priority"]
    :param milestone_number: ID numérico del milestone (opcional).
    """
    try:
        repo = gh.get_repo(_get_full_repo_name(repo_name))
        issue = repo.get_issue(number=issue_number)
        
        # Diccionario con los argumentos que vamos a cambiar
        edit_kwargs = {}
        if title: edit_kwargs['title'] = title
        if body: edit_kwargs['body'] = body
        if state: edit_kwargs['state'] = state
        if labels is not None: edit_kwargs['labels'] = labels
        
        # Manejar milestone
        if milestone_number is not None:
            try:
                milestone = repo.get_milestone(number=milestone_number)
                edit_kwargs['milestone'] = milestone
            except GithubException:
                return f"❌ Error: El milestone #{milestone_number} no existe en el repositorio {repo_name}."

        if not edit_kwargs:
            return "⚠️ No se proporcionaron campos para actualizar."

        issue.edit(**edit_kwargs)
        
        return f"✅ Issue #{issue_number} actualizada con éxito en {repo_name}."
    except Exception as e:
        return f"❌ Error al actualizar: {str(e)}"
    
@mcp.tool()
def create_issue(
    repo_name: str, 
    title: str, 
    body: Optional[str] = None,
    milestone_number: Optional[int] = None
) -> str:
    """
    Crea una nueva issue en el repositorio.
    :param repo_name: Nombre del repo (puedes omitir el usuario si está en el .env).
    :param title: Título de la issue.
    :param body: Descripción detallada.
    :param milestone_number: ID numérico del milestone (opcional).
    """
    try:
        repo = gh.get_repo(_get_full_repo_name(repo_name))
        
        # Preparar argumentos opcionales
        kwargs = {}
        if body: kwargs['body'] = body
        
        if milestone_number:
            # Buscamos el objeto milestone por su número
            milestone = repo.get_milestone(number=milestone_number)
            kwargs['milestone'] = milestone

        new_issue = repo.create_issue(title=title, **kwargs)
        
        return f"✅ Issue creada con éxito: #{new_issue.number} - {new_issue.html_url}"
    except Exception as e:
        return f"❌ Error al crear la issue: {str(e)}"

@mcp.tool()
def create_issue_with_labels(
    repo_name: str, 
    title: str, 
    labels: str,
    body: Optional[str] = None,
    milestone_number: Optional[int] = None
) -> str:
    """
    Crea una nueva issue en el repositorio con etiquetas.
    :param repo_name: Nombre del repo (puedes omitir el usuario si está en el .env).
    :param title: Título de la issue.
    :param labels: Etiquetas separadas por comas (ej: 'bug,documentation,enhancement').
    :param body: Descripción detallada.
    :param milestone_number: ID numérico del milestone (opcional).
    """
    try:
        repo = gh.get_repo(_get_full_repo_name(repo_name))
        
        # Preparar argumentos opcionales
        kwargs = {}
        if body: kwargs['body'] = body
        
        # Procesar labels - separar por comas y limpiar espacios
        if labels:
            labels_list = [label.strip() for label in labels.split(',') if label.strip()]
            kwargs['labels'] = labels_list
        
        if milestone_number:
            # Buscamos el objeto milestone por su número
            milestone = repo.get_milestone(number=milestone_number)
            kwargs['milestone'] = milestone

        new_issue = repo.create_issue(title=title, **kwargs)
        
        # Formatear labels para el mensaje de retorno
        labels_msg = ""
        if 'labels' in kwargs:
            labels_msg = f" con etiquetas: {', '.join(kwargs['labels'])}"
        
        return f"✅ Issue creada con éxito: #{new_issue.number} - {new_issue.html_url}{labels_msg}"
    except Exception as e:
        return f"❌ Error al crear la issue: {str(e)}"

@mcp.tool()
def delete_branch(repo_name: str, branch_name: str) -> str:
    """Borra una rama. Protege ramas críticas como main, master, develop."""
    try:
        repo = gh.get_repo(_get_full_repo_name(repo_name))
        
        # 1. Validar que la rama existe
        try:
            branch_ref = repo.get_git_ref(f"heads/{branch_name}")
        except GithubException:
            return f"❌ Error: La rama '{branch_name}' no existe en el repositorio {repo_name}."
        
        # 2. Proteger ramas críticas
        protected_branches = ['main', 'master', 'develop', 'dev', 'staging', 'production']
        if branch_name.lower() in protected_branches:
            return f"❌ Error: No se puede borrar la rama '{branch_name}'. Es una rama protegida. Ramas protegidas: {', '.join(protected_branches)}"
        
        # 3. Verificar si es la rama default del repositorio
        default_branch = repo.default_branch
        if branch_name == default_branch:
            return f"❌ Error: No se puede borrar la rama '{branch_name}'. Es la rama por defecto del repositorio ({default_branch})."
        
        # 4. Advertencia de seguridad (confirmación implícita)
        # En un entorno real, querrías una confirmación explícita
        
        # 5. Borrar la rama
        branch_ref.delete()
        
        # 6. Confirmación exitosa
        return f"✅ Rama '{branch_name}' borrada exitosamente del repositorio {repo_name}."
        
    except Exception as e:
        # Manejo específico de errores comunes
        error_str = str(e)
        
        if "403" in error_str:
            return f"❌ Error de permisos: No tienes permisos para borrar la rama '{branch_name}'. Verifica que tienes acceso de escritura al repositorio."
        elif "404" in error_str:
            return f"❌ Error: La rama '{branch_name}' no existe o el repositorio '{repo_name}' no fue encontrado."
        elif "409" in error_str:
            return "❌ Error: Conflicto al borrar la rama. Puede que tenga protección de rama activa en GitHub."
        elif "reference already exists" in error_str.lower():
            return "❌ Error: Conflicto de referencias al borrar la rama."
        else:
            return f"❌ Error inesperado al borrar la rama '{branch_name}': {error_str}"

@mcp.tool()
def create_test_branch(repo_name: str, branch_name: str, base_branch: str = "main") -> str:
    """Crea una rama de prueba para facilitar testing de delete_branch()."""
    try:
        repo = gh.get_repo(_get_full_repo_name(repo_name))
        
        # 1. Verificar que la rama base existe
        try:
            base_commit = repo.get_branch(base_branch).commit
        except GithubException:
            return f"❌ Error: La rama base '{base_branch}' no existe."
        
        # 2. Verificar que la rama no existe ya
        try:
            repo.get_git_ref(f"heads/{branch_name}")
            return f"⚠️ Advertencia: La rama '{branch_name}' ya existe."
        except GithubException:
            # La rama no existe, es bueno
            pass
        
        # 3. Crear la rama
        repo.create_git_ref(f"refs/heads/{branch_name}", base_commit.sha)
        
        return f"✅ Rama de prueba '{branch_name}' creada exitosamente desde '{base_branch}'."
        
    except Exception as e:
        error_str = str(e)
        if "403" in error_str:
            return f"❌ Error de permisos: No tienes permisos para crear ramas en {repo_name}."
        elif "404" in error_str:
            return f"❌ Error: El repositorio '{repo_name}' no fue encontrado."
        else:
            return f"❌ Error inesperado al crear la rama: {error_str}"

@mcp.tool()
def manage_pull_request(repo_name: str, title: str, head: str, base: str, body: str = "") -> str:
    """Crea un Pull Request."""
    repo = gh.get_repo(_get_full_repo_name(repo_name))
    pr = repo.create_pull(title=title, body=body, head=head, base=base)
    return f"PR creado: {pr.html_url}"

# --- 3. GESTIÓN DE LABELS ---

@mcp.tool()
def list_labels(repo_name: str) -> str:
    """Lista todas las etiquetas (labels) disponibles en un repositorio."""
    try:
        repo = gh.get_repo(_get_full_repo_name(repo_name))
        labels = repo.get_labels()
        
        labels_list = list(labels)
        if not labels_list:
            return f"🔎 No hay etiquetas en {repo_name}"
        
        output = [_format_label(label) for label in labels_list]
        return "\n".join(output)
    except Exception as e:
        return f"❌ Error al listar etiquetas: {str(e)}"

@mcp.tool()
def create_label(
    repo_name: str, 
    name: str, 
    color: str, 
    description: Optional[str] = None
) -> str:
    """
    Crea una nueva etiqueta en el repositorio.
    :param repo_name: Nombre del repositorio.
    :param name: Nombre de la etiqueta (ej: 'bug', 'feature').
    :param color: Color hexadecimal sin # (ej: 'FF0000' para rojo).
    :param description: Descripción opcional de la etiqueta.
    """
    try:
        # Validaciones
        if not name or not name.strip():
            return "❌ Error: El nombre de la etiqueta no puede estar vacío."
        
        if not _validate_hex_color(color):
            return f"❌ Error: El color '{color}' no es un hexadecimal válido. Usa formato sin # (ej: FF0000)."
        
        repo = gh.get_repo(_get_full_repo_name(repo_name))
        
        kwargs = {"name": name.strip(), "color": color}
        if description:
            kwargs["description"] = description.strip()
        
        label = repo.create_label(**kwargs)
        
        return f"✅ Etiqueta '{name}' creada exitosamente. Color: #{label.color}"
    except GithubException as e:
        if "422" in str(e):
            return f"❌ Error: La etiqueta '{name}' ya existe en el repositorio."
        elif "403" in str(e):
            return "❌ Error de permisos: No tienes acceso para crear etiquetas en este repositorio."
        else:
            return f"❌ Error de GitHub: {str(e)}"
    except Exception as e:
        return f"❌ Error inesperado: {str(e)}"

@mcp.tool()
def update_label(
    repo_name: str, 
    current_name: str, 
    new_name: Optional[str] = None, 
    color: Optional[str] = None, 
    description: Optional[str] = None
) -> str:
    """
    Actualiza una etiqueta existente.
    :param repo_name: Nombre del repositorio.
    :param current_name: Nombre actual de la etiqueta a modificar.
    :param new_name: Nuevo nombre (opcional).
    :param color: Nuevo color hexadecimal sin # (opcional).
    :param description: Nueva descripción (opcional).
    """
    try:
        if not current_name or not current_name.strip():
            return "❌ Error: El nombre actual de la etiqueta no puede estar vacío."
        
        if color and not _validate_hex_color(color):
            return f"❌ Error: El color '{color}' no es un hexadecimal válido. Usa formato sin # (ej: FF0000)."
        
        repo = gh.get_repo(_get_full_repo_name(repo_name))
        
        try:
            label = repo.get_label(current_name.strip())
        except GithubException:
            return f"❌ Error: La etiqueta '{current_name}' no existe en el repositorio."
        
        # Preparar argumentos para la actualización
        edit_kwargs = {}
        if new_name:
            edit_kwargs["name"] = new_name.strip()
        if color:
            edit_kwargs["color"] = color
        if description is not None:
            edit_kwargs["description"] = description.strip() if description else ""
        
        if not edit_kwargs:
            return "⚠️ No se proporcionaron campos para actualizar."
        
        label.edit(**edit_kwargs)
        
        updated_name = edit_kwargs.get("name", current_name)
        return f"✅ Etiqueta actualizada exitosamente. Nuevo nombre: '{updated_name}'"
    except GithubException as e:
        if "422" in str(e):
            return f"❌ Error: El nombre de etiqueta ya existe o es inválido."
        elif "403" in str(e):
            return "❌ Error de permisos: No tienes acceso para actualizar etiquetas."
        else:
            return f"❌ Error de GitHub: {str(e)}"
    except Exception as e:
        return f"❌ Error inesperado: {str(e)}"

@mcp.tool()
def delete_label(repo_name: str, name: str) -> str:
    """
    Elimina una etiqueta del repositorio.
    :param repo_name: Nombre del repositorio.
    :param name: Nombre de la etiqueta a eliminar.
    """
    try:
        if not name or not name.strip():
            return "❌ Error: El nombre de la etiqueta no puede estar vacío."
        
        repo = gh.get_repo(_get_full_repo_name(repo_name))
        
        try:
            label = repo.get_label(name.strip())
        except GithubException:
            return f"❌ Error: La etiqueta '{name}' no existe en el repositorio."
        
        label.delete()
        
        return f"✅ Etiqueta '{name}' eliminada exitosamente del repositorio."
    except GithubException as e:
        if "403" in str(e):
            return "❌ Error de permisos: No tienes acceso para eliminar etiquetas."
        else:
            return f"❌ Error de GitHub: {str(e)}"
    except Exception as e:
        return f"❌ Error inesperado: {str(e)}"

# --- 4. GESTIÓN DE MILESTONES ---

@mcp.tool()
def create_milestone(
    repo_name: str, 
    title: str, 
    description: Optional[str] = None, 
    due_on: Optional[str] = None,
    state: str = "open"
) -> str:
    """
    Crea un nuevo milestone (hito) en el repositorio.
    :param repo_name: Nombre del repositorio.
    :param title: Título del milestone.
    :param description: Descripción opcional.
    :param due_on: Fecha de vencimiento en formato ISO8601 (ej: '2025-12-31').
    :param state: Estado inicial ('open' o 'closed').
    """
    try:
        if not title or not title.strip():
            return "❌ Error: El título del milestone no puede estar vacío."
        
        if state not in ["open", "closed"]:
            return "❌ Error: El estado debe ser 'open' o 'closed'."
        
        if due_on and not _validate_iso_date(due_on):
            return f"❌ Error: La fecha '{due_on}' no es un ISO8601 válido (ej: 2025-12-31)."
        
        repo = gh.get_repo(_get_full_repo_name(repo_name))
        
        kwargs = {"title": title.strip(), "state": state}
        if description:
            kwargs["description"] = description.strip()
        if due_on:
            # PyGithub acepta string aunque LSP lo marque como error
            kwargs["due_on"] = due_on  # type: ignore
        
        milestone = repo.create_milestone(**kwargs)  # type: ignore
        
        return f"✅ Milestone '{title}' creado exitosamente. (ID: {milestone.number})"
    except GithubException as e:
        if "422" in str(e):
            return f"❌ Error: El milestone '{title}' ya existe."
        elif "403" in str(e):
            return "❌ Error de permisos: No tienes acceso para crear milestones."
        else:
            return f"❌ Error de GitHub: {str(e)}"
    except Exception as e:
        return f"❌ Error inesperado: {str(e)}"

@mcp.tool()
def update_milestone(
    repo_name: str, 
    milestone_number: int, 
    title: Optional[str] = None, 
    description: Optional[str] = None, 
    due_on: Optional[str] = None, 
    state: Optional[str] = None
) -> str:
    """
    Actualiza un milestone existente.
    :param repo_name: Nombre del repositorio.
    :param milestone_number: ID del milestone a actualizar.
    :param title: Nuevo título (opcional).
    :param description: Nueva descripción (opcional).
    :param due_on: Nueva fecha de vencimiento ISO8601 (opcional).
    :param state: Nuevo estado 'open' o 'closed' (opcional).
    """
    try:
        if state and state not in ["open", "closed"]:
            return "❌ Error: El estado debe ser 'open' o 'closed'."
        
        if due_on and not _validate_iso_date(due_on):
            return f"❌ Error: La fecha '{due_on}' no es un ISO8601 válido (ej: 2025-12-31)."
        
        repo = gh.get_repo(_get_full_repo_name(repo_name))
        
        try:
            milestone = repo.get_milestone(number=milestone_number)
        except GithubException:
            return f"❌ Error: El milestone {milestone_number} no existe en el repositorio."
        
        edit_kwargs = {}
        if title:
            edit_kwargs["title"] = title.strip()
        if description is not None:
            edit_kwargs["description"] = description.strip() if description else ""
        if due_on:
            edit_kwargs["due_on"] = due_on
        if state:
            edit_kwargs["state"] = state
        
        if not edit_kwargs:
            return "⚠️ No se proporcionaron campos para actualizar."
        
        milestone.edit(**edit_kwargs)
        
        return f"✅ Milestone {milestone_number} actualizado exitosamente."
    except GithubException as e:
        if "403" in str(e):
            return "❌ Error de permisos: No tienes acceso para actualizar milestones."
        else:
            return f"❌ Error de GitHub: {str(e)}"
    except Exception as e:
        return f"❌ Error inesperado: {str(e)}"

@mcp.tool()
def delete_milestone(repo_name: str, milestone_number: int) -> str:
    """
    Elimina un milestone del repositorio.
    :param repo_name: Nombre del repositorio.
    :param milestone_number: ID del milestone a eliminar.
    """
    try:
        repo = gh.get_repo(_get_full_repo_name(repo_name))
        
        try:
            milestone = repo.get_milestone(number=milestone_number)
        except GithubException:
            return f"❌ Error: El milestone {milestone_number} no existe en el repositorio."
        
        milestone.delete()
        
        return f"✅ Milestone {milestone_number} eliminado exitosamente."
    except GithubException as e:
        if "403" in str(e):
            return "❌ Error de permisos: No tienes acceso para eliminar milestones."
        else:
            return f"❌ Error de GitHub: {str(e)}"
    except Exception as e:
        return f"❌ Error inesperado: {str(e)}"

# --- 5. GESTIÓN DE RAMAS (MEJORADA) ---

@mcp.tool()
def create_branch(repo_name: str, branch_name: str, base_branch: str = "main") -> str:
    """
    Crea una nueva rama en el repositorio.
    :param repo_name: Nombre del repositorio.
    :param branch_name: Nombre de la nueva rama.
    :param base_branch: Rama base desde la cual crear (por defecto 'main').
    """
    try:
        if not branch_name or not branch_name.strip():
            return "❌ Error: El nombre de la rama no puede estar vacío."
        
        branch_name = branch_name.strip()
        repo = gh.get_repo(_get_full_repo_name(repo_name))
        
        # Verificar que la rama base existe
        try:
            base_commit = repo.get_branch(base_branch).commit
        except GithubException:
            return f"❌ Error: La rama base '{base_branch}' no existe."
        
        # Verificar que la rama no existe ya
        try:
            repo.get_git_ref(f"heads/{branch_name}")
            return f"⚠️ Advertencia: La rama '{branch_name}' ya existe."
        except GithubException:
            pass
        
        # Crear la rama
        repo.create_git_ref(f"refs/heads/{branch_name}", base_commit.sha)
        
        return f"✅ Rama '{branch_name}' creada exitosamente desde '{base_branch}'."
    except GithubException as e:
        if "403" in str(e):
            return f"❌ Error de permisos: No tienes acceso para crear ramas en {repo_name}."
        else:
            return f"❌ Error de GitHub: {str(e)}"
    except Exception as e:
        return f"❌ Error inesperado: {str(e)}"

@mcp.tool()
def rename_branch(repo_name: str, old_name: str, new_name: str) -> str:
    """
    Renombra una rama (eliminando la antigua y creando una nueva con el mismo contenido).
    :param repo_name: Nombre del repositorio.
    :param old_name: Nombre actual de la rama.
    :param new_name: Nuevo nombre para la rama.
    """
    try:
        if not old_name or not old_name.strip() or not new_name or not new_name.strip():
            return "❌ Error: Los nombres de rama no pueden estar vacíos."
        
        old_name = old_name.strip()
        new_name = new_name.strip()
        repo = gh.get_repo(_get_full_repo_name(repo_name))
        
        # Proteger ramas críticas
        protected_branches = ['main', 'master', 'develop', 'dev', 'staging', 'production']
        if old_name.lower() in protected_branches:
            return f"❌ Error: No se puede renombrar la rama '{old_name}'. Es una rama protegida."
        
        # Verificar que la rama antigua existe
        try:
            old_branch = repo.get_branch(old_name)
            commit_sha = old_branch.commit.sha
        except GithubException:
            return f"❌ Error: La rama '{old_name}' no existe."
        
        # Verificar que la nueva rama no existe
        try:
            repo.get_git_ref(f"heads/{new_name}")
            return f"⚠️ Advertencia: La rama '{new_name}' ya existe."
        except GithubException:
            pass
        
        # Crear nueva rama con el mismo contenido
        repo.create_git_ref(f"refs/heads/{new_name}", commit_sha)
        
        # Eliminar rama antigua
        old_ref = repo.get_git_ref(f"heads/{old_name}")
        old_ref.delete()
        
        return f"✅ Rama '{old_name}' renombrada a '{new_name}' exitosamente."
    except GithubException as e:
        if "403" in str(e):
            return f"❌ Error de permisos: No tienes acceso para renombrar ramas."
        else:
            return f"❌ Error de GitHub: {str(e)}"
    except Exception as e:
        return f"❌ Error inesperado: {str(e)}"

# --- 6. GESTIÓN DE PULL REQUESTS (MEJORADA) ---

@mcp.tool()
def list_pull_requests(repo_name: str, state: str = "open") -> str:
    """
    Lista los pull requests de un repositorio.
    :param repo_name: Nombre del repositorio.
    :param state: Estado del PR ('open', 'closed', 'all').
    """
    try:
        repo = gh.get_repo(_get_full_repo_name(repo_name))
        prs = repo.get_pulls(state=state)
        
        prs_list = list(prs)[:20]  # Limitamos a 20 resultados
        if not prs_list:
            return f"🔎 No hay PRs {state} en {repo_name}"
        
        output = [_format_pr(pr) for pr in prs_list]
        return "\n".join(output)
    except Exception as e:
        return f"❌ Error al listar PRs: {str(e)}"

@mcp.tool()
def get_pull_request(repo_name: str, pr_number: int) -> str:
    """
    Obtiene los detalles completos de un pull request específico.
    :param repo_name: Nombre del repositorio.
    :param pr_number: Número del PR.
    """
    try:
        repo = gh.get_repo(_get_full_repo_name(repo_name))
        
        try:
            pr = repo.get_pull(number=pr_number)
        except GithubException:
            return f"❌ Error: El PR #{pr_number} no existe en {repo_name}."
        
        labels = ", ".join([l.name for l in pr.labels]) or "Sin etiquetas"
        
        detail = (
            f"--- PR #{pr.number} ---\n"
            f"Título: {pr.title}\n"
            f"Estado: {pr.state}\n"
            f"Autor: {pr.user.login}\n"
            f"De: {pr.head.ref} → A: {pr.base.ref}\n"
            f"Etiquetas: {labels}\n"
            f"Comentarios: {pr.comments}\n"
            f"URL: {pr.html_url}\n"
            f"Descripción:\n{pr.body or 'Sin descripción'}"
        )
        
        return detail
    except Exception as e:
        return f"❌ Error al obtener el PR: {str(e)}"

@mcp.tool()
def update_pull_request(
    repo_name: str, 
    pr_number: int, 
    title: Optional[str] = None, 
    body: Optional[str] = None, 
    state: Optional[str] = None
) -> str:
    """
    Actualiza un pull request existente.
    :param repo_name: Nombre del repositorio.
    :param pr_number: Número del PR.
    :param title: Nuevo título (opcional).
    :param body: Nuevo cuerpo/descripción (opcional).
    :param state: Nuevo estado ('open' o 'closed') (opcional).
    """
    try:
        if state and state not in ["open", "closed"]:
            return "❌ Error: El estado debe ser 'open' o 'closed'."
        
        repo = gh.get_repo(_get_full_repo_name(repo_name))
        
        try:
            pr = repo.get_pull(number=pr_number)
        except GithubException:
            return f"❌ Error: El PR #{pr_number} no existe en {repo_name}."
        
        edit_kwargs = {}
        if title:
            edit_kwargs["title"] = title
        if body is not None:
            edit_kwargs["body"] = body
        if state:
            edit_kwargs["state"] = state
        
        if not edit_kwargs:
            return "⚠️ No se proporcionaron campos para actualizar."
        
        pr.edit(**edit_kwargs)
        
        return f"✅ PR #{pr_number} actualizado exitosamente."
    except GithubException as e:
        if "403" in str(e):
            return "❌ Error de permisos: No tienes acceso para actualizar PRs."
        else:
            return f"❌ Error de GitHub: {str(e)}"
    except Exception as e:
        return f"❌ Error inesperado: {str(e)}"

# --- 7. FUNCIONALIDADES EXTRA ÚTILES ---

@mcp.tool()
def search_issues_by_label(repo_name: str, labels: str, state: str = "open") -> str:
    """
    Busca issues filtradas por una o más etiquetas.
    :param repo_name: Nombre del repositorio.
    :param labels: Etiquetas separadas por comas (ej: 'bug,urgent').
    :param state: Estado de la issue ('open', 'closed', 'all').
    """
    try:
        if not labels or not labels.strip():
            return "❌ Error: Debes proporcionar al menos una etiqueta."
        
        repo = gh.get_repo(_get_full_repo_name(repo_name))
        labels_list = [l.strip() for l in labels.split(",") if l.strip()]
        
        # Construir query para GitHub API
        label_query = " label:".join(labels_list)
        query = f"repo:{repo.full_name} is:{state} label:{label_query}"
        
        issues = gh.search_issues(query)
        issues_list = list(issues)[:15]  # Limitamos a 15
        
        if not issues_list:
            return f"🔎 No hay issues {state} con etiquetas {labels} en {repo_name}"
        
        output = [f"#{i.number}: {i.title} [{i.state}]" for i in issues_list]
        return "\n".join(output)
    except Exception as e:
        return f"❌ Error en la búsqueda: {str(e)}"

@mcp.tool()
def assign_issue(repo_name: str, issue_number: int, assignees: str) -> str:
    """
    Asigna una issue a uno o más usuarios.
    :param repo_name: Nombre del repositorio.
    :param issue_number: Número de la issue.
    :param assignees: Nombres de usuario separados por comas (ej: 'user1,user2').
    """
    try:
        if not assignees or not assignees.strip():
            return "❌ Error: Debes proporcionar al menos un usuario."
        
        repo = gh.get_repo(_get_full_repo_name(repo_name))
        
        try:
            issue = repo.get_issue(number=issue_number)
        except GithubException:
            return f"❌ Error: La issue #{issue_number} no existe en {repo_name}."
        
        assignees_list = [a.strip() for a in assignees.split(",") if a.strip()]
        
        # PyGithub acepta list[str] aunque LSP lo marque como error
        issue.edit(assignees=assignees_list)  # type: ignore
        
        assignees_str = ", ".join(assignees_list)
        return f"✅ Issue #{issue_number} asignada a: {assignees_str}"
    except GithubException as e:
        if "404" in str(e):
            return f"❌ Error: Uno o más usuarios no existen, o la issue no se encontró."
        elif "403" in str(e):
            return "❌ Error de permisos: No tienes acceso para asignar issues."
        else:
            return f"❌ Error de GitHub: {str(e)}"
    except Exception as e:
        return f"❌ Error inesperado: {str(e)}"

@mcp.tool()
def close_issue(repo_name: str, issue_number: int) -> str:
    """
    Cierra una issue de forma sencilla.
    :param repo_name: Nombre del repositorio.
    :param issue_number: Número de la issue.
    """
    try:
        repo = gh.get_repo(_get_full_repo_name(repo_name))
        
        try:
            issue = repo.get_issue(number=issue_number)
        except GithubException:
            return f"❌ Error: La issue #{issue_number} no existe en {repo_name}."
        
        issue.edit(state="closed")
        
        return f"✅ Issue #{issue_number} cerrada exitosamente."
    except GithubException as e:
        if "403" in str(e):
            return "❌ Error de permisos: No tienes acceso para cerrar issues."
        else:
            return f"❌ Error de GitHub: {str(e)}"
    except Exception as e:
        return f"❌ Error inesperado: {str(e)}"

if __name__ == "__main__":
    mcp.run()