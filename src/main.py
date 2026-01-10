import os
import json
from typing import Optional, List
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

# --- FUNCIÓN AUXILIAR (No es una herramienta) ---
def _get_full_repo_name(name: str) -> str:
    """Si no hay '/', le añade el usuario por defecto."""
    if "/" not in name and gh_user:
        return f"{gh_user}/{name}"
    return name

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
    labels: Optional[List[str]] = None
) -> str:
    """
    Actualiza cualquier campo de una issue: título, descripción, estado o etiquetas.
    :param labels: Lista de nombres de etiquetas, ej: ["bug", "priority"]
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

if __name__ == "__main__":
    mcp.run()