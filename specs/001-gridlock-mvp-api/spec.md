# Feature Specification: MVP API The Gridlock

**Feature Branch**: `001-gridlock-mvp-api`  
**Created**: 2026-04-05  
**Status**: Draft  
**Input**: User description: "MVP API The Gridlock: uma api que seguirá o arquitetura .md"

> **Constitution Cross-Cutting Requirements** (apply to EVERY feature in this project):
> - **Principle I — TDD**: Every endpoint/service MUST have failing tests written before
>   implementation begins. Include test tasks first in every user story.
> - **Principle II — JWT**: Every new endpoint MUST apply the shared JWT auth dependency.
>   Explicitly list any route intended to be public and justify it.
> - **Principle III — Performance**: Every endpoint MUST respond in < 200ms (p95). Include
>   a timing assertion in acceptance scenarios and integration tests.
>
> These requirements need not be repeated per story; they are assumed and verified at PR time.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Acesso e Autenticação de Usuários (Priority: P1)

Um novo usuário chega à plataforma sem nenhuma conta. Ele precisa se registrar
fornecendo nome de usuário, e-mail e senha. Após o cadastro, ele faz login com
suas credenciais e recebe um token de acesso que usará em todas as demais
interações com a API. Se tentar acessar qualquer recurso protegido sem o token,
ou com um token expirado, o sistema recusa o acesso imediatamente.

**Why this priority**: Sem autenticação, nenhum outro fluxo da API pode ser
testado ou demonstrado. É o alicerce que desbloqueia todas as histórias seguintes
e é o único ponto de entrada para novos usuários.

**Independent Test**: Pode ser validado inteiramente chamando apenas os endpoints
`/auth/register` e `/auth/login`, e verificando que o token retornado permite
acesso a um endpoint protegido (ex.: `GET /health` com Authorization header).
Entrega valor standalone: um usuário pode se cadastrar e provar que está autenticado.

**Acceptance Scenarios**:

1. **Given** um visitante sem conta, **When** envia nome de usuário, e-mail e senha
   válidos para o registro, **Then** recebe confirmação com seus dados cadastrais
   (sem a senha) e o registro é persistido.
2. **Given** um usuário cadastrado, **When** envia e-mail e senha corretos ao login,
   **Then** recebe um token de acesso válido com tipo `bearer` e prazo de expiração.
3. **Given** um usuário com token válido, **When** acessa qualquer endpoint protegido,
   **Then** o acesso é concedido e a operação é processada normalmente.
4. **Given** qualquer usuário, **When** acessa um endpoint protegido sem token ou com
   token expirado/inválido, **Then** recebe imediatamente uma resposta de acesso negado
   sem que nenhum dado seja exposto.
5. **Given** que já existe um usuário com determinado e-mail ou nome de usuário,
   **When** alguém tenta se registrar com o mesmo e-mail ou nome de usuário,
   **Then** o sistema recusa o registro com mensagem de conflito.

---

### User Story 2 - Gerenciamento do Catálogo de Criaturas (Priority: P2)

Um usuário autenticado quer construir seu arsenal para as batalhas. Ele cria
criaturas personalizadas definindo nome, posição inicial no grid, nível de poder
e ícone visual. Pode listar todas as suas criaturas, consultar uma criatura
específica, atualizar suas propriedades e removê-la quando não for mais necessária.
Nenhum usuário pode ver ou modificar criaturas que pertencem a outro usuário.

**Why this priority**: Criaturas são a matéria-prima obrigatória para criar e
popular arenas. Sem um catálogo de criaturas, a história de simulação (P4) não
pode avançar. CRUD de criaturas é simples o suficiente para validar a arquitetura
de camadas antes de introduzir a lógica de batalha.

**Independent Test**: Pode ser validado inteiramente usando os endpoints de
criaturas com um usuário autenticado, sem precisar de arena ou simulação.
Demonstra criação, listagem, consulta, atualização e remoção de criaturas.

**Acceptance Scenarios**:

1. **Given** um usuário autenticado, **When** cria uma criatura com nome, posição
   inicial (linha e coluna dentro do grid 5×5), poder (inteiro positivo) e ícone
   válidos, **Then** a criatura é persistida e retornada com identificador único.
2. **Given** um usuário autenticado com criaturas cadastradas, **When** solicita
   a lista das suas criaturas com parâmetros de paginação, **Then** recebe apenas
   suas criaturas, ordenadas por data de criação, em blocos paginados.
3. **Given** um usuário autenticado, **When** consulta uma criatura pelo ID,
   **Then** recebe todos os seus atributos se ela lhe pertencer, ou acesso negado
   se pertencer a outro usuário.
4. **Given** uma criatura existente, **When** o dono atualiza qualquer atributo
   com valores válidos, **Then** os novos valores são persistidos e retornados.
5. **Given** uma criatura existente, **When** o dono a remove, **Then** ela é
   eliminada e não aparece mais nas listagens.
6. **Given** um usuário tentando acessar, editar ou remover criatura de outro
   usuário, **When** realiza a operação, **Then** recebe acesso negado sem expor
   dados do outro usuário.

---

### User Story 3 - Criação e Configuração de Arenas (Priority: P3)

Um usuário autenticado quer preparar uma sessão de batalha. Ele cria uma arena
nomeada, depois adiciona criaturas do seu catálogo à arena definindo a sequência
de movimentos de cada uma (máximo de 3 movimentos consecutivos dentre cima, baixo,
esquerda e direita). A arena fica em estado de espera até que a simulação seja
iniciada. O usuário pode listar suas arenas, ver o estado atual de uma arena
(incluindo o grid visual) e remover arenas finalizadas.

**Why this priority**: A arena é o contêiner que agrega criaturas e habilita a
simulação. Precisa ser construída antes da história de batalha, porém as regras
de negócio de arena são mais simples que as de simulação.

**Independent Test**: Pode ser validado criando uma arena, adicionando participantes
e verificando que o estado do grid reflete corretamente as posições iniciais das
criaturas. Nenhuma simulação precisa ser executada.

**Acceptance Scenarios**:

1. **Given** um usuário autenticado, **When** cria uma arena com nome, **Then**
   a arena é criada com grade padrão 5×5, status `pendente` e retorna seus dados.
2. **Given** uma arena em status `pendente`, **When** o dono adiciona uma criatura
   do seu catálogo com sequência de movimentos válida (1 a 3 direções aceitas),
   **Then** a criatura é registrada como participante na posição inicial definida.
3. **Given** uma arena já com uma criatura registrada, **When** o dono tenta
   adicionar a mesma criatura novamente, **Then** o sistema recusa com mensagem
   de conflito.
4. **Given** uma arena com participantes, **When** o dono consulta o detalhe da
   arena, **Then** recebe o estado do grid com os ícones das criaturas em suas
   posições, o placar atual e o status da arena.
5. **Given** uma arena em status diferente de `pendente`, **When** alguém tenta
   adicionar novos participantes, **Then** o sistema recusa com mensagem indicando
   que a arena não está mais em fase de configuração.
6. **Given** um usuário autenticado, **When** solicita listagem de arenas,
   **Then** recebe apenas suas próprias arenas paginadas.

---

### User Story 4 - Simulação de Batalha e Resultados (Priority: P4)

Com a arena configurada, o usuário quer dar início à batalha. Pode optar pela
simulação completa (todos os rounds de uma vez) ou avançar round a round para
acompanhar cada momento da batalha. Em cada round, todas as criaturas se movem
simultaneamente, colisões no mesmo espaço do grid desencadeiam batalhas e a
criatura mais poderosa vence acumulando pontos iguais ao poder somado dos
derrotados. Criaturas eliminadas saem do grid definitivamente. Ao final, o
usuário consulta o placar e o histórico completo de rounds.

**Why this priority**: É a entrega central de valor do produto — sem ela, arenas
e criaturas são apenas dados sem propósito. Depende das histórias P1, P2 e P3
estarem funcionando.

**Independent Test**: Pode ser validado criando um cenário canônico (Dragon,
Goblin, Ogre, Troll, Wizard com as posições e movimentos do documento de
referência), executando a simulação completa e verificando que Dragon termina
com 12 pontos e os demais com 0.

**Acceptance Scenarios**:

1. **Given** uma arena em status `pendente` com ao menos uma criatura participante,
   **When** o dono inicia a simulação completa, **Then** todos os rounds são
   processados, o status da arena muda para `finalizada` e o resultado completo
   com placar final é retornado.
2. **Given** a arena canônica (Dragon 7, Goblin 3, Ogre 5, Troll 4, Wizard 6 —
   posições e movimentos conforme documento de referência), **When** a simulação
   é executada, **Then** Dragon termina com 12 pontos; Goblin, Ogre e Troll com 0.
3. **Given** uma arena `pendente` com participantes, **When** o usuário avança
   round a round, **Then** cada chamada retorna os movimentos daquele round,
   as batalhas ocorridas, o estado do grid após o round e o status atualizado da
   arena (`em andamento` ou `finalizada`).
4. **Given** duas criaturas com o mesmo nível de poder que se encontram na mesma
   célula, **When** a batalha é resolvida, **Then** ambas são eliminadas e nenhuma
   acumula pontos.
5. **Given** uma arena `finalizada`, **When** o usuário solicita o placar,
   **Then** recebe todas as criaturas rankeadas por pontuação, com indicação de
   sobrevivente ou eliminada.
6. **Given** uma arena `finalizada`, **When** o usuário consulta o histórico de
   rounds, **Then** recebe cada round com sumário dos eventos (movimentos e
   resultados de batalhas) e o snapshot do grid correspondente.
7. **Given** uma arena já `finalizada`, **When** alguém tenta iniciar nova
   simulação, **Then** o sistema recusa com mensagem indicando que a arena já
   foi encerrada.
8. **Given** uma criatura que tentaria se mover para fora dos limites do grid
   5×5, **When** o round é processado, **Then** a criatura permanece na borda
   sem erro, sem cruzar o limite.

---

### Edge Cases

- O que acontece quando uma criatura recebe um movimento inválido (ex.: string
  diferente de UP, DOWN, LEFT, RIGHT) ao ser adicionada à arena?
- Como o sistema se comporta se uma arena não tiver nenhum participante e o
  usuário tentar iniciar a simulação?
- O que ocorre se duas criaturas de poder igual e uma terceira de poder maior
  se encontrarem na mesma célula no mesmo round?
- O que acontece quando um usuário tenta acessar arena de outro usuário?
- Como o sistema trata sequências de movimentos com menos de 3 itens (rounds
  além da sequência prevista: criatura fica parada)?

---

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: O sistema DEVE permitir que visitantes criem contas fornecendo
  nome de usuário único, e-mail único e senha.
- **FR-002**: O sistema DEVE validar credenciais e emitir tokens de acesso
  com prazo de expiração configurável via variável de ambiente.
- **FR-003**: O sistema DEVE proteger todos os endpoints exceto registro,
  login e verificação de disponibilidade, exigindo token de acesso válido.
- **FR-004**: O sistema DEVE armazenar senhas de forma não reversível.
- **FR-005**: Usuários DEVEM ser capazes de criar, consultar, listar, atualizar
  e remover suas próprias criaturas.
- **FR-006**: Criaturas DEVEM ter nome (texto), posição inicial na grade (linha
  e coluna, inteiros não negativos dentro dos limites da arena), nível de poder
  (inteiro positivo) e identificador visual (ícone).
- **FR-007**: O sistema DEVE impedir que um usuário acesse, modifique ou remova
  criaturas pertencentes a outro usuário.
- **FR-008**: Usuários DEVEM ser capazes de criar arenas nomeadas com grade 5×5.
- **FR-009**: Usuários DEVEM poder adicionar criaturas do seu catálogo a uma
  arena, associando uma sequência de até 3 movimentos (UP, DOWN, LEFT, RIGHT).
- **FR-010**: O sistema DEVE impedir adição de novos participantes em arenas
  que não estejam em status `pendente`.
- **FR-011**: O sistema DEVE impedir adição da mesma criatura mais de uma vez
  na mesma arena.
- **FR-012**: Usuários DEVEM poder iniciar a simulação completa de uma arena
  `pendente`, obtendo todos os rounds e o placar final em uma única resposta.
- **FR-013**: Usuários DEVEM poder avançar a simulação round a round em arenas
  `pendentes` ou `em andamento`.
- **FR-014**: O sistema DEVE resolver batalhas quando múltiplas criaturas
  chegam à mesma célula: a de maior poder vence e acumula a soma dos poderes
  das derrotadas; em empate de poder máximo entre duas ou mais, todas são eliminadas
  sem pontuação.
- **FR-015**: O sistema DEVE respeitar os limites do grid 5×5, mantendo criaturas
  nas células de borda quando um movimento as levaria para fora.
- **FR-016**: O sistema DEVE persistir o histórico de cada round (movimentos,
  batalhas e snapshot do grid) e disponibilizá-lo mediante consulta.
- **FR-017**: O sistema DEVE expor um endpoint de verificação de disponibilidade
  que confirme conexão com o banco de dados sem exigir autenticação.
- **FR-018**: Nenhuma secret (chave JWT, credencial de banco) DEVE existir
  hard-coded no código; todas as configurações sensíveis DEVEM ser carregadas
  de variáveis de ambiente.

### Key Entities

- **Usuário**: Titular de conta na plataforma. Possui credenciais de acesso,
  um catálogo de criaturas e arenas criadas por ele. Identificado por ID único,
  nome de usuário único e e-mail único.
- **Criatura**: Unidade de batalha pertencente a um usuário. Possui nome, posição
  inicial (linha, coluna), nível de poder e ícone. Pode participar de múltiplas
  arenas em momentos distintos.
- **Arena**: Sessão de batalha criada por um usuário. Possui nome, grade 5×5 e
  ciclo de vida: `pendente` → `em andamento` → `finalizada`. Contém um conjunto
  de participantes.
- **Participante de Arena**: Associação entre uma criatura e uma arena. Armazena
  a sequência de movimentos atribuída, posição atual na grade, pontuação acumulada
  e status de sobrevivência.
- **Round de Batalha**: Registro imutável de um turno da simulação. Armazena os
  movimentos de todas as criaturas, batalhas ocorridas e o snapshot do grid
  resultante.

---

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Todos os endpoints respondem em menos de 200ms no percentil p95
  sob condições normais de operação — verificado por assertions automáticas nos
  testes de integração.
- **SC-002**: 100% dos endpoints protegidos rejeitam requisições sem token ou
  com token inválido/expirado — verificado pela suíte de testes de segurança.
- **SC-003**: A simulação do cenário canônico (Dragon, Goblin, Ogre, Troll,
  Wizard com posições e movimentos de referência) produz Dragon com 12 pontos e
  demais com 0 — verificado por teste de integração determinístico.
- **SC-004**: Cobertura de testes ≥ 80% das linhas de código — verificado pelo
  relatório de cobertura gerado a cada execução da suíte.
- **SC-005**: Nenhum secret está presente no código-fonte ou histórico de commits
  — verificado por varredura automatizada de padrões de secret no pipeline.
- **SC-006**: 100% dos endpoints do catálogo de criaturas aplicam verificação de
  propriedade, retornando acesso negado para recursos de outros usuários —
  verificado pela suíte de testes de autorização.
- **SC-007**: A API mantém funcionamento correto durante toda a sequência de
  3 rounds para qualquer combinação de criaturas dentro dos limites do grid —
  verificado por testes de propriedade com inputs variados.

---

## Assumptions

- A plataforma será usada por desenvolvedores e testadores internos no MVP; não
  há requisito de suporte a grandes volumes de usuários simultâneos nesta fase.
- A grade tem tamanho fixo 5×5 em todas as arenas no MVP; configuração dinâmica
  de tamanho é fora de escopo.
- Cada arena suporta no máximo 5 criaturas (uma por célula de partida), refletindo
  o cenário de referência do documento de arquitetura.
- A sequência de movimentos de cada criatura tem exatamente 3 passos; criaturas
  com menos de 3 movimentos ficam paradas nos rounds excedentes.
- Não há funcionalidade de recuperação de senha no MVP; e-mail de verificação
  e redefinição de senha são fora de escopo.
- O banco de dados MySQL é provisionado exclusivamente via Docker Compose conforme
  especificado no documento de arquitetura; não há suporte a outros bancos no MVP.
- O documento `docs/arquitetura.md` é a fonte de verdade para decisões técnicas,
  estrutura de diretórios, schemas de banco e contratos de API.

