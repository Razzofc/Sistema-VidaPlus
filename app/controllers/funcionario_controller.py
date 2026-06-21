from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import func
from sqlalchemy.orm import Session
from typing import Optional
from app.config.database import get_db
from app.middleware.auth import get_usuario_atual, requer_perfis, registrar_log
from app.models.models import Paciente, Consulta, Prontuario, Exame, Prescricao, proximo_id
from app.utils import to_dict, paginated, parse_date

router = APIRouter(prefix="/pacientes", tags=["Pacientes"])

OBRIGATORIOS = ["cpf","nome","data_nascimento","sexo","email","telefone","endereco","tipo_sanguineo"]


@router.post("", status_code=201)
def criar(body: dict, request: Request,
          db: Session = Depends(get_db),
          usuario=Depends(requer_perfis("admin","recepcao"))):
    for c in OBRIGATORIOS:
        if not body.get(c):
            raise HTTPException(400, f"Campo obrigatório ausente: {c}")
    if db.query(Paciente).filter(Paciente.cpf == body["cpf"]).first():
        raise HTTPException(409, "CPF já cadastrado.")
    dados = {k: v for k, v in body.items() if hasattr(Paciente, k)}
    if "data_nascimento" in dados:
        dados["data_nascimento"] = parse_date(dados["data_nascimento"])
    dados.setdefault("alergias",    "Nenhuma")
    dados.setdefault("plano_saude", "Particular")
    p = Paciente(id=proximo_id(db, "P"), **dados)
    db.add(p); db.commit(); db.refresh(p)
    registrar_log(db, usuario.id, "CRIAR", "Paciente", p.id, body, request.client.host)
    return to_dict(p)


@router.get("")
def listar(page: int = 1, limit: int = 20,
           nome: Optional[str] = None, cpf: Optional[str] = None,
           ativo: Optional[bool] = None,
           db: Session = Depends(get_db), usuario=Depends(get_usuario_atual)):
    if usuario.perfil == "paciente":
        q = db.query(Paciente).filter(Paciente.id == usuario.entidade_id)
    else:
        q = db.query(Paciente)
        if nome:  q = q.filter(Paciente.nome.ilike(f"%{nome}%"))
        if cpf:   q = q.filter(Paciente.cpf == cpf)
        if ativo is not None: q = q.filter(Paciente.ativo == ativo)
    total = q.count()
    dados = q.order_by(func.length(Paciente.id), Paciente.id).offset((page-1)*limit).limit(limit).all()
    return paginated(total, page, dados)


@router.get("/{id}")
def buscar(id: str, db: Session = Depends(get_db), usuario=Depends(get_usuario_atual)):
    if usuario.perfil == "paciente" and usuario.entidade_id != id:
        raise HTTPException(403, "Acesso negado. Você só pode visualizar seus próprios dados.")
    p = db.query(Paciente).filter(Paciente.id == id).first()
    if not p: raise HTTPException(404, f"Paciente {id} não encontrado.")
    return to_dict(p)


@router.put("/{id}")
def atualizar(id: str, body: dict, request: Request,
              db: Session = Depends(get_db),
              usuario=Depends(requer_perfis("admin","recepcao"))):
    p = db.query(Paciente).filter(Paciente.id == id).first()
    if not p: raise HTTPException(404, f"Paciente {id} não encontrado.")
    for k, v in body.items():
        if hasattr(Paciente, k) and k not in ("id","cpf"):
            val = parse_date(v) if k == "data_nascimento" else v
            setattr(p, k, val)
    db.commit(); db.refresh(p)
    registrar_log(db, usuario.id, "ATUALIZAR", "Paciente", id, body, request.client.host)
    return to_dict(p)


@router.delete("/{id}")
def inativar(id: str, request: Request,
             db: Session = Depends(get_db),
             usuario=Depends(requer_perfis("admin"))):
    p = db.query(Paciente).filter(Paciente.id == id).first()
    if not p: raise HTTPException(404, f"Paciente {id} não encontrado.")
    p.ativo = False; db.commit()
    registrar_log(db, usuario.id, "INATIVAR", "Paciente", id, {}, request.client.host)
    return {"mensagem": f"Paciente {id} inativado conforme LGPD."}


@router.get("/{id}/historico")
def historico(id: str, db: Session = Depends(get_db),
              usuario=Depends(get_usuario_atual)):
    if usuario.perfil == "paciente" and usuario.entidade_id != id:
        raise HTTPException(403, "Acesso negado. Você só pode visualizar seu próprio histórico.")
    if usuario.perfil not in ("admin","medico","enfermeiro","paciente"):
        raise HTTPException(403, f"Acesso negado. Perfil '{usuario.perfil}' não tem permissão.")
    p = db.query(Paciente).filter(Paciente.id == id).first()
    if not p: raise HTTPException(404, f"Paciente {id} não encontrado.")
    return {
        "paciente":    to_dict(p),
        "consultas":   to_dict(db.query(Consulta).filter(Consulta.paciente_id==id).order_by(Consulta.data_hora.desc()).limit(20).all()),
        "prontuarios": to_dict(db.query(Prontuario).filter(Prontuario.paciente_id==id).order_by(Prontuario.data_registro.desc()).limit(10).all()),
        "exames":      to_dict(db.query(Exame).filter(Exame.paciente_id==id).order_by(Exame.data_solicitacao.desc()).limit(10).all()),
        "prescricoes": to_dict(db.query(Prescricao).filter(Prescricao.paciente_id==id).order_by(Prescricao.emitido_em.desc()).limit(10).all()),
    }