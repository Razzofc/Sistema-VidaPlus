import json, uuid
from datetime import datetime
from typing import List
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.config.database import get_db
from app.config.security import decodificar_token
from app.models.models import Usuario, LogAuditoria

bearer_scheme = HTTPBearer()


def get_usuario_atual(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> Usuario:
    payload  = decodificar_token(credentials.credentials)
    usuario  = db.query(Usuario).filter(Usuario.id == payload.get("id"), Usuario.ativo == True).first()
    if not usuario:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Usuário inativo ou não encontrado.")
    return usuario


def requer_perfis(*perfis: str):
    def verificar(usuario: Usuario = Depends(get_usuario_atual)):
        if usuario.perfil not in perfis:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Acesso negado. Perfil '{usuario.perfil}' não tem permissão.",
            )
        return usuario
    return verificar


def registrar_log(db: Session, usuario_id: str | None, acao: str, entidade: str,
                  entidade_id: str | None = None, dados_novos: dict | None = None,
                  ip: str | None = None):
    """Registra auditoria. Usa UUID curto para o id do log (não usa sequência prefixada)."""
    try:
        log_id = "LOG" + uuid.uuid4().hex[:7].upper()   # ex: LOG3A2F1B7
        log = LogAuditoria(
            id          = log_id,
            usuario_id  = usuario_id,
            acao        = acao,
            entidade    = entidade,
            entidade_id = entidade_id,
            dados_novos = json.dumps(dados_novos or {}, default=str),
            ip_origem   = ip,
            ocorrido_em = datetime.utcnow(),
        )
        db.add(log)
        db.commit()
    except Exception as e:
        db.rollback()   # auditoria nunca derruba a operação principal
