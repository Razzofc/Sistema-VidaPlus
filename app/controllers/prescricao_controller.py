import hashlib
from datetime import datetime, date, timedelta
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from app.config.database import get_db
from app.middleware.auth import get_usuario_atual, requer_perfis, registrar_log
from app.models.models import Prescricao, proximo_id
from app.utils import to_dict

router = APIRouter(prefix="/prescricoes", tags=["Prescrições"])


@router.post("", status_code=201)
def emitir(body: dict, request: Request,
           db: Session=Depends(get_db),
           usuario=Depends(requer_perfis("admin","medico"))):
    for c in ["prontuario_id","medico_id","paciente_id","medicamentos"]:
        if not body.get(c): raise HTTPException(400, f"Campo obrigatório: {c}")
    hash_val = hashlib.sha256(
        f"{body['prontuario_id']}{body['medico_id']}{datetime.utcnow().isoformat()}".encode()
    ).hexdigest()
    rx = Prescricao(
        id            = proximo_id(db, "RX"),
        prontuario_id = body["prontuario_id"],
        medico_id     = body["medico_id"],
        paciente_id   = body["paciente_id"],
        medicamentos  = body["medicamentos"],
        posologia     = body.get("posologia","Conforme orientação médica"),
        via           = body.get("via","Oral"),
        validade      = date.today() + timedelta(days=30),
        observacoes   = body.get("observacoes","Nenhuma"),
        hash_validacao= hash_val,
    )
    db.add(rx); db.commit(); db.refresh(rx)
    registrar_log(db, usuario.id, "EMITIR", "Prescricao", rx.id, body, request.client.host)
    d = to_dict(rx)
    d["url_validacao"] = f"/api/v1/prescricoes/verificar/{hash_val}"
    return d


@router.get("/verificar/{hash_val}")
def verificar(hash_val: str, db: Session=Depends(get_db)):
    rx = db.query(Prescricao).filter(Prescricao.hash_validacao == hash_val).first()
    if not rx: raise HTTPException(404, {"valida": False, "erro": "Prescrição inválida."})
    return {"valida": True, "prescricao": to_dict(rx)}


@router.get("/{id}")
def buscar(id: str, db: Session=Depends(get_db), _=Depends(get_usuario_atual)):
    rx = db.query(Prescricao).filter(Prescricao.id == id).first()
    if not rx: raise HTTPException(404, f"Prescrição {id} não encontrada.")
    return to_dict(rx)
