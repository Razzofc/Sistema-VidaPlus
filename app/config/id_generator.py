"""
Gerador de IDs customizados no formato: PREFIXO + número com zeros.
Exemplos: P0001, M0001, F0001, C0001, PR0001, RX0001
"""
from sqlalchemy.orm import Session

PREFIXOS = {
    "paciente":          ("P",   "pacientes"),
    "medico":            ("M",   "medicos"),
    "funcionario":       ("F",   "funcionarios"),
    "unidade":           ("U",   "unidades_hospitalares"),
    "consulta":          ("C",   "consultas"),
    "prontuario":        ("PR",  "prontuarios"),
    "prescricao":        ("RX",  "prescricoes"),
    "exame":             ("EX",  "exames"),
    "leito":             ("L",   "leitos"),
    "internacao":        ("IN",  "internacoes"),
    "suprimento":        ("S",   "suprimentos"),
    "usuario":           ("US",  "usuarios"),
    "log":               ("LA",  "logs_auditoria"),
    "notificacao":       ("NO",  "notificacoes"),
}


def gerar_id(db: Session, tipo: str) -> str:
    prefixo, tabela = PREFIXOS[tipo]
    from sqlalchemy import text
    resultado = db.execute(text(f"SELECT COUNT(*) FROM {tabela}")).scalar()
    numero = (resultado or 0) + 1
    return f"{prefixo}{str(numero).zfill(4)}"
