from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from app.config.database import get_db
from app.middleware.auth import get_usuario_atual, requer_perfis, registrar_log
from app.models.models import Exame, proximo_id
from app.utils import to_dict

router = APIRouter(prefix="/exames", tags=["Exames"])


@router.post("", status_code=201)
def solicitar(body: dict, request: Request,
              db: Session=Depends(get_db),
              usuario=Depends(requer_perfis("admin","medico"))):
    for c in ["paciente_id","medico_id","unidade_id","tipo_exame"]:
        if not body.get(c): raise HTTPException(400, f"Campo obrigatório: {c}")
    e = Exame(
        id               = proximo_id(db, "E"),
        paciente_id      = body["paciente_id"],
        medico_id        = body["medico_id"],
        unidade_id       = body["unidade_id"],
        tipo_exame       = body["tipo_exame"],
        codigo_tuss      = body.get("codigo_tuss","00000000"),
        urgencia         = body.get("urgencia","eletivo"),
        resultado        = "Aguardando realização",
        url_laudo        = "",
    )
    db.add(e); db.commit(); db.refresh(e)
    registrar_log(db, usuario.id, "SOLICITAR", "Exame", e.id, body, request.client.host)
    return to_dict(e)


@router.get("")
def listar(paciente_id: Optional[str]=None, status: Optional[str]=None,
           urgencia: Optional[str]=None,
           db: Session=Depends(get_db), _=Depends(get_usuario_atual)):
    q = db.query(Exame)
    if paciente_id: q = q.filter(Exame.paciente_id == paciente_id)
    if status:      q = q.filter(Exame.status == status)
    if urgencia:    q = q.filter(Exame.urgencia == urgencia)
    return to_dict(q.order_by(Exame.data_solicitacao.desc()).all())


@router.put("/{id}/resultado")
def registrar_resultado(id: str, body: dict, request: Request,
                        db: Session=Depends(get_db),
                        usuario=Depends(requer_perfis("admin","medico"))):
    e = db.query(Exame).filter(Exame.id == id).first()
    if not e: raise HTTPException(404, f"Exame {id} não encontrado.")
    e.resultado       = body.get("resultado","Resultado registrado")
    e.url_laudo       = body.get("url_laudo","")
    e.status          = "disponivel"
    e.data_realizacao = datetime.utcnow()
    db.commit(); db.refresh(e)
    registrar_log(db, usuario.id, "RESULTADO", "Exame", id, body, request.client.host)
    return to_dict(e)
