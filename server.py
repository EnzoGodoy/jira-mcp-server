"""
Jira MCP Server — Cobertura completa da API REST do Jira v3
Compatível com Claude Desktop e Claude Code
"""

import os
import json
import base64
from typing import Any
import httpx
from mcp.server.fastmcp import FastMCP

# ── Configuração ──────────────────────────────────────────────────────────────
JIRA_BASE_URL = os.environ.get("JIRA_BASE_URL", "").rstrip("/")
JIRA_EMAIL    = os.environ.get("JIRA_EMAIL", "")
JIRA_API_TOKEN = os.environ.get("JIRA_API_TOKEN", "")

def _auth_header() -> dict[str, str]:
    creds = base64.b64encode(f"{JIRA_EMAIL}:{JIRA_API_TOKEN}".encode()).decode()
    return {
        "Authorization": f"Basic {creds}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }

def _url(path: str) -> str:
    return f"{JIRA_BASE_URL}/rest/api/3{path}"

def _req(method: str, path: str, **kwargs) -> dict:
    """Realiza uma requisição autenticada à API do Jira."""
    with httpx.Client(timeout=30) as client:
        resp = client.request(method, _url(path), headers=_auth_header(), **kwargs)
    if resp.status_code == 204:
        return {"status": "success", "code": 204}
    try:
        data = resp.json()
    except Exception:
        data = {"raw": resp.text}
    if resp.status_code >= 400:
        raise RuntimeError(f"Jira API {resp.status_code}: {data}")
    return data


# ── Instância MCP ─────────────────────────────────────────────────────────────
mcp = FastMCP("jira-mcp")


# ═══════════════════════════════════════════════════════════════════════════════
# ISSUES
# ═══════════════════════════════════════════════════════════════════════════════

@mcp.tool()
def get_issue(issue_key: str) -> dict:
    """
    Retorna todos os detalhes de uma issue pelo seu key (ex: KAN-1).

    Args:
        issue_key: Chave da issue, ex: KAN-1
    """
    return _req("GET", f"/issue/{issue_key}")


@mcp.tool()
def create_issue(
    project_key: str,
    summary: str,
    issue_type: str = "Task",
    description: str = "",
    assignee_account_id: str = "",
    priority: str = "",
    labels: list[str] = [],
    parent_key: str = "",
) -> dict:
    """
    Cria uma nova issue no Jira.

    Args:
        project_key: Chave do projeto, ex: KAN
        summary: Título da issue
        issue_type: Tipo (Task, Bug, Story, Epic, Sub-task)
        description: Descrição em texto puro
        assignee_account_id: Account ID do responsável
        priority: Prioridade (Highest, High, Medium, Low, Lowest)
        labels: Lista de labels
        parent_key: Key da issue pai (para sub-tasks ou filhos de Epic)
    """
    fields: dict[str, Any] = {
        "project": {"key": project_key},
        "summary": summary,
        "issuetype": {"name": issue_type},
    }
    if description:
        fields["description"] = {
            "type": "doc",
            "version": 1,
            "content": [{"type": "paragraph", "content": [{"type": "text", "text": description}]}],
        }
    if assignee_account_id:
        fields["assignee"] = {"accountId": assignee_account_id}
    if priority:
        fields["priority"] = {"name": priority}
    if labels:
        fields["labels"] = labels
    if parent_key:
        fields["parent"] = {"key": parent_key}
    return _req("POST", "/issue", json={"fields": fields})


@mcp.tool()
def update_issue(issue_key: str, fields: dict) -> dict:
    """
    Atualiza campos de uma issue existente.

    Args:
        issue_key: Chave da issue, ex: KAN-1
        fields: Dicionário com os campos a atualizar.
                Exemplos:
                  {"summary": "Novo título"}
                  {"priority": {"name": "High"}}
                  {"assignee": {"accountId": "abc123"}}
                  {"labels": ["backend", "bug"]}
    """
    return _req("PUT", f"/issue/{issue_key}", json={"fields": fields})


@mcp.tool()
def delete_issue(issue_key: str) -> dict:
    """
    Deleta uma issue permanentemente.

    Args:
        issue_key: Chave da issue, ex: KAN-1
    """
    return _req("DELETE", f"/issue/{issue_key}")


@mcp.tool()
def assign_issue(issue_key: str, account_id: str) -> dict:
    """
    Atribui uma issue a um usuário.

    Args:
        issue_key: Chave da issue
        account_id: Account ID do usuário (use search_users para encontrar)
    """
    return _req("PUT", f"/issue/{issue_key}/assignee", json={"accountId": account_id})


@mcp.tool()
def get_issue_transitions(issue_key: str) -> dict:
    """
    Lista as transições de status disponíveis para uma issue.

    Args:
        issue_key: Chave da issue, ex: KAN-1
    """
    return _req("GET", f"/issue/{issue_key}/transitions")


@mcp.tool()
def transition_issue(issue_key: str, transition_id: str) -> dict:
    """
    Muda o status de uma issue usando o ID de transição.
    Use get_issue_transitions para descobrir os IDs disponíveis.

    Args:
        issue_key: Chave da issue, ex: KAN-1
        transition_id: ID da transição (ex: "11", "21", "31")
    """
    return _req("POST", f"/issue/{issue_key}/transitions", json={"transition": {"id": transition_id}})


@mcp.tool()
def add_comment(issue_key: str, comment: str) -> dict:
    """
    Adiciona um comentário a uma issue.

    Args:
        issue_key: Chave da issue
        comment: Texto do comentário
    """
    body = {
        "body": {
            "type": "doc",
            "version": 1,
            "content": [{"type": "paragraph", "content": [{"type": "text", "text": comment}]}],
        }
    }
    return _req("POST", f"/issue/{issue_key}/comment", json=body)


@mcp.tool()
def get_comments(issue_key: str) -> dict:
    """
    Lista todos os comentários de uma issue.

    Args:
        issue_key: Chave da issue
    """
    return _req("GET", f"/issue/{issue_key}/comment")


@mcp.tool()
def get_issue_changelog(issue_key: str) -> dict:
    """
    Retorna o histórico de mudanças de uma issue.

    Args:
        issue_key: Chave da issue
    """
    return _req("GET", f"/issue/{issue_key}/changelog")


@mcp.tool()
def add_watcher(issue_key: str, account_id: str) -> dict:
    """
    Adiciona um watcher (observador) a uma issue.

    Args:
        issue_key: Chave da issue
        account_id: Account ID do usuário
    """
    return _req("POST", f"/issue/{issue_key}/watchers", json=account_id)


@mcp.tool()
def get_issue_worklogs(issue_key: str) -> dict:
    """
    Retorna os worklogs (registros de tempo) de uma issue.

    Args:
        issue_key: Chave da issue
    """
    return _req("GET", f"/issue/{issue_key}/worklog")


@mcp.tool()
def add_worklog(issue_key: str, time_spent: str, comment: str = "") -> dict:
    """
    Registra tempo trabalhado em uma issue.

    Args:
        issue_key: Chave da issue
        time_spent: Tempo no formato Jira, ex: "2h 30m", "1d"
        comment: Comentário opcional sobre o trabalho
    """
    body: dict[str, Any] = {"timeSpent": time_spent}
    if comment:
        body["comment"] = {
            "type": "doc",
            "version": 1,
            "content": [{"type": "paragraph", "content": [{"type": "text", "text": comment}]}],
        }
    return _req("POST", f"/issue/{issue_key}/worklog", json=body)


@mcp.tool()
def link_issues(
    inward_issue_key: str,
    outward_issue_key: str,
    link_type: str = "Relates",
) -> dict:
    """
    Cria um link entre duas issues.

    Args:
        inward_issue_key: Issue de origem
        outward_issue_key: Issue de destino
        link_type: Tipo do link (Blocks, Cloners, Duplicate, Relates)
    """
    return _req(
        "POST",
        "/issueLink",
        json={
            "type": {"name": link_type},
            "inwardIssue": {"key": inward_issue_key},
            "outwardIssue": {"key": outward_issue_key},
        },
    )


# ═══════════════════════════════════════════════════════════════════════════════
# BUSCA / JQL
# ═══════════════════════════════════════════════════════════════════════════════

@mcp.tool()
def search_issues(
    jql: str,
    max_results: int = 50,
    fields: list[str] = [],
) -> dict:
    """
    Busca issues usando JQL (Jira Query Language).

    Exemplos de JQL:
      - project = KAN AND status = "In Progress"
      - project = KAN AND assignee = currentUser()
      - project = KAN AND created >= -7d ORDER BY created DESC
      - project = KAN AND priority = High AND status != Done
      - project = KAN AND labels = "bug"

    Args:
        jql: Query JQL
        max_results: Máximo de resultados (padrão 50)
        fields: Lista de campos a retornar (vazio = todos)
    """
    params: dict[str, Any] = {"jql": jql, "maxResults": max_results}
    if fields:
        params["fields"] = ",".join(fields)
    return _req("GET", "/search", params=params)


# ═══════════════════════════════════════════════════════════════════════════════
# PROJETOS
# ═══════════════════════════════════════════════════════════════════════════════

@mcp.tool()
def list_projects(max_results: int = 50) -> dict:
    """Lista todos os projetos acessíveis."""
    return _req("GET", "/project/search", params={"maxResults": max_results})


@mcp.tool()
def get_project(project_key: str) -> dict:
    """
    Retorna detalhes de um projeto.

    Args:
        project_key: Chave do projeto, ex: KAN
    """
    return _req("GET", f"/project/{project_key}")


@mcp.tool()
def get_project_statuses(project_key: str) -> dict:
    """
    Lista todos os status disponíveis no projeto.

    Args:
        project_key: Chave do projeto
    """
    return _req("GET", f"/project/{project_key}/statuses")


@mcp.tool()
def get_project_components(project_key: str) -> dict:
    """
    Lista os componentes de um projeto.

    Args:
        project_key: Chave do projeto
    """
    return _req("GET", f"/project/{project_key}/components")


@mcp.tool()
def get_project_versions(project_key: str) -> dict:
    """
    Lista as versões (releases) de um projeto.

    Args:
        project_key: Chave do projeto
    """
    return _req("GET", f"/project/{project_key}/versions")


# ═══════════════════════════════════════════════════════════════════════════════
# BOARDS & SPRINTS (API Agile v1)
# ═══════════════════════════════════════════════════════════════════════════════

def _agile_url(path: str) -> str:
    return f"{JIRA_BASE_URL}/rest/agile/1.0{path}"

def _agile_req(method: str, path: str, **kwargs) -> dict:
    with httpx.Client(timeout=30) as client:
        resp = client.request(method, _agile_url(path), headers=_auth_header(), **kwargs)
    if resp.status_code == 204:
        return {"status": "success", "code": 204}
    try:
        data = resp.json()
    except Exception:
        data = {"raw": resp.text}
    if resp.status_code >= 400:
        raise RuntimeError(f"Jira Agile API {resp.status_code}: {data}")
    return data


@mcp.tool()
def list_boards(project_key: str = "") -> dict:
    """
    Lista todos os boards acessíveis.

    Args:
        project_key: Filtra por projeto (opcional)
    """
    params = {}
    if project_key:
        params["projectKeyOrId"] = project_key
    return _agile_req("GET", "/board", params=params)


@mcp.tool()
def get_board(board_id: int) -> dict:
    """
    Retorna detalhes de um board.

    Args:
        board_id: ID numérico do board
    """
    return _agile_req("GET", f"/board/{board_id}")


@mcp.tool()
def get_board_issues(board_id: int, max_results: int = 50) -> dict:
    """
    Lista as issues de um board.

    Args:
        board_id: ID do board
        max_results: Máximo de resultados
    """
    return _agile_req("GET", f"/board/{board_id}/issue", params={"maxResults": max_results})


@mcp.tool()
def list_sprints(board_id: int, state: str = "") -> dict:
    """
    Lista os sprints de um board.

    Args:
        board_id: ID do board
        state: Filtro de estado: active, closed, future (vazio = todos)
    """
    params: dict = {}
    if state:
        params["state"] = state
    return _agile_req("GET", f"/board/{board_id}/sprint", params=params)


@mcp.tool()
def get_sprint(sprint_id: int) -> dict:
    """
    Retorna detalhes de um sprint.

    Args:
        sprint_id: ID do sprint
    """
    return _agile_req("GET", f"/sprint/{sprint_id}")


@mcp.tool()
def get_sprint_issues(sprint_id: int, max_results: int = 50) -> dict:
    """
    Lista as issues de um sprint.

    Args:
        sprint_id: ID do sprint
        max_results: Máximo de resultados
    """
    return _agile_req("GET", f"/sprint/{sprint_id}/issue", params={"maxResults": max_results})


@mcp.tool()
def create_sprint(board_id: int, name: str, start_date: str = "", end_date: str = "") -> dict:
    """
    Cria um novo sprint.

    Args:
        board_id: ID do board
        name: Nome do sprint
        start_date: Data de início (ISO 8601, ex: 2025-05-10T00:00:00.000Z)
        end_date: Data de fim (ISO 8601)
    """
    body: dict[str, Any] = {"name": name, "originBoardId": board_id}
    if start_date:
        body["startDate"] = start_date
    if end_date:
        body["endDate"] = end_date
    return _agile_req("POST", "/sprint", json=body)


@mcp.tool()
def update_sprint(sprint_id: int, name: str = "", state: str = "", start_date: str = "", end_date: str = "") -> dict:
    """
    Atualiza um sprint (nome, estado, datas).

    Args:
        sprint_id: ID do sprint
        name: Novo nome
        state: Novo estado (active, closed, future)
        start_date: Nova data de início
        end_date: Nova data de fim
    """
    body: dict[str, Any] = {}
    if name:
        body["name"] = name
    if state:
        body["state"] = state
    if start_date:
        body["startDate"] = start_date
    if end_date:
        body["endDate"] = end_date
    return _agile_req("POST", f"/sprint/{sprint_id}", json=body)


@mcp.tool()
def move_issues_to_sprint(sprint_id: int, issue_keys: list[str]) -> dict:
    """
    Move issues para um sprint.

    Args:
        sprint_id: ID do sprint de destino
        issue_keys: Lista de chaves de issues, ex: ["KAN-1", "KAN-2"]
    """
    return _agile_req("POST", f"/sprint/{sprint_id}/issue", json={"issues": issue_keys})


@mcp.tool()
def get_board_backlog(board_id: int, max_results: int = 50) -> dict:
    """
    Retorna as issues no backlog de um board.

    Args:
        board_id: ID do board
        max_results: Máximo de resultados
    """
    return _agile_req("GET", f"/board/{board_id}/backlog", params={"maxResults": max_results})


# ═══════════════════════════════════════════════════════════════════════════════
# USUÁRIOS
# ═══════════════════════════════════════════════════════════════════════════════

@mcp.tool()
def get_current_user() -> dict:
    """Retorna os dados do usuário autenticado."""
    return _req("GET", "/myself")


@mcp.tool()
def search_users(query: str, max_results: int = 20) -> dict:
    """
    Busca usuários pelo nome ou e-mail.

    Args:
        query: Nome ou e-mail parcial
        max_results: Máximo de resultados
    """
    return _req("GET", "/user/search", params={"query": query, "maxResults": max_results})


@mcp.tool()
def get_user(account_id: str) -> dict:
    """
    Retorna detalhes de um usuário pelo accountId.

    Args:
        account_id: Account ID do usuário
    """
    return _req("GET", "/user", params={"accountId": account_id})


# ═══════════════════════════════════════════════════════════════════════════════
# LABELS, PRIORIDADES, TIPOS
# ═══════════════════════════════════════════════════════════════════════════════

@mcp.tool()
def get_priorities() -> dict:
    """Lista todas as prioridades disponíveis no Jira."""
    return _req("GET", "/priority")


@mcp.tool()
def get_issue_types() -> dict:
    """Lista todos os tipos de issue disponíveis."""
    return _req("GET", "/issuetype")


@mcp.tool()
def get_fields() -> list:
    """Lista todos os campos disponíveis no Jira (padrão e customizados)."""
    return _req("GET", "/field")


@mcp.tool()
def get_link_types() -> dict:
    """Lista os tipos de link entre issues (Blocks, Relates, Duplicate, etc)."""
    return _req("GET", "/issueLinkType")


# ═══════════════════════════════════════════════════════════════════════════════
# FILTROS & DASHBOARDS
# ═══════════════════════════════════════════════════════════════════════════════

@mcp.tool()
def get_my_filters() -> dict:
    """Lista os filtros JQL salvos do usuário atual."""
    return _req("GET", "/filter/my")


@mcp.tool()
def create_filter(name: str, jql: str, description: str = "") -> dict:
    """
    Cria um filtro JQL salvo.

    Args:
        name: Nome do filtro
        jql: Query JQL
        description: Descrição opcional
    """
    body: dict[str, Any] = {"name": name, "jql": jql}
    if description:
        body["description"] = description
    return _req("POST", "/filter", json=body)


# ═══════════════════════════════════════════════════════════════════════════════
# VERSÕES (RELEASES)
# ═══════════════════════════════════════════════════════════════════════════════

@mcp.tool()
def create_version(
    project_key: str,
    name: str,
    release_date: str = "",
    description: str = "",
) -> dict:
    """
    Cria uma versão (release) no projeto.

    Args:
        project_key: Chave do projeto
        name: Nome da versão
        release_date: Data de release (YYYY-MM-DD)
        description: Descrição
    """
    body: dict[str, Any] = {"name": name, "project": project_key}
    if release_date:
        body["releaseDate"] = release_date
    if description:
        body["description"] = description
    return _req("POST", "/version", json=body)


@mcp.tool()
def update_version(version_id: str, fields: dict) -> dict:
    """
    Atualiza uma versão.

    Args:
        version_id: ID da versão
        fields: Campos a atualizar, ex: {"released": true, "releaseDate": "2025-06-01"}
    """
    return _req("PUT", f"/version/{version_id}", json=fields)


# ═══════════════════════════════════════════════════════════════════════════════
# COMPONENTES
# ═══════════════════════════════════════════════════════════════════════════════

@mcp.tool()
def create_component(project_key: str, name: str, description: str = "") -> dict:
    """
    Cria um componente no projeto.

    Args:
        project_key: Chave do projeto
        name: Nome do componente
        description: Descrição opcional
    """
    body: dict[str, Any] = {"name": name, "project": project_key}
    if description:
        body["description"] = description
    return _req("POST", "/component", json=body)


# ═══════════════════════════════════════════════════════════════════════════════
# ENTRY POINT
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    mcp.run()
