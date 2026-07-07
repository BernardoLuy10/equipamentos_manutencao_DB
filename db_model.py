import sqlite3
from pathlib import Path
from typing import Any, Optional


class DatabaseModel:
    """
    Model do sistema de controle de manutenção industrial.

    Este arquivo concentra:
    - conexão com SQLite;
    - criação das tabelas;
    - restrições CHECK;
    - chaves primárias e estrangeiras;
    - estrutura RBAC de controle de acesso;
    - inserção de dados iniciais;
    - métodos básicos para uso futuro pelo Controller/API.

    O arquivo não contém View nem Controller.
    """

    def __init__(self, db_name: str = "sistema_manutencao.db") -> None:
        self.db_name = db_name
        self.db_path = Path(db_name)

    def connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_name)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def initialize_database(self, reset: bool = False, seed: bool = True) -> None:
        """
        Inicializa o banco de dados.

        Parâmetros:
        - reset=True: apaga o banco existente e recria tudo.
        - seed=True: insere dados iniciais para testes.
        """

        if reset and self.db_path.exists():
            self.db_path.unlink()

        with self.connect() as conn:
            self.create_tables(conn)

            if seed:
                self.seed_data(conn)

    def create_tables(self, conn: sqlite3.Connection) -> None:
        sql = """
        PRAGMA foreign_keys = ON;

        CREATE TABLE IF NOT EXISTS Empresa (
            id_empresa INTEGER PRIMARY KEY AUTOINCREMENT,
            nome_empresa TEXT NOT NULL,
            cnpj TEXT NOT NULL UNIQUE,

            CHECK (nome_empresa <> ''),
            CHECK (length(cnpj) = 14)
        );

        CREATE TABLE IF NOT EXISTS Endereco_Empresa (
            id_endereco_empresa INTEGER PRIMARY KEY AUTOINCREMENT,
            rua TEXT NOT NULL,
            bairro TEXT NOT NULL,
            id_empresa INTEGER NOT NULL,

            FOREIGN KEY (id_empresa) REFERENCES Empresa(id_empresa)
                ON UPDATE CASCADE
                ON DELETE CASCADE,

            CHECK (rua <> ''),
            CHECK (bairro <> '')
        );

        CREATE TABLE IF NOT EXISTS Telefone_Empresa (
            id_telefone_empresa INTEGER PRIMARY KEY AUTOINCREMENT,
            telefone TEXT NOT NULL,
            id_empresa INTEGER NOT NULL,

            FOREIGN KEY (id_empresa) REFERENCES Empresa(id_empresa)
                ON UPDATE CASCADE
                ON DELETE CASCADE,

            CHECK (length(telefone) >= 8)
        );

        CREATE TABLE IF NOT EXISTS Email_Empresa (
            id_email_empresa INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT NOT NULL,
            id_empresa INTEGER NOT NULL,

            FOREIGN KEY (id_empresa) REFERENCES Empresa(id_empresa)
                ON UPDATE CASCADE
                ON DELETE CASCADE,

            CHECK (email LIKE '%@%.%')
        );

        CREATE TABLE IF NOT EXISTS Setor (
            id_setor INTEGER PRIMARY KEY AUTOINCREMENT,
            nome_setor TEXT NOT NULL,
            descricao TEXT,
            localizacao TEXT NOT NULL,
            id_empresa INTEGER NOT NULL,

            FOREIGN KEY (id_empresa) REFERENCES Empresa(id_empresa)
                ON UPDATE CASCADE
                ON DELETE CASCADE,

            CHECK (nome_setor <> ''),
            CHECK (localizacao <> '')
        );

        CREATE TABLE IF NOT EXISTS Maquina (
            id_maquina INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo_maquina TEXT NOT NULL UNIQUE,
            nome_maquina TEXT NOT NULL,
            modelo TEXT NOT NULL,
            fabricante TEXT NOT NULL,
            numero_serie TEXT NOT NULL UNIQUE,
            data_aquisicao DATE NOT NULL,
            status_operacional TEXT NOT NULL,
            id_setor INTEGER NOT NULL,

            FOREIGN KEY (id_setor) REFERENCES Setor(id_setor)
                ON UPDATE CASCADE
                ON DELETE RESTRICT,

            CHECK (codigo_maquina <> ''),
            CHECK (nome_maquina <> ''),
            CHECK (status_operacional IN (
                'Ativa',
                'Em manutenção',
                'Parada',
                'Desativada'
            ))
        );

        CREATE TABLE IF NOT EXISTS Componente (
            id_componente INTEGER PRIMARY KEY AUTOINCREMENT,
            nome_componente TEXT NOT NULL,
            tipo_componente TEXT NOT NULL,
            fabricante TEXT NOT NULL,
            vida_util_estimada INTEGER NOT NULL,
            data_instalacao DATE NOT NULL,
            status_componente TEXT NOT NULL,
            id_maquina INTEGER NOT NULL,

            FOREIGN KEY (id_maquina) REFERENCES Maquina(id_maquina)
                ON UPDATE CASCADE
                ON DELETE CASCADE,

            CHECK (nome_componente <> ''),
            CHECK (tipo_componente <> ''),
            CHECK (vida_util_estimada > 0),
            CHECK (status_componente IN (
                'Em uso',
                'Substituído',
                'Desgastado',
                'Inativo'
            ))
        );

        CREATE TABLE IF NOT EXISTS Ordem_de_Servico (
            id_ordem_servico INTEGER PRIMARY KEY AUTOINCREMENT,
            data_abertura DATE NOT NULL,
            descricao_solicitacao TEXT NOT NULL,
            prioridade TEXT NOT NULL,
            status_ordem TEXT NOT NULL,
            solicitante TEXT NOT NULL,
            id_maquina INTEGER NOT NULL,

            FOREIGN KEY (id_maquina) REFERENCES Maquina(id_maquina)
                ON UPDATE CASCADE
                ON DELETE RESTRICT,

            CHECK (descricao_solicitacao <> ''),
            CHECK (solicitante <> ''),
            CHECK (prioridade IN (
                'Baixa',
                'Média',
                'Alta',
                'Crítica'
            )),
            CHECK (status_ordem IN (
                'Aberta',
                'Em análise',
                'Em execução',
                'Concluída',
                'Cancelada'
            ))
        );

        CREATE TABLE IF NOT EXISTS Funcionario (
            id_funcionario INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            cpf TEXT NOT NULL UNIQUE,
            matricula TEXT NOT NULL UNIQUE,
            cargo TEXT NOT NULL,

            CHECK (nome <> ''),
            CHECK (length(cpf) = 11),
            CHECK (matricula <> ''),
            CHECK (cargo <> '')
        );

        CREATE TABLE IF NOT EXISTS Telefone_Funcionario (
            id_telefone_funcionario INTEGER PRIMARY KEY AUTOINCREMENT,
            telefone TEXT NOT NULL,
            id_funcionario INTEGER NOT NULL,

            FOREIGN KEY (id_funcionario) REFERENCES Funcionario(id_funcionario)
                ON UPDATE CASCADE
                ON DELETE CASCADE,

            CHECK (length(telefone) >= 8)
        );

        CREATE TABLE IF NOT EXISTS Email_Funcionario (
            id_email_funcionario INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT NOT NULL,
            id_funcionario INTEGER NOT NULL,

            FOREIGN KEY (id_funcionario) REFERENCES Funcionario(id_funcionario)
                ON UPDATE CASCADE
                ON DELETE CASCADE,

            CHECK (email LIKE '%@%.%')
        );

        CREATE TABLE IF NOT EXISTS Profissional_de_Manutencao (
            id_funcionario INTEGER PRIMARY KEY,
            area_atuacao TEXT NOT NULL,

            FOREIGN KEY (id_funcionario) REFERENCES Funcionario(id_funcionario)
                ON UPDATE CASCADE
                ON DELETE CASCADE,

            CHECK (area_atuacao <> '')
        );

        CREATE TABLE IF NOT EXISTS Supervisor (
            id_funcionario INTEGER PRIMARY KEY,
            id_setor INTEGER NOT NULL,

            FOREIGN KEY (id_funcionario) REFERENCES Funcionario(id_funcionario)
                ON UPDATE CASCADE
                ON DELETE CASCADE,

            FOREIGN KEY (id_setor) REFERENCES Setor(id_setor)
                ON UPDATE CASCADE
                ON DELETE RESTRICT
        );

        CREATE TABLE IF NOT EXISTS Manutencao (
            id_manutencao INTEGER PRIMARY KEY AUTOINCREMENT,
            data_manutencao DATE NOT NULL,
            descricao_servico TEXT NOT NULL,
            status_manutencao TEXT NOT NULL,
            observacoes TEXT,
            id_maquina INTEGER NOT NULL,
            id_ordem_servico INTEGER NOT NULL UNIQUE,

            FOREIGN KEY (id_maquina) REFERENCES Maquina(id_maquina)
                ON UPDATE CASCADE
                ON DELETE RESTRICT,

            FOREIGN KEY (id_ordem_servico) REFERENCES Ordem_de_Servico(id_ordem_servico)
                ON UPDATE CASCADE
                ON DELETE RESTRICT,

            CHECK (descricao_servico <> ''),
            CHECK (status_manutencao IN (
                'Programada',
                'Em andamento',
                'Concluída',
                'Cancelada'
            ))
        );

        CREATE TABLE IF NOT EXISTS Manutencao_Corretiva (
            id_manutencao INTEGER PRIMARY KEY,
            falha_identificada TEXT NOT NULL,
            causa_provavel TEXT,
            acao_corretiva_realizada TEXT NOT NULL,
            tempo_maquina_parada REAL,

            FOREIGN KEY (id_manutencao) REFERENCES Manutencao(id_manutencao)
                ON UPDATE CASCADE
                ON DELETE CASCADE,

            CHECK (falha_identificada <> ''),
            CHECK (acao_corretiva_realizada <> ''),
            CHECK (tempo_maquina_parada IS NULL OR tempo_maquina_parada >= 0)
        );

        CREATE TABLE IF NOT EXISTS Manutencao_Preventiva (
            id_manutencao INTEGER PRIMARY KEY,
            checklist_prevista TEXT NOT NULL,
            periodicidade TEXT NOT NULL,
            proxima_manutencao DATE NOT NULL,

            FOREIGN KEY (id_manutencao) REFERENCES Manutencao(id_manutencao)
                ON UPDATE CASCADE
                ON DELETE CASCADE,

            CHECK (checklist_prevista <> ''),
            CHECK (periodicidade <> '')
        );

        CREATE TABLE IF NOT EXISTS Manutencao_Preditiva (
            id_manutencao INTEGER PRIMARY KEY,
            parametro_monitorado TEXT NOT NULL,
            valor_medido REAL NOT NULL,
            limite_aceitavel REAL NOT NULL,
            tecnica_utilizada TEXT NOT NULL,
            tendencia_identificada TEXT,
            recomendacao_tecnica TEXT,

            FOREIGN KEY (id_manutencao) REFERENCES Manutencao(id_manutencao)
                ON UPDATE CASCADE
                ON DELETE CASCADE,

            CHECK (parametro_monitorado <> ''),
            CHECK (valor_medido >= 0),
            CHECK (limite_aceitavel >= 0),
            CHECK (tecnica_utilizada <> '')
        );

        CREATE TABLE IF NOT EXISTS Executada_Por (
            id_execucao INTEGER PRIMARY KEY AUTOINCREMENT,
            id_funcionario INTEGER NOT NULL,
            id_manutencao INTEGER NOT NULL,
            funcao_na_manutencao TEXT NOT NULL,
            data_inicio DATETIME NOT NULL,
            data_fim DATETIME,

            FOREIGN KEY (id_funcionario) REFERENCES Profissional_de_Manutencao(id_funcionario)
                ON UPDATE CASCADE
                ON DELETE RESTRICT,

            FOREIGN KEY (id_manutencao) REFERENCES Manutencao(id_manutencao)
                ON UPDATE CASCADE
                ON DELETE CASCADE,

            CHECK (funcao_na_manutencao <> ''),
            CHECK (data_fim IS NULL OR data_fim >= data_inicio)
        );

        CREATE TABLE IF NOT EXISTS Laudo_Tecnico (
            id_laudo INTEGER PRIMARY KEY AUTOINCREMENT,
            data_emissao DATE NOT NULL,
            descricao_tecnica TEXT NOT NULL,
            conclusao TEXT NOT NULL,
            recomendacoes TEXT,
            condicao_seguranca TEXT NOT NULL,
            status_aprovacao TEXT NOT NULL,
            id_manutencao INTEGER NOT NULL UNIQUE,
            id_funcionario INTEGER NOT NULL,

            FOREIGN KEY (id_manutencao) REFERENCES Manutencao(id_manutencao)
                ON UPDATE CASCADE
                ON DELETE CASCADE,

            FOREIGN KEY (id_funcionario) REFERENCES Supervisor(id_funcionario)
                ON UPDATE CASCADE
                ON DELETE RESTRICT,

            CHECK (descricao_tecnica <> ''),
            CHECK (conclusao <> ''),
            CHECK (condicao_seguranca IN (
                'Segura',
                'Restrita',
                'Insegura'
            )),
            CHECK (status_aprovacao IN (
                'Aprovado',
                'Reprovado',
                'Pendente'
            ))
        );

        CREATE TABLE IF NOT EXISTS Usuario (
            id_usuario INTEGER PRIMARY KEY AUTOINCREMENT,
            nome_usuario TEXT NOT NULL,
            login TEXT NOT NULL UNIQUE,
            senha_hash TEXT NOT NULL,
            ativo INTEGER NOT NULL DEFAULT 1,

            CHECK (nome_usuario <> ''),
            CHECK (login <> ''),
            CHECK (senha_hash <> ''),
            CHECK (ativo IN (0, 1))
        );

        CREATE TABLE IF NOT EXISTS Papel (
            id_papel INTEGER PRIMARY KEY AUTOINCREMENT,
            nome_papel TEXT NOT NULL UNIQUE,
            descricao TEXT,

            CHECK (nome_papel <> '')
        );

        CREATE TABLE IF NOT EXISTS Permissao (
            id_permissao INTEGER PRIMARY KEY AUTOINCREMENT,
            nome_permissao TEXT NOT NULL UNIQUE,
            descricao TEXT,

            CHECK (nome_permissao <> '')
        );

        CREATE TABLE IF NOT EXISTS Usuario_Papel (
            id_usuario INTEGER NOT NULL,
            id_papel INTEGER NOT NULL,

            PRIMARY KEY (id_usuario, id_papel),

            FOREIGN KEY (id_usuario) REFERENCES Usuario(id_usuario)
                ON UPDATE CASCADE
                ON DELETE CASCADE,

            FOREIGN KEY (id_papel) REFERENCES Papel(id_papel)
                ON UPDATE CASCADE
                ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS Papel_Permissao (
            id_papel INTEGER NOT NULL,
            id_permissao INTEGER NOT NULL,

            PRIMARY KEY (id_papel, id_permissao),

            FOREIGN KEY (id_papel) REFERENCES Papel(id_papel)
                ON UPDATE CASCADE
                ON DELETE CASCADE,

            FOREIGN KEY (id_permissao) REFERENCES Permissao(id_permissao)
                ON UPDATE CASCADE
                ON DELETE CASCADE
        );
        """

        conn.executescript(sql)
        conn.commit()

    def seed_data(self, conn: sqlite3.Connection) -> None:
        """
        Insere dados iniciais coerentes para teste.

        O método usa INSERT OR IGNORE para evitar duplicação caso o banco
        seja inicializado mais de uma vez sem reset.
        """

        cur = conn.cursor()

        cur.executemany(
            """
            INSERT OR IGNORE INTO Empresa (id_empresa, nome_empresa, cnpj)
            VALUES (?, ?, ?);
            """,
            [
                (1, "Madeireira Planalto Norte LTDA", "12345678000190"),
                (2, "Indústria Mecânica Serrana SA", "22345678000191"),
                (3, "Fábrica de Componentes Sul LTDA", "32345678000192"),
                (4, "Metalúrgica São Bento LTDA", "42345678000193"),
                (5, "Moveleira Industrial Brasil LTDA", "52345678000194"),
                (6, "Usinagem Técnica Catarinense LTDA", "62345678000195"),
            ]
        )

        cur.executemany(
            """
            INSERT OR IGNORE INTO Endereco_Empresa
            (id_endereco_empresa, rua, bairro, id_empresa)
            VALUES (?, ?, ?, ?);
            """,
            [
                (1, "Rua das Indústrias, 100", "Industrial Norte", 1),
                (2, "Avenida Central, 250", "Centro", 2),
                (3, "Rua dos Componentes, 45", "Distrito Industrial", 3),
                (4, "Rua da Metalurgia, 700", "Progresso", 4),
                (5, "Estrada da Produção, 155", "Serra Alta", 5),
                (6, "Rua Técnica, 880", "Colonial", 6),
            ]
        )

        cur.executemany(
            """
            INSERT OR IGNORE INTO Telefone_Empresa
            (id_telefone_empresa, telefone, id_empresa)
            VALUES (?, ?, ?);
            """,
            [
                (1, "4733331000", 1),
                (2, "4733332000", 2),
                (3, "4733333000", 3),
                (4, "4733334000", 4),
                (5, "4733335000", 5),
                (6, "4733336000", 6),
            ]
        )

        cur.executemany(
            """
            INSERT OR IGNORE INTO Email_Empresa
            (id_email_empresa, email, id_empresa)
            VALUES (?, ?, ?);
            """,
            [
                (1, "manutencao@planaltonorte.com.br", 1),
                (2, "contato@serrana.com.br", 2),
                (3, "engenharia@componentessul.com.br", 3),
                (4, "suporte@metalurgicasb.com.br", 4),
                (5, "controle@moveleirabrasil.com.br", 5),
                (6, "tecnica@usinagemcatarinense.com.br", 6),
            ]
        )

        cur.executemany(
            """
            INSERT OR IGNORE INTO Setor
            (id_setor, nome_setor, descricao, localizacao, id_empresa)
            VALUES (?, ?, ?, ?, ?);
            """,
            [
                (1, "Produção", "Área principal de fabricação", "Galpão 01", 1),
                (2, "Usinagem", "Setor de usinagem de peças", "Galpão 02", 2),
                (3, "Montagem", "Montagem de conjuntos mecânicos", "Linha 03", 3),
                (4, "Embalagem", "Área de embalagem final", "Galpão 04", 4),
                (5, "Acabamento", "Setor de acabamento superficial", "Linha 05", 5),
                (6, "Manutenção Interna", "Oficina interna de manutenção", "Bloco Técnico", 6),
            ]
        )

        cur.executemany(
            """
            INSERT OR IGNORE INTO Maquina
            (id_maquina, codigo_maquina, nome_maquina, modelo, fabricante,
             numero_serie, data_aquisicao, status_operacional, id_setor)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?);
            """,
            [
                (1, "M01", "Serra Fita", "SF-500", "Metalmaq", "SF500-2020-001", "2020-02-10", "Ativa", 1),
                (2, "M02", "Torno CNC", "TCN-300", "CNC Brasil", "TCN300-2019-002", "2019-05-15", "Em manutenção", 2),
                (3, "M03", "Prensa Hidráulica", "PH-100", "HidraSul", "PH100-2021-003", "2021-08-20", "Ativa", 3),
                (4, "M04", "Esteira Transportadora", "ET-40", "Transmaq", "ET40-2018-004", "2018-03-12", "Parada", 4),
                (5, "M05", "Lixadeira Industrial", "LX-900", "LixaTec", "LX900-2022-005", "2022-11-01", "Ativa", 5),
                (6, "M06", "Compressor de Ar", "CA-50", "Pneumaq", "CA50-2020-006", "2020-07-30", "Desativada", 6),
            ]
        )

        cur.executemany(
            """
            INSERT OR IGNORE INTO Componente
            (id_componente, nome_componente, tipo_componente, fabricante,
             vida_util_estimada, data_instalacao, status_componente, id_maquina)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?);
            """,
            [
                (1, "Motor principal", "Elétrico", "WEG", 24000, "2020-02-15", "Em uso", 1),
                (2, "Rolamento do eixo", "Mecânico", "SKF", 12000, "2019-06-01", "Desgastado", 2),
                (3, "Válvula direcional", "Hidráulico", "Bosch Rexroth", 18000, "2021-09-10", "Em uso", 3),
                (4, "Correia transportadora", "Transmissão", "Continental", 10000, "2018-04-05", "Substituído", 4),
                (5, "Sensor de vibração", "Eletrônico", "IFM", 30000, "2022-12-01", "Em uso", 5),
                (6, "Pressostato", "Pneumático", "Festo", 15000, "2020-08-15", "Inativo", 6),
            ]
        )

        cur.executemany(
            """
            INSERT OR IGNORE INTO Ordem_de_Servico
            (id_ordem_servico, data_abertura, descricao_solicitacao, prioridade,
             status_ordem, solicitante, id_maquina)
            VALUES (?, ?, ?, ?, ?, ?, ?);
            """,
            [
                (1, "2026-06-01", "Ruído elevado no conjunto de corte", "Alta", "Concluída", "Operador João", 1),
                (2, "2026-06-02", "Inspeção preventiva do torno CNC", "Média", "Concluída", "Supervisor Carlos", 2),
                (3, "2026-06-03", "Análise de temperatura da unidade hidráulica", "Baixa", "Concluída", "Técnico Marcos", 3),
                (4, "2026-06-04", "Falha na movimentação da esteira", "Crítica", "Em execução", "Operador Pedro", 4),
                (5, "2026-06-05", "Troca programada de abrasivos", "Média", "Aberta", "Operador Luiz", 5),
                (6, "2026-06-06", "Avaliação de perda de pressão", "Alta", "Em análise", "Técnico Renato", 6),
            ]
        )

        cur.executemany(
            """
            INSERT OR IGNORE INTO Funcionario
            (id_funcionario, nome, cpf, matricula, cargo)
            VALUES (?, ?, ?, ?, ?);
            """,
            [
                (1, "Carlos Almeida", "11111111111", "MAT001", "Supervisor de Manutenção"),
                (2, "Marcos Pereira", "22222222222", "MAT002", "Técnico Mecânico"),
                (3, "Ana Souza", "33333333333", "MAT003", "Técnica Eletricista"),
                (4, "Renato Lima", "44444444444", "MAT004", "Técnico Hidráulico"),
                (5, "Fernanda Costa", "55555555555", "MAT005", "Supervisora de Produção"),
                (6, "João Martins", "66666666666", "MAT006", "Técnico de Automação"),
            ]
        )

        cur.executemany(
            """
            INSERT OR IGNORE INTO Telefone_Funcionario
            (id_telefone_funcionario, telefone, id_funcionario)
            VALUES (?, ?, ?);
            """,
            [
                (1, "47990010001", 1),
                (2, "47990010002", 2),
                (3, "47990010003", 3),
                (4, "47990010004", 4),
                (5, "47990010005", 5),
                (6, "47990010006", 6),
            ]
        )

        cur.executemany(
            """
            INSERT OR IGNORE INTO Email_Funcionario
            (id_email_funcionario, email, id_funcionario)
            VALUES (?, ?, ?);
            """,
            [
                (1, "carlos.almeida@empresa.com.br", 1),
                (2, "marcos.pereira@empresa.com.br", 2),
                (3, "ana.souza@empresa.com.br", 3),
                (4, "renato.lima@empresa.com.br", 4),
                (5, "fernanda.costa@empresa.com.br", 5),
                (6, "joao.martins@empresa.com.br", 6),
            ]
        )

        cur.executemany(
            """
            INSERT OR IGNORE INTO Profissional_de_Manutencao
            (id_funcionario, area_atuacao)
            VALUES (?, ?);
            """,
            [
                (2, "Mecânica"),
                (3, "Elétrica"),
                (4, "Hidráulica"),
                (6, "Automação"),
            ]
        )

        cur.executemany(
            """
            INSERT OR IGNORE INTO Supervisor
            (id_funcionario, id_setor)
            VALUES (?, ?);
            """,
            [
                (1, 1),
                (5, 5),
            ]
        )

        cur.executemany(
            """
            INSERT OR IGNORE INTO Manutencao
            (id_manutencao, data_manutencao, descricao_servico, status_manutencao,
             observacoes, id_maquina, id_ordem_servico)
            VALUES (?, ?, ?, ?, ?, ?, ?);
            """,
            [
                (1, "2026-06-07", "Substituição de rolamento e ajuste do conjunto de corte", "Concluída", "Máquina liberada após teste operacional", 1, 1),
                (2, "2026-06-08", "Inspeção preventiva de guias, fusos e lubrificação", "Concluída", "Sem anomalias críticas", 2, 2),
                (3, "2026-06-09", "Medição térmica da unidade hidráulica", "Concluída", "Temperatura dentro do limite aceitável", 3, 3),
                (4, "2026-06-10", "Avaliação de falha na esteira transportadora", "Em andamento", "Aguardando componente de reposição", 4, 4),
                (5, "2026-06-11", "Troca programada de abrasivos e limpeza interna", "Programada", "Planejada para próxima parada", 5, 5),
                (6, "2026-06-12", "Inspeção de perda de pressão do compressor", "Em andamento", "Teste de estanqueidade em execução", 6, 6),
            ]
        )

        cur.executemany(
            """
            INSERT OR IGNORE INTO Manutencao_Corretiva
            (id_manutencao, falha_identificada, causa_provavel,
             acao_corretiva_realizada, tempo_maquina_parada)
            VALUES (?, ?, ?, ?, ?);
            """,
            [
                (1, "Ruído excessivo no rolamento", "Desgaste natural do componente", "Substituição do rolamento e alinhamento do eixo", 3.50),
                (4, "Esteira sem movimentação", "Rompimento parcial da correia", "Correia removida e substituição programada", 5.00),
            ]
        )

        cur.executemany(
            """
            INSERT OR IGNORE INTO Manutencao_Preventiva
            (id_manutencao, checklist_prevista, periodicidade, proxima_manutencao)
            VALUES (?, ?, ?, ?);
            """,
            [
                (2, "Verificar guias, fusos, lubrificação, fixações e proteções", "Mensal", "2026-07-08"),
                (5, "Trocar abrasivos, limpar compartimento interno e verificar proteções", "Bimestral", "2026-08-11"),
            ]
        )

        cur.executemany(
            """
            INSERT OR IGNORE INTO Manutencao_Preditiva
            (id_manutencao, parametro_monitorado, valor_medido, limite_aceitavel,
             tecnica_utilizada, tendencia_identificada, recomendacao_tecnica)
            VALUES (?, ?, ?, ?, ?, ?, ?);
            """,
            [
                (3, "Temperatura hidráulica", 62.50, 80.00, "Termografia", "Estabilidade térmica observada", "Manter monitoramento mensal"),
                (6, "Pressão pneumática", 5.20, 6.00, "Medição de pressão", "Queda gradual de pressão", "Investigar vazamentos e conexões"),
            ]
        )

        cur.executemany(
            """
            INSERT OR IGNORE INTO Executada_Por
            (id_execucao, id_funcionario, id_manutencao, funcao_na_manutencao,
             data_inicio, data_fim)
            VALUES (?, ?, ?, ?, ?, ?);
            """,
            [
                (1, 2, 1, "Responsável pela substituição mecânica", "2026-06-07 08:00:00", "2026-06-07 11:30:00"),
                (2, 3, 2, "Inspeção elétrica e testes de comando", "2026-06-08 09:00:00", "2026-06-08 10:30:00"),
                (3, 4, 3, "Medição e avaliação hidráulica", "2026-06-09 13:00:00", "2026-06-09 14:30:00"),
                (4, 2, 4, "Diagnóstico mecânico da esteira", "2026-06-10 08:30:00", None),
                (5, 6, 5, "Apoio em bloqueio e teste operacional", "2026-06-11 15:00:00", None),
                (6, 4, 6, "Teste de estanqueidade pneumática", "2026-06-12 10:00:00", None),
            ]
        )

        cur.executemany(
            """
            INSERT OR IGNORE INTO Laudo_Tecnico
            (id_laudo, data_emissao, descricao_tecnica, conclusao, recomendacoes,
             condicao_seguranca, status_aprovacao, id_manutencao, id_funcionario)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?);
            """,
            [
                (1, "2026-06-07", "Avaliação da substituição do rolamento e teste funcional.", "Equipamento liberado para operação.", "Monitorar ruído na próxima semana.", "Segura", "Aprovado", 1, 1),
                (2, "2026-06-08", "Inspeção preventiva executada conforme checklist.", "Equipamento em condição adequada.", "Manter rotina mensal.", "Segura", "Aprovado", 2, 1),
                (3, "2026-06-09", "Análise térmica sem evidência de sobreaquecimento.", "Sistema hidráulico dentro dos parâmetros.", "Repetir análise em 30 dias.", "Segura", "Aprovado", 3, 1),
                (4, "2026-06-10", "Falha na esteira ainda em tratamento.", "Equipamento não liberado.", "Substituir correia antes da liberação.", "Insegura", "Pendente", 4, 5),
                (5, "2026-06-11", "Manutenção preventiva programada, ainda não finalizada.", "Aguardar execução completa.", "Executar teste operacional após troca dos abrasivos.", "Restrita", "Pendente", 5, 5),
                (6, "2026-06-12", "Perda de pressão em análise.", "Equipamento deve permanecer bloqueado até conclusão.", "Verificar conexões, mangueiras e pressostato.", "Restrita", "Pendente", 6, 1),
            ]
        )

        self.seed_rbac(cur)

        conn.commit()

    def seed_rbac(self, cur: sqlite3.Cursor) -> None:
        """
        Estrutura RBAC.

        RBAC significa Role-Based Access Control.
        A lógica é:
        - Usuario representa quem acessa o sistema;
        - Papel representa o perfil/função de acesso;
        - Permissao representa o que pode ser feito;
        - Usuario_Papel vincula usuários aos papéis;
        - Papel_Permissao vincula papéis às permissões.
        """

        cur.executemany(
            """
            INSERT OR IGNORE INTO Usuario
            (id_usuario, nome_usuario, login, senha_hash, ativo)
            VALUES (?, ?, ?, ?, ?);
            """,
            [
                (1, "Administrador do Sistema", "admin", "hash_admin_123", 1),
                (2, "Operador de Manutenção", "operador", "hash_operador_123", 1),
            ]
        )

        cur.executemany(
            """
            INSERT OR IGNORE INTO Papel
            (id_papel, nome_papel, descricao)
            VALUES (?, ?, ?);
            """,
            [
                (1, "ADMINISTRADOR", "Acesso completo ao sistema."),
                (2, "OPERADOR", "Acesso para consultar e inserir registros operacionais."),
                (3, "SUPERVISOR", "Acesso para consultar, inserir, atualizar e emitir laudos."),
            ]
        )

        cur.executemany(
            """
            INSERT OR IGNORE INTO Permissao
            (id_permissao, nome_permissao, descricao)
            VALUES (?, ?, ?);
            """,
            [
                (1, "EMPRESA_CONSULTAR", "Permite consultar empresas."),
                (2, "EMPRESA_INSERIR", "Permite inserir empresas."),
                (3, "EMPRESA_ATUALIZAR", "Permite atualizar empresas."),
                (4, "EMPRESA_REMOVER", "Permite remover empresas."),

                (5, "MAQUINA_CONSULTAR", "Permite consultar máquinas."),
                (6, "MAQUINA_INSERIR", "Permite inserir máquinas."),
                (7, "MAQUINA_ATUALIZAR", "Permite atualizar máquinas."),
                (8, "MAQUINA_REMOVER", "Permite remover máquinas."),

                (9, "MANUTENCAO_CONSULTAR", "Permite consultar manutenções."),
                (10, "MANUTENCAO_INSERIR", "Permite inserir manutenções."),
                (11, "MANUTENCAO_ATUALIZAR", "Permite atualizar manutenções."),
                (12, "MANUTENCAO_REMOVER", "Permite remover manutenções."),

                (13, "LAUDO_CONSULTAR", "Permite consultar laudos técnicos."),
                (14, "LAUDO_INSERIR", "Permite inserir laudos técnicos."),
                (15, "LAUDO_ATUALIZAR", "Permite atualizar laudos técnicos."),
                (16, "LAUDO_REMOVER", "Permite remover laudos técnicos."),

                (17, "FUNCIONARIO_CONSULTAR", "Permite consultar funcionários."),
                (18, "FUNCIONARIO_INSERIR", "Permite inserir funcionários."),
                (19, "FUNCIONARIO_ATUALIZAR", "Permite atualizar funcionários."),
                (20, "FUNCIONARIO_REMOVER", "Permite remover funcionários."),
            ]
        )

        admin_permissions = [(1, permission_id) for permission_id in range(1, 21)]

        operador_permissions = [
            (2, 1),
            (2, 5),
            (2, 6),
            (2, 9),
            (2, 10),
            (2, 13),
            (2, 17),
        ]

        supervisor_permissions = [
            (3, 1),
            (3, 5),
            (3, 7),
            (3, 9),
            (3, 10),
            (3, 11),
            (3, 13),
            (3, 14),
            (3, 15),
            (3, 17),
        ]

        cur.executemany(
            """
            INSERT OR IGNORE INTO Papel_Permissao
            (id_papel, id_permissao)
            VALUES (?, ?);
            """,
            admin_permissions + operador_permissions + supervisor_permissions
        )

        cur.executemany(
            """
            INSERT OR IGNORE INTO Usuario_Papel
            (id_usuario, id_papel)
            VALUES (?, ?);
            """,
            [
                (1, 1),
                (2, 2),
            ]
        )

    def execute_query(
        self,
        query: str,
        params: tuple[Any, ...] = (),
        fetch_one: bool = False,
        fetch_all: bool = False,
        commit: bool = False
    ) -> Optional[Any]:
        """
        Método genérico para consultas.

        Este método poderá ser usado futuramente pelo Controller/API.
        """

        with self.connect() as conn:
            cur = conn.cursor()
            cur.execute(query, params)

            result = None

            if fetch_one:
                row = cur.fetchone()
                result = dict(row) if row else None

            if fetch_all:
                rows = cur.fetchall()
                result = [dict(row) for row in rows]

            if commit:
                conn.commit()

            return result

    def insert(self, table: str, data: dict[str, Any]) -> int:
        """
        Insere um registro em uma tabela.

        Exemplo:
        model.insert("Empresa", {
            "nome_empresa": "Empresa Teste",
            "cnpj": "12345678000199"
        })
        """

        columns = ", ".join(data.keys())
        placeholders = ", ".join(["?"] * len(data))
        values = tuple(data.values())

        query = f"INSERT INTO {table} ({columns}) VALUES ({placeholders});"

        with self.connect() as conn:
            cur = conn.cursor()
            cur.execute(query, values)
            conn.commit()
            return cur.lastrowid

    def get_all(self, table: str) -> list[dict[str, Any]]:
        """
        Retorna todos os registros de uma tabela.
        """

        query = f"SELECT * FROM {table};"
        result = self.execute_query(query, fetch_all=True)
        return result if result else []

    def get_by_id(
        self,
        table: str,
        id_column: str,
        id_value: int
    ) -> Optional[dict[str, Any]]:
        """
        Retorna um registro pelo ID.
        """

        query = f"SELECT * FROM {table} WHERE {id_column} = ?;"
        return self.execute_query(query, (id_value,), fetch_one=True)

    def update(
        self,
        table: str,
        data: dict[str, Any],
        id_column: str,
        id_value: int
    ) -> None:
        """
        Atualiza um registro pelo ID.
        """

        set_clause = ", ".join([f"{column} = ?" for column in data.keys()])
        values = tuple(data.values()) + (id_value,)

        query = f"UPDATE {table} SET {set_clause} WHERE {id_column} = ?;"

        self.execute_query(query, values, commit=True)

    def delete(
        self,
        table: str,
        id_column: str,
        id_value: int
    ) -> None:
        """
        Remove um registro pelo ID.
        """

        query = f"DELETE FROM {table} WHERE {id_column} = ?;"
        self.execute_query(query, (id_value,), commit=True)

    def has_permission(self, login: str, permission_name: str) -> bool:
        """
        Verifica se determinado usuário possui uma permissão.

        Exemplo:
        model.has_permission("admin", "MAQUINA_REMOVER")
        """

        query = """
        SELECT 1
        FROM Usuario u
        INNER JOIN Usuario_Papel up
            ON up.id_usuario = u.id_usuario
        INNER JOIN Papel p
            ON p.id_papel = up.id_papel
        INNER JOIN Papel_Permissao pp
            ON pp.id_papel = p.id_papel
        INNER JOIN Permissao pe
            ON pe.id_permissao = pp.id_permissao
        WHERE u.login = ?
          AND pe.nome_permissao = ?
          AND u.ativo = 1
        LIMIT 1;
        """

        result = self.execute_query(
            query,
            (login, permission_name),
            fetch_one=True
        )

        return result is not None

    def get_user_permissions(self, login: str) -> list[dict[str, Any]]:
        """
        Retorna todas as permissões de um usuário.
        """

        query = """
        SELECT
            u.login,
            p.nome_papel,
            pe.nome_permissao,
            pe.descricao
        FROM Usuario u
        INNER JOIN Usuario_Papel up
            ON up.id_usuario = u.id_usuario
        INNER JOIN Papel p
            ON p.id_papel = up.id_papel
        INNER JOIN Papel_Permissao pp
            ON pp.id_papel = p.id_papel
        INNER JOIN Permissao pe
            ON pe.id_permissao = pp.id_permissao
        WHERE u.login = ?
          AND u.ativo = 1
        ORDER BY p.nome_papel, pe.nome_permissao;
        """

        result = self.execute_query(query, (login,), fetch_all=True)
        return result if result else []

    def get_maintenance_history_by_machine(
        self,
        id_maquina: int
    ) -> list[dict[str, Any]]:
        """
        Consulta o histórico de manutenção de uma máquina.
        """

        query = """
        SELECT
            m.id_manutencao,
            maq.codigo_maquina,
            maq.nome_maquina,
            m.data_manutencao,
            m.descricao_servico,
            m.status_manutencao,
            os.prioridade,
            os.status_ordem,
            os.solicitante
        FROM Manutencao m
        INNER JOIN Maquina maq
            ON maq.id_maquina = m.id_maquina
        INNER JOIN Ordem_de_Servico os
            ON os.id_ordem_servico = m.id_ordem_servico
        WHERE maq.id_maquina = ?
        ORDER BY m.data_manutencao DESC;
        """

        result = self.execute_query(query, (id_maquina,), fetch_all=True)
        return result if result else []

    def get_full_maintenance_report(
        self,
        id_manutencao: int
    ) -> Optional[dict[str, Any]]:
        """
        Consulta consolidada de uma manutenção.

        Essa consulta já deixa pronto um ponto útil para a futura API ou tela
        de detalhes de manutenção.
        """

        query = """
        SELECT
            m.id_manutencao,
            m.data_manutencao,
            m.descricao_servico,
            m.status_manutencao,
            m.observacoes,

            maq.codigo_maquina,
            maq.nome_maquina,
            maq.modelo,
            maq.fabricante,
            maq.numero_serie,
            maq.status_operacional,

            s.nome_setor,
            s.localizacao,

            e.nome_empresa,
            e.cnpj,

            os.id_ordem_servico,
            os.data_abertura,
            os.descricao_solicitacao,
            os.prioridade,
            os.status_ordem,
            os.solicitante,

            lt.id_laudo,
            lt.data_emissao,
            lt.condicao_seguranca,
            lt.status_aprovacao,
            lt.conclusao

        FROM Manutencao m
        INNER JOIN Maquina maq
            ON maq.id_maquina = m.id_maquina
        INNER JOIN Setor s
            ON s.id_setor = maq.id_setor
        INNER JOIN Empresa e
            ON e.id_empresa = s.id_empresa
        INNER JOIN Ordem_de_Servico os
            ON os.id_ordem_servico = m.id_ordem_servico
        LEFT JOIN Laudo_Tecnico lt
            ON lt.id_manutencao = m.id_manutencao
        WHERE m.id_manutencao = ?;
        """

        return self.execute_query(query, (id_manutencao,), fetch_one=True)

    def count_records(self) -> dict[str, int]:
        """
        Retorna a quantidade de registros por tabela.
        """

        tables = [
            "Empresa",
            "Endereco_Empresa",
            "Telefone_Empresa",
            "Email_Empresa",
            "Setor",
            "Maquina",
            "Componente",
            "Ordem_de_Servico",
            "Funcionario",
            "Telefone_Funcionario",
            "Email_Funcionario",
            "Profissional_de_Manutencao",
            "Supervisor",
            "Manutencao",
            "Manutencao_Corretiva",
            "Manutencao_Preventiva",
            "Manutencao_Preditiva",
            "Executada_Por",
            "Laudo_Tecnico",
            "Usuario",
            "Papel",
            "Permissao",
            "Usuario_Papel",
            "Papel_Permissao",
        ]

        counts = {}

        with self.connect() as conn:
            for table in tables:
                total = conn.execute(f"SELECT COUNT(*) FROM {table};").fetchone()[0]
                counts[table] = total

        return counts


if __name__ == "__main__":
    model = DatabaseModel()
    model.initialize_database(reset=True, seed=True)

    print("Banco de dados criado com sucesso.")
    print(f"Arquivo gerado: {model.db_name}")

    print("\nQuantidade de registros por tabela:")
    for table_name, total in model.count_records().items():
        print(f"{table_name}: {total}")

    print("\nTeste de permissão RBAC:")
    print("admin pode remover máquina?", model.has_permission("admin", "MAQUINA_REMOVER"))
    print("operador pode remover máquina?", model.has_permission("operador", "MAQUINA_REMOVER"))

    print("\nExemplo de relatório consolidado da manutenção 1:")
    report = model.get_full_maintenance_report(1)
    print(report)