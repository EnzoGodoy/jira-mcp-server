# Jira MCP Server (Python)

MCP completo para integrar Claude com o Jira — cobre toda a API REST v3 e Agile v1.

---

## 📋 Pré-requisitos

- Python 3.11+
- Conta no Atlassian com acesso ao projeto KAN

---

## 🔑 Passo 1 — Obter credenciais do Jira

1. Acesse: https://id.atlassian.com/manage-profile/security/api-tokens
2. Clique em **"Create API token"**
3. Nome sugerido: `claude-mcp`
4. **Copie o token** (aparece apenas uma vez!)

Você vai precisar de:
| Variável | Valor |
|---|---|
| `JIRA_BASE_URL` | `https://godoyenzo89.atlassian.net` |
| `JIRA_EMAIL` | Seu e-mail do Atlassian |
| `JIRA_API_TOKEN` | Token gerado no passo acima |

---

## ⚙️ Passo 2 — Instalar dependências

```bash
cd jira-mcp
pip install -r requirements.txt
```

---

## 🖥️ Passo 3 — Configurar no Claude Desktop

Abra o arquivo de configuração:

**macOS:**
```
~/Library/Application Support/Claude/claude_desktop_config.json
```

**Windows:**
```
%APPDATA%\Claude\claude_desktop_config.json
```

**Linux:**
```
~/.config/Claude/claude_desktop_config.json
```

Adicione o bloco abaixo dentro de `"mcpServers"`:

```json
{
  "mcpServers": {
    "jira": {
      "command": "python",
      "args": ["/caminho/absoluto/para/jira-mcp/server.py"],
      "env": {
        "JIRA_BASE_URL": "https://godoyenzo89.atlassian.net",
        "JIRA_EMAIL": "seu@email.com",
        "JIRA_API_TOKEN": "seu_token_aqui"
      }
    }
  }
}
```

> ⚠️ Substitua `/caminho/absoluto/para/jira-mcp/server.py` pelo caminho real na sua máquina.
> Exemplo macOS: `/Users/enzo/jira-mcp/server.py`

Depois, **reinicie o Claude Desktop**.

---

## 💻 Passo 4 — Configurar no Claude Code (alternativa)

```bash
claude mcp add jira \
  --scope user \
  -e JIRA_BASE_URL=https://godoyenzo89.atlassian.net \
  -e JIRA_EMAIL=seu@email.com \
  -e JIRA_API_TOKEN=seu_token_aqui \
  -- python /caminho/para/jira-mcp/server.py
```

Verifique com:
```bash
claude mcp list
```

---

## 🧪 Passo 5 — Testar

Após conectar, você verá um ícone de martelo 🔨 no Claude.
Experimente pedir:

- "Liste as issues do projeto KAN"
- "Crie uma task no KAN com o título 'Implementar login'"
- "Qual o status da KAN-1?"
- "Mova a KAN-3 para In Progress"
- "Liste os sprints ativos do board KAN"

---

## 🛠️ Ferramentas disponíveis

### Issues
| Ferramenta | Descrição |
|---|---|
| `get_issue` | Detalhes de uma issue |
| `create_issue` | Criar nova issue |
| `update_issue` | Atualizar campos |
| `delete_issue` | Deletar issue |
| `assign_issue` | Atribuir responsável |
| `transition_issue` | Mudar status |
| `add_comment` | Adicionar comentário |
| `get_comments` | Listar comentários |
| `get_issue_changelog` | Histórico de mudanças |
| `add_worklog` | Registrar tempo |
| `get_issue_worklogs` | Listar worklogs |
| `link_issues` | Vincular issues |
| `add_watcher` | Adicionar observador |

### Busca
| Ferramenta | Descrição |
|---|---|
| `search_issues` | Buscar com JQL |

### Projetos
| Ferramenta | Descrição |
|---|---|
| `list_projects` | Listar projetos |
| `get_project` | Detalhes do projeto |
| `get_project_statuses` | Status disponíveis |
| `get_project_components` | Componentes |
| `get_project_versions` | Versões/Releases |

### Boards & Sprints (Agile)
| Ferramenta | Descrição |
|---|---|
| `list_boards` | Listar boards |
| `get_board` | Detalhes do board |
| `get_board_issues` | Issues do board |
| `get_board_backlog` | Backlog do board |
| `list_sprints` | Listar sprints |
| `get_sprint` | Detalhes do sprint |
| `get_sprint_issues` | Issues do sprint |
| `create_sprint` | Criar sprint |
| `update_sprint` | Atualizar sprint |
| `move_issues_to_sprint` | Mover issues para sprint |

### Usuários
| Ferramenta | Descrição |
|---|---|
| `get_current_user` | Usuário autenticado |
| `search_users` | Buscar usuários |
| `get_user` | Detalhes de usuário |

### Configuração
| Ferramenta | Descrição |
|---|---|
| `get_priorities` | Listar prioridades |
| `get_issue_types` | Tipos de issue |
| `get_fields` | Campos disponíveis |
| `get_link_types` | Tipos de link |
| `get_my_filters` | Filtros salvos |
| `create_filter` | Criar filtro JQL |
| `create_version` | Criar release |
| `update_version` | Atualizar release |
| `create_component` | Criar componente |

---

## 🔒 Segurança

- **Nunca** coloque o API token diretamente no código
- O token fica apenas nas variáveis de ambiente do arquivo de config
- O arquivo `claude_desktop_config.json` não deve ser commitado em repositórios públicos
