from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from app.config.database import get_db
from app.middleware.auth import get_usuario_atual, requer_perfis, registrar_log
from app.models.models import Prontuario, proximo_id
from app.utils import to_dict, paginated

router = APIRouter(prefix="/prontuarios", tags=["Prontuários"])


@router.get("")
def listar(page: int = 1, limit: int = 20,
           paciente_id: Optional[str] = None, medico_id: Optional[str] = None,
           db: Session = Depends(get_db),
           _=Depends(requer_perfis("admin","medico","enfermeiro"))):
    q = db.query(Prontuario)
    if paciente_id: q = q.filter(Prontuario.paciente_id == paciente_id)
    if medico_id:   q = q.filter(Prontuario.medico_id == medico_id)
    total = q.count()
    dados = q.order_by(Prontuario.data_registro.desc()).offset((page-1)*limit).limit(limit).all()
    return paginated(total, page, dados)


@router.post("", status_code=201)
def criar(body: dict, request: Request,
          db: Session=Depends(get_db),
          usuario=Depends(requer_perfis("admin","medico","enfermeiro"))):
    for c in ["paciente_id","medico_id"]:
        if not body.get(c): raise HTTPException(400, f"Campo obrigatório: {c}")
    p = Prontuario(
        id               = proximo_id(db, "PR"),
        paciente_id      = body["paciente_id"],
        medico_id        = body["medico_id"],
        consulta_id      = body.get("consulta_id"),
        anamnese         = body.get("anamnese","Sem queixas relatadas"),
        diagnostico      = body.get("diagnostico","A definir"),
        cid10            = body.get("cid10","Z00.0"),
        evolucao         = body.get("evolucao","Paciente em acompanhamento"),
        pressao_arterial = body.get("pressao_arterial","N/A"),
        temperatura      = body.get("temperatura","N/A"),
        peso_kg          = body.get("peso_kg","N/A"),
        altura_cm        = body.get("altura_cm","N/A"),
    )
    db.add(p); db.commit(); db.refresh(p)
    registrar_log(db, usuario.id, "CRIAR", "Prontuario", p.id, body, request.client.host)
    return to_dict(p)


@router.get("/{id}")
def buscar(id: str, db: Session=Depends(get_db),
           _=Depends(requer_perfis("admin","medico","enfermeiro"))):
    p = db.query(Prontuario).filter(Prontuario.id == id).first()
    if not p: raise HTTPException(404, f"Prontuário {id} não encontrado.")
    return to_dict(p)


@router.put("/{id}")
def atualizar(id: str, body: dict, request: Request,
              db: Session=Depends(get_db),
              usuario=Depends(requer_perfis("admin","medico"))):
    p = db.query(Prontuario).filter(Prontuario.id == id).first()
    if not p: raise HTTPException(404, f"Prontuário {id} não encontrado.")
    for k, v in body.items():
        if hasattr(Prontuario, k) and k not in ("id","paciente_id","medico_id"):
            setattr(p, k, v)
    db.commit(); db.refresh(p)
    registrar_log(db, usuario.id, "ATUALIZAR", "Prontuario", id, body, request.client.host)
    return to_dict(p)