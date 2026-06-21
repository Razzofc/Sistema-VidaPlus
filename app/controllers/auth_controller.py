from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.config.database import get_db
from app.config.security import verificar_senha, criar_token, criar_refresh_token, decodificar_token
from app.middleware.auth import get_usuario_atual
from app.models.models import Usuario
from app.models.schemas import LoginRequest, TokenResponse, RefreshRequest, MeResponse

router = APIRouter(prefix="/auth", tags=["Autenticação"])


@router.post("/login", response_model=TokenResponse)
def login(body: LoginRequest, db: Session = Depends(get_db)):
    usuario = db.query(Usuario).filter(Usuario.email == body.email, Usuario.ativo == True).first()
    if not usuario or not verificar_senha(body.senha, usuario.senha_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Credenciais inválidas.")

    usuario.ultimo_acesso = datetime.utcnow()
    db.commit()

    payload = {"id": usuario.id, "perfil": usuario.perfil, "email": usuario.email}
    return TokenResponse(
        access_token=criar_token(payload),
        refresh_token=criar_refresh_token({"id": usuario.id}),
        perfil=usuario.perfil,
    )


@router.post("/refresh")
def refresh(body: RefreshRequest, db: Session = Depends(get_db)):
    payload  = decodificar_token(body.refresh_token)
    usuario  = db.query(Usuario).filter(Usuario.id == payload.get("id"), Usuario.ativo == True).first()
    if not usuario:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Usuário inválido.")
    token = criar_token({"id": usuario.id, "perfil": usuario.perfil, "email": usuario.email})
    return {"access_token": token, "token_type": "bearer"}


@router.get("/me", response_model=MeResponse)
def me(usuario: Usuario = Depends(get_usuario_atual)):
    return MeResponse(id=usuario.id, email=usuario.email, perfil=usuario.perfil, ativo=usuario.ativo)
