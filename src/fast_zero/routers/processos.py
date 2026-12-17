from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from fast_zero.database import get_session
from fast_zero.models import Processos, User
from fast_zero.schemas import (
    FilterProcesso,
    Message,
    ProcessoList,
    ProcessoPublic,
    ProcessoSchema,
    ProcessoUpdate,
)
from fast_zero.security import get_current_user

router = APIRouter(prefix='/processos', tags=['processos'])

Session = Annotated[AsyncSession, Depends(get_session)]
CurrentUser = Annotated[User, Depends(get_current_user)]


@router.post('/', status_code=HTTPStatus.CREATED, response_model=ProcessoPublic)
async def create_processo(
    processo: ProcessoSchema,
    user: CurrentUser,
    session: Session,
):
    db_processo = Processos(
        processo=processo.processo,
        inicio=processo.inicio,
        encaminhamento=processo.encaminhamento,
        status=processo.status.value,
        origem=processo.origem.value,
        assunto=processo.assunto.value,
        infracao=processo.infracao.value,
        resolucao=processo.resolucao.value,
        interessado=processo.interessado,
        local=processo.local,
        relator=processo.relator.value if processo.relator else None,
        designacao=processo.designacao,
        decisao=processo.decisao,
        ndeliberacao=processo.ndeliberacao,
        ddeliberacao=processo.ddeliberacao,
        sei=processo.sei,
        oficio=processo.oficio,
        user_id=user.id,
    )
    session.add(db_processo)
    await session.commit()
    await session.refresh(db_processo)

    return db_processo


@router.get('/', response_model=ProcessoList)
async def list_processos(
    session: Session,
    user: CurrentUser,
    processo_filter: Annotated[FilterProcesso, Query()],
):
    query = select(Processos).where(Processos.user_id == user.id)

    if processo_filter.processo:
        query = query.filter(Processos.processo.contains(processo_filter.processo))

    if processo_filter.status:
        query = query.filter(Processos.status == processo_filter.status.value)

    if processo_filter.origem:
        query = query.filter(Processos.origem == processo_filter.origem.value)

    if processo_filter.relator:
        query = query.filter(Processos.relator == processo_filter.relator.value)

    result = await session.scalars(
        query.offset(processo_filter.offset).limit(processo_filter.limit)
    )
    processos = result.all()

    return {'processos': processos}


@router.patch('/{processo_id}', response_model=ProcessoPublic)
async def patch_processo(
    processo_id: int,
    session: Session,
    user: CurrentUser,
    processo: ProcessoUpdate,
):
    db_processo = await session.scalar(
        select(Processos).where(
            Processos.user_id == user.id, Processos.id == processo_id
        )
    )

    if not db_processo:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND, detail='Processo not found.'
        )

    update_data = processo.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        if hasattr(value, 'value'):
            value = value.value
        setattr(db_processo, key, value)

    session.add(db_processo)
    await session.commit()
    await session.refresh(db_processo)

    return db_processo


@router.delete('/{processo_id}', response_model=Message)
async def delete_processo(
    processo_id: int,
    session: Session,
    user: CurrentUser,
):
    db_processo = await session.scalar(
        select(Processos).where(
            Processos.user_id == user.id, Processos.id == processo_id
        )
    )

    if not db_processo:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND, detail='Processo not found.'
        )

    await session.delete(db_processo)
    await session.commit()

    return {'message': 'Processo has been deleted successfully.'}

