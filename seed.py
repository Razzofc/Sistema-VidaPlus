"""
Seed — popula o banco com dados completos de teste.
Execute com:  python seed.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from datetime import date, datetime
from app.config.database import engine, SessionLocal, Base
from app.config.security import hash_senha
import app.models.models as M
from app.models.models import (
    Sequencia, UnidadeHospitalar, Paciente, Medico, Funcionario,
    Leito, Suprimento, Usuario, Teleconsulta,
)

Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)
db = SessionLocal()


def seq(prefixo, n):
    """Gera IDs sequenciais: P0001, M0002, etc."""
    obj = db.query(Sequencia).filter(Sequencia.prefixo == prefixo).first()
    if not obj:
        obj = Sequencia(prefixo=prefixo, ultimo=0)
        db.add(obj)
    obj.ultimo = n
    db.flush()
    return f"{prefixo}{str(n).zfill(4)}"


# ─── Unidades ─────────────────────────────────────────────────────────────────
u1 = UnidadeHospitalar(
    id=seq("U", 1), nome="Hospital Central VidaPlus", tipo="hospital",
    cnpj="11.222.333/0001-44", endereco="Av. Paulista, 1000 — São Paulo/SP",
    telefone="(11) 3000-1000")
u2 = UnidadeHospitalar(
    id=seq("U", 2), nome="Clínica Norte VidaPlus", tipo="clinica",
    cnpj="11.222.333/0002-25", endereco="Rua das Flores, 200 — Guarulhos/SP",
    telefone="(11) 3000-2000")
u3 = UnidadeHospitalar(
    id=seq("U", 3), nome="Lab VidaPlus Diagnósticos", tipo="laboratorio",
    cnpj="11.222.333/0003-06", endereco="Rua da Saúde, 50 — São Paulo/SP",
    telefone="(11) 3000-3000")
db.add_all([u1, u2, u3]); db.commit()
print("✅ Unidades: U0001, U0002, U0003")

# ─── Médicos ──────────────────────────────────────────────────────────────────
medicos_data = [
    ("M", 1, "111.111.111-01", "Dr. Lucas Ferreira",    "CRM-SP-54321", "Cardiologia",         "lucas@vidaplus.com",    "(11) 99001-0001", "Rua A, 10 — SP", date(2015,3,1),  u1.id),
    ("M", 2, "111.111.111-02", "Dra. Ana Lima",          "CRM-SP-54322", "Clínica Geral",       "ana@vidaplus.com",      "(11) 99001-0002", "Rua B, 20 — SP", date(2018,6,15), u1.id),
    ("M", 3, "111.111.111-03", "Dr. Paulo Souza",        "CRM-SP-54323", "Ortopedia",           "paulo@vidaplus.com",    "(11) 99001-0003", "Rua C, 30 — SP", date(2012,1,10), u1.id),
    ("M", 4, "111.111.111-04", "Dra. Camila Rocha",      "CRM-SP-54324", "Pediatria",           "camila@vidaplus.com",   "(11) 99001-0004", "Rua D, 40 — SP", date(2020,8,1),  u2.id),
    ("M", 5, "111.111.111-05", "Dr. Marcus Lima",        "CRM-SP-54325", "Neurologia",          "marcus@vidaplus.com",   "(11) 99001-0005", "Rua E, 50 — SP", date(2010,5,20), u1.id),
    ("M", 6, "111.111.111-06", "Dra. Juliana Alves",     "CRM-SP-54326", "Dermatologia",        "juliana@vidaplus.com",  "(11) 99001-0006", "Rua F, 60 — SP", date(2017,4,3),  u2.id),
]
medicos = []
for pre, n, cpf, nome, crm, esp, email, tel, end, adm, uid in medicos_data:
    m = Medico(id=seq(pre, n), cpf=cpf, nome=nome, crm=crm, especialidade=esp,
               email=email, telefone=tel, endereco=end, data_admissao=adm, unidade_id=uid)
    db.add(m); medicos.append(m)
db.commit()
ids_m = [m.id for m in medicos]
print(f"✅ Médicos: {', '.join(ids_m)}")

# ─── Funcionários ─────────────────────────────────────────────────────────────
funcs_data = [
    ("F", 1, "222.222.222-01", "Enf. Rita Souza",       "enfermeiro",       "COREN-SP-9001", "rita@vidaplus.com",      "(11) 99002-0001", "Rua G, 10 — SP", date(2016,2,1),  "integral", u1.id),
    ("F", 2, "222.222.222-02", "Tec. Bruno Santos",      "tecnico_enfermagem","COREN-SP-9002", "bruno@vidaplus.com",     "(11) 99002-0002", "Rua H, 20 — SP", date(2019,7,10), "manha",    u1.id),
    ("F", 3, "222.222.222-03", "Rec. Clara Mendes",      "recepcionista",    None,            "clara@vidaplus.com",     "(11) 99002-0003", "Rua I, 30 — SP", date(2021,1,5),  "manha",    u1.id),
    ("F", 4, "222.222.222-04", "Farm. Diego Costa",      "farmaceutico",     None,            "diego@vidaplus.com",     "(11) 99002-0004", "Rua J, 40 — SP", date(2018,9,15), "tarde",    u1.id),
    ("F", 5, "222.222.222-05", "Fisio. Larissa Pinto",   "fisioterapeuta",   None,            "larissa@vidaplus.com",   "(11) 99002-0005", "Rua K, 50 — SP", date(2020,3,20), "integral", u2.id),
    ("F", 6, "222.222.222-06", "Adm. Fernando Nunes",    "administrativo",   None,            "fernando@vidaplus.com",  "(11) 99002-0006", "Rua L, 60 — SP", date(2014,11,1), "integral", u1.id),
]
funcionarios = []
for pre, n, cpf, nome, cargo, coren, email, tel, end, adm, turno, uid in funcs_data:
    f = Funcionario(id=seq(pre, n), cpf=cpf, nome=nome, cargo=cargo, coren=coren,
                    email=email, telefone=tel, endereco=end, data_admissao=adm,
                    turno=turno, unidade_id=uid)
    db.add(f); funcionarios.append(f)
db.commit()
ids_f = [f.id for f in funcionarios]
print(f"✅ Funcionários: {', '.join(ids_f)}")

# ─── Pacientes ────────────────────────────────────────────────────────────────
pacs_data = [
    ("P", 1,  "345.678.901-01", "João Carlos Silva",       date(1979,3,15),  "M", "joao@email.com",    "(11) 98000-0001", "Rua M, 1 — SP",   "A+",  "Penicilina",        "Unimed"),
    ("P", 2,  "345.678.901-02", "Maria Fernanda Oliveira", date(1992,7,22),  "F", "maria@email.com",   "(11) 98000-0002", "Rua N, 2 — SP",   "O+",  "Nenhuma",           "Amil"),
    ("P", 3,  "345.678.901-03", "Carlos Roberto Mendes",   date(1964,11,8),  "M", "carlos@email.com",  "(11) 98000-0003", "Rua O, 3 — SP",   "B-",  "Dipirona",          "SulAmérica"),
    ("P", 4,  "345.678.901-04", "Ana Paula Costa",         date(1988,5,30),  "F", "ana.p@email.com",   "(11) 98000-0004", "Rua P, 4 — SP",   "AB+", "Nenhuma",           "Particular"),
    ("P", 5,  "345.678.901-05", "Pedro Henrique Alves",    date(1975,9,14),  "M", "pedro@email.com",   "(11) 98000-0005", "Rua Q, 5 — SP",   "O-",  "Aspirina",          "Bradesco Saúde"),
    ("P", 6,  "345.678.901-06", "Luísa Ferreira Lima",     date(2001,2,28),  "F", "luisa@email.com",   "(11) 98000-0006", "Rua R, 6 — SP",   "A-",  "Nenhuma",           "Particular"),
    ("P", 7,  "345.678.901-07", "Roberto Carlos Santos",   date(1955,12,3),  "M", "roberto@email.com", "(11) 98000-0007", "Rua S, 7 — SP",   "B+",  "Látex",             "Unimed"),
    ("P", 8,  "345.678.901-08", "Fernanda Gomes Dias",     date(1997,4,19),  "F", "ferna@email.com",   "(11) 98000-0008", "Rua T, 8 — SP",   "AB-", "Nenhuma",           "Amil"),
    ("P", 9,  "345.678.901-09", "Gustavo Henrique Neves",  date(1983,8,7),   "M", "gustavo@email.com", "(11) 98000-0009", "Rua U, 9 — SP",   "O+",  "Sulfa",             "Particular"),
    ("P", 10, "345.678.901-10", "Beatriz Souza Carvalho",  date(2010,1,25),  "F", "beatriz@email.com", "(11) 98000-0010", "Rua V, 10 — SP",  "A+",  "Nenhuma",           "SulAmérica"),
]
pacientes = []
for pre, n, cpf, nome, nasc, sexo, email, tel, end, sang, alergia, plano in pacs_data:
    p = Paciente(id=seq(pre, n), cpf=cpf, nome=nome, data_nascimento=nasc,
                 sexo=sexo, email=email, telefone=tel, endereco=end,
                 tipo_sanguineo=sang, alergias=alergia, plano_saude=plano)
    db.add(p); pacientes.append(p)
db.commit()
ids_p = [p.id for p in pacientes]
print(f"✅ Pacientes: {', '.join(ids_p)}")

# ─── Leitos ───────────────────────────────────────────────────────────────────
leitos = []
for i in range(1, 11):
    st = "ocupado" if i <= 6 else "livre"
    l = Leito(id=seq("L", i), unidade_id=u1.id, numero=f"A-{200+i}",
              tipo="enfermaria", ala="A", status=st)
    db.add(l); leitos.append(l)
for i in range(11, 15):
    st = "ocupado" if i <= 13 else "livre"
    l = Leito(id=seq("L", i), unidade_id=u1.id, numero=f"B-{100+i-10}",
              tipo="uti", ala="B", status=st, uti=True)
    db.add(l); leitos.append(l)
db.commit()
ids_l = [l.id for l in leitos]
print(f"✅ Leitos: {ids_l[0]} … {ids_l[-1]}")

# ─── Suprimentos ──────────────────────────────────────────────────────────────
sups_data = [
    ("S", 1,  "Soro Fisiológico 500ml",   "medicamento", "SF500",   "Baxter",     42,   100, "un",  "Farmácia A"),
    ("S", 2,  "Luvas Descartáveis P",      "epi",         "LVP",     "Supermax",   380,  200, "cx",  "Almoxarifado"),
    ("S", 3,  "Seringa 10ml",              "material",    "SER10",   "BD",         1200, 500, "un",  "Almoxarifado"),
    ("S", 4,  "Paracetamol 750mg",         "medicamento", "PCT750",  "EMS",        68,   150, "cx",  "Farmácia A"),
    ("S", 5,  "Álcool 70% 1L",             "material",    "ALC70",   "Rioquímica", 95,   50,  "un",  "Almoxarifado"),
    ("S", 6,  "Máscara Cirúrgica",         "epi",         "MASC",    "Descarpack", 500,  300, "cx",  "Almoxarifado"),
    ("S", 7,  "Omeprazol 20mg",            "medicamento", "OME20",   "Medley",     120,  80,  "cx",  "Farmácia A"),
    ("S", 8,  "Glicosímetro Accu-Chek",    "equipamento", "GLICO",   "Roche",      8,    3,   "un",  "Enfermaria"),
    ("S", 9,  "Cateter Nasal O2",          "material",    "CATNAS",  "Multifarma", 200,  100, "un",  "UTI B"),
    ("S", 10, "Dipirona 500mg/ml Inj.",    "medicamento", "DIP500",  "Cristália",  30,   60,  "amp", "Farmácia A"),
]
suprimentos = []
for pre, n, nome, cat, cod, fab, qtd, min_, um, loc in sups_data:
    s = Suprimento(id=seq(pre, n), unidade_id=u1.id, nome=nome, categoria=cat,
                   codigo=cod, fabricante=fab, quantidade_estoque=qtd,
                   estoque_minimo=min_, unidade_medida=um, localizacao=loc)
    db.add(s); suprimentos.append(s)
db.commit()
ids_s = [s.id for s in suprimentos]
print(f"✅ Suprimentos: {', '.join(ids_s)}")

# ─── Teleconsulta de exemplo ──────────────────────────────────────────────────
import uuid
tele = Teleconsulta(
    id=seq("T", 1),
    paciente_id=pacientes[0].id,
    medico_id=medicos[0].id,
    unidade_id=u1.id,
    data_hora=datetime(2026, 7, 1, 9, 0),
    duracao_minutos=30,
    status="agendada",
    motivo="Retorno cardiologia",
    link_sala=f"https://tele.vidaplus.com.br/sala/{uuid.uuid4().hex}",
    token_paciente=uuid.uuid4().hex,
    token_medico=uuid.uuid4().hex,
    anotacoes="",
)
db.add(tele); db.commit()
print(f"✅ Teleconsulta: {tele.id}")

# ─── Usuários ─────────────────────────────────────────────────────────────────
usuarios = [
    ("US",1,  "admin@vidaplus.com",   "Admin@123",    "admin",     None,            "admin"),
    ("US",2,  "lucas@vidaplus.com",   "Medico@123",   "medico",    medicos[0].id,   "medico"),
    ("US",3,  "ana@vidaplus.com",     "Medico@123",   "medico",    medicos[1].id,   "medico"),
    ("US",4,  "paulo@vidaplus.com",   "Medico@123",   "medico",    medicos[2].id,   "medico"),
    ("US",5,  "rita@vidaplus.com",    "Enfer@123",    "enfermeiro",funcionarios[0].id,"funcionario"),
    ("US",6,  "clara@vidaplus.com",   "Recep@123",    "recepcao",  funcionarios[2].id,"funcionario"),
    ("US",7,  "joao@email.com",       "Paciente@123", "paciente",  pacientes[0].id, "paciente"),
    ("US",8,  "maria@email.com",      "Paciente@123", "paciente",  pacientes[1].id, "paciente"),
    ("US",9,  "carlos@email.com",     "Paciente@123", "paciente",  pacientes[2].id, "paciente"),
    ("US",10, "ana.p@email.com",      "Paciente@123", "paciente",  pacientes[3].id, "paciente"),
]
for pre, n, email, senha, perfil, ent_id, tipo_ent in usuarios:
    u = Usuario(id=seq(pre, n), email=email, senha_hash=hash_senha(senha),
                perfil=perfil, entidade_id=ent_id, tipo_entidade=tipo_ent)
    db.add(u)
db.commit()
print("✅ Usuários: US0001 … US0010")

db.close()
print("""
🎉 Seed concluído!

┌─────────────────────────────────────────────────────────┐
│                   CREDENCIAIS DE TESTE                  │
├──────────────────────────────┬──────────────────────────┤
│ Usuário                      │ Senha                    │
├──────────────────────────────┼──────────────────────────┤
│ admin@vidaplus.com           │ Admin@123                │
│ lucas@vidaplus.com (médico)  │ Medico@123               │
│ ana@vidaplus.com   (médico)  │ Medico@123               │
│ rita@vidaplus.com  (enf.)    │ Enfer@123                │
│ clara@vidaplus.com (recep.)  │ Recep@123                │
│ joao@email.com    (paciente) │ Paciente@123             │
├──────────────────────────────┴──────────────────────────┤
│  IDs gerados:                                           │
│  Unidades:    U0001 — U0003                             │
│  Médicos:     M0001 — M0006                             │
│  Funcionários:F0001 — F0006                             │
│  Pacientes:   P0001 — P0010                             │
│  Leitos:      L0001 — L0014                             │
│  Suprimentos: S0001 — S0010                             │
│  Teleconsulta:T0001                                     │
│  Usuários:    US0001 — US0010                           │
└─────────────────────────────────────────────────────────┘
""")
