# Locadora de Veiculos

Sistema desktop de gerenciamento de locacoes de veiculos, desenvolvido em Python com Tkinter e PostgreSQL.

## Funcionalidades

- Cadastro de veiculos (Carro e Motorhome) com validacao de placa
- Listagem de veiculos cadastrados no banco de dados
- Gerenciamento de locacoes com ciclo de vida completo: Reservado > Locado > Devolvido / Cancelado
- Busca de veiculos disponiveis por periodo e categoria
- Tela do Usuario da Locadora com acoes operacionais
- Tela do Administrador com CRUD completo e irrestrito
- Calculo automatico do valor da locacao com suporte a estrategia padrao e VIP

## Tecnologias

- Python 3.13
- PostgreSQL 18 (banco de dados)
- psycopg 3 (driver de conexao)

## Como Executar

### 1. Instalar dependencia

```
python -m pip install psycopg[binary]
```

### 2. Criar o banco de dados no pgAdmin

```
CREATE DATABASE db_lpoo_locadora_veiculos;
```

### 3. Criar as tabelas (rodar no pgAdmin)

```
CREATE TABLE tb_veiculos (
    vei_id           SERIAL PRIMARY KEY,
    vei_placa        CHAR(7)        UNIQUE NOT NULL,
    vei_categoria    VARCHAR(20)    NOT NULL,
    vei_taxa_diaria  NUMERIC(10,2)  NOT NULL,
    vei_estado_atual VARCHAR(20),
    vei_tipo         VARCHAR(20)    NOT NULL
);

CREATE TABLE tb_locacoes (
    loc_id            SERIAL PRIMARY KEY,
    loc_veiculo_placa CHAR(7)      NOT NULL,
    loc_data_inicio   DATE         NOT NULL,
    loc_data_fim      DATE,
    loc_status        VARCHAR(20)  NOT NULL DEFAULT 'reservado',
    CONSTRAINT fk_locacao_veiculo
        FOREIGN KEY (loc_veiculo_placa)
        REFERENCES tb_veiculos(vei_placa)
        ON DELETE RESTRICT,
    CONSTRAINT chk_status
        CHECK (loc_status IN ('reservado', 'locado', 'devolvido', 'cancelado')),
    CONSTRAINT chk_datas
        CHECK (loc_data_fim IS NULL OR loc_data_inicio <= loc_data_fim)
);
```

### 4. Executar o sistema

```
python main.py
```

## Estrutura do Projeto

```
locadora_final/
├── main.py                          # Janela principal com menu
├── create_tables.sql                # Script SQL
├── model/
│   ├── veiculo.py                   # Veiculo, Carro, Motorhome, VeiculoFactory, Categoria
│   ├── locacao.py                   # Locacao, StatusLocacao
│   ├── estados_veiculo.py           # Padrao State: Disponivel, Alugado, Manutencao
│   ├── LocacaoStrategy.py           # Padrao Strategy: Padrao e VIP
│   └── ExcecoesPersonalizadas.py    # PlacaInvalidaError, DataInvalidaError
├── dao/
│   ├── db_config.py                 # Conexao com PostgreSQL via psycopg
│   ├── generic_dao.py               # Classe base abstrata DAO
│   ├── veiculo_dao.py               # CRUD de veiculos
│   └── locacao_dao.py               # CRUD de locacoes
├── control/
│   ├── veiculo_controller.py        # Regras de negocio de veiculos
│   └── locacao_controller.py        # Regras de negocio de locacoes
└── view/
    ├── veiculo_view.py              # Formulario de cadastro de veiculo
    ├── veiculo_list_view.py         # Listagem de veiculos
    ├── janela_locacao_usuario.py    # Tela operacional do Usuario
    ├── janela_nova_reserva.py       # Formulario de nova reserva
    ├── janela_listagem_locacoes.py  # Tela Admin CRUD locacoes
    └── janela_cadastro_locacao.py   # Formulario Admin criar/editar locacao
```

## Padroes de Projeto Utilizados

| Padrao | Categoria | Onde e usado |
|---|---|---|
| MVC | Arquitetural | Toda a estrutura do projeto |
| Factory | Criacional | VeiculoFactory cria Carro ou Motorhome |
| State | Comportamental | DisponivelState, AlugadoState, ManutencaoState |
| Strategy | Comportamental | CalculoPadraoStrategy e CalculoVIPStrategy |
| DAO | Estrutural | VeiculoDAO e LocacaoDAO isolam o acesso ao BD |

---

## Detalhamento de Aprendizado

**Dificuldades Encontradas:**
- Configurar a conexao com PostgreSQL no Windows usando psycopg3, pois o psycopg2 gerava UnicodeDecodeError em funcao de caracteres especiais no caminho de instalacao do sistema
- Estruturar a hierarquia de janelas com Toplevel e garantir o recarregamento de dados com wait_window() apos fechar janelas filhas
- Lidar com parametros nulos no psycopg3, que exige query dinamica para evitar erros de tipo ao passar None em UPDATE

**Como resolvi:**
- Substituicao do psycopg2 pelo psycopg3, que nao apresenta o problema de encoding no Windows
- Estudo da documentacao do Tkinter sobre Toplevel e wait_window para entender o fluxo correto de janelas modais
- Construcao dinamica da query SQL no metodo atualizar_status(), adicionando apenas os campos com valor definido

**Principal Aprendizado:**
- Entendi na pratica como o padrao MVC separa responsabilidades: a View nunca acessa o banco, o Controller nunca monta widgets, e o DAO nunca aplica regras de negocio
- Compreendi como o padrao State elimina estruturas if/elif para controle de comportamento por estado
- Aprendi que o wait_window() trava o fluxo da tela pai ate a janela filha ser fechada, o que garante o recarregamento correto dos dados

---

## Declaracao de Uso de IA

- [x] **Utilizei IA** como ferramenta de apoio.
- **Ferramenta:** Claude Sonnet 4.6 (Anthropic)
- **Finalidade:** A IA foi utilizada como ferramenta de apoio para acelerar o desenvolvimento, especialmente na geração de estruturas iniciais e resolução de problemas técnicos específicos. E principalmente foi utilizada no auxilio na configuracao da conexao com o banco de dados PostgreSQL (resolucao do UnicodeDecodeError no Windows com psycopg2 e migracao para psycopg3) e geracao de codigo boilerplate para os arquivos de DAO e configuracao do banco.
- **Validacao:** Declaro que todo o codigo gerado foi lido, testado e compreendido antes da entrega.
