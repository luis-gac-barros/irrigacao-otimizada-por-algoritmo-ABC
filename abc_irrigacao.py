"""
Artificial Bee Colony (ABC) com a biblioteca ecabc.

Problema: distribuir a água de irrigação entre três culturas (uva, manga
e goiaba) para gastar o mínimo possível, perdendo o mínimo de produção e
sem passar do total de água disponível.
(Receitas, saturação e custo da água são valores ilustrativos.)

Instalação: pip install ecabc matplotlib
"""
from ecabc import ABC
import matplotlib.pyplot as plt
import math

# ------------------------------------------------------------------
# O PROBLEMA
# A função objetivo recebe uma possível solução (litros para cada
# cultura) e devolve um custo. O ABC procura o menor custo possível.
# ------------------------------------------------------------------
LIMITE_AGUA = 100   # total de água disponível (mil litros/dia)

def custo_irrigacao(agua):    # agua = [uva, manga, goiaba]
    receita  = [90, 70, 50]      # receita máxima de cada cultura
    saturacao = [0.08, 0.10, 0.12]   # quanto maior, mais rápido a cultura "enche" e mais água deixa de ajudar
    perda = sum(r * math.exp(-s * a) for r, s, a in zip(receita, saturacao, agua))  # Perda de produção: diminui conforme a cultura recebe mais água
    gasto = 0.5 * sum(agua)                          # custo da água
    excesso = max(0, sum(agua) - LIMITE_AGUA) * 1000 # penalidade se passar do limite
    return perda + gasto + excesso

# O guard abaixo evita erro no Windows, pois o ecabc usa multiprocessing
if __name__ == "__main__":
    CICLOS = 30     # quantas vezes a colônia repete a busca

    # --------------------------------------------------------------
        # CONFIGURAÇÃO DA COLÔNIA
        # 10 abelhas operárias, cada uma explorando uma solução. Cada
        # add_param cria uma variável (uma cultura) e seu intervalo de
        # valores permitido: de 0 a 60 mil litros.
        # --------------------------------------------------------------
    abc = ABC(10, custo_irrigacao)              
    abc.add_param(0.0, 60.0, name="Uva")
    abc.add_param(0.0, 60.0, name="Manga")
    abc.add_param(0.0, 60.0, name="Goiaba")

    # --------------------------------------------------------------
        # INICIALIZAÇÃO
        # Sorteia as soluções iniciais (as fontes de alimento) dentro dos
        # limites definidos e calcula o custo de cada uma.
        # --------------------------------------------------------------
    abc.initialize()

        # --------------------------------------------------------------
    # CICLOS DE BUSCA
    # Cada search() executa um ciclo completo: operárias exploram a
    # vizinhança, observadoras escolhem as melhores fontes e
    # exploradoras trocam as fontes sem melhora.
    # O ecabc devolve a aptidão (quanto maior, melhor); a conta
    # 1 / aptidão - 1 converte de volta para custo. O melhor custo de
    # cada ciclo é guardado para o gráfico.
    # --------------------------------------------------------------
    historico = []
    for _ in range(CICLOS):
        abc.search()
        custo = 1 / abc.best_fitness - 1
        historico.append(custo)

    # --------------------------------------------------------------
        # RESULTADO
        # Mostra a água destinada a cada cultura, o total usado e o custo
        # final, com duas casas decimais.
        # --------------------------------------------------------------
    print("Água por cultura:")
    for nome, valor in abc.best_params.items():
          print(f"  {nome}: {valor:.2f}")
          print(f"Total de água: {sum(abc.best_params.values()):.2f} de {LIMITE_AGUA}")
    print(f"Melhor custo: {custo:.2f}")

    # --------------------------------------------------------------
        # GRÁFICO DE CONVERGÊNCIA
        # Mostra como o melhor custo caiu ao longo dos ciclos e salva a
        # imagem na mesma pasta do código.
        # --------------------------------------------------------------
    plt.plot(range(1, CICLOS + 1), historico, marker="o", markersize=3)
    plt.xlabel("Ciclo")
    plt.ylabel("Melhor custo")
    plt.title("Convergência do ABC (ecabc) - Irrigação")
    plt.grid(True, alpha=0.3)
    plt.savefig("convergencia_ecabc.png", dpi=150, bbox_inches="tight")
    plt.show()
