import sqlite3
from pathlib import Path

DB_NAME = "sistema_manutencao.db"


def conectar():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def criar_tabelas(conn):
    sql = """
    PRAGMA foreign_keys = ON;

    DROP TABLE IF EXISTS Laudo_Tecnico;
    DROP TABLE IF EXISTS Executada_Por;
    DROP TABLE IF EXISTS Manutencao_Preditiva;
    DROP TABLE IF EXISTS Manutencao_Preventiva;
    DROP TABLE IF EXISTS Manutencao_Corretiva;
    DROP TABLE IF EXISTS Manutencao;
    DROP TABLE IF EXISTS Supervisor;
    DROP TABLE IF EXISTS Profissional_de_Manutencao;
    DROP TABLE IF EXISTS Email_Funcionario;
    DROP TABLE IF EXISTS Telefone_Funcionario;
    DROP TABLE IF EXISTS Funcionario;
    DROP TABLE IF EXISTS Ordem_de_Servico;
    DROP TABLE IF EXISTS Componente;
    DROP TABLE IF EXISTS Maquina;
    DROP TABLE IF EXISTS Setor;
    DROP TABLE IF EXISTS Email_Empresa;
    DROP TABLE IF EXISTS Telefone_Empresa;
    DROP TABLE IF EXISTS Endereco_Empresa;
    DROP TABLE IF EXISTS Empresa;
    DROP TABLE IF EXISTS Perfil_Acesso;

    CREATE TABLE Empresa (
        id_empresa INTEGER PRIMARY KEY AUTOINCREMENT,
        nome_empresa TEXT NOT NULL,
        cnpj TEXT NOT NULL UNIQUE,
        CHECK (length(cnpj) = 14),
        CHECK (nome_empresa <> '')
    );

    CREATE TABLE Endereco_Empresa (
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

    CREATE TABLE Telefone_Empresa (
        id_telefone_empresa INTEGER PRIMARY KEY AUTOINCREMENT,
        telefone TEXT NOT NULL,
        id_empresa INTEGER NOT NULL,
        FOREIGN KEY (id_empresa) REFERENCES Empresa(id_empresa)
            ON UPDATE CASCADE
            ON DELETE CASCADE,
        CHECK (length(telefone) >= 8)
    );

    CREATE TABLE Email_Empresa (
        id_email_empresa INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT NOT NULL,
        id_empresa INTEGER NOT NULL,
        FOREIGN KEY (id_empresa) REFERENCES Empresa(id_empresa)
            ON UPDATE CASCADE
            ON DELETE CASCADE,
        CHECK (email LIKE '%@%.%')
    );

    CREATE TABLE Setor (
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

    CREATE TABLE Maquina (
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
        CHECK (status_operacional IN ('Ativa', 'Em manutenção', 'Parada', 'Desativada')),
        CHECK (codigo_maquina <> '')
    );

    CREATE TABLE Componente (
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
        CHECK (vida_util_estimada > 0),
        CHECK (status_componente IN ('Em uso', 'Substituído', 'Desgastado', 'Inativo'))
    );

    CREATE TABLE Ordem_de_Servico (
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
        CHECK (prioridade IN ('Baixa', 'Média', 'Alta', 'Crítica')),
        CHECK (status_ordem IN ('Aberta', 'Em análise', 'Em execução', 'Concluída', 'Cancelada'))
    );

    CREATE TABLE Funcionario (
        id_funcionario INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL,
        cpf TEXT NOT NULL UNIQUE,
        matricula TEXT NOT NULL UNIQUE,
        cargo TEXT NOT NULL,
        CHECK (length(cpf) = 11),
        CHECK (nome <> '')
    );

    CREATE TABLE Telefone_Funcionario (
        id_telefone_funcionario INTEGER PRIMARY KEY AUTOINCREMENT,
        telefone TEXT NOT NULL,
        id_funcionario INTEGER NOT NULL,
        FOREIGN KEY (id_funcionario) REFERENCES Funcionario(id_funcionario)
            ON UPDATE CASCADE
            ON DELETE CASCADE,
        CHECK (length(telefone) >= 8)
    );

    CREATE TABLE Email_Funcionario (
        id_email_funcionario INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT NOT NULL,
        id_funcionario INTEGER NOT NULL,
        FOREIGN KEY (id_funcionario) REFERENCES Funcionario(id_funcionario)
            ON UPDATE CASCADE
            ON DELETE CASCADE,
        CHECK (email LIKE '%@%.%')
    );

    CREATE TABLE Profissional_de_Manutencao (
        id_funcionario INTEGER PRIMARY KEY,
        area_atuacao TEXT NOT NULL,
        FOREIGN KEY (id_funcionario) REFERENCES Funcionario(id_funcionario)
            ON UPDATE CASCADE
            ON DELETE CASCADE,
        CHECK (area_atuacao <> '')
    );

    CREATE TABLE Supervisor (
        id_funcionario INTEGER PRIMARY KEY,
        id_setor INTEGER NOT NULL,
        FOREIGN KEY (id_funcionario) REFERENCES Funcionario(id_funcionario)
            ON UPDATE CASCADE
            ON DELETE CASCADE,
        FOREIGN KEY (id_setor) REFERENCES Setor(id_setor)
            ON UPDATE CASCADE
            ON DELETE RESTRICT
    );

    CREATE TABLE Manutencao (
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
        CHECK (status_manutencao IN ('Programada', 'Em andamento', 'Concluída', 'Cancelada')),
        CHECK (descricao_servico <> '')
    );

    CREATE TABLE Manutencao_Corretiva (
        id_manutencao INTEGER PRIMARY KEY,
        falha_identificada TEXT NOT NULL,
        causa_provavel TEXT,
        acao_corretiva_realizada TEXT NOT NULL,
        tempo_maquina_parada REAL,
        FOREIGN KEY (id_manutencao) REFERENCES Manutencao(id_manutencao)
            ON UPDATE CASCADE
            ON DELETE CASCADE,
        CHECK (tempo_maquina_parada IS NULL OR tempo_maquina_parada >= 0)
    );

    CREATE TABLE Manutencao_Preventiva (
        id_manutencao INTEGER PRIMARY KEY,
        checklist_prevista TEXT NOT NULL,
        periodicidade TEXT NOT NULL,
        proxima_manutencao DATE NOT NULL,
        FOREIGN KEY (id_manutencao) REFERENCES Manutencao(id_manutencao)
            ON UPDATE CASCADE
            ON DELETE CASCADE,
        CHECK (periodicidade <> '')
    );

    CREATE TABLE Manutencao_Preditiva (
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
        CHECK (valor_medido >= 0),
        CHECK (limite_aceitavel >= 0)
    );

    CREATE TABLE Executada_Por (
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

    CREATE TABLE Laudo_Tecnico (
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
        CHECK (condicao_seguranca IN ('Segura', 'Restrita', 'Insegura')),
        CHECK (status_aprovacao IN ('Aprovado', 'Reprovado', 'Pendente'))
    );

    CREATE TABLE Perfil_Acesso (
        id_perfil INTEGER PRIMARY KEY AUTOINCREMENT,
        nome_perfil TEXT NOT NULL UNIQUE,
        descricao TEXT NOT NULL,
        pode_consultar INTEGER NOT NULL DEFAULT 1,
        pode_inserir INTEGER NOT NULL DEFAULT 0,
        pode_atualizar INTEGER NOT NULL DEFAULT 0,
        pode_remover INTEGER NOT NULL DEFAULT 0,
        CHECK (pode_consultar IN (0, 1)),
        CHECK (pode_inserir IN (0, 1)),
        CHECK (pode_atualizar IN (0, 1)),
        CHECK (pode_remover IN (0, 1))
    );
    """
    conn.executescript(sql)
    conn.commit()


def inserir_dados(conn):
    cur = conn.cursor()

    empresas = [
        ("Madeireira Planalto Norte LTDA", "12345678000190"),
        ("Indústria Mecânica Serrana SA", "22345678000191"),
        ("Fábrica de Componentes Sul LTDA", "32345678000192"),
        ("Metalúrgica São Bento LTDA", "42345678000193"),
        ("Moveleira Industrial Brasil LTDA", "52345678000194"),
        ("Usinagem Técnica Catarinense LTDA", "62345678000195"),
    ]
    cur.executemany(
        "INSERT INTO Empresa (nome_empresa, cnpj) VALUES (?, ?);",
        empresas
    )

    enderecos = [
        ("Rua das Indústrias, 100", "Industrial Norte", 1),
        ("Avenida Central, 250", "Centro", 2),
        ("Rua dos Componentes, 45", "Distrito Industrial", 3),
        ("Rua da Metalurgia, 700", "Progresso", 4),
        ("Estrada da Produção, 155", "Serra Alta", 5),
        ("Rua Técnica, 880", "Colonial", 6),
    ]
    cur.executemany(
        "INSERT INTO Endereco_Empresa (rua, bairro, id_empresa) VALUES (?, ?, ?);",
        enderecos
    )

    telefones_empresa = [
        ("4733331000", 1),
        ("4733332000", 2),
        ("4733333000", 3),
        ("4733334000", 4),
        ("4733335000", 5),
        ("4733336000", 6),
    ]
    cur.executemany(
        "INSERT INTO Telefone_Empresa (telefone, id_empresa) VALUES (?, ?);",
        telefones_empresa
    )

    emails_empresa = [
        ("manutencao@planaltonorte.com.br", 1),
        ("contato@serrana.com.br", 2),
        ("engenharia@componentessul.com.br", 3),
        ("suporte@metalurgicasb.com.br", 4),
        ("controle@moveleirabrasil.com.br", 5),
        ("tecnica@usinagemcatarinense.com.br", 6),
    ]
    cur.executemany(
        "INSERT INTO Email_Empresa (email, id_empresa) VALUES (?, ?);",
        emails_empresa
    )

    setores = [
        ("Produção", "Área principal de fabricação", "Galpão 01", 1),
        ("Usinagem", "Setor de usinagem de peças", "Galpão 02", 2),
        ("Montagem", "Montagem de conjuntos mecânicos", "Linha 03", 3),
        ("Embalagem", "Área de embalagem final", "Galpão 04", 4),
        ("Acabamento", "Setor de acabamento superficial", "Linha 05", 5),
        ("Manutenção Interna", "Oficina interna de manutenção", "Bloco Técnico", 6),
    ]
    cur.executemany(
        """
        INSERT INTO Setor (nome_setor, descricao, localizacao, id_empresa)
        VALUES (?, ?, ?, ?);
        """,
        setores
    )

    maquinas = [
        ("M01", "Serra Fita", "SF-500", "Metalmaq", "SF500-2020-001", "2020-02-10", "Ativa", 1),
        ("M02", "Torno CNC", "TCN-300", "CNC Brasil", "TCN300-2019-002", "2019-05-15", "Em manutenção", 2),
        ("M03", "Prensa Hidráulica", "PH-100", "HidraSul", "PH100-2021-003", "2021-08-20", "Ativa", 3),
        ("M04", "Esteira Transportadora", "ET-40", "Transmaq", "ET40-2018-004", "2018-03-12", "Parada", 4),
        ("M05", "Lixadeira Industrial", "LX-900", "LixaTec", "LX900-2022-005", "2022-11-01", "Ativa", 5),
        ("M06", "Compressor de Ar", "CA-50", "Pneumaq", "CA50-2020-006", "2020-07-30", "Desativada", 6),
    ]
    cur.executemany(
        """
        INSERT INTO Maquina
        (codigo_maquina, nome_maquina, modelo, fabricante, numero_serie, data_aquisicao, status_operacional, id_setor)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?);
        """,
        maquinas
    )

    componentes = [
        ("Motor principal", "Elétrico", "WEG", 24000, "2020-02-15", "Em uso", 1),
        ("Rolamento do eixo", "Mecânico", "SKF", 12000, "2019-06-01", "Desgastado", 2),
        ("Válvula direcional", "Hidráulico", "Bosch Rexroth", 18000, "2021-09-10", "Em uso", 3),
        ("Correia transportadora", "Transmissão", "Continental", 10000, "2018-04-05", "Substituído", 4),
        ("Sensor de vibração", "Eletrônico", "IFM", 30000, "2022-12-01", "Em uso", 5),
        ("Pressostato", "Pneumático", "Festo", 15000, "2020-08-15", "Inativo", 6),
    ]
    cur.executemany(
        """
        INSERT INTO Componente
        (nome_componente, tipo_componente, fabricante, vida_util_estimada, data_instalacao, status_componente, id_maquina)
        VALUES (?, ?, ?, ?, ?, ?, ?);
        """,
        componentes
    )

    ordens = [
        ("2026-06-01", "Ruído elevado no conjunto de corte", "Alta", "Concluída", "Operador João", 1),
        ("2026-06-02", "Inspeção preventiva do torno CNC", "Média", "Concluída", "Supervisor Carlos", 2),
        ("2026-06-03", "Análise de temperatura da unidade hidráulica", "Baixa", "Concluída", "Técnico Marcos", 3),
        ("2026-06-04", "Falha na movimentação da esteira", "Crítica", "Em execução", "Operador Pedro", 4),
        ("2026-06-05", "Troca programada de abrasivos", "Média", "Aberta", "Operador Luiz", 5),
        ("2026-06-06", "Avaliação de perda de pressão", "Alta", "Em análise", "Técnico Renato", 6),
    ]
    cur.executemany(
        """
        INSERT INTO Ordem_de_Servico
        (data_abertura, descricao_solicitacao, prioridade, status_ordem, solicitante, id_maquina)
        VALUES (?, ?, ?, ?, ?, ?);
        """,
        ordens
    )

    funcionarios = [
        ("Carlos Almeida", "11111111111", "MAT001", "Supervisor de Manutenção"),
        ("Marcos Pereira", "22222222222", "MAT002", "Técnico Mecânico"),
        ("Ana Souza", "33333333333", "MAT003", "Técnica Eletricista"),
        ("Renato Lima", "44444444444", "MAT004", "Técnico Hidráulico"),
        ("Fernanda Costa", "55555555555", "MAT005", "Supervisora de Produção"),
        ("João Martins", "66666666666", "MAT006", "Técnico de Automação"),
    ]
    cur.executemany(
        """
        INSERT INTO Funcionario (nome, cpf, matricula, cargo)
        VALUES (?, ?, ?, ?);
        """,
        funcionarios
    )

    telefones_funcionarios = [
        ("47990010001", 1),
        ("47990010002", 2),
        ("47990010003", 3),
        ("47990010004", 4),
        ("47990010005", 5),
        ("47990010006", 6),
    ]
    cur.executemany(
        """
        INSERT INTO Telefone_Funcionario (telefone, id_funcionario)
        VALUES (?, ?);
        """,
        telefones_funcionarios
    )

    emails_funcionarios = [
        ("carlos.almeida@empresa.com.br", 1),
        ("marcos.pereira@empresa.com.br", 2),
        ("ana.souza@empresa.com.br", 3),
        ("renato.lima@empresa.com.br", 4),
        ("fernanda.costa@empresa.com.br", 5),
        ("joao.martins@empresa.com.br", 6),
    ]
    cur.executemany(
        """
        INSERT INTO Email_Funcionario (email, id_funcionario)
        VALUES (?, ?);
        """,
        emails_funcionarios
    )

    profissionais = [
        (2, "Mecânica"),
        (3, "Elétrica"),
        (4, "Hidráulica"),
        (6, "Automação"),
    ]
    cur.executemany(
        """
        INSERT INTO Profissional_de_Manutencao (id_funcionario, area_atuacao)
        VALUES (?, ?);
        """,
        profissionais
    )

    supervisores = [
        (1, 1),
        (5, 5),
    ]
    cur.executemany(
        """
        INSERT INTO Supervisor (id_funcionario, id_setor)
        VALUES (?, ?);
        """,
        supervisores
    )

    manutencoes = [
        ("2026-06-07", "Substituição de rolamento e ajuste do conjunto de corte", "Concluída", "Máquina liberada após teste operacional", 1, 1),
        ("2026-06-08", "Inspeção preventiva de guias, fusos e lubrificação", "Concluída", "Sem anomalias críticas", 2, 2),
        ("2026-06-09", "Medição térmica da unidade hidráulica", "Concluída", "Temperatura dentro do limite aceitável", 3, 3),
        ("2026-06-10", "Avaliação de falha na esteira transportadora", "Em andamento", "Aguardando componente de reposição", 4, 4),
        ("2026-06-11", "Troca programada de abrasivos e limpeza interna", "Programada", "Planejada para próxima parada", 5, 5),
        ("2026-06-12", "Inspeção de perda de pressão do compressor", "Em andamento", "Teste de estanqueidade em execução", 6, 6),
    ]
    cur.executemany(
        """
        INSERT INTO Manutencao
        (data_manutencao, descricao_servico, status_manutencao, observacoes, id_maquina, id_ordem_servico)
        VALUES (?, ?, ?, ?, ?, ?);
        """,
        manutencoes
    )

    corretivas = [
        (1, "Ruído excessivo no rolamento", "Desgaste natural do componente", "Substituição do rolamento e alinhamento do eixo", 3.50),
        (4, "Esteira sem movimentação", "Rompimento parcial da correia", "Correia removida e substituição programada", 5.00),
    ]
    cur.executemany(
        """
        INSERT INTO Manutencao_Corretiva
        (id_manutencao, falha_identificada, causa_provavel, acao_corretiva_realizada, tempo_maquina_parada)
        VALUES (?, ?, ?, ?, ?);
        """,
        corretivas
    )

    preventivas = [
        (2, "Verificar guias, fusos, lubrificação, fixações e proteções", "Mensal", "2026-07-08"),
        (5, "Trocar abrasivos, limpar compartimento interno e verificar proteções", "Bimestral", "2026-08-11"),
    ]
    cur.executemany(
        """
        INSERT INTO Manutencao_Preventiva
        (id_manutencao, checklist_prevista, periodicidade, proxima_manutencao)
        VALUES (?, ?, ?, ?);
        """,
        preventivas
    )

    preditivas = [
        (3, "Temperatura hidráulica", 62.50, 80.00, "Termografia", "Estabilidade térmica observada", "Manter monitoramento mensal"),
        (6, "Pressão pneumática", 5.20, 6.00, "Medição de pressão", "Queda gradual de pressão", "Investigar vazamentos e conexões"),
    ]
    cur.executemany(
        """
        INSERT INTO Manutencao_Preditiva
        (id_manutencao, parametro_monitorado, valor_medido, limite_aceitavel, tecnica_utilizada, tendencia_identificada, recomendacao_tecnica)
        VALUES (?, ?, ?, ?, ?, ?, ?);
        """,
        preditivas
    )

    execucoes = [
        (2, 1, "Responsável pela substituição mecânica", "2026-06-07 08:00:00", "2026-06-07 11:30:00"),
        (3, 2, "Inspeção elétrica e testes de comando", "2026-06-08 09:00:00", "2026-06-08 10:30:00"),
        (4, 3, "Medição e avaliação hidráulica", "2026-06-09 13:00:00", "2026-06-09 14:30:00"),
        (2, 4, "Diagnóstico mecânico da esteira", "2026-06-10 08:30:00", None),
        (6, 5, "Apoio em bloqueio e teste operacional", "2026-06-11 15:00:00", None),
        (4, 6, "Teste de estanqueidade pneumática", "2026-06-12 10:00:00", None),
    ]
    cur.executemany(
        """
        INSERT INTO Executada_Por
        (id_funcionario, id_manutencao, funcao_na_manutencao, data_inicio, data_fim)
        VALUES (?, ?, ?, ?, ?);
        """,
        execucoes
    )

    laudos = [
        ("2026-06-07", "Avaliação da substituição do rolamento e teste funcional.", "Equipamento liberado para operação.", "Monitorar ruído na próxima semana.", "Segura", "Aprovado", 1, 1),
        ("2026-06-08", "Inspeção preventiva executada conforme checklist.", "Equipamento em condição adequada.", "Manter rotina mensal.", "Segura", "Aprovado", 2, 1),
        ("2026-06-09", "Análise térmica sem evidência de sobreaquecimento.", "Sistema hidráulico dentro dos parâmetros.", "Repetir análise em 30 dias.", "Segura", "Aprovado", 3, 1),
        ("2026-06-10", "Falha na esteira ainda em tratamento.", "Equipamento não liberado.", "Substituir correia antes da liberação.", "Insegura", "Pendente", 4, 5),
        ("2026-06-11", "Manutenção preventiva programada, ainda não finalizada.", "Aguardar execução completa.", "Executar teste operacional após troca dos abrasivos.", "Restrita", "Pendente", 5, 5),
        ("2026-06-12", "Perda de pressão em análise.", "Equipamento deve permanecer bloqueado até conclusão.", "Verificar conexões, mangueiras e pressostato.", "Restrita", "Pendente", 6, 1),
    ]
    cur.executemany(
        """
        INSERT INTO Laudo_Tecnico
        (data_emissao, descricao_tecnica, conclusao, recomendacoes, condicao_seguranca, status_aprovacao, id_manutencao, id_funcionario)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?);
        """,
        laudos
    )

    perfis = [
        ("Administrador", "Perfil com acesso total ao banco de dados.", 1, 1, 1, 1),
        ("Operador", "Perfil com permissão para consulta e inserção de registros.", 1, 1, 0, 0),
    ]
    cur.executemany(
        """
        INSERT INTO Perfil_Acesso
        (nome_perfil, descricao, pode_consultar, pode_inserir, pode_atualizar, pode_remover)
        VALUES (?, ?, ?, ?, ?, ?);
        """,
        perfis
    )

    conn.commit()


def consultar_resumo(conn):
    tabelas = [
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
        "Perfil_Acesso",
    ]

    print("\nResumo de registros inseridos:")
    for tabela in tabelas:
        total = conn.execute(f"SELECT COUNT(*) FROM {tabela};").fetchone()[0]
        print(f"{tabela}: {total} registro(s)")


def main():
    db_path = Path(DB_NAME)

    if db_path.exists():
        db_path.unlink()

    conn = conectar()

    try:
        criar_tabelas(conn)
        inserir_dados(conn)
        consultar_resumo(conn)
        print(f"\nBanco criado com sucesso: {DB_NAME}")
    except sqlite3.Error as erro:
        print("Erro ao criar o banco de dados:")
        print(erro)
    finally:
        conn.close()


if __name__ == "__main__":
    main()