import uuid
from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from app.config.database import get_db
from app.middleware.auth import get_usuario_atual, requer_perfis, registrar_log
from app.models.models import Teleconsulta, Notificacao, Prontuario, Prescricao, proximo_id
from app.utils import to_dict, paginated, parse_datetime

router = APIRouter(prefix="/teleconsultas", tags=["Telemedicina"])


@router.post("", status_code=201)
def agendar(body: dict, request: Request,
            db: Session = Depends(get_db),
            usuario=Depends(get_usuario_atual)):
    for c in ["paciente_id","medico_id","unidade_id","data_hora","motivo"]:
        if not body.get(c):
            raise HTTPException(400, f"Campo obrigatório ausente: {c}")

    tok_pac = uuid.uuid4().hex
    tok_med = uuid.uuid4().hex
    sala    = uuid.uuid4().hex
    link    = f"https://tele.vidaplus.com.br/sala/{sala}"

    t = Teleconsulta(
        id              = proximo_id(db, "T"),
        paciente_id     = body["paciente_id"],
        medico_id       = body["medico_id"],
        unidade_id      = body["unidade_id"],
        data_hora       = parse_datetime(body["data_hora"]),
        duracao_minutos = body.get("duracao_minutos", 30),
        status          = "agendada",
        motivo          = body["motivo"],
        link_sala       = link,
        token_paciente  = tok_pac,
        token_medico    = tok_med,
        anotacoes       = body.get("anotacoes", ""),
    )
    db.add(t); db.commit(); db.refresh(t)

    db.add(Notificacao(
        id=proximo_id(db, "N"),
        paciente_id=body["paciente_id"],
        tipo="teleconsulta",
        titulo="Teleconsulta agendada",
        mensagem=f"Sua teleconsulta foi agendada para {t.data_hora.strftime('%d/%m/%Y %H:%M')}. "
                 f"Acesse: {link}?token={tok_pac}",
    )); db.commit()

    registrar_log(db, usuario.id, "AGENDAR", "Teleconsulta", t.id, body, request.client.host)
    d = to_dict(t)
    d["acesso_paciente"] = f"{link}?token={tok_pac}"
    d["acesso_medico"]   = f"{link}?token={tok_med}"
    return d


@router.get("")
def listar(page: int = 1, limit: int = 20,
           paciente_id: Optional[str] = None, medico_id: Optional[str] = None,
           status: Optional[str] = None,
           db: Session = Depends(get_db), _=Depends(get_usuario_atual)):
    q = db.query(Teleconsulta)
    if paciente_id: q = q.filter(Teleconsulta.paciente_id == paciente_id)
    if medico_id:   q = q.filter(Teleconsulta.medico_id == medico_id)
    if status:      q = q.filter(Teleconsulta.status == status)
    total = q.count()
    dados = q.order_by(Teleconsulta.data_hora.desc()).offset((page-1)*limit).limit(limit).all()
    return paginated(total, page, dados)


@router.get("/{id}")
def buscar(id: str, db: Session = Depends(get_db), _=Depends(get_usuario_atual)):
    t = db.query(Teleconsulta).filter(Teleconsulta.id == id).first()
    if not t: raise HTTPException(404, f"Teleconsulta {id} não encontrada.")
    return to_dict(t)


@router.patch("/{id}/iniciar")
def iniciar(id: str, request: Request,
            db: Session = Depends(get_db),
            usuario=Depends(requer_perfis("admin","medico"))):
    t = db.query(Teleconsulta).filter(Teleconsulta.id == id).first()
    if not t: raise HTTPException(404, f"Teleconsulta {id} não encontrada.")
    if t.status != "agendada":
        raise HTTPException(400, f"Teleconsulta com status '{t.status}' não pode ser iniciada.")
    t.status = "em_andamento"; db.commit()
    registrar_log(db, usuario.id, "INICIAR", "Teleconsulta", id, {}, request.client.host)
    d = to_dict(t)
    d["acesso_paciente"] = f"{t.link_sala}?token={t.token_paciente}"
    d["acesso_medico"]   = f"{t.link_sala}?token={t.token_medico}"
    return d


@router.patch("/{id}/encerrar")
def encerrar(id: str, body: dict, request: Request,
             db: Session = Depends(get_db),
             usuario=Depends(requer_perfis("admin","medico"))):
    t = db.query(Teleconsulta).filter(Teleconsulta.id == id).first()
    if not t: raise HTTPException(404, f"Teleconsulta {id} não encontrada.")
    if t.status not in ("agendada","em_andamento"):
        raise HTTPException(400, "Teleconsulta já encerrada ou cancelada.")
    t.status       = "encerrada"
    t.encerrada_em = datetime.utcnow()
    t.anotacoes    = body.get("anotacoes", t.anotacoes)
    db.commit()
    registrar_log(db, usuario.id, "ENCERRAR", "Teleconsulta", id, body, request.client.host)
    return to_dict(t)


@router.patch("/{id}/cancelar")
def cancelar(id: str, request: Request,
             db: Session = Depends(get_db),
             usuario=Depends(get_usuario_atual)):
    t = db.query(Teleconsulta).filter(Teleconsulta.id == id).first()
    if not t: raise HTTPException(404, f"Teleconsulta {id} não encontrada.")
    if t.status in ("encerrada","cancelada"):
        raise HTTPException(400, "Teleconsulta já encerrada ou cancelada.")
    t.status = "cancelada"; db.commit()
    registrar_log(db, usuario.id, "CANCELAR", "Teleconsulta", id, {}, request.client.host)
    return {"mensagem": f"Teleconsulta {id} cancelada."}


@router.post("/{id}/prontuario")
def criar_prontuario(id: str, body: dict, request: Request,
                     db: Session = Depends(get_db),
                     usuario=Depends(requer_perfis("admin","medico"))):
    t = db.query(Teleconsulta).filter(Teleconsulta.id == id).first()
    if not t: raise HTTPException(404, f"Teleconsulta {id} não encontrada.")
    pr = Prontuario(
        id          = proximo_id(db, "PR"),
        paciente_id = t.paciente_id,
        medico_id   = t.medico_id,
        anamnese    = body.get("anamnese", "Atendimento por teleconsulta"),
        diagnostico = body.get("diagnostico", "A definir"),
        cid10       = body.get("cid10", "Z00.0"),
        evolucao    = body.get("evolucao", t.anotacoes or "Sem evolução registrada"),
        pressao_arterial = body.get("pressao_arterial", "N/A"),
        temperatura      = body.get("temperatura", "N/A"),
        peso_kg          = body.get("peso_kg", "N/A"),
        altura_cm        = body.get("altura_cm", "N/A"),
    )
    db.add(pr); db.commit(); db.refresh(pr)
    registrar_log(db, usuario.id, "CRIAR_PRONT_TELE", "Prontuario", pr.id, body, request.client.host)
    return to_dict(pr)


@router.post("/{id}/prescricao")
def criar_prescricao(id: str, body: dict, request: Request,
                     db: Session = Depends(get_db),
                     usuario=Depends(requer_perfis("admin","medico"))):
    import hashlib
    t = db.query(Teleconsulta).filter(Teleconsulta.id == id).first()
    if not t: raise HTTPException(404, f"Teleconsulta {id} não encontrada.")
    if not body.get("prontuario_id"):
        raise HTTPException(400, "prontuario_id é obrigatório.")
    from datetime import date, timedelta
    hash_val = hashlib.sha256(f"{id}{t.medico_id}{datetime.utcnow().isoformat()}".encode()).hexdigest()
    rx = Prescricao(
        id            = proximo_id(db, "RX"),
        prontuario_id = body["prontuario_id"],
        medico_id     = t.medico_id,
        paciente_id   = t.paciente_id,
        medicamentos  = body.get("medicamentos", "A definir"),
        posologia     = body.get("posologia", "Conforme orientação médica"),
        via           = body.get("via", "Oral"),
        validade      = date.today() + timedelta(days=30),
        observacoes   = body.get("observacoes", "Prescrição emitida via teleconsulta"),
        hash_validacao= hash_val,
    )
    db.add(rx)
    t.receita_emitida = True
    db.commit(); db.refresh(rx)
    d = to_dict(rx)
    d["url_validacao"] = f"/api/v1/prescricoes/verificar/{hash_val}"
    return d
