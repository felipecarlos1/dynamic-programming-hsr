"""
============================================================
DYNAMIC PROGRAMMING — Hospital São Rafael
FIAP | Engenharia de Software 2º Ano | 2025
============================================================
Integrantes:
  - [Nome 1] — RM: XXXXX
  - [Nome 2] — RM: XXXXX
  - [Nome 3] — RM: XXXXX

Descrição:
  Este módulo aplica técnicas de programação dinâmica ao
  contexto do CRM do Hospital São Rafael, abordando:
  - Sprint 3: Recursão e Memoização (verificação de
    duplicidade de leads e otimização de agenda médica)
  - Sprint 4: Grafos e Dijkstra (modelagem do fluxo do
    CRM e encontro do caminho mais eficiente entre etapas)
============================================================
"""

import time
from functools import lru_cache
from typing import Optional
import heapq


# ============================================================
#
#   SPRINT 3 — RECURSÃO E MEMOIZAÇÃO NO CRM
#
# ============================================================

print("=" * 60)
print("  SPRINT 3 — RECURSÃO E MEMOIZAÇÃO")
print("=" * 60)


# ------------------------------------------------------------
# TAREFA 1 — Verificação Recursiva de Duplicidade de Leads
# ------------------------------------------------------------
# Contexto: Quando um novo lead chega via Instagram, Google,
# etc., o CRM precisa verificar se ele já existe no banco,
# comparando nome, telefone, e-mail e CPF. Uma busca
# recursiva percorre a lista de cadastros existentes.
# ------------------------------------------------------------

# Base de cadastros existentes no CRM (simula registros do banco Oracle)
cadastros_existentes = [
    {"nome": "Ana Lima",        "telefone": "11999990001", "email": "ana@email.com",     "cpf": "111.111.111-01"},
    {"nome": "Bruno Santos",    "telefone": "11999990002", "email": "bruno@email.com",   "cpf": "111.111.111-02"},
    {"nome": "Carla Mendes",    "telefone": "11999990003", "email": "carla@email.com",   "cpf": "111.111.111-03"},
    {"nome": "Diego Rocha",     "telefone": "11999990004", "email": "diego@email.com",   "cpf": "111.111.111-04"},
    {"nome": "Elisa Ferreira",  "telefone": "11999990005", "email": "elisa@email.com",   "cpf": "111.111.111-05"},
    {"nome": "Felipe Correia",  "telefone": "11999990006", "email": "felipe@email.com",  "cpf": "111.111.111-06"},
    {"nome": "Gabriela Souza",  "telefone": "11999990007", "email": "gabi@email.com",    "cpf": "111.111.111-07"},
    {"nome": "Henrique Pinto",  "telefone": "11999990008", "email": "henrique@email.com","cpf": "111.111.111-08"},
]


def verificar_duplicidade_recursivo(
    novo_lead: dict,
    cadastros: list,
    indice: int = 0
) -> Optional[dict]:
    """
    Verifica recursivamente se um novo lead já existe na base
    de cadastros, comparando nome, telefone, e-mail ou CPF.

    Parâmetros:
        novo_lead  (dict): dados do lead recém-chegado
        cadastros  (list): lista de cadastros existentes no CRM
        indice     (int) : posição atual na lista (uso interno)

    Retorno:
        dict com o cadastro duplicado encontrado, ou None se
        o lead for único e pode ser cadastrado.

    Complexidade: O(n) — percorre no pior caso todos os n
    cadastros da lista.
    """
    # Caso base: chegou ao final da lista sem encontrar duplicata
    if indice >= len(cadastros):
        return None

    cadastro_atual = cadastros[indice]

    # Verifica se qualquer campo identificador coincide
    campos_chave = ["nome", "telefone", "email", "cpf"]
    for campo in campos_chave:
        if novo_lead.get(campo) and novo_lead[campo] == cadastro_atual.get(campo):
            return cadastro_atual  # duplicata encontrada

    # Passo recursivo: avança para o próximo cadastro
    return verificar_duplicidade_recursivo(novo_lead, cadastros, indice + 1)


# --- Testes Tarefa 1 ---
print("\n--- TAREFA 1: Verificação Recursiva de Duplicidade ---\n")

lead_novo = {
    "nome": "João Oliveira",
    "telefone": "11999990099",
    "email": "joao@email.com",
    "cpf": "222.222.222-99"
}
resultado = verificar_duplicidade_recursivo(lead_novo, cadastros_existentes)
print(f"Lead: {lead_novo['nome']}")
print(f"  → {'DUPLICATA: ' + str(resultado) if resultado else 'ÚNICO — pode ser cadastrado.'}\n")

lead_duplicado_email = {
    "nome": "Ana Costa",          # nome diferente
    "telefone": "11999990099",    # telefone diferente
    "email": "ana@email.com",     # e-mail já cadastrado!
    "cpf": "333.333.333-33"
}
resultado2 = verificar_duplicidade_recursivo(lead_duplicado_email, cadastros_existentes)
print(f"Lead: {lead_duplicado_email['nome']} (e-mail duplicado)")
print(f"  → {'DUPLICATA encontrada: ' + resultado2['nome'] if resultado2 else 'ÚNICO.'}\n")

lead_duplicado_cpf = {
    "nome": "B. Santos",
    "telefone": "11000000000",
    "email": "outro@email.com",
    "cpf": "111.111.111-02"      # CPF já cadastrado!
}
resultado3 = verificar_duplicidade_recursivo(lead_duplicado_cpf, cadastros_existentes)
print(f"Lead: {lead_duplicado_cpf['nome']} (CPF duplicado)")
print(f"  → {'DUPLICATA encontrada: ' + resultado3['nome'] if resultado3 else 'ÚNICO.'}\n")


# ------------------------------------------------------------
# TAREFA 2 — Memoização para Evitar Comparações Repetidas
# ------------------------------------------------------------
# Contexto: Em um CRM com milhares de leads chegando por dia,
# muitas comparações se repetem (mesmo lead tentando se
# cadastrar múltiplas vezes). A memoização armazena resultados
# já calculados em cache, evitando reprocessamento.
# ------------------------------------------------------------

# Cache manual para demonstrar o conceito de memoização
_cache_duplicidade: dict = {}
_comparacoes_totais = 0
_comparacoes_evitadas = 0


def verificar_duplicidade_memoizado(
    novo_lead: dict,
    cadastros: list
) -> Optional[dict]:
    """
    Versão memoizada da verificação de duplicidade.
    Usa uma chave de cache baseada nos campos identificadores
    do lead para evitar reprocessar verificações já feitas.

    A chave é uma tupla imutável dos valores principais,
    que pode ser usada como chave de dicionário.

    Parâmetros:
        novo_lead (dict): dados do lead recém-chegado
        cadastros (list): lista de cadastros existentes

    Retorno:
        dict com o cadastro duplicado, ou None se for único.
    """
    global _comparacoes_totais, _comparacoes_evitadas

    # Monta chave de cache com os campos identificadores
    chave_cache = (
        novo_lead.get("nome", "").lower().strip(),
        novo_lead.get("telefone", ""),
        novo_lead.get("email", "").lower().strip(),
        novo_lead.get("cpf", "")
    )

    # Se já foi verificado antes, retorna do cache
    if chave_cache in _cache_duplicidade:
        _comparacoes_evitadas += 1
        return _cache_duplicidade[chave_cache]

    # Caso contrário, faz a verificação recursiva
    _comparacoes_totais += 1
    resultado = verificar_duplicidade_recursivo(novo_lead, cadastros)

    # Armazena no cache para uso futuro
    _cache_duplicidade[chave_cache] = resultado
    return resultado


# --- Testes Tarefa 2 ---
print("--- TAREFA 2: Memoização ---\n")

leads_para_verificar = [
    {"nome": "Ana Lima",     "telefone": "11999990001", "email": "ana@email.com",   "cpf": "111.111.111-01"},
    {"nome": "Novo Lead A",  "telefone": "11888880001", "email": "novoa@email.com", "cpf": "999.999.999-01"},
    {"nome": "Ana Lima",     "telefone": "11999990001", "email": "ana@email.com",   "cpf": "111.111.111-01"},  # repetido
    {"nome": "Novo Lead B",  "telefone": "11888880002", "email": "novob@email.com", "cpf": "999.999.999-02"},
    {"nome": "Novo Lead A",  "telefone": "11888880001", "email": "novoa@email.com", "cpf": "999.999.999-01"},  # repetido
]

for lead in leads_para_verificar:
    r = verificar_duplicidade_memoizado(lead, cadastros_existentes)
    status = f"DUPLICATA ({r['nome']})" if r else "ÚNICO"
    print(f"  {lead['nome']:<15} → {status}")

print(f"\n  Verificações processadas (sem cache): {_comparacoes_totais}")
print(f"  Verificações evitadas pelo cache:     {_comparacoes_evitadas}")
print(f"  Economia de processamento:            "
      f"{_comparacoes_evitadas / len(leads_para_verificar) * 100:.0f}%\n")


# ------------------------------------------------------------
# TAREFA 3 — Otimização de Agenda com Subproblemas (DP)
# ------------------------------------------------------------
# Contexto: Um médico tem slots disponíveis na agenda. Cada
# consulta tem uma duração diferente. O sistema deve encontrar
# o melhor encaixe de horários para maximizar o número de
# consultas sem sobreposição, sem recalcular os mesmos
# subproblemas.
#
# Problema clássico: "Weighted Job Scheduling" adaptado.
# Para simplificar: dado um dia com N slots de 30 min,
# quais consultas cabem sem conflito e maximizam atendimentos?
# ------------------------------------------------------------

# Consultas pendentes para o Dr. Roberto Souza (início, fim em slots de 30min)
# Formato: (id, horario_inicio, horario_fim, prioridade)
# Horários em slots: 0=8h, 1=8h30, 2=9h, ... 16=16h
consultas_pendentes = [
    (1,  0,  2, 3),   # 8h00–9h00   — 2 slots — prioridade 3
    (2,  1,  4, 5),   # 8h30–10h00  — 3 slots — prioridade 5
    (3,  3,  5, 4),   # 9h30–10h30  — 2 slots — prioridade 4
    (4,  5,  7, 6),   # 10h30–11h30 — 2 slots — prioridade 6
    (5,  6,  9, 5),   # 11h00–12h30 — 3 slots — prioridade 5
    (6,  8, 10, 3),   # 12h00–13h00 — 2 slots — prioridade 3
    (7, 10, 13, 7),   # 13h00–14h30 — 3 slots — prioridade 7
    (8, 12, 14, 4),   # 14h00–15h00 — 2 slots — prioridade 4
    (9, 13, 16, 6),   # 14h30–16h00 — 3 slots — prioridade 6
]

# Ordena por horário de fim
consultas_pendentes.sort(key=lambda x: x[2])


def ultimo_sem_conflito(consultas: list, idx: int) -> int:
    """
    Encontra o índice da última consulta que termina antes
    da consulta 'idx' começar (sem sobreposição).
    Usa busca binária para eficiência.
    """
    lo, hi = 0, idx - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if consultas[mid][2] <= consultas[idx][1]:
            if mid + 1 <= idx - 1 and consultas[mid + 1][2] <= consultas[idx][1]:
                lo = mid + 1
            else:
                return mid
        else:
            hi = mid - 1
    return -1


_memo_agenda: dict = {}


def otimizar_agenda(consultas: list, idx: int) -> int:
    """
    Retorna a prioridade máxima acumulável considerando as
    consultas de 0 até idx (sem recalcular subproblemas).

    Usa memoização para armazenar resultados intermediários.
    Cada subproblema é resolvido apenas UMA vez.

    Parâmetros:
        consultas (list): lista de consultas ordenadas por fim
        idx       (int) : índice da consulta atual

    Retorno:
        int — maior prioridade total alcançável
    """
    if idx < 0:
        return 0

    if idx in _memo_agenda:
        return _memo_agenda[idx]

    # Opção 1: não incluir a consulta atual
    sem_atual = otimizar_agenda(consultas, idx - 1)

    # Opção 2: incluir a consulta atual + melhor solução sem conflito
    ultimo = ultimo_sem_conflito(consultas, idx)
    com_atual = consultas[idx][3] + otimizar_agenda(consultas, ultimo)

    # Escolhe a opção que maximiza a prioridade total
    _memo_agenda[idx] = max(sem_atual, com_atual)
    return _memo_agenda[idx]


def reconstruir_agenda(consultas: list, idx: int, memo: dict) -> list:
    """Reconstrói quais consultas foram selecionadas."""
    if idx < 0:
        return []
    sem_atual = memo.get(idx - 1, 0)
    ultimo = ultimo_sem_conflito(consultas, idx)
    com_atual = consultas[idx][3] + memo.get(ultimo, 0)
    if com_atual >= sem_atual:
        return reconstruir_agenda(consultas, ultimo, memo) + [consultas[idx]]
    else:
        return reconstruir_agenda(consultas, idx - 1, memo)


# --- Testes Tarefa 3 ---
print("--- TAREFA 3: Otimização de Agenda com Memoização ---\n")

n = len(consultas_pendentes)
prioridade_maxima = otimizar_agenda(consultas_pendentes, n - 1)
agenda_otima = reconstruir_agenda(consultas_pendentes, n - 1, _memo_agenda)

slots_para_hora = {
    0: "08:00", 1: "08:30", 2: "09:00", 3: "09:30", 4: "10:00",
    5: "10:30", 6: "11:00", 7: "11:30", 8: "12:00", 9: "12:30",
    10: "13:00", 11: "13:30", 12: "14:00", 13: "14:30", 14: "15:00",
    15: "15:30", 16: "16:00"
}

print(f"  Dr. Roberto Souza — {len(consultas_pendentes)} consultas pendentes")
print(f"  Subproblemas memoizados: {len(_memo_agenda)} (evitou recalcular)\n")
print(f"  Agenda otimizada ({len(agenda_otima)} consultas selecionadas):")
for c in agenda_otima:
    print(f"    Consulta #{c[0]}: "
          f"{slots_para_hora[c[1]]}–{slots_para_hora[c[2]]} "
          f"| Prioridade: {c[3]}")
print(f"\n  Prioridade total máxima alcançada: {prioridade_maxima}")
print(f"  (Consultas não selecionadas evitam sobreposição de horários)\n")


# ============================================================
#
#   SPRINT 4 — GRAFOS E DIJKSTRA NO CRM
#
# ============================================================

print("=" * 60)
print("  SPRINT 4 — GRAFOS E DIJKSTRA")
print("=" * 60)


# ------------------------------------------------------------
# TAREFA 1 — Representar o Fluxo do CRM como Grafo
# ------------------------------------------------------------
# Contexto: O processo de atendimento no CRM do Hospital São
# Rafael pode ser modelado como um grafo direcionado, onde:
#   - Nós = etapas do processo (Lead, Triagem, Contato, etc.)
#   - Arestas = transições entre etapas
#   - Pesos = custo/tempo médio em horas de cada transição
#
# Objetivo: encontrar o caminho mais eficiente (menor custo
# total) desde a entrada do Lead até a Confirmação do paciente.
# ------------------------------------------------------------

# Grafo direcionado ponderado — representa o fluxo do CRM
# Formato: { nó_origem: [(nó_destino, custo_horas), ...] }
#
# Etapas do fluxo:
#   Lead         → entrada do lead via redes sociais
#   Triagem      → classificação inicial pelo sistema
#   Contato      → primeiro contato do operador
#   Qualificação → entende necessidade e verifica fit
#   Agendamento  → marca a consulta
#   Confirmação  → confirma presença e fecha a venda
#
# Caminhos alternativos representam diferentes fluxos:
#   - Caminho rápido: Lead → Triagem → Contato → Agendamento → Confirmação
#   - Caminho completo: passa por Qualificação antes de Agendar
#   - Caminho de recuperação: Reagendamento após falta/cancelamento

grafo_crm = {
    "Lead": [
        ("Triagem Automática", 0.5),    # triagem automática por IA: 30min
        ("Contato Direto", 3.0),        # lead vai direto para operador: 3h
    ],
    "Triagem Automática": [
        ("Contato Operador", 1.0),      # distribuição para operador: 1h
        ("Descartado", 99.0),           # lead sem fit: custo alto (penalidade)
    ],
    "Contato Direto": [
        ("Qualificação", 2.0),          # qualificação manual: 2h
    ],
    "Contato Operador": [
        ("Qualificação", 1.5),          # qualificação após triagem: 1.5h
        ("Agendamento Direto", 2.0),    # lead já decidido: agenda diretamente
    ],
    "Qualificação": [
        ("Agendamento", 1.0),           # agendamento após qualificação: 1h
        ("Orçamento", 2.5),             # precisa de orçamento antes: 2.5h
        ("Nurturing", 5.0),             # lead frio, vai para nutrição: 5h
    ],
    "Agendamento Direto": [
        ("Confirmação", 1.0),           # confirma diretamente: 1h
    ],
    "Agendamento": [
        ("Confirmação", 1.5),           # confirmação após agendamento: 1.5h
        ("Reagendamento", 3.0),         # paciente precisa reagendar: 3h
    ],
    "Orçamento": [
        ("Agendamento", 1.0),           # aprovado o orçamento, agenda: 1h
        ("Descartado", 10.0),           # orçamento recusado: perdeu o lead
    ],
    "Nurturing": [
        ("Qualificação", 24.0),         # volta ao fluxo após nutrição: 24h
    ],
    "Reagendamento": [
        ("Confirmação", 2.0),           # confirmação após reagendar: 2h
    ],
    "Confirmação": [],                  # nó destino final
    "Descartado": [],                   # nó de saída negativa
}


# ------------------------------------------------------------
# TAREFA 2 — Implementar o Algoritmo de Dijkstra
# ------------------------------------------------------------
# Dijkstra encontra o caminho de menor custo entre dois nós
# em um grafo com pesos não negativos.
#
# Complexidade: O((V + E) log V) com heap binário,
# onde V = vértices (etapas) e E = arestas (transições).
# ------------------------------------------------------------

def dijkstra(grafo: dict, origem: str, destino: str) -> tuple:
    """
    Implementa o algoritmo de Dijkstra para encontrar o menor
    caminho entre dois nós em um grafo direcionado ponderado.

    Parâmetros:
        grafo   (dict): grafo no formato {nó: [(vizinho, peso)]}
        origem  (str) : nó de partida
        destino (str) : nó de chegada

    Retorno:
        (custo_total, caminho) onde:
          - custo_total (float): custo mínimo acumulado
          - caminho (list)     : sequência de nós do menor caminho

    Estrutura de dados: heap mínimo (fila de prioridade)
    garante que sempre processamos o nó de menor custo atual.
    """
    # Inicialização: distância infinita para todos os nós
    distancias = {no: float('inf') for no in grafo}
    distancias[origem] = 0

    # Predecessores para reconstrução do caminho
    predecessores = {no: None for no in grafo}

    # Heap: (custo_acumulado, nó_atual)
    heap = [(0, origem)]

    visitados = set()

    while heap:
        custo_atual, no_atual = heapq.heappop(heap)

        # Nó já processado — ignora
        if no_atual in visitados:
            continue
        visitados.add(no_atual)

        # Chegou ao destino — encerra
        if no_atual == destino:
            break

        # Relaxamento das arestas vizinhas
        for vizinho, peso in grafo.get(no_atual, []):
            novo_custo = custo_atual + peso
            if novo_custo < distancias.get(vizinho, float('inf')):
                distancias[vizinho] = novo_custo
                predecessores[vizinho] = no_atual
                heapq.heappush(heap, (novo_custo, vizinho))

    # Reconstrói o caminho do destino até a origem
    caminho = []
    no = destino
    while no is not None:
        caminho.append(no)
        no = predecessores.get(no)
    caminho.reverse()

    # Se o caminho não começa na origem, destino é inacessível
    if caminho[0] != origem:
        return float('inf'), []

    return distancias[destino], caminho


# --- Testes Tarefa 2 ---
print("\n--- TAREFA 1 e 2: Grafo do CRM + Dijkstra ---\n")

print("  Nós do grafo (etapas do CRM):")
for no in grafo_crm:
    vizinhos = [(v, p) for v, p in grafo_crm[no]]
    if vizinhos:
        viz_str = ", ".join([f"{v} ({p}h)" for v, p in vizinhos])
        print(f"    {no:<25} → {viz_str}")
    else:
        print(f"    {no:<25} → [nó terminal]")

# Encontra menor caminho de Lead até Confirmação
custo, caminho = dijkstra(grafo_crm, "Lead", "Confirmação")

print(f"\n  Dijkstra: Lead → Confirmação")
print(f"  Menor caminho encontrado:")
for i, etapa in enumerate(caminho):
    if i < len(caminho) - 1:
        prox = caminho[i + 1]
        custo_aresta = next(p for v, p in grafo_crm[etapa] if v == prox)
        print(f"    {i+1}. {etapa:<25} ──({custo_aresta}h)──▶")
    else:
        print(f"    {i+1}. {etapa}")
print(f"\n  Custo total do caminho: {custo}h")


# ------------------------------------------------------------
# TAREFA 3 — Interpretar o Resultado
# ------------------------------------------------------------

print("\n--- TAREFA 3: Interpretação do Resultado ---\n")

# Compara com caminhos alternativos
caminhos_alternativos = [
    ("Lead", "Descartado"),
    ("Lead", "Confirmação"),
]

print("  Comparação de caminhos possíveis:\n")
for origem, destino in caminhos_alternativos:
    c, p = dijkstra(grafo_crm, origem, destino)
    if p:
        print(f"  {origem} → {destino}")
        print(f"    Caminho: {' → '.join(p)}")
        print(f"    Custo:   {c}h\n")

print("  ─" * 30)
print(f"\n  INTERPRETAÇÃO:\n")
print(f"  O menor caminho encontrado pelo Dijkstra é:")
print(f"  {' → '.join(caminho)}")
print(f"\n  Custo total: {custo} horas")
print(f"\n  Este fluxo é mais eficiente porque:")
print(f"  1. A Triagem Automática (IA) classifica o lead em apenas 0.5h,")
print(f"     muito mais rápido que o Contato Direto (3h).")
print(f"  2. O Contato pelo Operador após triagem leva 1h, enquanto")
print(f"     caminhos alternativos via Orçamento ou Nurturing adicionam")
print(f"     entre 2.5h e 24h ao processo.")
print(f"  3. O agendamento direto elimina a etapa de Qualificação,")
print(f"     reduzindo 1.5h do fluxo total.")
print(f"  4. O custo total de {custo}h é significativamente menor que")
print(f"     caminhos alternativos (ex: via Qualificação → Orçamento")
print(f"     levaria {custo + 3.5:.1f}h ou mais).")
print(f"\n  CONCLUSÃO: Investir na automação da triagem por IA e")
print(f"  permitir agendamento direto para leads qualificados são")
print(f"  as principais alavancas para reduzir o tempo do ciclo de")
print(f"  vendas do Hospital São Rafael.")

print("\n" + "=" * 60)
print("  FIM — Dynamic Programming | Hospital São Rafael")
print("  FIAP | Engenharia de Software 2º Ano | 2025")
print("=" * 60)
