# Sistema de Planejamento de Eventos e Controle de Orçamento Mensal

---

## 1. Visão Geral Conceitual

O domínio do sistema gira em torno de quatro conceitos principais:

- **Cargo**  
  Tipos de profissionais usados como base de cálculo do orçamento  
  (ex.: Motorista, Ajudante).

- **Orçamento Mensal**  
  Valor disponível por mês/ano, calculado a partir de quantidades planejadas de cargos.

- **Orçamento Mensal por Cargo**  
  Detalhamento de como o orçamento mensal se compõe por cargo.

- **Evento**  
  Ocorrências em datas específicas que consomem orçamento via valor previsto e depois valor concreto.

O sistema faz comparação mensal entre:

- **Orçamento do mês × somatório de valores previstos dos eventos**.
- **Orçamento do mês × somatório de valores concretos dos eventos**.

Sempre com **alertas informativos**, **sem bloqueio** de operação.

---

## 2. Visão Geral do Sistema

Sistema desenvolvido em **Python**, para uso **offline**, com foco em:

- Planejamento de **eventos ao longo do ano** (visão por calendário e por mês).
- Controle de **orçamento mensal** baseado em **cargos** (ex.: Motorista, Ajudante).
- Acompanhamento de **gasto previsto** e **gasto concreto (realizado)** por mês.
- Geração de **relatórios mensais e anuais** com visão de saldos.

O sistema **não bloqueia** operações quando o orçamento é excedido.  
Ele apenas **emite alertas informativos**.

---

## 3. Objetivos do Sistema

1. Configurar **cargos** e seus **valores unitários**.
2. Definir **orçamento mensal** com base em **quantidades planejadas por cargo**.
3. Cadastrar **eventos** em um **calendário mensal**.
4. Registrar **valor previsto** por evento.
5. Registrar posteriormente o **valor concreto/realizado** de cada evento.
6. Calcular automaticamente:
   - Orçamento total do mês.
   - Gasto previsto total do mês.
   - Gasto concreto total do mês.
   - Saldos (previsto e concreto).
7. Gerar relatórios:
   - **Relatório mensal** (detalhado).
   - **Resumo anual** (visão consolidada).

---

## 4. Escopo

### 4.1. Incluído

- Cadastro de cargos e seus valores unitários.
- Cadastro de orçamento mensal por ano/mês (baseado em cargos).
- Cadastro, edição e exclusão de eventos.
- Registro de valores previstos e concretos para eventos.
- Cálculo de previsão, realizado e saldos mensais.
- Alertas ao ultrapassar o orçamento (previsto e realizado).
- Relatórios mensais e anuais.
- Funcionamento 100% offline.
- Persistência local (arquivo ou banco local).

### 4.2. Fora de Escopo (por enquanto)

- Autenticação/login e controle de acesso.
- Múltiplos tipos de usuários com permissões diferentes.
- Fluxos de aprovação de orçamento ou eventos.
- Integrações com ERPs, sistemas financeiros ou RH.
- Controle avançado de centros de custo, notas fiscais, etc.

---

## 5. Glossário

- **Cargo**: Tipo de profissional considerado no orçamento (ex.: Motorista, Ajudante).
- **Valor unitário**: Valor em reais associado a um cargo (ex.: Motorista = R$ 80,00).
- **Orçamento mensal**: Valor total disponível para gastos em um determinado mês.
- **Previsto**: Valor planejado para ser gasto (por evento ou mês).
- **Concreto / Realizado**: Valor efetivamente gasto (pagamento real).
- **Saldo previsto**: `orçamento mensal − gasto previsto do mês`.
- **Saldo concreto**: `orçamento mensal − gasto concreto do mês`.
- **Evento**: Ocorrência em uma data específica (qualquer tipo de evento corporativo/interno).

---

## 6. Perfil de Usuário

### 6.1. Operador/Admin

- Pode configurar cargos e valores.
- Pode definir orçamentos mensais.
- Pode criar, editar e excluir eventos.
- Pode registrar valores previstos e concretos.
- Pode acessar todos os relatórios.

> Versão inicial considera apenas **um perfil único** com todas as permissões.

---

## 7. Módulos do Sistema

- **Configurações**
  - Cargos e Valores
  - Orçamento Mensal
- **Calendário / Eventos**
- **Financeiro (Realizado)**
- **Relatórios**
- **Persistência (Infraestrutura)**

---

## 7.1. Módulo Configurações

### 7.1.1. Cargos e Valores

**Objetivo:** Manter a lista de cargos e seus valores unitários.

**Funcionalidades:**

- Listar cargos existentes.
- Adicionar novo cargo.
- Editar cargo existente.
- Excluir cargo.

**Regras básicas de tela:**

- Exibir tabela com: Cargo, Valor unitário, Ações (Editar/Excluir).
- Bloquear Orçamento Mensal se não houver nenhum Cargo cadastrado (mostrar aviso).

---

### 7.1.2. Orçamento Mensal

**Objetivo:** Definir o orçamento mensal a partir de quantidades planejadas por cargo.

**Funcionalidades:**

- Selecionar ano/mês.
- Carregar orçamento existente ou inicializar com todos os cargos (quantidade = 0).
- Preencher/editar quantidades planejadas por cargo.
- Visualizar total por cargo e total do mês.
- Salvar orçamento mensal.

**Regras básicas de tela:**

- Tabela com: Cargo, Quantidade planejada, Valor unitário, Total por cargo.
- Exibir `orcamento_total_mes` abaixo da tabela.
- Se não houver cargos, mostrar aviso e impedir edição.

---

## 7.2. Módulo Calendário / Eventos

### 7.2.1. Visão de Calendário

**Objetivo:** Visualizar eventos por dia e acessar fluxos de cadastro/edição.

**Elementos da Tela:**

- Filtros:
  - Ano
  - Mês (Jan–Dez)
- Grade de dias do mês (1 a 28–31).
- Indicação de eventos em cada dia (ex.: lista simples ou contador).
- Resumo do mês:
  - Orçamento total do mês (se existir).
  - Gasto previsto do mês.
  - Saldo previsto do mês.

**Regras:**

- Se **não houver orçamento** para o mês:
  - Exibir mensagem:
    - “Sem orçamento cadastrado para este mês.”
  - Permitir cadastro de eventos normalmente.
- **Gasto previsto do mês** = soma dos `valor_previsto` dos eventos do mês  
  (considerando regras de status definidas na seção de regras de negócio).

---

### 7.2.2. Cadastro de Evento (Valor Previsto)

**Fluxo – Criar Evento:**

1. Usuário seleciona um dia no calendário ou clica em “Novo Evento”.
2. Sistema abre formulário com:
   - Data (pré-preenchida se veio do calendário).
   - Descrição (obrigatório).
   - Responsável (obrigatório).
   - Valor previsto (obrigatório, ≥ 0).
   - Observações (opcional).
3. Usuário preenche campos obrigatórios.
4. Ao salvar:
   1. Sistema valida campos.
   2. Obtém:
      - `orcamento_total_mes` (se existir).
      - `gasto_previsto_mes_atual` (conforme regras de negócio do status).
   3. Calcula:
      - `novo_gasto_previsto = gasto_previsto_mes_atual + valor_previsto_do_evento`.
   5. Se **não existir orçamento**:
      - Salvar normalmente.
      - Exibir alerta:
        - “Não há orçamento cadastrado para este mês. Este evento não está sendo comparado com nenhum orçamento.”
   6. Se **existir orçamento** e `novo_gasto_previsto > orcamento_total_mes`:
      - Salvar normalmente.
      - Exibir alerta de estouro de **PREVISTO**.
5. Atualizar exibição do calendário e resumo do mês.

---

### 7.2.3. Edição e Exclusão de Evento

**Edição:**

1. Usuário abre detalhes de um evento.
2. Sistema exibe dados atuais (data, descrição, responsável, valor previsto, etc.).
3. Usuário clica em “Editar”, altera campos e salva.
4. Sistema:
   - Recalcula `gasto_previsto_mes` considerando o novo valor.
   - Se ultrapassar orçamento, exibe alerta (sem bloquear).
   - Atualiza calendários e resumos.

**Exclusão:**

1. Usuário seleciona “Excluir”.
2. Sistema pede confirmação.
3. Ao confirmar:
   - Exclui o evento.
   - Recalcula o gasto previsto do mês.
   - Atualiza indicadores.

---

## 7.3. Módulo Financeiro (Realizado)

### 7.3.1. Lista de Eventos (Financeiro)

**Objetivo:** Facilitar registro e edição dos valores concretos (realizados).

**Elementos da Tela:**

- Filtros:
  - Ano
  - Mês
  - Status/condição (ex.: “apenas sem valor concreto”, “apenas com valor concreto”, “todos”).
- Tabela:
  - Data
  - Descrição
  - Responsável
  - Valor previsto
  - Valor concreto
  - Status
  - Ação: Registrar/Editar Realizado

---

### 7.3.2. Registro de Valor Concreto

**Fluxo:**

1. Usuário escolhe um evento na lista (ou via calendário) e clica em “Registrar/Editar Realizado”.
2. Sistema abre formulário com:
   - Campo “Valor concreto (R$)” (≥ 0).
   - (Opcional) Data de pagamento.
   - (Opcional) Observações financeiras.
3. Usuário preenche e salva.
4. Sistema:
   - Valida valor.
   - Obtém `orcamento_total_mes` (se existir) e `gasto_concreto_mes_atual`.
   - Calcula `novo_gasto_concreto`.
   - Se **não existir orçamento**:
     - Salvar e exibir mensagem de ausência de orçamento.
   - Se **existir orçamento** e `novo_gasto_concreto > orcamento_total_mes`:
     - Salvar e exibir alerta de estouro de **REALIZADO**.
   - Atualiza tabela, resumos e relatórios.

---

## 7.4. Módulo Relatórios

### 7.4.1. Relatório Mensal

**Filtros:**

- Ano
- Mês

**Saída:**

- **Resumo do Mês:**
  - Orçamento total do mês.
  - Gasto previsto.
  - Gasto concreto.
  - Saldo previsto.
  - Saldo concreto.
  - Indicador de situação (dentro/estourado).

- **Tabela de Eventos:**
  - Data
  - Descrição
  - Responsável
  - Status
  - Valor previsto
  - Valor concreto
  - Diferença (`valor_concreto − valor_previsto`).

---

### 7.4.2. Resumo Anual

**Filtro:**

- Ano

**Saída (por mês):**

- Nome do mês.
- Orçamento total (se definido).
- Gasto concreto do mês.
- Saldo do mês.
- Quantidade de eventos.
- Indicador se o mês estourou ou não o orçamento.

**Ações:**

- Clicar em um mês abre:
  - Relatório mensal do mês **ou**
  - Calendário do mês (a definir na implementação).

---

## 7.5. Módulo Persistência (Infraestrutura)

**Requisitos:**

- Persistência em:
  - Arquivos locais (JSON/CSV) **ou**
  - Banco local (ex.: SQLite).
- Operação totalmente offline.
- Ao iniciar:
  - Carregar Cargos, Orçamentos e Eventos salvos.
- Ao realizar operações de CRUD:
  - Persistir alterações.

**Entidades a Persistir:**

- Cargos
- Orçamentos mensais
- Orçamentos mensais por cargo
- Eventos

---

## 8. Entidades e Responsabilidades (Modelo de Dados Conceitual)

### 8.1. Entidade: Cargo

**Propósito:**  
Representar cada tipo de profissional utilizado como base para o orçamento.

**Atributos conceituais:**

- `id`  
  Identificador interno do cargo (sem significado de negócio direto).

- `nome`  
  Nome do cargo (ex.: “Motorista”, “Ajudante”).  
  Deve ser **único** no sistema.

- `valor_unitario`  
  Valor monetário associado a uma unidade daquele cargo  
  (ex.: diária, plantão, turno – a unidade é definida pelo negócio, mas é consistente para o cargo).  
  Usado como base para cálculo do orçamento mensal.

**Regras associadas:**

- `nome` não pode ser vazio.
- `nome` não pode se repetir.
- `valor_unitario` não pode ser negativo.
- Quando `valor_unitario` é alterado, isso **não recalcula orçamentos passados** – eles ficam congelados com o valor copiado na época (em `OrcamentoMensalCargo.valor_unitario`).

---

### 8.2. Entidade: OrçamentoMensal

**Propósito:**  
Representar o orçamento de um determinado mês de um determinado ano, como um todo.

**Atributos conceituais:**

- `id`  
  Identificador interno do orçamento mensal.

- `ano`  
  Ano de referência (ex.: 2025).

- `mes`  
  Mês de referência (1 a 12).

**Atributos derivados / calculados (conceituais):**

- `orcamento_total_mes`  
  Soma dos valores planejados por cargo naquele mês.  
  Não precisa ser armazenado fisicamente; pode ser calculado a partir de `OrcamentoMensalCargo`.

**Regras associadas:**

- **Unicidade por período**:  
  Para cada combinação `(ano, mes)` só pode existir um `OrçamentoMensal`.
- `OrçamentoMensal` só existe se houver ao menos um `Cargo` cadastrado  
  (é aceitável criar o registro do mês com `quantidade_planejada = 0` para todos).
- O orçamento mensal é construído pela soma dos registros de `OrcamentoMensalCargo` daquele mês.

---

### 8.3. Entidade: OrçamentoMensalCargo

**Propósito:**  
Detalhar como o orçamento mensal se distribui entre os cargos.

**Atributos conceituais:**

- `id`  
  Identificador interno do registro de orçamento por cargo.

- `orcamento_mensal`  
  Referência ao `OrçamentoMensal` ao qual este registro pertence (ano/mês).

- `cargo`  
  Referência ao `Cargo` que está sendo planejado para aquele mês.

- `quantidade_planejada`  
  Quantidade planejada daquele cargo no mês (inteiro ≥ 0).  
  A unidade (dias, turnos, eventos, etc.) é definida pelo negócio, mas é uniforme para aquele cargo.

- `valor_unitario`  
  **Cópia** do valor unitário do cargo no momento do planejamento.  
  Esse valor fica **congelado** e não é afetado por alterações futuras em `Cargo.valor_unitario`.

- `valor_total_planejado`  
  Valor calculado para aquele cargo no mês:  
  `valor_total_planejado = quantidade_planejada × valor_unitario`.

**Regras associadas:**

- Cada `OrcamentoMensalCargo` deve estar ligado:
  - a um `OrçamentoMensal` existente;
  - a um `Cargo` existente.
- Para um dado `OrçamentoMensal`, deve haver **no máximo um registro por Cargo**  
  (um mesmo cargo não deve aparecer duas vezes para o mesmo mês).
- `quantidade_planejada` não pode ser negativa (zero é permitido).
- `valor_total_planejado` é sempre calculado a partir de `quantidade_planejada` e `valor_unitario`;  
  não é editado diretamente pelo usuário.

---

### 8.4. Entidade: Evento

**Propósito:**  
Representar qualquer ocorrência em uma data específica que consome (ou não) orçamento, através de valor previsto e depois valor concreto.

**Atributos conceituais:**

- `id`  
  Identificador interno do evento.

- `data`  
  Data em que o evento acontece (yyyy-mm-dd).

- `ano_ref`  
  Ano de referência do evento, **derivado** de `data`.

- `mes_ref`  
  Mês de referência do evento, **derivado** de `data`.

- `descricao`  
  Texto descritivo do evento (**obrigatório**).

- `responsavel`  
  Nome ou identificação do responsável pelo evento (**obrigatório**).

- `valor_previsto`  
  Valor monetário planejado para o evento (≥ 0).  
  É usado nos cálculos de **gasto previsto do mês**.

- `valor_concreto`  
  Valor monetário efetivamente gasto no evento (≥ 0).  
  Pode ser nulo enquanto o evento não tiver realizado financeiro.  
  É usado nos cálculos de **gasto concreto do mês**.

- `status`  
  Situação do evento, com valores possíveis, por exemplo:
  - `planejado`
  - `realizado`
  - `cancelado`

- `observacoes`  
  Campo de texto livre para comentários gerais (opcional).

**Atributos opcionais ligados ao financeiro (se incorporados):**

- `data_pagamento`  
  Data efetiva do pagamento do evento (opcional).

- `observacoes_financeiras`  
  Comentários específicos sobre a parte financeira (opcional).

**Regras associadas:**

- `data`, `descricao`, `responsavel` e `valor_previsto` são obrigatórios na criação.
- `valor_previsto` não pode ser negativo.
- `valor_concreto`, se informado, não pode ser negativo.
- `ano_ref` e `mes_ref` não são editáveis pelo usuário; são sempre derivados de `data`.
- **Eventos não são detalhados por cargo**:  
  o valor previsto/concreto do evento já representa o **total do evento**,  
  possivelmente incluindo vários cargos misturados.
- **Eventos recorrentes** são representados como vários eventos independentes,  
  cada um com sua própria data e seus valores.  
  A lógica de gerar múltiplos eventos recorrentes fica a cargo da aplicação (não da entidade).

---

## 9. Relacionamentos Conceituais

### 9.1. Cargo ↔ OrçamentoMensalCargo

- Um **Cargo** pode aparecer em vários registros de `OrcamentoMensalCargo` (ao longo de vários meses/anos).
- Um `OrcamentoMensalCargo` está ligado a **um único Cargo**.

**Cardinalidade:**

- `Cargo` **1 —— N** `OrcamentoMensalCargo`

---

### 9.2. OrçamentoMensal ↔ OrçamentoMensalCargo

- Um `OrcamentoMensal` (ex.: Jan/2025) possui vários registros de `OrcamentoMensalCargo`  
  (um por Cargo relevante).
- Cada `OrcamentoMensalCargo` está ligado a um único `OrcamentoMensal`.

**Cardinalidade:**

- `OrcamentoMensal` **1 —— N** `OrcamentoMensalCargo`

---

### 9.3. OrçamentoMensal ↔ Evento (via ano/mês)

Não existe, conceitualmente, uma chave estrangeira direta entre `Evento` e `OrcamentoMensal`.  
A associação é feita via `(ano_ref, mes_ref)`:

- Um `OrcamentoMensal` para `(ano=X, mes=Y)` está conceitualmente relacionado com **todos os Eventos** cujo `(ano_ref=X, mes_ref=Y)`.

Isso é importante para:

- Cálculo do **gasto previsto do mês**:
  - soma de `valor_previsto` de todos os Eventos daquele `(ano_ref, mes_ref)`  
    (considerando as regras de status).
- Cálculo do **gasto concreto do mês**:
  - soma de `valor_concreto` dos Eventos daquele `(ano_ref, mes_ref)` que têm valor informado  
    (também considerando regras de status, se definidas).

**Cardinalidade conceitual:**

- Para cada `(ano, mes)` pode haver **um** `OrcamentoMensal` e **vários Eventos** relacionados ao mesmo período.

---

## 10. Regras de Negócio Centrais

### 10.1. Cálculos de orçamento e gastos

**Orçamento do mês**

```text
orcamento_total_mes = soma(valor_total_planejado de todos os OrçamentoMensalCargo do mês)
```

**Gasto previsto do mês**

```text
gasto_previsto_mes = soma(valor_previsto de todos os Eventos do mês (ano_ref, mes_ref) considerados no previsto)
```

Obs.: A inclusão ou não de eventos cancelados no previsto é definida pelas regras de status (seção 10.2).

**Gasto concreto do mês**

```text
gasto_concreto_mes = soma(valor_concreto de todos os Eventos do mês que têm valor_concreto informado e são considerados no concreto)
```

**Saldo previsto**

```text
saldo_previsto = orcamento_total_mes − gasto_previsto_mes
```

**Saldo concreto**

```text
saldo_concreto = orcamento_total_mes − gasto_concreto_mes
```

### 10.2. Regras em relação ao status do evento

Conceitualmente, o sistema pode adotar (e documentar) as seguintes regras:

- **Eventos com status = cancelado**
  - Não participam do gasto previsto (ignorar `valor_previsto` desses eventos nos cálculos de `gasto_previsto_mes`).
  - Idealmente, não deveriam ter `valor_concreto > 0`. Caso tenham, pode-se definir se ainda contam no gasto concreto ou se são ignorados.

- **Eventos com status = planejado**
  - Participam do gasto previsto normalmente.
  - Participam do gasto concreto quando `valor_concreto` for preenchido (mesmo que o status ainda esteja "planejado", se essa for a regra adotada).

- **Eventos com status = realizado**
  - Continuam contando no gasto previsto (mantêm seu `valor_previsto`).
  - Contam no gasto concreto se `valor_concreto` estiver preenchido.

O ponto principal é documentar claramente quais status entram em cada cálculo. A implementação deve seguir a regra escolhida (ex.: ignorar cancelados, considerar planejados e realizados).

### 10.3. Alertas de estouro de orçamento

Ao salvar/editar valor previsto de um evento:

- O sistema calcula o novo `gasto_previsto_mes`.
- Compara com `orcamento_total_mes`.
- Se `gasto_previsto_mes > orcamento_total_mes`:
  - Exibe alerta de estouro de **PREVISTO**, mas não bloqueia o salvamento.

Ao salvar/editar valor concreto de um evento:

- O sistema calcula o novo `gasto_concreto_mes`.
- Compara com `orcamento_total_mes`.
- Se `gasto_concreto_mes > orcamento_total_mes`:
  - Exibe alerta de estouro de **REALIZADO**, mas não bloqueia o salvamento.

Quando não houver orçamento para o mês:

- Eventos e valores concretos são registrados normalmente.
- O sistema exibe mensagens do tipo:
  - "Não há orçamento cadastrado para este mês. Os valores não estão sendo comparados com nenhum orçamento."

### 10.4. Alterações no orçamento depois de eventos já cadastrados

Se um `OrcamentoMensal` ou seus `OrcamentoMensalCargo` forem alterados após eventos já existirem:

- Os eventos permanecem inalterados (valores previstos e concretos não mudam).
- Os próximos cálculos e alertas passam a considerar o novo orçamento daquele mês.

Ou seja, o orçamento é interpretado como "orçamento vigente" para aquele período:

- Atualizar o orçamento muda a base de comparação futura.
- Mas não regrava os valores de eventos nem reinterpreta o passado.

---

## 11. Requisitos Não Funcionais

- **Linguagem:** Python.
- **Modo de execução:** Offline.
- **Interface de usuário (UI):** Aplicação desktop em PySide6 (Qt for Python).
- **Persistência:** SQLite.
- **Desempenho:** Adequado para alguns milhares de registros (meses, eventos, cargos).
- **Usabilidade:**
  - Menu principal com módulos:
    - Configurações
    - Orçamento
    - Calendário/Eventos
    - Financeiro
    - Relatórios
  - Fluxo híbrido:
    - Módulos independentes com mini fluxos dentro deles.

---

## 12. Fundação inicial do projeto

### 12.1. Estrutura de pastas (iniciada)

- `main.py`
- `src/`
  - `domain/`
  - `application/`
  - `infrastructure/`
  - `ui/`
    - `ui/views/`

### 12.2. Dependências iniciais

- **Python:** 3.11+ recomendado.
- **Biblioteca UI:** PySide6 6.10.1 (Qt for Python). Os wheels via `pip` trazem os bindings, mas **não** incluem `shiboken6_generator`; se precisar gerar bindings C++ é necessário baixar o wheel correspondente pelos servidores da Qt (conforme documentação oficial do Qt for Python 6).
- **Ícones:** QtAwesome 1.4.0 (Font Awesome 6; prefixos `fa6`/`fa6s`/`fa6b`).
- **Tema:** módulo `src/ui/theme.py` centraliza as paletas (light/dark) e aplica `QPalette` + `stylesheet` global; basta chamar `apply_theme(app, "light"|"dark")`.

Instalação rápida:

```bash
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

### 12.3. Progresso na fundação

- Janela principal criada em PySide6 com navegação lateral para módulos (placeholders).
- Navegação lateral agora usa ícones Font Awesome 6 via QtAwesome para reforçar a identificação de cada módulo.
- Esquema de cores modular pronto (light/dark) aplicado no `main.py` logo após instanciar `QApplication`.
- Componente de card mensal (`MonthCard`) e `ReportsView` de exemplo exibindo 12 meses com orçamento/previsto/realizado para servir de modelo visual.
- Componentes para calendário: `CalendarEventCard` (item de agenda sem valores) e `CalendarMonthEventsCard` (card por mês contendo lista de eventos), usados em `CalendarView`.
- Placeholders de tela para Configurações, Calendário/Eventos, Financeiro e Relatórios.
- Estrutura de pacotes base criada para domínio, aplicação, infraestrutura e UI.

