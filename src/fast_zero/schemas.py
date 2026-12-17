from datetime import date
from typing import Annotated

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from fast_zero.models import (
    ProcessosAssunto,
    ProcessosInfracao,
    ProcessosOrigem,
    ProcessosRelator,
    ProcessosResolucao,
    ProcessosStatus,
    TodoState,
)


class Message(BaseModel):
    message: str


class UserSchema(BaseModel):
    username: str
    email: EmailStr
    password: str


class UserPublic(BaseModel):
    id: int
    username: str
    email: EmailStr
    model_config = ConfigDict(from_attributes=True)


class UserList(BaseModel):
    users: list[UserPublic]


class Token(BaseModel):
    access_token: str
    token_type: str


class FilterPage(BaseModel):
    offset: int = Field(0, ge=0)
    limit: int = Field(100, ge=1)


class TodoSchema(BaseModel):
    title: str
    description: str
    state: TodoState


class TodoPublic(TodoSchema):
    id: int


class TodoList(BaseModel):
    todos: list[TodoPublic]


class TodoUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    state: TodoState | None = None


class FilterTodo(FilterPage):
    title: str | None = Field(None, min_length=3, max_length=20)
    description: str | None = Field(None, min_length=3, max_length=20)
    state: TodoState | None = None


# --- SCHEMAS DE PROCESSOS (CEP-CAU/RJ) ---

class ProcessoSchema(BaseModel):
    processo: str
    inicio: date | None = None
    encaminhamento: date | None = None
    status: ProcessosStatus = ProcessosStatus.aguardando_distribuicao
    origem: ProcessosOrigem = ProcessosOrigem.gerfis
    assunto: ProcessosAssunto = ProcessosAssunto.ai_revelia
    infracao: ProcessosInfracao = ProcessosInfracao.nao_se_aplica
    resolucao: ProcessosResolucao = ProcessosResolucao.r22
    interessado: str = ''
    local: str = ''
    relator: ProcessosRelator | None = None
    designacao: date | None = None
    decisao: str | None = None
    ndeliberacao: str | None = None
    ddeliberacao: date | None = None
    sei: str | None = None
    oficio: str | None = None

    @field_validator(
        'inicio',
        'encaminhamento',
        'relator',
        'designacao',
        'decisao',
        'ndeliberacao',
        'ddeliberacao',
        'sei',
        'oficio',
        mode='before',
    )
    @classmethod
    def empty_str_to_none(cls, v):
        if v == '':
            return None
        return v


class ProcessoPublic(BaseModel):
    id: int
    processo: str
    inicio: date | None = None
    encaminhamento: date | None = None
    status: str
    origem: str
    assunto: str
    infracao: str
    resolucao: str
    interessado: str
    local: str
    relator: str | None = None
    designacao: date | None = None
    decisao: str | None = None
    ndeliberacao: str | None = None
    ddeliberacao: date | None = None
    sei: str | None = None
    oficio: str | None = None

    model_config = ConfigDict(from_attributes=True)


class ProcessoList(BaseModel):
    processos: list[ProcessoPublic]


class ProcessoUpdate(BaseModel):
    processo: str | None = None
    inicio: date | None = None
    encaminhamento: date | None = None
    status: ProcessosStatus | None = None
    origem: ProcessosOrigem | None = None
    assunto: ProcessosAssunto | None = None
    infracao: ProcessosInfracao | None = None
    resolucao: ProcessosResolucao | None = None
    interessado: str | None = None
    local: str | None = None
    relator: ProcessosRelator | None = None
    designacao: date | None = None
    decisao: str | None = None
    ndeliberacao: str | None = None
    ddeliberacao: date | None = None
    sei: str | None = None
    oficio: str | None = None

    @field_validator(
        'inicio',
        'encaminhamento',
        'relator',
        'designacao',
        'decisao',
        'ndeliberacao',
        'ddeliberacao',
        'sei',
        'oficio',
        mode='before',
    )
    @classmethod
    def empty_str_to_none(cls, v):
        if v == '':
            return None
        return v


class FilterProcesso(BaseModel):
    offset: int = Field(0, ge=0)
    limit: int = Field(500, ge=1, le=2000)
    processo: str | None = None
    status: ProcessosStatus | None = None
    origem: ProcessosOrigem | None = None
    relator: ProcessosRelator | None = None

