from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.config.database import get_db
from app.middleware.auth import requer_perfis
from app.models.models import Prontuario, Paciente
from app.utils import to_dict

router = APIRouter(prefix="/pacientes", tags=["Prontuários"])


@router.get("/{paciente_id}/prontuarios")
def listar_por_paciente(paciente_id: str,
                        db: Session = Depends(get_db),
                        _=Depends(requer_perfis("admin", "medico", "enfermeiro"))):
    if not db.query(Paciente).filter(Paciente.id == paciente_id).first():
        raise HTTPException(404, "Paciente não encontrado.")
    items = (db.query(Prontuario)
               .filter(Prontuario.paciente_id == paciente_id)
               .order_by(Prontuario.data_registro.desc())
               .all())
    return to_dict(items)
