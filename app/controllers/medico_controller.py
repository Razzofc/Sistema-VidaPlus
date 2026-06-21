from datetime import date
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from app.config.database import get_db
from app.middleware.auth import get_usuario_atual, requer_perfis, registrar_log
from app.models.models import Medico, proximo_id
from app.utils import to_dict, paginated, parse_date
 
router = APIRouter(prefix="/medicos", tags=["Médicos"])
 
 
@router.post("", status_code=201)
@router.post("", status_code=201)
def criar(body: dict, request: Request,
          db: Session = Depends(get_db),
          usuario=Depends(requer_perfis("admin"))):
    campos_obrigatorios = ["cpf","nome","crm","especialidade","email","telefone","endereco","data_admissao","unidade_id"]
    for c in campos_obrigatorios:
        if not body.get(c):
            raise HTTPException(400, f"Campo obrigatório ausente: {c}")
    if db.query(Medico).filter(Medico.cpf == body["cpf"]).first():
        raise HTTPException(409, "CPF já cadastrado.")
    if db.query(Medico).filter(Medico.crm == body["crm"]).first():
        raise HTTPException(409, "CRM já cadastrado.")
    dados = {k: v for k, v in body.items() if hasattr(Medico, k)}
    dados["data_admissao"] = parse_date(dados.get("data_admissao"))
    print(">>> data_admissao convertida:", dados["data_admissao"], type(dados["data_admissao"]))
    m = Medico(id=proximo_id(db, "M"), **dados)
    db.add(m); db.commit(); db.refresh(m)
    registrar_log(db, usuario.id, "CRIAR", "Medico", m.id, body, request.client.host)
    return to_dict(m)
 
 
@router.get("")
def listar(page: int = 1, limit: int = 20,
           nome: Optional[str] = None, especialidade: Optional[str] = None,
           unidade_id: Optional[str] = None, ativo: Optional[bool] = None,
           db: Session = Depends(get_db), _=Depends(get_usuario_atual)):
    q = db.query(Medico)
    if nome:         q = q.filter(Medico.nome.ilike(f"%{nome}%"))
    if especialidade:q = q.filter(Medico.especialidade.ilike(f"%{especialidade}%"))
    if unidade_id:   q = q.filter(Medico.unidade_id == unidade_id)
    if ativo is not None: q = q.filter(Medico.ativo == ativo)
    total = q.count()
    dados = q.order_by(Medico.nome).offset((page-1)*limit).limit(limit).all()
    return paginated(total, page, dados)
 
 
@router.get("/{id}")
def buscar(id: str, db: Session = Depends(get_db), _=Depends(get_usuario_atual)):
    m = db.query(Medico).filter(Medico.id == id).first()
    if not m: raise HTTPException(404, f"Médico {id} não encontrado.")
    return to_dict(m)
 
 
@router.put("/{id}")
def atualizar(id: str, body: dict, request: Request,
              db: Session = Depends(get_db),
              usuario=Depends(requer_perfis("admin"))):
    m = db.query(Medico).filter(Medico.id == id).first()
    if not m: raise HTTPException(404, f"Médico {id} não encontrado.")
    if "cpf" in body and body["cpf"] != m.cpf:
        existente = db.query(Medico).filter(Medico.cpf == body["cpf"]).first()
        if existente:
            raise HTTPException(409, "CPF já cadastrado para outro médico.")
    for k, v in body.items():
        if hasattr(Medico, k) and k != "id":
            val = parse_date(v) if k == "data_admissao" else v
            setattr(m, k, val)
    db.commit(); db.refresh(m)
    registrar_log(db, usuario.id, "ATUALIZAR", "Medico", id, body, request.client.host)
    return to_dict(m)
 
 
@router.delete("/{id}")
def inativar(id: str, request: Request,
             db: Session = Depends(get_db),
             usuario=Depends(requer_perfis("admin"))):
    m = db.query(Medico).filter(Medico.id == id).first()
    if not m: raise HTTPException(404, f"Médico {id} não encontrado.")
    m.ativo = False; db.commit()
    registrar_log(db, usuario.id, "INATIVAR", "Medico", id, {}, request.client.host)
    return {"mensagem": f"Médico {id} inativado."}