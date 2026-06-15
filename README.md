# Sistema de Controle de Estoque de Sementes com Gestão de Pedidos

Projeto Tecnológico - Curso Superior de Tecnologia em Análise e Desenvolvimento de Sistemas
Aluno: Lucas

Sistema web para controle de estoque de sementes agrícolas entre dois centros
de armazenagem (Goiás e Mato Grosso), com cadastro de produtores rurais e
gestão de pedidos de distribuição com baixa automática de estoque.

---

## 1. Tecnologias utilizadas

- **Python 3** + **Flask** (back-end)
- **Flask-SQLAlchemy** (ORM / banco de dados)
- **Flask-Login** (autenticação)
- **PostgreSQL** (banco de dados em produção) / SQLite (banco local para testes)
- **HTML5, CSS3, Bootstrap 5** (front-end)

---

## 2. Como rodar o sistema no seu computador (teste local)

### Passo 1 - Extrair os arquivos

Extraia o conteúdo deste pacote para uma pasta, por exemplo:
`C:\SistemaSementes`

### Passo 2 - Abrir a pasta no terminal

Abra o **Prompt de Comando (cmd)** e navegue até a pasta:

```
cd C:\SistemaSementes
```

### Passo 3 - Criar e ativar o ambiente virtual (se ainda não tiver feito)

```
python -m venv venv
venv\Scripts\activate
```

Você verá `(venv)` no início da linha quando estiver ativo.

### Passo 4 - Instalar as dependências

```
pip install -r requirements.txt
```

### Passo 5 - Inicializar o banco de dados

Este comando cria as tabelas e alguns dados de exemplo (sementes, centros,
produtores e usuários):

```
python init_db.py
```

Você verá no terminal os logins de teste criados:

```
Administrador -> admin@sementes.com / admin123
Operador      -> operador@sementes.com / operador123
```

### Passo 6 - Rodar o sistema

```
python app.py
```

O terminal mostrará algo como:
```
* Running on http://127.0.0.1:5000
```

Abra o navegador e acesse: **http://127.0.0.1:5000**

Faça login com um dos usuários acima.

---

## 3. Funcionalidades do sistema

| Funcionalidade | Onde encontrar |
|---|---|
| Login / Logout | Tela inicial |
| Painel de controle (resumo geral) | Menu "Painel" |
| Cadastro de sementes (cultura, variedade, lote, validade) | Menu "Sementes" |
| Controle de estoque por centro (Goiás / Mato Grosso) | Menu "Estoque" |
| Registro de entradas e saídas de estoque | Menu "Estoque" > "Registrar Movimentação" |
| Cadastro de produtores rurais | Menu "Produtores" |
| Abertura e confirmação de pedidos (com baixa automática) | Menu "Pedidos" |
| Histórico de movimentações | Menu "Histórico" |
| Gerenciamento de usuários (somente Administrador) | Menu "Usuários" |

---

## 4. Publicando o sistema online (Render.com)

Para a entrega da Etapa 4, é necessário um **link público**. O guia
completo de publicação está no arquivo **GUIA_DEPLOY_RENDER.md**.

Resumindo:

1. Crie uma conta gratuita no [GitHub](https://github.com) e no
   [Render](https://render.com).
2. Suba este projeto para um repositório no GitHub.
3. No Render, crie um banco de dados **PostgreSQL** gratuito.
4. No Render, crie um **Web Service** apontando para o seu repositório.
5. Configure a variável de ambiente `DATABASE_URL` com a URL do banco PostgreSQL.
6. Pronto! O Render vai gerar um link público (ex: `https://seu-projeto.onrender.com`).

---

## 5. Estrutura de pastas do projeto

```
SistemaSementes/
├── app.py                 -> Rotas principais do sistema (telas)
├── models.py               -> Modelos do banco de dados (tabelas)
├── config.py                -> Configurações (banco de dados, chave secreta)
├── init_db.py                -> Script para criar tabelas e dados iniciais
├── requirements.txt           -> Lista de bibliotecas necessárias
├── Procfile                   -> Configuração para publicação no Render
├── .env.example                -> Exemplo de variáveis de ambiente
├── templates/                   -> Telas HTML do sistema
└── static/css/style.css          -> Estilo visual do sistema
```

---

## 6. Usuários de teste

| Perfil | E-mail | Senha |
|---|---|---|
| Administrador | admin@sementes.com | admin123 |
| Operador | operador@sementes.com | operador123 |

> ⚠️ Altere essas senhas após o primeiro acesso em produção.

---

## 7. Modelo de dados (Diagrama ER)

O sistema possui 7 tabelas principais, conforme o Diagrama ER do projeto:

- **usuario** - usuários do sistema (administrador/operador)
- **centro** - centros de armazenagem (Goiás e Mato Grosso)
- **semente** - sementes cadastradas (cultura, variedade, lote, validade)
- **estoque** - quantidade de cada semente em cada centro
- **produtor** - produtores rurais atendidos
- **pedido** - pedidos de distribuição feitos pelos produtores
- **movimentacao** - histórico de entradas e saídas de estoque
