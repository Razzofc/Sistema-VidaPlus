import uuid
from datetime import datetime, date
from sqlalchemy import (
    Column, String, Boolean, Date, DateTime,
    Text, Integer, ForeignKey, Enum as SAEnum
)
from sqlalchemy.orm import relationship
from app.config.database import Base


def new_uuid() -> str:
    return str(uuid.uuid4())


# ─── Sequenciadores de ID ─────────────────────────────────────────────────────
class Sequencia(Base):
    __tablename__ = "sequencias"
    prefixo = Column(String(5), primary_key=True)
    ultimo  = Column(Integer, default=0)


def proximo_id(db, prefixo: str) -> str:
    seq = db.query(Sequencia).filter(Sequencia.prefixo == prefixo).with_for_update().first()
    if not seq:
        seq = Sequencia(prefixo=prefixo, ultimo=0)
        db.add(seq)
        db.flush()
    seq.ultimo += 1
    db.flush()
    return f"{prefixo}{str(seq.ultimo).zfill(4)}"


# ─── Unidade Hospitalar ───────────────────────────────────────────────────────
class UnidadeHospitalar(Base):
    __tablename__ = "unidades_hospitalares"

    id       = Column(String(10), primary_key=True)   # U0001
    nome     = Column(String(200), nullable=False)
    tipo     = Column(SAEnum("hospital","clinica","laboratorio","home_care", name="tipo_unidade"), nullable=False)
    endereco = Column(String(300), nullable=False, default="Não informado")
    cnpj     = Column(String(18), unique=True, nullable=False)
    telefone = Column(String(20), nullable=False, default="Não informado")
    ativa    = Column(Boolean, default=True)
    criado_em     = Column(DateTime, default=datetime.utcnow)
    atualizado_em = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    profissionais = relationship("ProfissionalSaude", back_populates="unidade")
    medicos       = relationship("Medico",            back_populates="unidade")
    funcionarios  = relationship("Funcionario",       back_populates="unidade")
    consultas     = relationship("Consulta",          back_populates="unidade")
    leitos        = relationship("Leito",             back_populates="unidade")
    suprimentos   = relationship("Suprimento",        back_populates="unidade")
    internacoes   = relationship("Internacao",        back_populates="unidade")
    teleconsultas = relationship("Teleconsulta",      back_populates="unidade")


# ─── Paciente ─────────────────────────────────────────────────────────────────
class Paciente(Base):
    __tablename__ = "pacientes"

    id              = Column(String(10), primary_key=True)   # P0001
    cpf             = Column(String(14), unique=True, nullable=False)
    nome            = Column(String(200), nullable=False)
    data_nascimento = Column(Date, nullable=False)
    sexo            = Column(SAEnum("M","F","O", name="sexo_enum"), nullable=False)
    email           = Column(String(200), nullable=False)
    telefone        = Column(String(20), nullable=False)
    endereco        = Column(String(300), nullable=False)
    tipo_sanguineo  = Column(SAEnum("A+","A-","B+","B-","AB+","AB-","O+","O-", name="tipo_sang"), nullable=False)
    alergias        = Column(Text, nullable=False, default="Nenhuma")
    plano_saude     = Column(String(100), nullable=False, default="Particular")
    ativo           = Column(Boolean, default=True)
    criado_em       = Column(DateTime, default=datetime.utcnow)
    atualizado_em   = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    consultas     = relationship("Consulta",     back_populates="paciente")
    prontuarios   = relationship("Prontuario",   back_populates="paciente")
    exames        = relationship("Exame",        back_populates="paciente")
    internacoes   = relationship("Internacao",   back_populates="paciente")
    prescricoes   = relationship("Prescricao",   back_populates="paciente")
    notificacoes  = relationship("Notificacao",  back_populates="paciente")
    teleconsultas = relationship("Teleconsulta", back_populates="paciente")


# ─── Médico ───────────────────────────────────────────────────────────────────
class Medico(Base):
    __tablename__ = "medicos"

    id            = Column(String(10), primary_key=True)   # M0001
    cpf           = Column(String(14), unique=True, nullable=False)
    nome          = Column(String(200), nullable=False)
    crm           = Column(String(20), unique=True, nullable=False)
    especialidade = Column(String(100), nullable=False)
    email         = Column(String(200), unique=True, nullable=False)
    telefone      = Column(String(20), nullable=False)
    endereco      = Column(String(300), nullable=False)
    data_admissao = Column(Date, nullable=False)
    unidade_id    = Column(String(10), ForeignKey("unidades_hospitalares.id"), nullable=False)
    ativo         = Column(Boolean, default=True)
    criado_em     = Column(DateTime, default=datetime.utcnow)
    atualizado_em = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    unidade       = relationship("UnidadeHospitalar", back_populates="medicos")
    consultas     = relationship("Consulta",     back_populates="medico")
    prontuarios   = relationship("Prontuario",   back_populates="medico")
    prescricoes   = relationship("Prescricao",   back_populates="medico")
    exames        = relationship("Exame",        back_populates="medico")
    internacoes   = relationship("Internacao",   back_populates="medico", foreign_keys="Internacao.medico_id")
    teleconsultas = relationship("Teleconsulta", back_populates="medico")


# ─── Funcionário ──────────────────────────────────────────────────────────────
class Funcionario(Base):
    __tablename__ = "funcionarios"

    id            = Column(String(10), primary_key=True)   # F0001
    cpf           = Column(String(14), unique=True, nullable=False)
    nome          = Column(String(200), nullable=False)
    cargo         = Column(SAEnum("enfermeiro","tecnico_enfermagem","recepcionista","farmaceutico","fisioterapeuta","administrativo", name="cargo_func"), nullable=False)
    coren         = Column(String(20))
    email         = Column(String(200), unique=True, nullable=False)
    telefone      = Column(String(20), nullable=False)
    endereco      = Column(String(300), nullable=False)
    data_admissao = Column(Date, nullable=False)
    turno         = Column(SAEnum("manha","tarde","noite","integral", name="turno_func"), nullable=False, default="integral")
    unidade_id    = Column(String(10), ForeignKey("unidades_hospitalares.id"), nullable=False)
    ativo         = Column(Boolean, default=True)
    criado_em     = Column(DateTime, default=datetime.utcnow)
    atualizado_em = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    unidade = relationship("UnidadeHospitalar", back_populates="funcionarios")


# ─── Profissional de Saúde (legado — mantido para compatibilidade) ────────────
class ProfissionalSaude(Base):
    __tablename__ = "profissionais_saude"

    id            = Column(String(10), primary_key=True)
    cpf           = Column(String(14), unique=True, nullable=False)
    nome          = Column(String(200), nullable=False)
    crm_coren     = Column(String(30), unique=True, nullable=False)
    especialidade = Column(String(100), nullable=False, default="Geral")
    tipo          = Column(SAEnum("medico","enfermeiro","tecnico","fisioterapeuta", name="tipo_prof"), nullable=False)
    email         = Column(String(200), unique=True, nullable=False)
    telefone      = Column(String(20), nullable=False)
    unidade_id    = Column(String(10), ForeignKey("unidades_hospitalares.id"), nullable=False)
    ativo         = Column(Boolean, default=True)
    criado_em     = Column(DateTime, default=datetime.utcnow)
    atualizado_em = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    unidade = relationship("UnidadeHospitalar", back_populates="profissionais")


# ─── Consulta ─────────────────────────────────────────────────────────────────
class Consulta(Base):
    __tablename__ = "consultas"

    id              = Column(String(10), primary_key=True)   # C0001
    paciente_id     = Column(String(10), ForeignKey("pacientes.id"), nullable=False)
    medico_id       = Column(String(10), ForeignKey("medicos.id"), nullable=False)
    unidade_id      = Column(String(10), ForeignKey("unidades_hospitalares.id"), nullable=False)
    data_hora       = Column(DateTime, nullable=False)
    tipo            = Column(SAEnum("rotina","retorno","urgencia","primeira_consulta", name="tipo_cons"), default="rotina")
    status          = Column(SAEnum("agendada","confirmada","realizada","cancelada","falta", name="status_cons"), default="agendada")
    modalidade      = Column(SAEnum("presencial","teleconsulta","home_care", name="modal_cons"), default="presencial")
    motivo          = Column(String(300), nullable=False, default="Consulta de rotina")
    observacoes     = Column(Text, nullable=False, default="Sem observações")
    url_teleconsulta= Column(String(300), nullable=True, default="")
    sala_token      = Column(String(64), nullable=True, default="")
    criado_em       = Column(DateTime, default=datetime.utcnow)
    atualizado_em   = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    paciente   = relationship("Paciente",         back_populates="consultas")
    medico     = relationship("Medico",           back_populates="consultas")
    unidade    = relationship("UnidadeHospitalar",back_populates="consultas")
    prontuario = relationship("Prontuario",       back_populates="consulta", uselist=False)


# ─── Teleconsulta ─────────────────────────────────────────────────────────────
class Teleconsulta(Base):
    __tablename__ = "teleconsultas"

    id               = Column(String(10), primary_key=True)   # T0001
    paciente_id      = Column(String(10), ForeignKey("pacientes.id"), nullable=False)
    medico_id        = Column(String(10), ForeignKey("medicos.id"), nullable=False)
    unidade_id       = Column(String(10), ForeignKey("unidades_hospitalares.id"), nullable=False)
    data_hora        = Column(DateTime, nullable=False)
    duracao_minutos  = Column(Integer, nullable=False, default=30)
    status           = Column(SAEnum("agendada","em_andamento","encerrada","cancelada", name="status_tele"), default="agendada")
    motivo           = Column(String(300), nullable=False, default="Consulta online")
    link_sala        = Column(String(300), nullable=False, default="")
    token_paciente   = Column(String(64), nullable=False, default="")
    token_medico     = Column(String(64), nullable=False, default="")
    anotacoes        = Column(Text, nullable=False, default="")
    receita_emitida  = Column(Boolean, default=False)
    criado_em        = Column(DateTime, default=datetime.utcnow)
    encerrada_em     = Column(DateTime)

    paciente = relationship("Paciente",         back_populates="teleconsultas")
    medico   = relationship("Medico",           back_populates="teleconsultas")
    unidade  = relationship("UnidadeHospitalar",back_populates="teleconsultas")


# ─── Prontuário ───────────────────────────────────────────────────────────────
class Prontuario(Base):
    __tablename__ = "prontuarios"

    id              = Column(String(10), primary_key=True)   # PR0001
    paciente_id     = Column(String(10), ForeignKey("pacientes.id"), nullable=False)
    medico_id       = Column(String(10), ForeignKey("medicos.id"), nullable=False)
    consulta_id     = Column(String(10), ForeignKey("consultas.id"))
    anamnese        = Column(Text, nullable=False, default="Sem queixas relatadas")
    diagnostico     = Column(Text, nullable=False, default="A definir")
    cid10           = Column(String(10), nullable=False, default="Z00.0")
    evolucao        = Column(Text, nullable=False, default="Paciente em acompanhamento")
    pressao_arterial= Column(String(20), nullable=False, default="N/A")
    temperatura     = Column(String(10), nullable=False, default="N/A")
    peso_kg         = Column(String(10), nullable=False, default="N/A")
    altura_cm       = Column(String(10), nullable=False, default="N/A")
    status          = Column(SAEnum("rascunho","assinado", name="status_pront"), default="rascunho")
    data_registro   = Column(DateTime, default=datetime.utcnow)
    atualizado_em   = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    paciente    = relationship("Paciente", back_populates="prontuarios")
    medico      = relationship("Medico",   back_populates="prontuarios")
    consulta    = relationship("Consulta", back_populates="prontuario")
    prescricoes = relationship("Prescricao", back_populates="prontuario")


# ─── Prescrição ───────────────────────────────────────────────────────────────
class Prescricao(Base):
    __tablename__ = "prescricoes"

    id             = Column(String(10), primary_key=True)   # RX0001
    prontuario_id  = Column(String(10), ForeignKey("prontuarios.id"), nullable=False)
    medico_id      = Column(String(10), ForeignKey("medicos.id"), nullable=False)
    paciente_id    = Column(String(10), ForeignKey("pacientes.id"), nullable=False)
    medicamentos   = Column(Text, nullable=False)
    posologia      = Column(Text, nullable=False, default="Conforme orientação médica")
    via            = Column(String(50), nullable=False, default="Oral")
    validade       = Column(Date, nullable=False)
    observacoes    = Column(Text, nullable=False, default="Nenhuma")
    digital        = Column(Boolean, default=True)
    hash_validacao = Column(String(64), unique=True)
    emitido_em     = Column(DateTime, default=datetime.utcnow)

    prontuario = relationship("Prontuario", back_populates="prescricoes")
    medico     = relationship("Medico",     back_populates="prescricoes")
    paciente   = relationship("Paciente",   back_populates="prescricoes")


# ─── Exame ────────────────────────────────────────────────────────────────────
class Exame(Base):
    __tablename__ = "exames"

    id               = Column(String(10), primary_key=True)   # E0001
    paciente_id      = Column(String(10), ForeignKey("pacientes.id"), nullable=False)
    medico_id        = Column(String(10), ForeignKey("medicos.id"), nullable=False)
    unidade_id       = Column(String(10), ForeignKey("unidades_hospitalares.id"), nullable=False)
    tipo_exame       = Column(String(200), nullable=False)
    codigo_tuss      = Column(String(20), nullable=False, default="00000000")
    urgencia         = Column(SAEnum("eletivo","urgente","emergencia", name="urgencia_ex"), default="eletivo")
    status           = Column(SAEnum("solicitado","agendado","realizado","disponivel", name="status_ex"), default="solicitado")
    resultado        = Column(Text, nullable=False, default="Aguardando realização")
    url_laudo        = Column(String(300), nullable=False, default="")
    data_solicitacao = Column(DateTime, default=datetime.utcnow)
    data_realizacao  = Column(DateTime)

    paciente = relationship("Paciente", back_populates="exames")
    medico   = relationship("Medico",   back_populates="exames")
    unidade  = relationship("UnidadeHospitalar")


# ─── Leito ────────────────────────────────────────────────────────────────────
class Leito(Base):
    __tablename__ = "leitos"

    id         = Column(String(10), primary_key=True)   # L0001
    unidade_id = Column(String(10), ForeignKey("unidades_hospitalares.id"), nullable=False)
    numero     = Column(String(10), nullable=False)
    tipo       = Column(SAEnum("enfermaria","apartamento","uti","obs", name="tipo_leito"), default="enfermaria")
    ala        = Column(String(50), nullable=False, default="A")
    status     = Column(SAEnum("livre","ocupado","manutencao","reservado", name="status_leito"), default="livre")
    uti        = Column(Boolean, default=False)

    unidade    = relationship("UnidadeHospitalar", back_populates="leitos")
    internacoes= relationship("Internacao", back_populates="leito")


# ─── Internação ───────────────────────────────────────────────────────────────
class Internacao(Base):
    __tablename__ = "internacoes"

    id          = Column(String(10), primary_key=True)   # I0001
    paciente_id = Column(String(10), ForeignKey("pacientes.id"), nullable=False)
    unidade_id  = Column(String(10), ForeignKey("unidades_hospitalares.id"), nullable=False)
    leito_id    = Column(String(10), ForeignKey("leitos.id"), nullable=False)
    medico_id   = Column(String(10), ForeignKey("medicos.id"), nullable=False)
    entrada     = Column(DateTime, default=datetime.utcnow)
    saida       = Column(DateTime)
    motivo      = Column(Text, nullable=False)
    diagnostico = Column(Text, nullable=False, default="A definir")
    status      = Column(SAEnum("ativo","alta","transferido","obito", name="status_int"), default="ativo")
    observacoes = Column(Text, nullable=False, default="Sem observações")
    criado_em   = Column(DateTime, default=datetime.utcnow)

    paciente = relationship("Paciente",         back_populates="internacoes")
    unidade  = relationship("UnidadeHospitalar",back_populates="internacoes")
    leito    = relationship("Leito",            back_populates="internacoes")
    medico   = relationship("Medico",           back_populates="internacoes", foreign_keys=[medico_id])


# ─── Suprimento ───────────────────────────────────────────────────────────────
class Suprimento(Base):
    __tablename__ = "suprimentos"

    id                 = Column(String(10), primary_key=True)   # S0001
    unidade_id         = Column(String(10), ForeignKey("unidades_hospitalares.id"), nullable=False)
    nome               = Column(String(200), nullable=False)
    categoria          = Column(SAEnum("medicamento","epi","material","equipamento", name="cat_sup"), nullable=False)
    codigo             = Column(String(30), nullable=False, default="SEM-COD")
    fabricante         = Column(String(100), nullable=False, default="Não informado")
    quantidade_estoque = Column(Integer, default=0)
    estoque_minimo     = Column(Integer, default=10)
    unidade_medida     = Column(String(20), nullable=False, default="un")
    localizacao        = Column(String(100), nullable=False, default="Almoxarifado")
    atualizado_em      = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    unidade = relationship("UnidadeHospitalar", back_populates="suprimentos")


# ─── Usuário ──────────────────────────────────────────────────────────────────
class Usuario(Base):
    __tablename__ = "usuarios"

    id            = Column(String(10), primary_key=True)   # US0001
    email         = Column(String(200), unique=True, nullable=False)
    senha_hash    = Column(String(200), nullable=False)
    perfil        = Column(SAEnum("admin","medico","enfermeiro","recepcao","paciente", name="perfil_usr"), nullable=False)
    entidade_id   = Column(String(10))
    tipo_entidade = Column(SAEnum("paciente","medico","funcionario","admin", name="tipo_ent"))
    ativo         = Column(Boolean, default=True)
    ultimo_acesso = Column(DateTime)
    criado_em     = Column(DateTime, default=datetime.utcnow)

    logs = relationship("LogAuditoria", back_populates="usuario")


# ─── Log de Auditoria ─────────────────────────────────────────────────────────
class LogAuditoria(Base):
    __tablename__ = "logs_auditoria"

    id               = Column(String(10), primary_key=True)
    usuario_id       = Column(String(10), ForeignKey("usuarios.id"))
    acao             = Column(String(100), nullable=False)
    entidade         = Column(String(100), nullable=False)
    entidade_id      = Column(String(10))
    dados_anteriores = Column(Text)
    dados_novos      = Column(Text)
    ip_origem        = Column(String(45))
    ocorrido_em      = Column(DateTime, default=datetime.utcnow)

    usuario = relationship("Usuario", back_populates="logs")


# ─── Notificação ──────────────────────────────────────────────────────────────
class Notificacao(Base):
    __tablename__ = "notificacoes"

    id          = Column(String(10), primary_key=True)
    paciente_id = Column(String(10), ForeignKey("pacientes.id"), nullable=False)
    tipo        = Column(SAEnum("consulta","exame","prescricao","alerta","teleconsulta", name="tipo_notif"), default="consulta")
    titulo      = Column(String(200), nullable=False)
    mensagem    = Column(Text, nullable=False)
    lida        = Column(Boolean, default=False)
    enviada_em  = Column(DateTime, default=datetime.utcnow)

    paciente = relationship("Paciente", back_populates="notificacoes")
