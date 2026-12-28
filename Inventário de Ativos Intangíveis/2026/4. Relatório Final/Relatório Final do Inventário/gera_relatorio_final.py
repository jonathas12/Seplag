"""Gera o Relatório Final do Inventário (HTML, PDF e Word) a partir de um arquivo JSON de conteúdo.

Uso:
    python gera_relatorio_final.py relatorio_final_v1.1.json

O JSON segue a estrutura de relatorio_final.json (versão 1.0): titulo, subtitulos, arquivo_saida, cidade_data,
setor, cards, blocos e responsavel. A partir da versão 1.1, aceita também "assinaturas" (lista de
[rótulo, nome, [linhas]]), usada no lugar de "responsavel" quando este for nulo.
Os arquivos são gravados na mesma pasta do JSON, com o nome de "arquivo_saida".
"""
import json
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / '_Modelo_Institucional'))
from laudo_blocos import DocumentoSobrio as Documento  # noqa: E402  (mesmo modelo da versão 1.0)


def gera(caminho_json):
    caminho_json = Path(caminho_json).resolve()
    pasta = caminho_json.parent
    c = json.loads(caminho_json.read_text(encoding='utf-8'))
    d = Documento(c['titulo'], c['subtitulos'], nome_arquivo=c['arquivo_saida'], setor=c['setor'],
                  cidade_data=c.get('cidade_data'))
    if c.get('cards'):
        d.cards([tuple(x) for x in c['cards']])
    for b in c['blocos']:
        tipo, args = b[0], b[1:]
        if tipo == 'secao':
            d.secao(args[0], args[1])
        elif tipo == 'subsecao':
            d.subsecao(args[0])
        elif tipo == 'p':
            d.p(*args)
        elif tipo == 'caixa':
            d.caixa(args[0], args[1], *args[2:])
        elif tipo == 'lista':
            d.lista(*args)
        elif tipo == 'figura':
            d.figura(pasta / args[0], *args[1:])
        elif tipo == 'tabela':
            cab, linhas = args[0], args[1]
            legenda = args[2] if len(args) > 2 else None
            larguras = args[3] if len(args) > 3 else None
            numericas = args[4] if len(args) > 4 else ()
            destaque = args[5] if len(args) > 5 else ()
            d.tabela(cab, linhas, legenda=legenda, larguras=larguras, numericas=numericas, destaque_linhas=destaque)
        elif tipo == 'quebra':
            d.quebra()
        else:
            raise ValueError(f'Bloco desconhecido: {tipo}')
    if c.get('responsavel'):
        r = c['responsavel']
        d.assinatura(r['rotulo'], r['nome'], *r['linhas'])
    for rotulo, nome, linhas in c.get('assinaturas') or []:
        d.assinatura(rotulo, nome, *linhas)
    return d.salvar(pasta / c['arquivo_saida'])


if __name__ == '__main__':
    for saida in gera(sys.argv[1]):
        print(saida)
