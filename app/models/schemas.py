from pydantic import BaseModel
from typing import Optional
from datetime import datetime, date
from enum import Enum


# ─── Enums ────────────────────────────────────────────────────────────────────
class TipoUnidade(str, Enum):
    hospital="hospital"; clinica="clinica"; laboratorio="laboratorio"; home_care="home_care"

class SexoEnum(str, Enum):
    M="M"; F="F"; O="O"

class TipoSanguineo(str, Enum):
    ap="A+"; am="A-"; bp="B+"; bm="B-"; abp="AB+"; abm="AB-"; op="O+"; om="O-"

class TurnoEnum(str, Enum):
    manha="manha"; tarde="tarde"; noite="noite"; integral="integral"

class CargoFunc(str, Enum):
    enfermeiro="enfermeiro"; tecnico_enfermagem="tecnico_enfermagem"
    recepcao="recepcao"; fisioterapeuta="fisioterapeuta"
    farmaceutico="farmaceutico"; administrativo="administrativo"

class PerfilUsuario(str, Enum):
    admin="admin"; medico="medico"; enfermeiro="enfermeiro"
    recepcao="recepcao"; paciente="paciente"

class StatusConsulta(str, Enum):
    agendada="agendada"; confirmada="confirmada"; realizada="realizada"
    cancelada="cancelada"; falta="falta"

class ModalidadeConsulta(str, Enum):
    presencial="presencial"; teleconsulta="teleconsulta"; home_care="home_care"

class TipoConsulta(str, Enum):
    rotina="rotina"; retorno="retorno"; urgencia="urgencia"; primeira_consulta="primeira_consulta"

class StatusInternacao(str, Enum):
    ativo="ativo"; alta="alta"; transferido="transferido"; obito="obito"

class UrgenciaExame(str, Enum):
    eletivo="eletivo"; urgente="urgente"; emergencia="emergencia"

class OperacaoEstoque(str, Enum):
    entrada="entrada"; saida="saida"

class StatusTele(str, Enum):
    aguardando="aguardando"; em_andamento="em_andamento"
    encerrada="encerrada"; cancelada="cancelada"


# ─── Auth ─────────────────────────────────────────────────────────────────────
class LoginRequest(BaseModel):
    email: str
    senha: str

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    perfil: str
    token_type: str = "bearer"

class RefreshRequest(BaseModel):
    refresh_token: str


# ─── Paciente ─────────────────────────────────────────────────────────────────
class PacienteCreate(BaseModel):
    cpf: str
    nome: str
    data_nascimento: date
    sexo: SexoEnum
    email: str
    telefone: str
    endereco: str
    tipo_sanguineo: TipoSanguineo
    alergias: str = "Nenhuma"
    convenio: str = "Particular"
    numero_convenio: str = "N/A"

class PacienteUpdate(BaseModel):
    nome: Optional[str] = None
    email: Optional[str] = None
    telefone: Optional[str] = None
    endereco: Optional[str] = None
    tipo_sanguineo: Optional[TipoSanguineo] = None
    alergias: Optional[str] = None
    convenio: Optional[str] = None
    numero_convenio: Optional[str] = None


# ─── Médico ───────────────────────────────────────────────────────────────────
class MedicoCreate(BaseModel):
    cpf: str
    nome: str
    crm: str
    especialidade: str
    email: str
    telefone: str
    endereco: str
    data_admissao: date
    turno: TurnoEnum
    unidade_id: str

class MedicoUpdate(BaseModel):
    especialidade: Optional[str] = None
    email: Optional[str] = None
    telefone: Optional[str] = None
    endereco: Optional[str] = None
    turno: Optional[TurnoEnum] = None
    unidade_id: Optional[str] = None


# ─── Funcionário ──────────────────────────────────────────────────────────────
class FuncionarioCreate(BaseModel):
    cpf: str
    nome: str
    cargo: CargoFunc
    coren: Optional[str] = None
    email: str
    telefone: str
    endereco: str
    data_admissao: date
    turno: TurnoEnum
    salario: str
    unidade_id: str

class FuncionarioUpdate(BaseModel):
    cargo: Optional[CargoFunc] = None
    email: Optional[str] = None
    telefone: Optional[str] = None
    endereco: Optional[str] = None
    turno: Optional[TurnoEnum] = None
    salario: Optional[str] = None
    unidade_id: Optional[str] = None


# ─── Consulta ─────────────────────────────────────────────────────────────────
class ConsultaCreate(BaseModel):
    paciente_id: str
    medico_id: str
    unidade_id: str
    data_hora: datetime
    tipo: TipoConsulta = TipoConsulta.rotina
    modalidade: ModalidadeConsulta = ModalidadeConsulta.presencial
    duracao_minutos: int = 30
    observacoes: str = "Sem observações"

class ConsultaStatusUpdate(BaseModel):
    status: StatusConsulta


# ─── Prontuário ───────────────────────────────────────────────────────────────
class ProntuarioCreate(BaseModel):
    paciente_id: str
    medico_id: str
    consulta_id: Optional[str] = None
    anamnese: str
    diagnostico: str
    cid10: str
    evolucao: str
    pressao_arterial: str = "N/A"
    frequencia_cardiaca: str = "N/A"
    temperatura: str = "N/A"
    peso_kg: str = "N/A"
    altura_cm: str = "N/A"

class ProntuarioUpdate(BaseModel):
    anamnese: Optional[str] = None
    diagnostico: Optional[str] = None
    cid10: Optional[str] = None
    evolucao: Optional[str] = None
    pressao_arterial: Optional[str] = None
    frequencia_cardiaca: Optional[str] = None
    temperatura: Optional[str] = None
    peso_kg: Optional[str] = None
    altura_cm: Optional[str] = None
    status: Optional[str] = None


# ─── Prescrição ───────────────────────────────────────────────────────────────
class PrescricaoCreate(BaseModel):
    prontuario_id: str
    medico_id: str
    paciente_id: str
    medicamentos: str
    posologia: str
    via_administracao: str = "oral"
    duracao_dias: int = 7
    validade: date


# ─── Exame ────────────────────────────────────────────────────────────────────
class ExameCreate(BaseModel):
    paciente_id: str
    medico_id: str
    unidade_id: str
    tipo_exame: str
    codigo_tuss: str
    urgencia: UrgenciaExame = UrgenciaExame.eletivo
    laboratorio: str = "Lab VidaPlus"

class ExameResultado(BaseModel):
    resultado: str
    url_laudo: str


# ─── Internação ───────────────────────────────────────────────────────────────
class InternacaoCreate(BaseModel):
    paciente_id: str
    unidade_id: str
    leito_id: str
    medico_id: str
    motivo: str
    cid10: str = "Z00.0"
    plano_terapeutico: str = "A definir pelo médico responsável"
    observacoes: str = "Sem observações adicionais"


# ─── Suprimento ───────────────────────────────────────────────────────────────
class SuprimentoCreate(BaseModel):
    unidade_id: str
    nome: str
    categoria: str
    codigo: str
    fabricante: str
    lote: str
    validade_lote: date
    quantidade_estoque: int
    estoque_minimo: int
    unidade_medida: str = "un"

class EstoqueUpdate(BaseModel):
    quantidade: int
    operacao: OperacaoEstoque


# ─── Telemedicina ─────────────────────────────────────────────────────────────
class TeleIniciar(BaseModel):
    consulta_id: str

class TeleEncerrar(BaseModel):
    duracao_real_minutos: int
    observacoes: str = "Sessão encerrada normalmente"
    link_gravacao: str = "N/A"


# ─── Aliases para compatibilidade ─────────────────────────────────────────────
class MeResponse(BaseModel):
    id: str
    email: str
    perfil: str
    ativo: bool
