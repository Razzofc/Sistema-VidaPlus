from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from app.config.database import get_db
from app.middleware.auth import get_usuario_atual, requer_perfis, registrar_log
from app.models.models import Internacao, Leito, proximo_id
from app.utils import to_dict

router_internacoes = APIRouter(prefix="/internacoes", tags=["Internações"])
router_leitos      = APIRouter(prefix="/leitos",      tags=["Leitos"])


@router_leitos.get("")
def listar_leitos(unidade_id: Optional[str]=None, status: Optional[str]=None,
                  db: Session=Depends(get_db), _=Depends(get_usuario_atual)):
    q = db.query(Leito)
    if unidade_id: q = q.filter(Leito.unidade_id == unidade_id)
    if status:     q = q.filter(Leito.status == status)
    leitos = q.order_by(Leito.ala, Leito.numero).all()
    resumo = {
        "total":      len(leitos),
        "livres":     sum(1 for l in leitos if l.status=="livre"),
        "ocupados":   sum(1 for l in leitos if l.status=="ocupado"),
        "manutencao": sum(1 for l in leitos if l.status=="manutencao"),
    }
    return {"resumo": resumo, "leitos": to_dict(leitos)}


@router_internacoes.post("", status_code=201)
def criar(body: dict, request: Request,
          db: Session=Depends(get_db),
          usuario=Depends(requer_perfis("admin","medico"))):
    for c in ["paciente_id","unidade_id","leito_id","medico_id","motivo"]:
        if not body.get(c): raise HTTPException(400, f"Campo obrigatório: {c}")
    leito = db.query(Leito).filter(Leito.id == body["leito_id"]).first()
    if not leito: raise HTTPException(404, f"Leito {body['leito_id']} não encontrado.")
    if leito.status != "livre":
        raise HTTPException(409, f"Leito {leito.numero} não está disponível ({leito.status}).")
    i = Internacao(
        id          = proximo_id(db,"I"),
        paciente_id = body["paciente_id"],
        unidade_id  = body["unidade_id"],
        leito_id    = body["leito_id"],
        medico_id   = body["medico_id"],
        motivo      = body["motivo"],
        diagnostico = body.get("diagnostico","A definir"),
        observacoes = body.get("observacoes","Sem observações"),
    )
    db.add(i); db.commit(); db.refresh(i)
    leito.status = "ocupado"; db.commit()
    registrar_log(db, usuario.id, "CRIAR", "Internacao", i.id, body, request.client.host)
    return to_dict(i)


@router_internacoes.get("")
def listar(unidade_id: Optional[str]=None, status: Optional[str]=None,
           db: Session=Depends(get_db), _=Depends(get_usuario_atual)):
    q = db.query(Internacao)
    if unidade_id: q = q.filter(Internacao.unidade_id == unidade_id)
    if status:     q = q.filter(Internacao.status == status)
    return to_dict(q.order_by(Internacao.entrada.desc()).all())


@router_internacoes.patch("/{id}/alta")
def registrar_alta(id: str, request: Request,
                   db: Session=Depends(get_db),
                   usuario=Depends(requer_perfis("admin","medico"))):
    i = db.query(Internacao).filter(Internacao.id == id).first()
    if not i: raise HTTPException(404, f"Internação {id} não encontrada.")
    if i.status != "ativo": raise HTTPException(400, "Internação já encerrada.")
    i.status = "alta"; i.saida = datetime.utcnow(); db.commit()
    leito = db.query(Leito).filter(Leito.id == i.leito_id).first()
    if leito: leito.status = "livre"; db.commit()
    registrar_log(db, usuario.id, "ALTA", "Internacao", id, {}, request.client.host)
    return {"mensagem": f"Alta registrada. Leito {leito.numero if leito else ''} liberado.", "internacao": to_dict(i)}
