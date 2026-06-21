#  SGHSS — Sistema de Gestão Hospitalar e de Serviços de Saúde
### VidaPlus · REST API · Python + FastAPI + SQLite

---

##  Pré-requisitos

| Software | Versão mínima | Link |
|----------|---------------|------|
| **Python** | 3.11 ou superior | https://www.python.org/downloads |
| **VS Code** | Qualquer recente | https://code.visualstudio.com |

Verifique no terminal:
```bash
python --version    # deve aparecer Python 3.11.x ou superior
pip --version       # deve aparecer pip 23.x ou superior
```


---

##  Passo a passo para rodar no VS Code

### Passo 1 — Abrir o projeto no VS Code

1. Abra o VS Code
2. **File → Open Folder**
3. Selecione a pasta `sghss-python`
4. Clique em **OK**

---

### Passo 2 — Abrir o terminal integrado

- **Windows/Linux:** `Ctrl + `` ` ``
- **Mac:** `Cmd + `` ` ``

---

### Passo 3 — Criar ambiente virtual Python

Um ambiente virtual isola as dependências do projeto do resto do seu sistema.

```bash
# Criar o ambiente virtual
python -m venv venv

# Ativar — Windows (PowerShell):
venv\Scripts\Activate.ps1

# Ativar — Windows (CMD):
venv\Scripts\activate.bat

# Ativar — Mac/Linux:
source venv/bin/activate
```

Você saberá que funcionou quando aparecer `(venv)` no início do terminal:
```
(venv) PS C:\projetos\sghss-python>
```

---

### Passo 4 — Instalar as dependências

```bash
pip install -r requirements.txt
```

Aguarde o download. Você verá algo como:
```
Successfully installed fastapi-0.111.0 uvicorn-0.30.1 sqlalchemy-2.0.31 ...
```

---

### Passo 5 — Popular o banco com dados de teste

```bash
python seed.py
```

Resultado esperado:
```
- Unidades criadas.
- Leitos criados.
- Suprimentos criados.
- Profissionais criados.
- Pacientes criados.
- Usuários criados.

 Seed concluído! Credenciais de teste:
─────────────────────────────────────────────
Admin:      admin@vidaplus.com    / Admin@123
Médico:     lucas@vidaplus.com    / Medico@123
Enfermeiro: rita@vidaplus.com     / Enfer@123
Recepção:   recepcao@vidaplus.com / Recep@123
Paciente:   joao@email.com        / Paciente@123
─────────────────────────────────────────────
```

---

### Passo 6 — Iniciar o servidor

```bash
python -m app.main
```

Ou com recarga automática ao editar arquivos:
```bash
uvicorn app.main:app --reload --port 8000
```

Você verá:
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Application startup complete.
```


#### Teste rápido no navegador:
http://localhost:8000 → deve retornar:
```json
{
  "sistema": "SGHSS VidaPlus",
  "versao": "1.0.0",
  "status": "online"
}

---


###  Fazer login e obter token

```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@vidaplus.com","senha":"Admin@123"}'
```

## 🔑 Controle de acesso (RBAC)

| Perfil       | Pacientes | Prontuários | Prescrições | Internações | Auditoria |
|---------------|------------|--------------|--------------|--------------|------------|
| `admin`       | Total      | Total        | Total        | Total        | Total      |
| `medico`      | Leitura    | Total        | Emitir       | Alta         | ❌         |
| `enfermeiro`  | Leitura    | Leitura      | Leitura      | ❌           | ❌         |
| `recepcao`    | Cadastro   | ❌           | ❌           | ❌          | ❌         |
| `paciente`    | Próprios   | Próprios     | Próprios     | ❌           | ❌         |
---

##  Referência rápida de endpoints

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| POST | `/api/v1/auth/login` | Login — retorna JWT |
| POST | `/api/v1/auth/refresh` | Renovar token |
| GET  | `/api/v1/auth/me` | Usuário logado |
| POST | `/api/v1/pacientes` | Cadastrar paciente |
| GET  | `/api/v1/pacientes` | Listar com filtros e paginação |
| GET  | `/api/v1/pacientes/{id}` | Buscar por ID |
| PUT  | `/api/v1/pacientes/{id}` | Atualizar |
| DELETE | `/api/v1/pacientes/{id}` | Inativar (LGPD) |
| GET  | `/api/v1/pacientes/{id}/historico` | Histórico clínico completo |
| GET  | `/api/v1/pacientes/{id}/prontuarios` | Prontuários do paciente |
| POST | `/api/v1/consultas` | Agendar consulta |
| GET  | `/api/v1/consultas` | Listar |
| PATCH | `/api/v1/consultas/{id}/status` | Atualizar status |
| DELETE | `/api/v1/consultas/{id}` | Cancelar |
| POST | `/api/v1/consultas/{id}/teleconsulta` | Iniciar teleconsulta |
| GET  | `/api/v1/agenda/{profissional_id}` | Agenda do profissional |
| POST | `/api/v1/prontuarios` | Criar prontuário |
| GET  | `/api/v1/prontuarios/{id}` | Buscar |
| PUT  | `/api/v1/prontuarios/{id}` | Atualizar |
| POST | `/api/v1/prescricoes` | Emitir prescrição digital |
| GET  | `/api/v1/prescricoes/{id}` | Buscar |
| GET  | `/api/v1/prescricoes/verificar/{hash}` | Validar (público) |
| POST | `/api/v1/exames` | Solicitar exame |
| GET  | `/api/v1/exames` | Listar |
| PUT  | `/api/v1/exames/{id}/resultado` | Registrar resultado |
| POST | `/api/v1/internacoes` | Registrar internação |
| GET  | `/api/v1/internacoes` | Listar |
| PATCH | `/api/v1/internacoes/{id}/alta` | Dar alta |
| GET  | `/api/v1/leitos` | Mapa de leitos |
| GET  | `/api/v1/suprimentos` | Listar estoque |
| PATCH | `/api/v1/suprimentos/{id}/estoque` | Entrada/saída |
| GET  | `/api/v1/auditoria/logs` | Logs (admin) |
| GET  | `/api/v1/relatorios/financeiro` | Relatório financeiro (admin) |

---

##  Extensões recomendadas para VS Code

Instale pela aba de extensões (`Ctrl+Shift+X`):

| Extensão | Para que serve |
|----------|---------------|
| **Python** (Microsoft) | Suporte à linguagem Python |
| **Pylance** | Autocomplete e checagem de tipos |
| **Thunder Client** | Testar endpoints HTTP no próprio VS Code |
| **SQLite Viewer** | Ver o banco `database.db` visualmente |

---

##  Problemas que podem rolar

**`ModuleNotFoundError`**
→ O ambiente virtual não está ativo. Rode `source venv/bin/activate` (Mac/Linux) ou `venv\Scripts\activate` (Windows)

**`Port 8000 already in use`**
→ Mude `PORT=8001` no `.env` ou rode `uvicorn app.main:app --port 8001`

**Banco corrompido**
→ Delete `database.db` e rode `python seed.py` novamente


**Token expirado (401)**
→ Faça login novamente em `POST /api/v1/auth/login`
