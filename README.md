# Dynamic Programming — CRM Hospital São Rafael
### FIAP | Engenharia de Software 2º Ano | Challenge 2025

**Integrantes:**
| Nome | RM |
|------|----|
| Felipe Carlos Abreu | RM559476 |
| Gabriel dos Santos Teixeira | RM97233 |

---

## Sobre o Projeto

Este repositório contém a entrega da disciplina **Dynamic Programming** do Challenge FIAP, desenvolvido em parceria com o **Hospital São Rafael (HSR)**.

O desafio propõe o desenvolvimento de um CRM de Vendas para o hospital. A contribuição desta disciplina aplica técnicas de **programação dinâmica** — recursão, memoização, grafos e o algoritmo de Dijkstra — para resolver problemas reais do sistema:

- Evitar cadastros duplicados de leads
- Otimizar a agenda médica sem sobreposição de horários
- Modelar o fluxo do CRM como grafo e encontrar o caminho mais eficiente do lead até a confirmação de paciente

---

## Estrutura do Repositório

```
📦 dynamic-programming-hsr
 ┣ 📄 dynamic_programming_hsr.py   ← código principal (Sprint 3 + Sprint 4)
 ┗ 📄 README.md                    ← este arquivo
```

---

## Pré-requisitos

- Python 3.8 ou superior
- Nenhuma biblioteca externa necessária — usa apenas módulos da biblioteca padrão (`heapq`, `functools`, `typing`)

Para verificar sua versão do Python:
```bash
python3 --version
```

---

## Como Executar

**1. Clone o repositório:**
```bash
git clone https://github.com/seu-usuario/dynamic-programming-hsr.git
cd dynamic-programming-hsr
```

**2. Execute o script:**
```bash
python3 dynamic_programming_hsr.py
```

A saída no terminal mostrará os resultados das 6 tarefas das duas sprints.

---

## Sprint 3 — Recursão e Memoização

### Contexto

Quando novos leads chegam ao CRM via Instagram, Facebook, Google ou TikTok, o sistema precisa impedir cadastros duplicados. Além disso, a agenda médica precisa ser otimizada para encaixar o maior número de consultas sem sobreposição de horários.

---

### Tarefa 1 — Verificação Recursiva de Duplicidade

**Objetivo:** percorrer recursivamente a lista de cadastros e verificar se um novo lead já existe, comparando nome, telefone, e-mail ou CPF.

**Função:** `verificar_duplicidade_recursivo(novo_lead, cadastros, indice)`

**Como funciona:**
```
verificar_duplicidade_recursivo(lead, cadastros, 0)
    ├── compara lead com cadastros[0]
    │       ├── campo coincide? → retorna cadastro (duplicata encontrada)
    │       └── não coincide → chama recursivamente com indice=1
    ├── compara lead com cadastros[1]
    │       └── ...
    └── indice >= len(cadastros) → retorna None (lead único)
```

**Complexidade:** O(n) — percorre no máximo todos os n cadastros.

**Exemplo de uso:**
```python
novo_lead = {"nome": "Ana Costa", "email": "ana@email.com", "cpf": "..."}
resultado = verificar_duplicidade_recursivo(novo_lead, cadastros_existentes)
# → DUPLICATA encontrada: Ana Lima (mesmo e-mail)
```

---

### Tarefa 2 — Memoização para Evitar Comparações Repetidas

**Objetivo:** evitar que o mesmo lead seja verificado múltiplas vezes, armazenando resultados em cache.

**Função:** `verificar_duplicidade_memoizado(novo_lead, cadastros)`

**Como funciona:**

A chave de cache é uma tupla com os campos identificadores do lead:
```python
chave = (nome, telefone, email, cpf)
```

No primeiro acesso, a verificação é processada e o resultado é salvo. Nas chamadas seguintes com o mesmo lead, o resultado é retornado diretamente do cache.

```
Lead A (1ª vez) → processa → salva no cache → retorna resultado
Lead A (2ª vez) → encontra no cache → retorna sem processar ✓
```

**Resultado no teste:**
```
Verificações processadas (sem cache): 3
Verificações evitadas pelo cache:     2
Economia de processamento:            40%
```

---

### Tarefa 3 — Otimização de Agenda com Subproblemas

**Objetivo:** dado um conjunto de consultas com horários de início, fim e prioridade, selecionar a combinação sem sobreposição que maximiza a prioridade total atendida.

**Funções:** `otimizar_agenda(consultas, idx)` + `reconstruir_agenda(...)`

**Problema:** variação do *Weighted Job Scheduling Problem*, resolvido com programação dinâmica bottom-up.

**Recorrência:**
```
otimizar_agenda(idx) = max(
    otimizar_agenda(idx - 1),                          # não inclui consulta atual
    prioridade[idx] + otimizar_agenda(ultimo_sem_conflito(idx))  # inclui consulta atual
)
```

A memoização armazena o resultado de cada subproblema `idx` para que nunca seja recalculado.

**Resultado no teste — Dr. Roberto Souza (9 consultas):**
```
Agenda otimizada (6 consultas selecionadas):
  Consulta #1: 08:00–09:00  | Prioridade: 3
  Consulta #3: 09:30–10:30  | Prioridade: 4
  Consulta #4: 10:30–11:30  | Prioridade: 6
  Consulta #6: 12:00–13:00  | Prioridade: 3
  Consulta #7: 13:00–14:30  | Prioridade: 7
  Consulta #9: 14:30–16:00  | Prioridade: 6

Prioridade total máxima: 29
Subproblemas memoizados: 9 (nenhum recalculado)
```

---

## Sprint 4 — Grafos e Dijkstra

### Contexto

O processo completo de atendimento no CRM — desde a entrada do lead até a confirmação como paciente — pode ser modelado como um **grafo direcionado ponderado**, onde cada etapa é um nó e as transições entre etapas são arestas com custo em horas.

---

### Tarefa 1 — Modelagem do Fluxo como Grafo

O grafo representa todos os caminhos possíveis dentro do CRM:

```
Lead
 ├──(0.5h)──▶ Triagem Automática
 │               ├──(1.0h)──▶ Contato Operador
 │               │               ├──(1.5h)──▶ Qualificação
 │               │               │               ├──(1.0h)──▶ Agendamento ──(1.5h)──▶ Confirmação
 │               │               │               ├──(2.5h)──▶ Orçamento   ──(1.0h)──▶ Agendamento
 │               │               │               └──(5.0h)──▶ Nurturing   ──(24h)──▶ Qualificação
 │               │               └──(2.0h)──▶ Agendamento Direto ──(1.0h)──▶ Confirmação ✓
 │               └──(99h)──▶ Descartado
 └──(3.0h)──▶ Contato Direto ──(2.0h)──▶ Qualificação ──...
```

**Nós (etapas):** Lead, Triagem Automática, Contato Direto, Contato Operador, Qualificação, Agendamento, Agendamento Direto, Orçamento, Nurturing, Reagendamento, Confirmação, Descartado

**Arestas (transições):** 14 transições com custos entre 0.5h e 99h

---

### Tarefa 2 — Algoritmo de Dijkstra

**Objetivo:** encontrar o menor caminho (menor custo total em horas) entre `Lead` e `Confirmação`.

**Função:** `dijkstra(grafo, origem, destino)`

**Funcionamento:**

```
1. Inicializa distâncias: Lead=0, todos os outros=∞
2. Insere (0, "Lead") no heap mínimo
3. Loop:
   a. Extrai nó de menor custo do heap
   b. Para cada vizinho: se novo_custo < distancia_atual → atualiza e insere no heap
   c. Repete até chegar ao destino ou esvaziar o heap
4. Reconstrói o caminho via dicionário de predecessores
```

**Complexidade:** O((V + E) log V) com heap binário, onde V=12 nós e E=14 arestas.

**Resultado:**
```
Caminho encontrado:
  Lead ──(0.5h)──▶ Triagem Automática ──(1.0h)──▶ Contato Operador ──(2.0h)──▶ Agendamento Direto ──(1.0h)──▶ Confirmação

Custo total: 4.5 horas
```

---

### Tarefa 3 — Interpretação do Resultado

| Caminho | Custo |
|---------|-------|
| Lead → Triagem → Contato Operador → **Agendamento Direto** → Confirmação | **4.5h** ✓ |
| Lead → Triagem → Contato Operador → Qualificação → Agendamento → Confirmação | 7.0h |
| Lead → Contato Direto → Qualificação → Agendamento → Confirmação | 8.5h |
| Lead → Triagem → Contato → Qualificação → Orçamento → Agendamento → Confirmação | 9.5h |
| Lead → Triagem → Contato → Qualificação → Nurturing → Qualificação → ... | 31h+ |

**Por que esse caminho é mais eficiente?**

1. A **Triagem Automática por IA** (0.5h) é 6x mais rápida que o Contato Direto manual (3h)
2. O **Agendamento Direto** elimina a etapa de Qualificação para leads já decididos, economizando 2.5h
3. Caminhos via **Nurturing** adicionam 24h+ ao processo, devendo ser evitados quando possível
4. A diferença entre o melhor e o pior caminho produtivo é de **4.5h → 8.5h** — quase o dobro do tempo

**Conclusão estratégica:** automatizar a triagem com IA e identificar rapidamente leads já qualificados (que podem ir direto ao agendamento) são as principais alavancas para reduzir o ciclo de vendas do Hospital São Rafael.

---

## Conceitos Aplicados

| Conceito | Sprint | Onde é usado |
|----------|--------|--------------|
| Recursão | 3 | Verificação de duplicidade percorrendo lista de cadastros |
| Caso base | 3 | `indice >= len(cadastros)` encerra a recursão |
| Memoização (cache manual) | 3 | Cache de chaves para evitar reprocessar leads |
| Programação dinâmica (bottom-up) | 3 | Otimização da agenda médica sem sobreposição |
| Grafo direcionado ponderado | 4 | Modelagem do fluxo do CRM com custos por transição |
| Algoritmo de Dijkstra | 4 | Menor caminho Lead → Confirmação |
| Heap mínimo (`heapq`) | 4 | Estrutura de dados do Dijkstra para eficiência |

---

## Saída Esperada

Ao executar `python3 dynamic_programming_hsr.py`, a saída será:

```
============================================================
  SPRINT 3 — RECURSÃO E MEMOIZAÇÃO
============================================================

--- TAREFA 1: Verificação Recursiva de Duplicidade ---
Lead: João Oliveira         → ÚNICO — pode ser cadastrado.
Lead: Ana Costa             → DUPLICATA encontrada: Ana Lima
Lead: B. Santos (CPF)       → DUPLICATA encontrada: Bruno Santos

--- TAREFA 2: Memoização ---
  Verificações processadas: 3
  Verificações evitadas:    2
  Economia:                 40%

--- TAREFA 3: Otimização de Agenda ---
  6 consultas selecionadas | Prioridade total: 29

============================================================
  SPRINT 4 — GRAFOS E DIJKSTRA
============================================================

  Menor caminho: Lead → Triagem Automática → Contato Operador
                 → Agendamento Direto → Confirmação
  Custo total: 4.5h
```

---

## Referências

- FIAP — Material de Dynamic Programming 2025
- Cormen, T. H. et al. *Introduction to Algorithms*. 3ª ed. MIT Press, 2009.
- Dijkstra, E. W. *A note on two problems in connexion with graphs*. Numerische Mathematik, 1959.
- Documentação Python — [`heapq`](https://docs.python.org/3/library/heapq.html) | [`functools`](https://docs.python.org/3/library/functools.html)
