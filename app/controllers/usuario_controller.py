from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from app.config.database import get_db
from app.config.security import hash_senha
from app.middleware.auth import get_usuario_atual, requer_perfis, registrar_log
from app.models.models import Usuario, proximo_id
from app.utils import to_dict, paginated

router = APIRouter(prefix="/usuarios", tags=["Usuários"])

PERFIS_VALIDOS = ["admin", "medico", "enfermeiro", "recepcao", "paciente"]


def _serializar(u: Usuario) -> dict:
    """Remove o hash de senha do retorno — nunca expor isso na API."""
    d = to_dict(u)
    d.pop("senha_hash", None)
    return d


# ─── Criar novo usuário ───────────────────────────────────────────────────────
@router.post("", status_code=201)
def criar(body: dict, request: Request,
          db: Session = Depends(get_db),
          usuario=Depends(requer_perfis("admin"))):
    for campo in ["email", "senha", "perfil"]:
        if not body.get(campo):
            raise HTTPException(400, f"Campo obrigatório ausente: {campo}")
    if body["perfil"] not in PERFIS_VALIDOS:
        raise HTTPException(400, f"Perfil inválido. Use um de: {PERFIS_VALIDOS}")
    if db.query(Usuario).filter(Usuario.email == body["email"]).first():
        raise HTTPException(409, "E-mail já cadastrado.")

    novo = Usuario(
        id=proximo_id(db, "US"),
        email=body["email"],
        senha_hash=hash_senha(body["senha"]),
        perfil=body["perfil"],
        entidade_id=body.get("entidade_id"),
        tipo_entidade=body.get("tipo_entidade"),
    )
    db.add(novo); db.commit(); db.refresh(novo)
    registrar_log(db, usuario.id, "CRIAR", "Usuario", novo.id,
                  {"email": body["email"], "perfil": body["perfil"]}, request.client.host)
    return _serializar(novo)


# ─── Listar usuários ──────────────────────────────────────────────────────────
@router.get("")
def listar(page: int = 1, limit: int = 20,
           perfil: Optional[str] = None, ativo: Optional[bool] = None,
           db: Session = Depends(get_db),
           _=Depends(requer_perfis("admin"))):
    q = db.query(Usuario)
    if perfil: q = q.filter(Usuario.perfil == perfil)
    if ativo is not None: q = q.filter(Usuario.ativo == ativo)
    total = q.count()
    dados = q.order_by(Usuario.email).offset((page-1)*limit).limit(limit).all()
    resultado = paginated(total, page, dados)
    for item in resultado["dados"]:
        item.pop("senha_hash", None)
    return resultado


# ─── Buscar usuário por ID ────────────────────────────────────────────────────
@router.get("/{id}")
def buscar(id: str, db: Session = Depends(get_db),
           _=Depends(requer_perfis("admin"))):
    u = db.query(Usuario).filter(Usuario.id == id).first()
    if not u: raise HTTPException(404, f"Usuário {id} não encontrado.")
    return _serializar(u)


# ─── Atualizar usuário (email, senha, perfil) ─────────────────────────────────
@router.put("/{id}")
def atualizar(id: str, body: dict, request: Request,
              db: Session = Depends(get_db),
              usuario=Depends(requer_perfis("admin"))):
    u = db.query(Usuario).filter(Usuario.id == id).first()
    if not u: raise HTTPException(404, f"Usuário {id} não encontrado.")

    # Impede remover o último admin do sistema (rebaixar perfil)
    if u.perfil == "admin" and body.get("perfil") and body["perfil"] != "admin":
        outros_admins = db.query(Usuario).filter(
            Usuario.perfil == "admin", Usuario.id != id, Usuario.ativo == True
        ).count()
        if outros_admins == 0:
            raise HTTPException(400, "Não é possível rebaixar o último administrador ativo do sistema.")

    if body.get("email"):
        existente = db.query(Usuario).filter(Usuario.email == body["email"], Usuario.id != id).first()
        if existente:
            raise HTTPException(409, "E-mail já está em uso por outro usuário.")
        u.email = body["email"]

    if body.get("senha"):
        u.senha_hash = hash_senha(body["senha"])

    if body.get("perfil"):
        if body["perfil"] not in PERFIS_VALIDOS:
            raise HTTPException(400, f"Perfil inválido. Use um de: {PERFIS_VALIDOS}")
        u.perfil = body["perfil"]

    if "entidade_id" in body:
        u.entidade_id = body["entidade_id"]
    if "tipo_entidade" in body:
        u.tipo_entidade = body["tipo_entidade"]

    db.commit(); db.refresh(u)
    log_dados = {k: v for k, v in body.items() if k != "senha"}
    if "senha" in body:
        log_dados["senha"] = "[alterada]"
    registrar_log(db, usuario.id, "ATUALIZAR", "Usuario", id, log_dados, request.client.host)
    return _serializar(u)


# ─── Inativar usuário ─────────────────────────────────────────────────────────
@router.delete("/{id}")
def inativar(id: str, request: Request,
             db: Session = Depends(get_db),
             usuario=Depends(requer_perfis("admin"))):
    u = db.query(Usuario).filter(Usuario.id == id).first()
    if not u: raise HTTPException(404, f"Usuário {id} não encontrado.")

    if u.perfil == "admin":
        outros_admins = db.query(Usuario).filter(
            Usuario.perfil == "admin", Usuario.id != id, Usuario.ativo == True
        ).count()
        if outros_admins == 0:
            raise HTTPException(400, "Não é possível inativar o último administrador ativo do sistema.")

    u.ativo = False; db.commit()
    registrar_log(db, usuario.id, "INATIVAR", "Usuario", id, {}, request.client.host)
    return {"mensagem": f"Usuário {id} inativado."}


# ─── Atualizar meus próprios dados (qualquer perfil autenticado) ─────────────
@router.put("/me/atualizar")
def atualizar_proprio(body: dict, request: Request,
                      db: Session = Depends(get_db),
                      usuario=Depends(get_usuario_atual)):
    """Permite que qualquer usuário logado troque a própria senha ou email,
    sem precisar ser admin. Não permite alterar perfil ou entidade_id."""
    if body.get("email"):
        existente = db.query(Usuario).filter(Usuario.email == body["email"], Usuario.id != usuario.id).first()
        if existente:
            raise HTTPException(409, "E-mail já está em uso por outro usuário.")
        usuario.email = body["email"]

    if body.get("senha"):
        usuario.senha_hash = hash_senha(body["senha"])

    db.commit(); db.refresh(usuario)
    registrar_log(db, usuario.id, "ATUALIZAR_PROPRIO", "Usuario", usuario.id,
                  {"email": body.get("email"), "senha": "[alterada]" if body.get("senha") else None},
                  request.client.host)
    return _serializar(usuario)
