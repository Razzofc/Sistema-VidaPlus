import uuid
from datetime import datetime, date
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from app.config.database import get_db
from app.middleware.auth import get_usuario_atual, requer_perfis, registrar_log
from app.models.models import Consulta, Notificacao, proximo_id
from app.utils import to_dict, paginated, parse_datetime

router = APIRouter(prefix="/consultas", tags=["Consultas"])


@router.post("", status_code=201)
def criar(body: dict, request: Request,
          db: Session = Depends(get_db), usuario=Depends(get_usuario_atual)):
    for c in ["paciente_id","medico_id","unidade_id","data_hora"]:
        if not body.get(c): raise HTTPException(400, f"Campo obrigatório: {c}")
    dt = parse_datetime(body["data_hora"])
    conflito = db.query(Consulta).filter(
        Consulta.medico_id == body["medico_id"],
        Consulta.data_hora == dt,
        Consulta.status.notin_(["cancelada","falta"]),
    ).first()
    if conflito: raise HTTPException(409, "Médico já tem consulta nesse horário.")
    c = Consulta(
        id          = proximo_id(db, "C"),
        paciente_id = body["paciente_id"],
        medico_id   = body["medico_id"],
        unidade_id  = body["unidade_id"],
        data_hora   = dt,
        tipo        = body.get("tipo", "rotina"),
        modalidade  = body.get("modalidade", "presencial"),
        motivo      = body.get("motivo", "Consulta de rotina"),
        observacoes = body.get("observacoes", "Sem observações"),
    )
    db.add(c); db.commit(); db.refresh(c)
    db.add(Notificacao(
        id=proximo_id(db,"N"), paciente_id=body["paciente_id"],
        tipo="consulta", titulo="Consulta agendada",
        mensagem=f"Sua consulta foi agendada para {dt.strftime('%d/%m/%Y %H:%M')}.",
    )); db.commit()
    registrar_log(db, usuario.id, "AGENDAR", "Consulta", c.id, body, request.client.host)
    return to_dict(c)


@router.get("")
def listar(page: int=1, limit: int=20,
           data: Optional[date]=None, medico_id: Optional[str]=None,
           paciente_id: Optional[str]=None, status: Optional[str]=None,
           modalidade: Optional[str]=None,
           db: Session=Depends(get_db), _=Depends(get_usuario_atual)):
    q = db.query(Consulta)
    if medico_id:   q = q.filter(Consulta.medico_id == medico_id)
    if paciente_id: q = q.filter(Consulta.paciente_id == paciente_id)
    if status:      q = q.filter(Consulta.status == status)
    if modalidade:  q = q.filter(Consulta.modalidade == modalidade)
    if data:
        inicio = datetime.combine(data, datetime.min.time())
        fim    = datetime.combine(data, datetime.max.time())
        q = q.filter(Consulta.data_hora.between(inicio, fim))
    total = q.count()
    dados = q.order_by(Consulta.data_hora).offset((page-1)*limit).limit(limit).all()
    return paginated(total, page, dados)


@router.get("/{id}")
def buscar(id: str, db: Session=Depends(get_db), _=Depends(get_usuario_atual)):
    c = db.query(Consulta).filter(Consulta.id == id).first()
    if not c: raise HTTPException(404, f"Consulta {id} não encontrada.")
    return to_dict(c)


@router.patch("/{id}/status")
def atualizar_status(id: str, body: dict, request: Request,
                     db: Session=Depends(get_db), usuario=Depends(get_usuario_atual)):
    validos = ["agendada","confirmada","realizada","cancelada","falta"]
    if body.get("status") not in validos:
        raise HTTPException(422, f"Status inválido. Use: {validos}")
    c = db.query(Consulta).filter(Consulta.id == id).first()
    if not c: raise HTTPException(404, f"Consulta {id} não encontrada.")
    c.status = body["status"]; db.commit(); db.refresh(c)
    registrar_log(db, usuario.id, "STATUS", "Consulta", id, body, request.client.host)
    return to_dict(c)


@router.delete("/{id}")
def cancelar(id: str, request: Request,
             db: Session=Depends(get_db), usuario=Depends(get_usuario_atual)):
    c = db.query(Consulta).filter(Consulta.id == id).first()
    if not c: raise HTTPException(404, f"Consulta {id} não encontrada.")
    c.status = "cancelada"; db.commit()
    registrar_log(db, usuario.id, "CANCELAR", "Consulta", id, {}, request.client.host)
    return {"mensagem": f"Consulta {id} cancelada."}
