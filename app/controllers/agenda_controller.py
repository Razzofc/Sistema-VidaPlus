from datetime import datetime, date
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.config.database import get_db
from app.middleware.auth import get_usuario_atual
from app.models.models import Consulta

router = APIRouter(prefix="/agenda", tags=["Agenda"])


@router.get("/{medico_id}")
def agenda(medico_id: str, data: date,
           db: Session = Depends(get_db), _=Depends(get_usuario_atual)):
    inicio = datetime.combine(data, datetime.min.time())
    fim    = datetime.combine(data, datetime.max.time())
    consultas = (
        db.query(Consulta)
        .filter(
            Consulta.medico_id == medico_id,
            Consulta.data_hora.between(inicio, fim),
            Consulta.status != "cancelada",
        )
        .order_by(Consulta.data_hora)
        .all()
    )
    return consultas
