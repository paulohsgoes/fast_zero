from datetime import date, datetime
from enum import Enum

from sqlalchemy import Date, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, registry, relationship

table_registry = registry()


class TodoState(str, Enum):
    draft = 'draft'
    todo = 'todo'
    doing = 'doing'
    done = 'done'
    trash = 'trash'


class ProcessosStatus(str, Enum):
    aguardando_distribuicao = 'Aguardando distribuição'
    aguardando_relato = 'Aguardando relato'
    em_diligencia = 'Em diligência'
    votado = 'Votado'
    aguardando_votacao = 'Aguardando votação'
    outros = 'Outros'
    extinto = 'Extinto'
    aguardando_relato_plenario = 'Aguardando relato Plenário CEP-CAU/RJ'
    aguardando_diligencia = 'Aguardando diligência'
    devolvido_gerfis = 'Devolvido à GERFIS'
    regularizado_antes_distribuicao = 'Regularizado antes da distribuição'


class ProcessosOrigem(str, Enum):
    gerfis = 'GERFIS'
    gertec = 'GERTEC'


class ProcessosAssunto(str, Enum):
    consulta = 'Consulta'
    ai_revelia = 'AI à revelia'
    ai_com_defesa = 'AI com defesa'
    contestacao_cat = 'Contestação de exigência em CAT'
    sugestao_processo_etico = 'Sugestão de processo ético de ofício'
    rda = 'RDA'
    sui_generis = 'Sui Generis'


class ProcessosInfracao(str, Enum):
    ausencia_rrt = 'Ausência de RRT'
    exercicio_ilegal = 'Exercício Ilegal'
    ausencia_registro_pj_cau = 'Ausência de registro de PJ no CAU'
    ausencia_registro_pj_cau_crea = 'Ausência de registro de PJ no CAU e no CREA'
    ausencia_rt_empresa = 'Ausência de responsável técnico pela empresa'
    ausencia_rt_atividade = 'Ausência de responsável técnico pela atividade'
    uso_indevido_designacao = 'Uso indevido da designação arquitetura e/ou urbanismo'
    obstrucao_fiscalizacao = 'Obstrução de fiscalização'
    sonegacao_informacoes = 'Sonegação de informações'
    descumprimento_piso = 'Descumprimento de piso salarial'
    ausencia_rt_atividade_r198 = 'Ausência de responsável técnico para atividade R198'
    exercicio_ilegal_pj_r198 = 'Exercício ilegal da profissão PJ R198'
    exercicio_ilegal_pf_r198 = 'Exercício ilegal da profissão PF R198'
    ausencia_irregular_placa = 'Ausência ou Utilização Irregular de Placa'
    reserva_tecnica = 'Reserva Técnica'
    exercicio_irregular_profissao = 'Exercício irregular da profissão'
    publicidade_desacordo = 'Publicidade em desacordo com o registro da atividade'
    omissao_rt_publicacao = 'Omissão de responsável técnico em publicação'
    rrt_desacordo = 'RRT registrado em desacordo'
    nao_se_aplica = 'Não se aplica'


class ProcessosResolucao(str, Enum):
    r22 = '22'
    r198 = '198'


class ProcessosRelator(str, Enum):
    saad = 'Saad'
    teresa = 'Teresa'
    jam = 'Jam'
    alexia = 'Alexia'
    junia = 'Júnia'
    marllon = 'Marllon'
    renata = 'Renata'
    millena = 'Millena'
    vivianne = 'Vivianne'
    rogerio_caderman = 'Rogério Caderman'
    sofia_eder = 'Sofia Eder'
    paulo_tadeu = 'Paulo Tadeu'
    tayane_nogueira = 'Tayane Nogueira'
    gabriella_facciolli = 'Gabriella Facciolli'
    katia_farah = 'Katia Farah'
    sandra_sayao = 'Sandra Sayão'


@table_registry.mapped_as_dataclass
class User:
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(init=False, primary_key=True)
    username: Mapped[str] = mapped_column(unique=True)
    password: Mapped[str]
    email: Mapped[str] = mapped_column(unique=True)
    created_at: Mapped[datetime] = mapped_column(
        init=False, server_default=func.now()
    )

    todos: Mapped[list['Todo']] = relationship(
        init=False, cascade='all, delete-orphan', lazy='selectin'
    )
    processos: Mapped[list['Processos']] = relationship(
        init=False, cascade='all, delete-orphan', lazy='selectin'
    )


@table_registry.mapped_as_dataclass
class Todo:
    __tablename__ = 'todos'

    id: Mapped[int] = mapped_column(init=False, primary_key=True)
    title: Mapped[str]
    description: Mapped[str]
    state: Mapped[TodoState]

    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'))

    user: Mapped[User] = relationship(init=False, back_populates='todos')


@table_registry.mapped_as_dataclass
class Processos:
    __tablename__ = 'processos'

    id: Mapped[int] = mapped_column(init=False, primary_key=True)
    processo: Mapped[str] = mapped_column(String, index=True)
    inicio: Mapped[date | None] = mapped_column(Date, nullable=True, default=None)
    encaminhamento: Mapped[date | None] = mapped_column(Date, nullable=True, default=None)
    status: Mapped[str] = mapped_column(String, default=ProcessosStatus.aguardando_distribuicao.value)
    origem: Mapped[str] = mapped_column(String, default=ProcessosOrigem.gerfis.value)
    assunto: Mapped[str] = mapped_column(String, default=ProcessosAssunto.ai_revelia.value)
    infracao: Mapped[str] = mapped_column(String, default=ProcessosInfracao.nao_se_aplica.value)
    resolucao: Mapped[str] = mapped_column(String, default=ProcessosResolucao.r22.value)
    interessado: Mapped[str] = mapped_column(String, default='')
    local: Mapped[str] = mapped_column(String, default='')
    relator: Mapped[str | None] = mapped_column(String, nullable=True, default=None)
    designacao: Mapped[date | None] = mapped_column(Date, nullable=True, default=None)
    decisao: Mapped[str | None] = mapped_column(String, nullable=True, default=None)
    ndeliberacao: Mapped[str | None] = mapped_column(String, nullable=True, default=None)
    ddeliberacao: Mapped[date | None] = mapped_column(Date, nullable=True, default=None)
    sei: Mapped[str | None] = mapped_column(String, nullable=True, default=None)
    oficio: Mapped[str | None] = mapped_column(String, nullable=True, default=None)

    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'), default=1)
    user: Mapped[User] = relationship(init=False, back_populates='processos')

