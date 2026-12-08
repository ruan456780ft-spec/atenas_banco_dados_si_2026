# Relatório NF3 - Loja Cerrado

Aluno: Henrique Martins Silva
Colaborador: Matheus Martins Silva
Curso: Sistemas de Informação
Disciplina: Banco de Dados
Professor: Luis Vinicius
Data: 08/12/2026
Commit inicial: c85cbf3

Relatório individual elaborado com base nos códigos, experimentos e resultados compartilhados durante a atividade em dupla com Matheus Martins Silva.

## 1. Preparação do ambiente

Para realizar as atividades, utilizamos o GitHub Codespaces
com Docker, MySQL e Python.

Versões utilizadas:
- MySQL 8.4.13
- Python 3.14.2
- Docker 29.9.2
- Docker Compose 5.6.1
- Redis 7.4
- PyMySQL 1.1.1
- ZODB 6.4

Após configurar o ambiente, conseguimos acessar o banco de
dados e executar os scripts disponibilizados.

Na inspeção inicial, encontramos 5 clientes, 5 pedidos,
5 produtos, 9 itens, 4 clientes PF, 1 cliente PJ e
3 endereços de entrega.

O mecanismo de armazenamento utilizado foi o InnoDB,
com isolamento padrão REPEATABLE READ.

### Comparação entre bancos de dados

O MySQL e o PostgreSQL trabalham com uma arquitetura
cliente-servidor e permitem o acesso de vários usuários.

O SQLite trabalha diretamente com um arquivo local,
sendo mais indicado para aplicações menores que não
precisam de muitos acessos simultâneos de escrita.

O InnoDB oferece suporte a transações, chaves estrangeiras
e controle de concorrência.

### Teste com arquivos CSV

Executamos o arquivo labs/arquivos.py e observamos que a
cliente Ana aparecia com duas cidades diferentes:
Paracatu e Catalão.

Isso aconteceu devido à repetição dos dados. Em um banco
relacional normalizado, a cidade pode ser armazenada
em um único cadastro, evitando essa inconsistência.

Uma consulta ao banco passa pela conexão do cliente,
autenticação, análise do SQL, otimização e execução.
O InnoDB utiliza páginas de dados, memória e logs
para realizar as operações.

## 2. Modelagem e integridade

O banco da Loja Cerrado possui relacionamentos entre
clientes, pedidos, produtos e endereços.

Modelo lógico:

- CLIENTE: PK cid.
- PEDIDO: PK pid e FK cid.
- PRODUTO: PK rid.
- ITEM: PK composta por pid e rid, ambos FKs.
- ENDERECO_ENTREGA: PK composta por cid e seq.
- CLIENTE_PF: cid como PK e FK.
- CLIENTE_PJ: cid como PK e FK.

Cardinalidades:

- CLIENTE 1:N PEDIDO.
- PEDIDO N:N PRODUTO, utilizando ITEM.
- CLIENTE 1:N ENDERECO_ENTREGA.

Um cliente pode não possuir pedidos, mas cada pedido
deve estar relacionado a exatamente um cliente.

ITEM é uma entidade associativa. ENDERECO_ENTREGA
é uma entidade fraca, pois depende do cliente para
sua identificação. PEDIDO é uma entidade forte,
pois possui sua própria chave primária.

### Testes realizados

Tentei cadastrar um pedido para um cliente inexistente.
O MySQL retornou o erro 1452 de chave estrangeira.

Também tentei cadastrar um endereço com uma chave
composta repetida. O banco retornou o erro 1062.

Ao tentar inserir um item com quantidade zero,
o banco retornou o erro 3819 devido ao CHECK.

Foi possível cadastrar dois pedidos para o mesmo
cliente, confirmando o relacionamento 1:N.

Nos testes de especialização, conseguimos cadastrar um
cliente como PF e PJ ao mesmo tempo. Também conseguimos
cadastrar um cliente sem nenhum subtipo.

Isso demonstra que as chaves estrangeiras não garantem
sozinhas a totalidade e a disjunção.

Uma possível solução seria controlar o cadastro dentro
de uma transação, bloqueando o registro do cliente e
validando a existência de exatamente um subtipo.

Da mesma forma, um pedido concluído deve possuir pelo
menos um item. Essa regra precisa de uma validação
adicional, pois a chave estrangeira não garante isso.

Os registros temporários dos testes foram desfeitos
utilizando ROLLBACK.

## 3. Normalização

### 3.1 Primeira Forma Normal (1FN)

Criamos a tabela EX_VENDA_1FN para separar os produtos
e suas quantidades em registros individuais.

Foram inseridos dois itens do pedido 101:
produto 10 com quantidade 1 e produto 20 com
quantidade 2.

A chave utilizada foi (pid, rid).

Dependências:
- pid determina cid.
- cid determina nome e cidade.
- (pid, rid) determina quantidade.

A tabela passou a possuir valores atômicos, mas ainda
apresenta repetição dos dados do cliente e dependências
que precisam ser tratadas nas próximas formas normais.

### 3.2 Segunda Forma Normal (2FN)

Criamos as tabelas EX_ALUNO, EX_CURSO e EX_MATRICULA.

Na estrutura original, a chave candidata era formada
pela matrícula do aluno e pelo código do curso.

O nome do aluno dependia somente da matrícula,
enquanto o nome do curso dependia somente do código.
Essas dependências parciais violavam a 2FN.

A situação da matrícula permaneceu na tabela de
associação, pois depende dos dois identificadores.

Cadastrei dois alunos, dois cursos e quatro matrículas.

Utilizamos JOIN para reconstruir os dados e obtivemos
quatro registros.

Atualizei o nome de Matheus para Matheus Martins
em apenas um registro. A alteração apareceu nas
duas matrículas relacionadas a ele.

Ao repetir uma inserção, o banco retornou o erro
1062, impedindo a duplicação das chaves primárias.

### 3.3 Terceira Forma Normal (3FN)

Criamos as tabelas EX_CLIENTE e EX_PEDIDO.

Na estrutura original, pid era a chave candidata.

Dependências:
- pid determina cid e status.
- cid determina nome e cidade.

Existia uma dependência transitiva entre o pedido
e os dados pessoais do cliente.

Separamos essas informações em duas tabelas e utilizamos
uma chave estrangeira para manter o relacionamento.

Cadastrei dois clientes e três pedidos.

Depois alteramos a cidade da cliente Ana de Catalão
para Goiânia. A mudança apareceu nos dois pedidos
relacionados a ela, sem precisar alterar cada pedido.

Essa organização evita problemas de atualização,
inserção e exclusão de dados repetidos.

### 3.4 Forma Normal de Boyce-Codd (BCNF)

Criamos as tabelas EX_PROFESSOR_DISCIPLINA e
EX_ALUNO_PROFESSOR.

Na relação original, as chaves candidatas eram:
(aluno, disciplina) e (aluno, professor).

As dependências eram:
- (aluno, disciplina) determina professor.
- professor determina disciplina.

A relação atendia à 3FN, mas não à BCNF, pois
professor não era uma superchave.

A separação permite reconstruir os registros válidos
por meio de JOIN, sem perda de informação.

No teste, conseguimos associar o aluno Matheus a dois
professores da disciplina Banco de Dados.

A consulta com GROUP BY e HAVING retornou dois
professores para o mesmo aluno e disciplina.

Isso mostrou que a decomposição não preservou todas
as dependências apenas com as restrições locais.

Uma validação adicional é necessária para impedir
essa situação. Desfizemos a inserção com ROLLBACK.

### Estruturas criadas

As oito tabelas foram exportadas para o arquivo
sql/10_normalizacao.sql.

Todas utilizam InnoDB e utf8mb4_unicode_ci.

O uso de INT é adequado para identificadores e
quantidades. DECIMAL é indicado para valores
monetários, evitando imprecisões de ponto flutuante.

NOT NULL permite exigir o preenchimento dos campos
obrigatórios. O utf8mb4 permite armazenar caracteres
Unicode, enquanto a collation define regras de
comparação e ordenação dos textos.

## 4. DDL, DML e filtros

Executamos o script sql/02_ddl_dml.sql e realizamos
testes complementares de manipulação de dados.

Na consulta com AND, apenas o Monitor foi retornado,
pois possuía preço acima de 500 e saldo positivo.

Na consulta com OR, foram retornados os cinco produtos,
pois bastava atender a uma das condições.

Também alteramos temporariamente o preço do Teclado
de 150 para 160.

Antes da alteração, consultamos o registro utilizando
o mesmo WHERE do UPDATE.

O ROW_COUNT retornou 1, indicando uma linha alterada.
Depois utilizamos ROLLBACK para desfazer a alteração.

Resultados dos filtros:

- Cidade igual a Catalão: 3 clientes.
- IN entre Catalão e Paracatu: 4 clientes.
- BETWEEN 10 e 30: 3 produtos.
- LIKE A%: retornou Ana.
- IS NULL: nenhum registro.

Na paginação com LIMIT e OFFSET, a primeira página
retornou Ana e Carla. A segunda retornou Eva e Diego.

O ORDER BY cidade,cid foi utilizado para manter
uma ordenação definida.

DELETE remove registros e pode utilizar WHERE.
TRUNCATE remove todos os registros da tabela.
DROP remove a própria estrutura da tabela.

No MySQL, operações DDL como DROP e TRUNCATE
normalmente provocam commit implícito e não podem
ser desfeitas com um ROLLBACK comum.


## 5. Consultas SQL

Executamos o arquivo sql/03_consultas.sql para analisar
os dados da Loja Cerrado.

Utilizamos SELECT, JOIN, LEFT JOIN, GROUP BY, HAVING,
subconsultas e funções de agregação.

O INNER JOIN retornou os clientes que possuíam
pedidos relacionados.

Com LEFT JOIN, conseguimos incluir clientes sem pedidos
concluídos, como Diego e Eva.

Ao colocar a condição de status no ON, os clientes
sem pedidos concluídos permaneceram no resultado.
Quando utilizamos a condição no WHERE, esses clientes
foram excluídos.

### Faturamento por cliente

| Cliente | Total concluído |
|---|---:|
| Ana | R$ 310,00 |
| Bruno | R$ 980,00 |
| Carla | R$ 1.130,00 |
| Diego | R$ 0,00 |
| Eva | R$ 0,00 |

Utilizamos LEFT JOIN, SUM e COALESCE para considerar
também os clientes sem faturamento.

O resultado geral foi:

- 3 pedidos concluídos.
- 7 linhas de itens nesses pedidos.
- Faturamento de R$ 2.420,00.
- Ticket médio de R$ 806,67.

O ticket médio foi calculado agrupando primeiro os
itens de cada pedido e depois calculando a média
dos valores encontrados.

Os pedidos com total superior a R$ 500,00 foram
o pedido 104, com R$ 1.130,00, e o pedido 103,
com R$ 980,00.

WHERE filtra os registros antes do agrupamento.
HAVING permite filtrar os resultados agrupados.

### Produtos sem vendas

Utilizamos NOT EXISTS para consultar os produtos
que nunca foram vendidos em pedidos concluídos.

O resultado foi Cadeira e Mesa.

Consulta utilizada:

```sql
SELECT p.rid, p.descricao
FROM PRODUTO p
WHERE NOT EXISTS (
    SELECT 1
    FROM ITEM i
    JOIN PEDIDO ped ON ped.pid = i.pid
    WHERE i.rid = p.rid
    AND ped.status = 'CONCLUIDO'
);
```

Também consultamos os produtos que nunca apareceram
em nenhum ITEM. Nesse caso, somente Mesa foi
retornada.

Testamos a expressão 10 NOT IN (20, NULL).
O resultado foi NULL, demonstrando que a presença
de valores nulos pode afetar o resultado do NOT IN.

NOT EXISTS é uma alternativa adequada para verificar
a ausência de registros relacionados.
Álgebra relacional
A consulta dos clientes de Catalão utiliza seleção
para filtrar a cidade e projeção para escolher
os atributos apresentados.

A consulta de produtos nunca vendidos em pedidos
concluídos envolve junção entre ITEM e PEDIDO,
seleção pelo status, projeção dos produtos e
diferença em relação ao conjunto de produtos.
## 6. Consultas complementares e Python

O filtro de cidade passou a ser opcional. Sem filtro, a consulta retornou cinco clientes. Com o filtro de Catalao, retornou tres clientes. A paginacao funcionou corretamente e o teste de SQL Injection nao retornou registros.

Executamos o arquivo sql/04_complementos.sql.

Utilizamos CTE, funções de janela, CASE, COALESCE
e operações de união.

O ranking dos pedidos concluídos apresentou:
1. Pedido 104: R$ 1.130,00.
2. Pedido 103: R$ 980,00.
3. Pedido 101: R$ 310,00.
As funções de janela permitem realizar cálculos
sem reduzir as linhas da mesma maneira que GROUP BY.

CASE foi utilizado para classificar os pedidos
de acordo com sua situação.

COALESCE permitiu substituir valores NULL por zero.

UNION elimina resultados repetidos, enquanto
UNION ALL mantém todas as ocorrências.
Integração com Python
Utilizamos o PyMySQL para conectar o Python ao banco.

A consulta pela cidade de Catalão retornou Ana,
Carla e Eva.

Também testamos uma entrada simulando SQL Injection.
Nenhum registro foi retornado, pois a entrada foi
tratada como parâmetro da consulta.

Modifiquei o arquivo scripts/sql_python.py para
adicionar paginação e opções de ordenação.

Foram adicionados os parâmetros:
- --cidade
- --limite
- --pagina
- --ordem
O limite permitido ficou entre 1 e 100 registros.

A ordenação utiliza uma lista de opções permitidas,
evitando inserir diretamente qualquer texto no SQL.

Nos testes, a primeira página retornou Ana e Carla.
A segunda página retornou Eva.

O Python executa SQL por meio de um driver.
Isso é diferente da sintaxe EXEC SQL, que utiliza
um mecanismo de pré-compilação.
Procedimento armazenado
Criamos o procedimento listar_saldo:
```sql
CREATE PROCEDURE listar_saldo(IN minimo INT)
BEGIN
    SELECT rid, descricao, saldo
    FROM ESTOQUE
    WHERE saldo >= minimo
    ORDER BY rid;
END
```

Utilizamos DELIMITER durante a criação no cliente MySQL
para permitir os comandos internos do procedimento.

O teste CALL listar_saldo(5) retornou três produtos:
Teclado, Mouse e Monitor.

O teste CALL listar_saldo(10) retornou dois produtos:
Teclado e Mouse.

O procedimento fica armazenado no servidor e pode
ser chamado novamente por diferentes aplicações.
## 7. Views, triggers e segurança
Executamos o arquivo sql/05_views_triggers.sql.

A view V_VENDAS_CONCLUIDAS apresentou os pedidos
101, 103 e 104 com seus respectivos valores.

Uma view comum representa uma consulta armazenada,
sem manter necessariamente uma cópia física dos
resultados.
Trigger de auditoria
O trigger tr_estoque_auditoria registra alterações
no saldo dos produtos.

Ele armazena o saldo anterior, o novo saldo, a conta
responsável e o horário da alteração.

Realizamos dois testes de transação.

No primeiro, alteramos o saldo de 10 para 11 e
executamos COMMIT.

O registro de auditoria 28 permaneceu armazenado.

No segundo, alteramos o saldo de 11 para 12.

O registro 29 apareceu na auditoria durante a
transação, mas desapareceu após o ROLLBACK.

O saldo voltou para 11 e depois foi restaurado
para 10.

Isso demonstrou que a auditoria também participa
da transação do InnoDB.

CHECK pode validar condições de uma linha.
Triggers podem automatizar ações relacionadas a
eventos do banco. A aplicação pode implementar
regras de negócio mais complexas.
Permissões de acesso
Realizamos testes utilizando o usuário leitor_nf3.

O usuário conseguiu consultar os produtos e a view
de vendas concluídas.

Ao tentar consultar o CPF dos clientes, recebeu
o erro 1142 de acesso negado.

Utilizamos SHOW GRANTS para verificar as permissões.

Depois executamos REVOKE para remover temporariamente
o acesso à view.

A consulta foi bloqueada com o erro 1142.

Utilizamos GRANT para restaurar a permissão e a
consulta voltou a funcionar.

Esses testes demonstraram a importância de conceder
somente as permissões necessárias para cada usuário.

SQL SECURITY DEFINER utiliza os privilégios do
definidor do objeto, enquanto INVOKER utiliza os
privilégios de quem executa a consulta.

Em um ambiente real, também é importante proteger
as conexões, revisar permissões e trocar credenciais
quando necessário.
## 8. Transações e concorrência
Utilizamos duas sessões do MySQL para simular acessos
simultâneos ao estoque.

As conexões utilizadas foram:
- Terminal A: 302.
- Terminal B: 336.
Também utilizamos um terceiro terminal para analisar
os bloqueios durante uma transação.
Propriedades ACID
Atomicidade: a transação deve ser concluída por
inteiro ou desfeita.

Consistência: as operações devem respeitar as
restrições e regras aplicáveis ao banco.

Isolamento: controla a interação entre transações
executadas simultaneamente.

Durabilidade: os dados confirmados devem permanecer
armazenados conforme as garantias de persistência.Leitura suja
Com READ UNCOMMITTED, o terminal B conseguiu
visualizar o saldo 99 antes da confirmação.

Após o ROLLBACK do terminal A, o saldo voltou
para 10.

Com READ COMMITTED, o terminal B apresentou
10 nas duas consultas.
Leitura não repetível
Com READ COMMITTED, a primeira consulta retornou 10.

Após a alteração confirmada pelo terminal B,
a segunda consulta retornou 15.

Com REPEATABLE READ, as duas consultas retornaram
10, mantendo a visão consistente dos dados.
Leitura fantasma
Com READ COMMITTED, a primeira consulta retornou
os produtos 30 e 40.

Após a inserção realizada pelo terminal B,
a segunda consulta retornou 30, 40 e 99.

Com REPEATABLE READ, as duas consultas da mesma
transação retornaram somente 30 e 40.

Após o COMMIT, o registro 99 passou a aparecer.
Atualização perdida
Os dois terminais consultaram o saldo inicial de 10.

Cada um calculou e gravou o valor 9.

O saldo final ficou em 9, mesmo após duas operações.

Corrigi o problema utilizando:
```sql
UPDATE ESTOQUE
SET saldo=saldo-1
WHERE rid=10 AND saldo>=1;
```

As duas atualizações retornaram ROW_COUNT igual a 1.
O saldo final ficou em 8.
Bloqueio pessimista
Utilizamos SELECT FOR UPDATE para bloquear um registro.

O terminal B aguardou a liberação do bloqueio.
A atualização levou 9,89 segundos para retornar.

Após as duas operações, o saldo ficou em 8.

Em um teste adicional, utilizamos o terceiro terminal
para consultar os registros internos do InnoDB.

A transação 2164 mantinha o bloqueio exclusivo.
A transação 2165 estava aguardando.

O Performance Schema apresentou os estados
GRANTED e WAITING.

O segundo comando levou 17,50 segundos para retornar.
Deadlock
O terminal A bloqueou o produto 10 e tentou
acessar o produto 20.

O terminal B bloqueou o produto 20 e tentou
acessar o produto 10.

O MySQL identificou o ciclo de espera e retornou
o erro 1213 no terminal B.

O terminal A conseguiu continuar após 8,17 segundos.

Consultamos SHOW ENGINE INNODB STATUS e confirmamos
que a transação 2156 foi cancelada.

As transações foram encerradas com ROLLBACK.

Uma forma de reduzir deadlocks é adquirir os
bloqueios sempre na mesma ordem, manter transações
curtas e realizar novas tentativas com limite.
Starvation e MVCC
Starvation ocorre quando uma transação sofre
adiamentos repetidos e não consegue avançar.

Um exemplo hipotético seria uma transação T1
aguardando enquanto T2, T3 e T4 conseguem acessar
o recurso antes dela repetidamente.

Para reduzir esse problema, seria importante
monitorar o tempo de espera, limitar tentativas
e evitar transações excessivamente longas.

Esse cenário foi analisado teoricamente, sem
reprodução controlada no laboratório.

MVCC permite manter diferentes versões dos dados.
Com isso, consultas consistentes podem visualizar
uma versão anterior enquanto outra transação
realiza uma atualização.

Isso não significa que todas as operações sejam
livres de bloqueios.
Reserva de estoque
Executamos o script scripts/reservar.py com o produto
10 e quantidade 1.

O programa retornou a reserva 2 como confirmada.

O script realiza a redução do estoque e a criação
da reserva dentro da mesma transação.

Caso não exista saldo suficiente ou ocorra um erro,
a transação é desfeita.

O código ainda pode receber melhorias para realizar
novas tentativas após deadlocks e timeouts.

Também não possui controle de idempotência.
Repetir uma solicitação confirmada pode criar
uma nova reserva.


## 9. Índices e desempenho

Executamos o script sql/07_preparar_indices.sql,
que criou uma tabela com 100 mil registros para
analisar o desempenho das consultas.

Antes da criação do índice, o banco realizou uma
varredura completa da tabela e uma ordenação.

Depois da criação do índice composto
ix_cliente_status_data, o banco passou a utilizar
uma busca pelo índice.

Resultados observados:

| Informação | Sem índice | Com índice |
|---|---:|---:|
| Tempo final do plano | 22,7 ms | 0,0159 ms |
| Registros retornados | 33 | 33 |
| Estratégia | Table scan | Covering index lookup |

O índice foi criado utilizando as colunas cid,
status, criado_em e id.

A ordem das colunas permite aproveitar os filtros
por cliente e status, além da ordenação por data.

Os índices melhoram determinadas consultas, mas
também ocupam espaço e aumentam o custo de inserções,
atualizações e exclusões.

A comparação foi realizada no ambiente do laboratório.
Os tempos podem variar conforme os dados, a memória
e as condições de execução.

Não realizamos uma comparação controlada entre
cache frio e cache quente.

### Funcionamento interno do InnoDB

Executamos o arquivo sql/08_motor.sql para consultar
as informações internas do banco.

Resultados encontrados:

- Buffer Pool: 128 MiB.
- Total de páginas: 8192.
- Páginas de dados: 5027.
- Páginas livres: 3165.
- innodb_flush_log_at_trx_commit: 1.
- sync_binlog: 1.

O Buffer Pool mantém páginas de dados e índices
na memória, reduzindo acessos ao armazenamento.

O redo log permite recuperar alterações após
uma falha.

O undo log permite desfazer alterações e acessar
versões anteriores dos dados.

O WAL estabelece que as informações necessárias
à recuperação sejam registradas antes da gravação
definitiva das páginas modificadas.

O checkpoint ajuda a estabelecer um ponto de
referência para o processo de recuperação.

O binary log registra eventos utilizados em
replicação e recuperação até determinado momento.

Shadow paging é outra abordagem de recuperação
que utiliza versões de páginas, diferente do
mecanismo de logs utilizado pelo InnoDB.

Esses conceitos foram analisados sem simular uma
falha abrupta do servidor.


### Comparação de consultas por data

Criamos o índice ix_data na coluna criado_em.

Comparei duas consultas referentes a janeiro de 2026.

A consulta utilizando YEAR e MONTH percorreu
100 mil registros e levou 38,6 ms.

A consulta utilizando um intervalo de datas
percorreu 10.353 registros e levou 4,73 ms.

As duas consultas retornaram 10.353 registros.

Nesse teste, a consulta por intervalo foi cerca
de 8,16 vezes mais rápida, pois conseguiu utilizar
uma faixa específica do índice.

Os tempos representam as medições realizadas
no ambiente do laboratório.

## 10. Backup e recuperação

Executamos o script scripts/backup.sh para criar
uma cópia do banco de dados.

Arquivo gerado:

backups/loja_20261207T194915Z.sql

Utilizamos o script scripts/restaurar.sh para
restaurar o backup em uma base separada.

A verificação de integridade retornou OK.

Resultados da restauração:

- 5 clientes.
- 9 itens.
- Valor total de R$ 4.220,00.
- Tempo SQL de restauração: 1 segundo.

Também realizamos um teste adicional para verificar
se o backup continha alterações posteriores.

Cadastrei um cliente fictício com cid 99 e nome
Teste Backup na base original.

Depois restaurei novamente o backup antigo na base
loja_restore_20261207210400_25367.

O cliente apareceu na base original, mas não
apareceu na base restaurada.

Após o teste, removemos o cliente fictício e confirmamos
que a base original voltou a possuir cinco clientes.

Esse teste demonstrou que o backup representa
o estado dos dados no momento em que foi criado.

### RPO e RTO

RPO representa a quantidade de dados que uma
empresa aceita perder em caso de falha.

RTO representa o tempo aceitável para recuperar
o funcionamento do sistema.

O tempo de um segundo observado corresponde
apenas à restauração SQL deste laboratório.

Em um ambiente real, seria necessário considerar
também a identificação da falha, a recuperação
dos arquivos e a validação do sistema.

Para melhorar a recuperação, seria importante
realizar backups periódicos, manter cópias externas,
utilizar criptografia e testar as restaurações.

A recuperação até determinado momento pode ser
realizada utilizando um backup consistente e os
eventos posteriores do binary log.

Também é necessário considerar procedimentos,
views, triggers, permissões e outras dependências
do banco.

## 11. Projeto físico e administração

O modelo físico utiliza tabelas relacionais,
chaves primárias, chaves estrangeiras, restrições
e índices.

O InnoDB foi utilizado por oferecer suporte a
transações e integridade referencial.

A escolha dos índices deve considerar as consultas
mais frequentes e o custo das operações de escrita.

Uma proposta de divisão de permissões seria:

| Perfil | Permissões propostas |
|---|---|
| Leitor | Consultar produtos e relatórios |
| Estoque | Consultar e realizar operações de estoque |
| Administrador | Administrar estruturas e permissões |

Os testes práticos foram realizados com o usuário
leitor e a conta administrativa do laboratório.

Os demais perfis representam propostas de organização.

Para concluir um pedido, a aplicação deve verificar
se existe pelo menos um item associado.

Essa validação deve ocorrer dentro de uma transação,
bloqueando o pedido e coordenando alterações nos itens
para impedir inconsistências durante acessos simultâneos.

Também é importante manter backups, monitorar
consultas lentas, revisar permissões e acompanhar
o funcionamento do banco.

## 12. Bancos distribuídos e outros modelos

### Bancos distribuídos

Executamos o arquivo labs/distribuido.py.

Na simulação, alteramos a cidade da cliente Ana
no banco primário.

Antes da propagação, a réplica ainda apresentava
a cidade Catalão.

Depois da propagação, a réplica apresentou
Cidade corrigida.

Isso demonstrou que uma réplica pode apresentar
informações desatualizadas temporariamente.

A simulação também apresentou uma consulta global
com os cinco clientes.

O particionamento divide os dados entre diferentes
partes, enquanto a replicação mantém cópias dos dados.

Sharding distribui partes dos dados entre diferentes
servidores.

Uma estratégia possível seria distribuir os clientes
utilizando o resto da divisão do cid por dois.

Manter os pedidos junto aos respectivos clientes
pode reduzir consultas entre diferentes servidores.

Quando uma parte do sistema fica indisponível,
uma consulta global pode retornar resultados
incompletos ou precisar aguardar.

Uma leitura realizada logo após uma gravação pode
ser direcionada ao primário para evitar dados antigos.

O protocolo de confirmação em duas fases coordena
transações entre participantes, enquanto operações
de compensação podem desfazer efeitos de etapas
anteriores em processos distribuídos.

O experimento foi uma simulação local, e não uma
implantação real em servidores distribuídos.

### Banco orientado a objetos

Executamos duas vezes o arquivo labs/objetos.py,
utilizando ZODB.

O programa apresentou a classe ClientePJ, identidade
persistente e referências compartilhadas.

As identidades exibidas foram:

- 0000000000000001.
- 0000000000000004.

Nos dois testes, a referência compartilhada foi
confirmada e a operação abort restaurou o nome.

A identidade de um objeto não depende somente da
igualdade dos valores de seus atributos.

Bancos orientados a objetos permitem persistir
objetos e seus relacionamentos diretamente.

Um ORM realiza o mapeamento entre objetos da
aplicação e estruturas do banco relacional,
não sendo necessariamente um banco de objetos.

### Documentos JSON

Executamos o arquivo sql/09_json_grafos.sql.

A consulta apresentou um documento JSON da
cliente Ana com identificador, nome, cidade e
uma lista de preferências.

As preferências encontradas foram Informatica
e Moveis.

O modelo de documentos permite representar
informações com estruturas flexíveis.

Um exemplo de utilização seria um catálogo de
produtos com características diferentes para
cada categoria.

O teste utilizou JSON dentro do MySQL, e não
um banco de documentos independente.

### Grafos

O mesmo script utilizou uma consulta recursiva
para percorrer relacionamentos.

Partindo do registro 1, foram encontrados:

- Registro 2, profundidade 1.
- Registro 4, profundidade 1.
- Registro 3, profundidade 2.
- Registro 5, profundidade 2.

Grafos são úteis para representar conexões,
como redes sociais e recomendações.

Em consultas recursivas, é necessário controlar
ciclos e limitar a profundidade quando necessário.

O experimento foi realizado com SQL e CTE
recursiva, não com um banco de grafos nativo.

### Redis

Inicializei o Redis 7.4 utilizando Docker Compose.

O teste PING retornou PONG.

Armazenei um saldo inicial de 10 utilizando SET.

O comando GET retornou 10.

Utilizamos DECRBY para reduzir duas unidades,
obtendo o saldo 8.

Também criamos uma sessão fictícia com expiração
de 60 segundos.

O comando TTL retornou 60.

O Redis utiliza o modelo chave-valor e pode ser
aplicado em cache, sessões e contadores.

O saldo criado no Redis foi apenas um exemplo
e não estava integrado ao estoque do MySQL.

A persistência por AOF não substitui uma estratégia
completa de backup e recuperação.

### Comparação dos modelos

| Modelo | Possível aplicação |
|---|---|
| Relacional | Pedidos, clientes e controle financeiro |
| Orientado a objetos | Persistência de objetos relacionados |
| Documentos | Catálogos com atributos variados |
| Chave-valor | Cache e sessões |
| Grafos | Redes e recomendações |
| Distribuído | Divisão e replicação de dados |

A escolha depende das necessidades da aplicação,
do volume de dados e das regras de consistência.

## 13. Arquivos modificados e resultados

Arquivos criados ou modificados durante a atividade:

- docs/relatorio.md: preenchimento do relatório
  com os resultados e explicações das atividades.

- scripts/sql_python.py: inclusão de paginação,
  validação de limites e ordenação por opções
  permitidas.

- sql/10_normalizacao.sql: exportação da estrutura
  das oito tabelas criadas na normalização.

Os scripts originais dos demais laboratórios foram
utilizados para a execução dos experimentos.

Os arquivos de configuração com credenciais e os
backups locais não devem ser publicados no GitHub.

## 14. Encerramento e conclusão

Durante esta atividade, conseguimos colocar em prática
diversos conteúdos estudados na disciplina de
Banco de Dados.

Os testes ajudaram a entender a importância da
normalização, das chaves, das consultas SQL,
das transações e do controle de concorrência.

Também observamos como os índices podem melhorar
o desempenho das consultas e como as permissões
ajudam a proteger as informações.

Os testes de backup demonstraram a importância
de manter cópias dos dados e verificar se podem
ser restauradas corretamente.

Algumas situações foram analisadas por meio de
simulações ou propostas teóricas, sem representar
um ambiente real de produção.

Após a conclusão e conferência dos arquivos,
o ambiente poderá ser encerrado com Docker Compose,
preservando os volumes dos bancos de dados.
