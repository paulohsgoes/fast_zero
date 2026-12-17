import re
from datetime import date, datetime
from pathlib import Path

import openpyxl
from sqlalchemy import select
from sqlalchemy.orm import Session

from fast_zero.database import engine
from fast_zero.models import (
    Processos,
    ProcessosAssunto,
    ProcessosInfracao,
    ProcessosOrigem,
    ProcessosRelator,
    ProcessosResolucao,
    ProcessosStatus,
    User,
)

# Ajuste o caminho exato onde a planilha está salva no seu computador
PLANILHA_PATH = Path.home() / 'DAILY WORK' / 'CAU' / 'COMISSÕES' / 'CEP' / 'CEP_2024-2026.xlsx'
ABA_NOME = 'TABELA'

MAPA_STATUS = {e.value.lower(): e.value for e in ProcessosStatus}
MAPA_ORIGEM = {e.value.lower(): e.value for e in ProcessosOrigem}
MAPA_ASSUNTO = {e.value.lower(): e.value for e in ProcessosAssunto}
MAPA_INFRACAO = {
    e.value.lower(): e.value for e in ProcessosInfracao
} | {
    'aus. de resp. técnico pela atividade': ProcessosInfracao.ausencia_rt_atividade.value,
    'aus. de responsável técnico pela atividade': ProcessosInfracao.ausencia_rt_atividade.value,
    'ausência de responsável técnico': ProcessosInfracao.ausencia_rt_atividade.value,
    'ausência de registro de pj': ProcessosInfracao.ausencia_registro_pj_cau.value,
}
MAPA_RELATOR = {e.value.lower(): e.value for e in ProcessosRelator}


def limpar_texto(valor) -> str | None:
    if valor is None:
        return None
    texto = str(valor).strip()
    if not texto or texto.lower() in {'n/a', 'none', 'null', '-'}:
        return None
    return texto


def limpar_data(valor) -> date | None:
    if valor is None:
        return None
    if isinstance(valor, datetime):
        return valor.date()
    if isinstance(valor, date):
        return valor

    texto = str(valor).strip()
    if not texto or texto.lower() in {'n/a', 'none', 'null', '-'}:
        return None

    texto = re.sub(r'^(\d{2})/(\d{2})(\d{4})$', r'\1/\2/\3', texto)

    for fmt in ('%d/%m/%Y', '%Y-%m-%d', '%d-%m-%Y', '%d/%m/%y'):
        try:
            dt = datetime.strptime(texto, fmt).date()
            if 1990 <= dt.year <= 2100:
                return dt
        except ValueError:
            continue
    return None


def normalizar_enum(valor, mapa: dict[str, str], padrao: str | None) -> str | None:
    texto = limpar_texto(valor)
    if not texto:
        return padrao
    return mapa.get(texto.lower(), padrao)


def normalizar_resolucao(valor) -> str:
    texto = limpar_texto(valor)
    if not texto:
        return ProcessosResolucao.r22.value
    if '198' in texto:
        return ProcessosResolucao.r198.value
    return ProcessosResolucao.r22.value


def importar():
    if not PLANILHA_PATH.exists():
        print(f'❌ Planilha não encontrada em: {PLANILHA_PATH}')
        return

    wb = openpyxl.load_workbook(PLANILHA_PATH, data_only=True)
    if ABA_NOME not in wb.sheetnames:
        print(f'❌ Aba "{ABA_NOME}" não encontrada. Abas disponíveis: {wb.sheetnames}')
        return

    sheet = wb[ABA_NOME]
    linhas = list(sheet.iter_rows(values_only=True))

    idx_header = 0
    for i, row in enumerate(linhas[:10]):
        row_str = [str(c).strip().upper() if c else '' for c in row]
        if any('PROCESSO' in c for c in row_str):
            idx_header = i
            break

    headers = [str(c).strip().upper() if c else f'COL_{j}' for j, c in enumerate(linhas[idx_header])]

    def achar_coluna(*palavras_chave):
        for idx, h in enumerate(headers):
            if any(p in h for p in palavras_chave):
                return idx
        return None

    col_processo = achar_coluna('N. PROCESSO', 'PROCESSO')
    col_inicio = achar_coluna('INÍCIO', 'INICIO')
    col_enc = achar_coluna('DATA DE ENC', 'ENCAMINHAMENTO')
    col_status = achar_coluna('STATUS', 'AGUARDANDO RELATO')
    col_origem = achar_coluna('ORIGEM')
    col_assunto = achar_coluna('ASSUNTO')
    col_infracao = achar_coluna('INFRAÇÃO', 'INFRACAO')
    col_resolucao = achar_coluna('RESOLUÇÃO', 'RESOLUCAO')
    col_interessado = achar_coluna('INTERESSADO')
    col_local = achar_coluna('LOCAL')
    col_relator = achar_coluna('RELATOR')
    col_designacao = achar_coluna('DESIGNAÇÃO', 'DESGINAÇÃO', 'DESIGNACAO')
    col_decisao = achar_coluna('DECISÃO', 'DECISAO')
    col_ndelib = achar_coluna('N. DELIBERAÇÃO', 'NDELIBERACAO')
    col_ddelib = achar_coluna('DATA DELIBERAÇÃO', 'DDELIBERACAO')
    col_sei = achar_coluna('SEI')
    col_oficio = achar_coluna('OFÍCIO', 'OFICIO')

    def pegar(row, idx):
        if idx is None or idx >= len(row):
            return None
        return row[idx]

    with Session(engine) as session:
        user = session.scalar(select(User).limit(1))
        if not user:
            print('❌ Nenhum usuário encontrado na tabela "users".')
            return

        inseridos = 0
        ignorados = 0

        for row in linhas[idx_header + 1 :]:
            num_processo = limpar_texto(pegar(row, col_processo))
            if not num_processo:
                ignorados += 1
                continue

            novo = Processos(
                processo=num_processo,
                inicio=limpar_data(pegar(row, col_inicio)),
                encaminhamento=limpar_data(pegar(row, col_enc)),
                status=normalizar_enum(
                    pegar(row, col_status),
                    MAPA_STATUS,
                    ProcessosStatus.aguardando_distribuicao.value,
                ),
                origem=normalizar_enum(
                    pegar(row, col_origem),
                    MAPA_ORIGEM,
                    ProcessosOrigem.gerfis.value,
                ),
                assunto=normalizar_enum(
                    pegar(row, col_assunto),
                    MAPA_ASSUNTO,
                    ProcessosAssunto.ai_revelia.value,
                ),
                infracao=normalizar_enum(
                    pegar(row, col_infracao),
                    MAPA_INFRACAO,
                    ProcessosInfracao.nao_se_aplica.value,
                ),
                resolucao=normalizar_resolucao(pegar(row, col_resolucao)),
                interessado=limpar_texto(pegar(row, col_interessado)) or '',
                local=limpar_texto(pegar(row, col_local)) or '',
                relator=normalizar_enum(pegar(row, col_relator), MAPA_RELATOR, None),
                designacao=limpar_data(pegar(row, col_designacao)),
                decisao=limpar_texto(pegar(row, col_decisao)),
                ndeliberacao=limpar_texto(pegar(row, col_ndelib)),
                ddeliberacao=limpar_data(pegar(row, col_ddelib)),
                sei=limpar_texto(pegar(row, col_sei)),
                oficio=limpar_texto(pegar(row, col_oficio)),
                user_id=user.id,
            )
            session.add(novo)
            inseridos += 1

        session.commit()
        print(f'✅ Importação concluída! {inseridos} processos inseridos ({ignorados} linhas vazias ignoradas).')


if __name__ == '__main__':
    importar()

