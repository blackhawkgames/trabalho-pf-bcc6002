"""
Parte 1 - Analisador de Textos e Frequência de Palavras.

Os trechos marcados com [PF: ...] demonstram conceitos de programação funcional.
"""
import re
import unicodedata
from functools import reduce
from pathlib import Path

try:
    from nltk.corpus import stopwords

    # [PF: Imutabilidade] frozenset não pode ser alterado depois de criado.
    STOPWORDS = frozenset(stopwords.words("portuguese"))
except ImportError:
    raise SystemExit("O NLTK não está instalado. Execute: pip install nltk")
except LookupError:
    raise SystemExit(
        "A lista de stopwords ainda não foi baixada. Execute uma vez:\n"
        "python -c \"import nltk; nltk.download('stopwords')\""
    )


# Processamento do texto (funções puras: não leem teclado nem imprimem nada)

def normalizar_texto(texto):
    """[PF: Função pura] Devolve o texto em minúsculas, com acentos padronizados."""
    return unicodedata.normalize("NFC", texto).lower()


def tokenizar(texto):
    """
    [PF: Função pura] Separa o texto em palavras.
    Ignora pontuação, números e espaços; mantém palavras com hífen inteiras.
    """
    return re.findall(r"[^\W\d_]+(?:-[^\W\d_]+)*", texto)


def compor(*funcoes):
    """
    [PF: Função de ordem superior] Recebe funções e devolve uma nova função.
    compor(f, g)(x) é o mesmo que f(g(x)): a última da lista é aplicada primeiro.
    """
    def funcao_composta(valor):
        for funcao in reversed(funcoes):
            valor = funcao(valor)
        return valor

    return funcao_composta


# [PF: Composição de funções] Primeiro normaliza, depois separa em palavras.
preparar_palavras = compor(tokenizar, normalizar_texto)


def aplicar_stopwords(palavras, remover):
    """[PF: Filter + Lambda] Devolve uma nova lista, sem alterar a original."""
    if remover:
        return list(filter(lambda palavra: palavra not in STOPWORDS, palavras))
    return list(palavras)


def contar_frequencias(palavras):
    """
    [PF: Função pura] Conta as ocorrências de cada palavra.
    O dicionário é alterado apenas aqui dentro; a entrada não é modificada.
    """
    frequencias = {}
    for palavra in palavras:
        frequencias[palavra] = frequencias.get(palavra, 0) + 1
    return frequencias


def calcular_total(frequencias):
    """[PF: Reduce + Lambda] Soma todas as frequências em um único número."""
    return reduce(lambda total, item: total + item[1], frequencias.items(), 0)


def sem_acento(palavra):
    """[PF: Função pura] Remove acentos, usado somente para ordenar."""
    return "".join(
        c for c in unicodedata.normalize("NFD", palavra)
        if not unicodedata.combining(c)
    )


# Cada critério é uma função anônima que gera a chave de ordenação.
CRITERIOS = {
    "frequencia": lambda item: (-item[1], sem_acento(item[0]), item[0]),
    "alfabetica": lambda item: (sem_acento(item[0]), item[0]),
}


def ordenar_resultados(frequencias, chave):
    """
    [PF: Função de ordem superior] Recebe a função que define a ordenação.
    Devolve uma nova lista de pares (palavra, frequência).
    """
    return sorted(frequencias.items(), key=chave)


def calcular_frequencias_relativas(resultados, total):
    """[PF: Map + Lambda] Acrescenta o percentual a cada par, mantendo a ordem."""
    if total == 0:
        return []
    return list(map(
        lambda item: (item[0], item[1], item[1] / total * 100),
        resultados
    ))


# ---------------------------------------------------------------------------
# Entrada e saída (efeitos colaterais ficam separados do processamento)
# ---------------------------------------------------------------------------

def ler_texto_digitado():
    """Permite digitar várias linhas; FIM sozinho em uma linha encerra."""
    print("\nDigite ou cole o texto.")
    print("Quando terminar, escreva FIM em uma linha separada:\n")

    linhas = []
    while True:
        linha = input()
        if linha.strip().upper() == "FIM":
            return "\n".join(linhas)
        linhas.append(linha)


def ler_texto_arquivo():
    """Lê um arquivo de texto UTF-8. Devolve None se não conseguir."""
    caminho = input("Informe o caminho do arquivo: ").strip().strip('"')

    try:
        return Path(caminho).read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        print("Erro: arquivo não encontrado.")
    except UnicodeDecodeError:
        print("Erro: o arquivo não está em UTF-8.")
    except OSError as erro:
        print(f"Erro ao abrir o arquivo: {erro}")
    return None


def obter_texto():
    """Pergunta a forma de entrada e devolve o texto informado."""
    print("1 - Digitar ou colar um texto")
    print("2 - Carregar um arquivo de texto")

    while True:
        opcao = input("\nEscolha a forma de entrada (1 ou 2): ").strip()
        if opcao == "1":
            return ler_texto_digitado()
        if opcao == "2":
            texto = ler_texto_arquivo()
            if texto is not None:
                return texto
        else:
            print("Opção inválida. Escolha 1 ou 2.")


def perguntar_sim_nao(mensagem):
    """Repete a pergunta até receber sim ou não."""
    while True:
        resposta = input(mensagem).strip().lower()
        if resposta in ("s", "sim"):
            return True
        if resposta in ("n", "nao", "não"):
            return False
        print("Digite S para sim ou N para não.")


def perguntar_criterio():
    """Devolve o nome do critério de ordenação escolhido."""
    print("\nComo deseja ordenar a lista completa?")
    print("1 - Por frequência (maior para menor)")
    print("2 - Por ordem alfabética")

    while True:
        opcao = input("Escolha (1 ou 2): ").strip()
        if opcao == "1":
            return "frequencia"
        if opcao == "2":
            return "alfabetica"
        print("Opção inválida. Escolha 1 ou 2.")


def perguntar_quantidade(maximo):
    """Pergunta quantas das palavras mais frequentes devem ser exibidas."""
    while True:
        resposta = input(
            "\nQuantas das palavras mais frequentes deseja ver? "
            f"(1 a {maximo}): "
        ).strip()
        try:
            quantidade = int(resposta)
            if 1 <= quantidade <= maximo:
                return quantidade
        except ValueError:
            pass
        print(f"Informe um número inteiro entre 1 e {maximo}.")


def exibir_tabela(resultados_relativos):
    """Mostra palavra, frequência e frequência relativa."""
    print("\nFREQUÊNCIA DAS PALAVRAS")
    print("-" * 62)
    print(f"{'PALAVRA':<25} {'FREQUÊNCIA':>12} {'FREQ. RELATIVA':>20}")
    print("-" * 62)
    for palavra, quantidade, percentual in resultados_relativos:
        print(f"{palavra:<25} {quantidade:>12} {percentual:>19.2f}%")


def exibir_mais_frequentes(mais_frequentes):
    """Mostra a classificação das palavras mais frequentes."""
    print(f"\nTOP {len(mais_frequentes)} PALAVRAS MAIS FREQUENTES")
    print("-" * 45)
    for posicao, (palavra, quantidade) in enumerate(mais_frequentes, start=1):
        print(f"{posicao:>2}. {palavra:<25} {quantidade:>5} ocorrência(s)")


def main():
    print("=" * 55)
    print("        ANALISADOR DE TEXTOS E PALAVRAS")
    print("=" * 55)

    palavras = preparar_palavras(obter_texto())
    if not palavras:
        print("\nNenhuma palavra encontrada. Encerrando o programa.")
        return

    remover = perguntar_sim_nao(
        "\nDeseja remover palavras comuns (stopwords)? (S/N): "
    )
    frequencias = contar_frequencias(aplicar_stopwords(palavras, remover))
    total = calcular_total(frequencias)

    print(f"\nTotal de palavras no texto:      {len(palavras)}")
    print(f"Palavras consideradas na análise: {total}")
    if not frequencias:
        print("\nNão sobrou nenhuma palavra depois de remover as stopwords.")
        return

    resultados = ordenar_resultados(frequencias, CRITERIOS[perguntar_criterio()])
    exibir_tabela(calcular_frequencias_relativas(resultados, total))

    quantidade = perguntar_quantidade(len(frequencias))
    ranking = ordenar_resultados(frequencias, CRITERIOS["frequencia"])
    exibir_mais_frequentes(ranking[:quantidade])


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nPrograma encerrado.")