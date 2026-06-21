from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from app.config.database import get_db
from app.middleware.auth import get_usuario_atual, requer_perfis, registrar_log
from app.models.models import Suprimento, LogAuditoria, proximo_id
from app.models.schemas import EstoqueUpdate
from app.utils import to_dict, paginated

router_suprimentos = APIRouter(prefix="/suprimentos", tags=["Suprimentos"])
router_auditoria   = APIRouter(prefix="/auditoria",   tags=["Auditoria"])


@router_suprimentos.post("", status_code=201)
def criar(body: dict, request: Request,
          db: Session = Depends(get_db),
          usuario=Depends(requer_perfis("admin"))):
    for c in ["nome","categoria","unidade_id"]:
        if not body.get(c):
            raise HTTPException(400, f"Campo obrigatório ausente: {c}")
    categorias_validas = ["medicamento","epi","material","equipamento"]
    if body["categoria"] not in categorias_validas:
        raise HTTPException(400, f"Categoria inválida. Use: {', '.join(categorias_validas)}")
    s = Suprimento(
        id                 = proximo_id(db, "S"),
        unidade_id         = body["unidade_id"],
        nome               = body["nome"],
        categoria          = body["categoria"],
        codigo             = body.get("codigo", "SEM-COD"),
        fabricante         = body.get("fabricante", "Não informado"),
        quantidade_estoque = body.get("quantidade_estoque", 0),
        estoque_minimo     = body.get("estoque_minimo", 10),
        unidade_medida     = body.get("unidade_medida", "un"),
        localizacao        = body.get("localizacao", "Almoxarifado"),
    )
    db.add(s); db.commit(); db.refresh(s)
    registrar_log(db, usuario.id, "CRIAR", "Suprimento", s.id, body, request.client.host)
    return to_dict(s)


@router_suprimentos.get("")
def listar(unidade_id: Optional[str] = None, categoria: Optional[str] = None,
           abaixo_minimo: bool = False,
           db: Session = Depends(get_db), _=Depends(get_usuario_atual)):
    q = db.query(Suprimento)
    if unidade_id: q = q.filter(Suprimento.unidade_id == unidade_id)
    if categoria:  q = q.filter(Suprimento.categoria == categoria)
    itens = q.order_by(Suprimento.nome).all()
    if abaixo_minimo:
        itens = [s for s in itens if s.quantidade_estoque < s.estoque_minimo]
    return to_dict(itens)


@router_suprimentos.patch("/{id}/estoque")
def atualizar_estoque(id: str, body: EstoqueUpdate, request: Request,
                      db: Session = Depends(get_db), usuario=Depends(requer_perfis("admin"))):
    s = db.query(Suprimento).filter(Suprimento.id == id).first()
    if not s: raise HTTPException(404, "Suprimento não encontrado.")
    if body.operacao == "entrada":
        s.quantidade_estoque += body.quantidade
    else:
        if s.quantidade_estoque < body.quantidade:
            raise HTTPException(400, "Estoque insuficiente para esta saída.")
        s.quantidade_estoque -= body.quantidade
    s.atualizado_em = datetime.utcnow(); db.commit(); db.refresh(s)
    registrar_log(db, usuario.id, "ESTOQUE", "Suprimento", id, body.model_dump(), request.client.host)
    d = to_dict(s); d["alerta_minimo"] = s.quantidade_estoque < s.estoque_minimo
    return d


@router_auditoria.get("/logs")
def listar_logs(page: int = 1, limit: int = 50,
                usuario_id: Optional[str] = None, acao: Optional[str] = None,
                entidade: Optional[str] = None,
                data_inicio: Optional[datetime] = None, data_fim: Optional[datetime] = None,
                db: Session = Depends(get_db), _=Depends(requer_perfis("admin"))):
    q = db.query(LogAuditoria)
    if usuario_id:  q = q.filter(LogAuditoria.usuario_id == usuario_id)
    if acao:        q = q.filter(LogAuditoria.acao.ilike(f"%{acao}%"))
    if entidade:    q = q.filter(LogAuditoria.entidade == entidade)
    if data_inicio: q = q.filter(LogAuditoria.ocorrido_em >= data_inicio)
    if data_fim:    q = q.filter(LogAuditoria.ocorrido_em <= data_fim)
    total = q.count()
    logs  = q.order_by(LogAuditoria.ocorrido_em.desc()).offset((page-1)*limit).limit(limit).all()
    return {"total": total, "pagina": page, "logs": to_dict(logs)}