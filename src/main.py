import os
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
except:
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
        
        output = [f"#{i.number}: {i.title} [{i.state}]" for i in issues[:10]]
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
    labels: Optional[List[str]] = None,
    milestone_number: Optional[int] = None
) -> str:
    """
    Crea una nueva issue en el repositorio.
    :param repo_name: Nombre del repo (puedes omitir el usuario si está en el .env).
    :param title: Título de la issue.
    :param body: Descripción detallada.
    :param labels: Lista de etiquetas (ej: ["bug", "documentation"]).
    :param milestone_number: ID numérico del milestone (opcional).
    """
    try:
        repo = gh.get_repo(_get_full_repo_name(repo_name))
        
        # Preparar argumentos opcionales
        kwargs = {}
        if body: kwargs['body'] = body
        if labels: kwargs['labels'] = labels
        if milestone_number:
            # Buscamos el objeto milestone por su número
            milestone = repo.get_milestone(number=milestone_number)
            kwargs['milestone'] = milestone

        new_issue = repo.create_issue(title=title, **kwargs)
        
        return f"✅ Issue creada con éxito: #{new_issue.number} - {new_issue.html_url}"
    except Exception as e:
        return f"❌ Error al crear la issue: {str(e)}"

@mcp.tool()
def delete_branch(repo_name: str, branch_name: str) -> str:
    """Borra una rama."""
    try:
        repo = gh.get_repo(_get_full_repo_name(repo_name))
        repo.get_git_ref(f"heads/{branch_name}").delete()
        return f"Rama '{branch_name}' borrada."
    except Exception as e:
        return f"Error: {str(e)}"

@mcp.tool()
def manage_pull_request(repo_name: str, title: str, head: str, base: str, body: str = "") -> str:
    """Crea un Pull Request."""
    repo = gh.get_repo(_get_full_repo_name(repo_name))
    pr = repo.create_pull(title=title, body=body, head=head, base=base)
    return f"PR creado: {pr.html_url}"

if __name__ == "__main__":
    mcp.run()