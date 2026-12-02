"""
Parte 2 - Jogo da Vida de Conway (Game of Life).

Os trechos marcados com [PF: ...] demonstram conceitos de programação funcional.
"""
import os
import random
import time

# [PF: Imutabilidade] Deslocamentos dos 8 vizinhos armazenados em tupla imutável.
DESLOCAMENTOS_VIZINHOS = (
    (-1, -1), (-1, 0), (-1, 1),
    (0, -1),           (0, 1),
    (1, -1),  (1, 0),  (1, 1),
)

# [PF: Imutabilidade] Padrões clássicos definidos como coordenadas imutáveis (linha, coluna).
PADROES = {
    "blinker": ((1, 2), (2, 2), (3, 2)),
    "glider": ((0, 1), (1, 2), (2, 0), (2, 1), (2, 2)),
    "toad": ((2, 2), (2, 3), (2, 4), (3, 1), (3, 2), (3, 3)),
    "beacon": ((1, 1), (1, 2), (2, 1), (3, 4), (4, 3), (4, 4)),
}


# ---------------------------------------------------------------------------
# Núcleo do Jogo da Vida (funções puras e estruturas imutáveis)
# ---------------------------------------------------------------------------

def criar_grade(linhas, colunas, celulas_vivas):
    """
    [PF: Função pura + Imutabilidade + Comprehension]
    Cria uma grade bidimensional imutável (tupla de tuplas de bool).
    """
    conjunto_vivas = frozenset(celulas_vivas)
    return tuple(
        tuple((l, c) in conjunto_vivas for c in range(colunas))
        for l in range(linhas)
    )


def contar_vizinhas_vivas(grade, linha, coluna):
    """
    [PF: Função pura + Filter + Lambda]
    Conta quantas das 8 posições vizinhas estão dentro da grade e vivas.
    """
    linhas = len(grade)
    colunas = len(grade[0])

    posicoes_validas = filter(
        lambda pos: 0 <= pos[0] < linhas and 0 <= pos[1] < colunas,
        map(lambda d: (linha + d[0], coluna + d[1]), DESLOCAMENTOS_VIZINHOS),
    )
    return sum(1 for l, c in posicoes_validas if grade[l][c])


def proximo_estado_celula(viva, vizinhas_vivas):
    """
    [PF: Função pura]
    Aplica as quatro regras clássicas de Conway:
    - Viva com 2 ou 3 vizinhas -> sobrevive
    - Morta com exatamente 3 vizinhas -> nasce
    - Demais casos -> morre ou permanece morta
    """
    if viva:
        return vizinhas_vivas in (2, 3)
    return vizinhas_vivas == 3


def proxima_geracao(grade):
    """
    [PF: Função pura + Imutabilidade]
    Calcula uma nova grade baseada exclusivamente no estado da grade anterior.
    """
    return tuple(
        tuple(
            proximo_estado_celula(
                grade[l][c],
                contar_vizinhas_vivas(grade, l, c),
            )
            for c in range(len(grade[0]))
        )
        for l in range(len(grade))
    )


def geracoes_infinitas(grade_inicial):
    """
    [PF: Avaliação preguiçosa (Lazy Evaluation)]
    Gera as próximas gerações sob demanda usando um generator (yield),
    sem calcular nem armazenar todas as gerações antecipadamente na memória.
    """
    grade_atual = grade_inicial
    numero = 0
    while True:
        yield numero, grade_atual
        grade_atual = proxima_geracao(grade_atual)
        numero += 1


def avancar_geracoes(grade, passos):
    """
    [PF: Recursão]
    Avança exatamente 'passos' gerações de forma recursiva.
    """
    if passos <= 0:
        return grade
    return avancar_geracoes(proxima_geracao(grade), passos - 1)


def contar_celulas_vivas(grade):
    """[PF: Função pura + Map] Conta o total de células vivas na grade."""
    return sum(map(sum, grade))


def formatar_grade(grade):
    """
    [PF: Função pura + Map + Lambda]
    Converte a grade booleana em representação textual ('O' viva, '.' morta).
    """
    return "\n".join(
        map(
            lambda linha: " ".join(map(lambda viva: "O" if viva else ".", linha)),
            grade,
        )
    )


# ---------------------------------------------------------------------------
# Entrada e saída (efeitos colaterais separados do núcleo puro)
# ---------------------------------------------------------------------------

def limpar_tela():
    os.system("cls" if os.name == "nt" else "clear")


def ler_inteiro(mensagem, minimo, maximo):
    while True:
        try:
            valor = int(input(mensagem).strip())
            if minimo <= valor <= maximo:
                return valor
        except ValueError:
            pass
        print(f"Informe um número inteiro entre {minimo} e {maximo}.")


def ler_float_positivo(mensagem):
    while True:
        try:
            valor = float(input(mensagem).strip().replace(",", "."))
            if valor > 0:
                return valor
        except ValueError:
            pass
        print("Informe um número maior que zero (ex: 0.5).")


def configurar_manual(linhas, colunas):
    print(f"\nInforme as coordenadas (linha coluna) de 0 a {linhas - 1} e 0 a {colunas - 1}.")
    print("Digite FIM para encerrar a entrada.\n")
    coordenadas = []
    while True:
        entrada = input("Coordenada (ex: 1 2) ou FIM: ").strip()
        if entrada.upper() == "FIM":
            return coordenadas
        partes = entrada.split()
        if len(partes) == 2 and all(p.isdigit() for p in partes):
            l, c = int(partes[0]), int(partes[1])
            if 0 <= l < linhas and 0 <= c < colunas:
                coordenadas.append((l, c))
                continue
        print("Coordenada inválida.")


def configurar_aleatoria(linhas, colunas):
    probabilidade = 0.3
    return [
        (l, c)
        for l in range(linhas)
        for c in range(colunas)
        if random.random() < probabilidade
    ]


def obter_configuracao_inicial():
    print("\nEscolha a configuração inicial:")
    print("1 - Padrão Blinker (grade 5x5 - exemplo do enunciado)")
    print("2 - Padrão Glider (grade 10x10)")
    print("3 - Padrão Toad (grade 6x6)")
    print("4 - Padrão Beacon (grade 6x6)")
    print("5 - Aleatória")
    print("6 - Manual")

    opcao = ler_inteiro("Opção (1 a 6): ", 1, 6)

    if opcao == 1:
        return criar_grade(5, 5, PADROES["blinker"])
    if opcao == 2:
        return criar_grade(10, 10, PADROES["glider"])
    if opcao == 3:
        return criar_grade(6, 6, PADROES["toad"])
    if opcao == 4:
        return criar_grade(6, 6, PADROES["beacon"])

    linhas = ler_inteiro("Número de linhas (5 a 30): ", 5, 30)
    colunas = ler_inteiro("Número de colunas (5 a 30): ", 5, 30)

    if opcao == 5:
        return criar_grade(linhas, colunas, configurar_aleatoria(linhas, colunas))
    return criar_grade(linhas, colunas, configurar_manual(linhas, colunas))


def exibir_estado(numero_geracao, grade):
    print(f"\nGeração: {numero_geracao} | Células vivas: {contar_celulas_vivas(grade)}")
    print("-" * (len(grade[0]) * 2 - 1))
    print(formatar_grade(grade))


def executar_continuo(gerador, geracao_atual, grade_atual):
    pausa = ler_float_positivo("Intervalo entre gerações em segundos (ex: 0.5): ")
    print("\nExecução contínua iniciada. Pressione Ctrl+C para interromper.")
    time.sleep(1)

    try:
        while True:
            geracao_atual, grade_atual = next(gerador)
            limpar_tela()
            print("JOGO DA VIDA DE CONWAY (Ctrl+C para pausar/encerrar)")
            exibir_estado(geracao_atual, grade_atual)
            time.sleep(pausa)
    except KeyboardInterrupt:
        print("\nExecução contínua interrompida pelo usuário.")

    return geracao_atual, grade_atual


def main():
    print("=" * 55)
    print("            JOGO DA VIDA DE CONWAY")
    print("=" * 55)

    grade_inicial = obter_configuracao_inicial()
    gerador = geracoes_infinitas(grade_inicial)
    geracao_atual, grade_atual = next(gerador)

    while True:
        exibir_estado(geracao_atual, grade_atual)
        print("\nOpções:")
        print("1 - Avançar 1 geração (execução controlada)")
        print("2 - Avançar N gerações (usando recursão)")
        print("3 - Execução contínua")
        print("4 - Encerrar e exibir geração atual")

        opcao = ler_inteiro("Escolha (1 a 4): ", 1, 4)

        if opcao == 1:
            geracao_atual, grade_atual = next(gerador)
        elif opcao == 2:
            passos = ler_inteiro("Quantas gerações deseja avançar (1 a 100)? ", 1, 100)
            grade_atual = avancar_geracoes(grade_atual, passos)
            geracao_atual += passos
            # Sincroniza o gerador a partir do novo estado
            gerador = geracoes_infinitas(grade_atual)
            next(gerador)
        elif opcao == 3:
            geracao_atual, grade_atual = executar_continuo(
                gerador, geracao_atual, grade_atual
            )
        elif opcao == 4:
            print("\nExecução encerrada. Estado final:")
            exibir_estado(geracao_atual, grade_atual)
            break


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nPrograma encerrado.")