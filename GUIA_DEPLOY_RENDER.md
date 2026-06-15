# Guia de Publicação do Sistema (Deploy no Render.com)

Este guia mostra, passo a passo, como colocar o sistema no ar e gerar um
**link público** para entrega do projeto. Vamos usar duas ferramentas
gratuitas: **GitHub** (para guardar o código) e **Render** (para hospedar
o sistema).

---

## Parte 1 - Enviar o código para o GitHub

### 1.1 Criar conta no GitHub

Acesse **https://github.com** e crie uma conta gratuita (se ainda não tiver).

### 1.2 Criar um novo repositório

1. No GitHub, clique no botão **"+"** no canto superior direito e escolha
   **"New repository"**.
2. Em **Repository name**, digite: `sistema-controle-sementes`
3. Deixe como **Public** (público).
4. **NÃO** marque "Add a README file" (o projeto já tem um).
5. Clique em **Create repository**.
6. Deixe essa página aberta - você vai precisar dos comandos mostrados nela.

### 1.3 Configurar o Git no seu computador (apenas na primeira vez)

Abra o **Prompt de Comando** dentro da pasta do projeto e digite (troque pelo
seu nome e e-mail do GitHub):

```
git config --global user.name "Seu Nome"
git config --global user.email "seu-email@exemplo.com"
```

### 1.4 Enviar o código para o GitHub

Dentro da pasta do projeto (`C:\SistemaSementes`), execute um comando por vez:

```
git init
git add .
git commit -m "Versão inicial do sistema"
git branch -M main
git remote add origin https://github.com/SEU-USUARIO/sistema-controle-sementes.git
git push -u origin main
```

> Troque `SEU-USUARIO` pelo seu nome de usuário do GitHub. Esse endereço
> aparece na página do repositório que você criou no passo 1.2.

Na primeira vez, o Git pode abrir uma janela do navegador pedindo para você
fazer login no GitHub e autorizar o acesso. Basta fazer login normalmente.

Quando terminar, atualize a página do seu repositório no GitHub - você verá
todos os arquivos do projeto lá.

---

## Parte 2 - Criar o banco de dados PostgreSQL no Render

### 2.1 Criar conta no Render

Acesse **https://render.com** e crie uma conta gratuita (pode usar login
com GitHub para facilitar).

### 2.2 Criar o banco de dados

1. No painel do Render, clique em **"New +"** e escolha **"PostgreSQL"**.
2. Preencha:
   - **Name**: `sementes-db`
   - **Database**: `sementes`
   - **Region**: escolha a mais próxima (ex: Ohio ou São Paulo, se disponível)
   - **Plan**: **Free**
3. Clique em **Create Database**.
4. Aguarde alguns segundos até o banco ficar com status **Available**.
5. Na página do banco, procure o campo **"Internal Database URL"** e copie
   essa URL (vamos usar no próximo passo). Ela se parece com:
   `postgresql://usuario:senha@host/sementes`

> ⚠️ Bancos gratuitos do Render expiram após cerca de 30 dias. Se o seu
> projeto for avaliado depois desse período, basta criar um novo banco
> gratuito e atualizar a variável `DATABASE_URL` no Web Service (Parte 3.5).

---

## Parte 3 - Criar o Web Service (publicar o sistema)

### 3.1 Criar o serviço

1. No painel do Render, clique em **"New +"** e escolha **"Web Service"**.
2. Conecte sua conta do GitHub (caso ainda não esteja conectada) e selecione
   o repositório `sistema-controle-sementes`.

### 3.2 Configurações básicas

- **Name**: `sistema-controle-sementes` (ou outro nome de sua escolha - esse
  nome vai aparecer no link público)
- **Region**: a mesma escolhida para o banco de dados
- **Branch**: `main`
- **Runtime**: **Python 3**

### 3.3 Comandos de build e start

- **Build Command**:
  ```
  pip install -r requirements.txt
  ```
- **Start Command**:
  ```
  gunicorn app:app
  ```

### 3.4 Plano

- Selecione o plano **Free**.

### 3.5 Variáveis de ambiente

Antes de clicar em "Create", role até a seção **"Environment Variables"**
e adicione:

| Key | Value |
|---|---|
| `DATABASE_URL` | Cole aqui a "Internal Database URL" copiada no passo 2.2 |
| `SECRET_KEY` | Digite qualquer texto aleatório, ex: `s3m3nt3s-2026-segredo` |

### 3.6 Criar o serviço

Clique em **"Create Web Service"**. O Render vai começar a instalar as
dependências e iniciar o sistema. Isso pode levar alguns minutos.

Quando o status ficar **"Live"**, o sistema está no ar! 🎉

O link público aparece no topo da página, algo como:
```
https://sistema-controle-sementes.onrender.com
```

---

## Parte 4 - Testar o sistema publicado

1. Acesse o link gerado pelo Render.
2. Faça login com:
   - **Administrador**: admin@sementes.com / admin123
   - **Operador**: operador@sementes.com / operador123
3. Navegue pelas telas (Painel, Sementes, Estoque, Produtores, Pedidos,
   Histórico, Usuários) para confirmar que tudo está funcionando.

> ⚠️ No plano gratuito, o serviço "dorme" após 15 minutos sem uso. O primeiro
> acesso depois disso pode levar de 30 a 60 segundos para carregar - isso é
> normal, basta aguardar.

---

## Parte 5 - Atualizando o sistema depois (opcional)

Se você fizer alterações no código no futuro, basta repetir:

```
git add .
git commit -m "Descrição da alteração"
git push
```

O Render detecta automaticamente o novo envio e atualiza o sistema publicado.

---

## Resolução de problemas comuns

**Erro "Application failed to respond" ou tela de erro ao abrir o link:**
- Verifique se a variável `DATABASE_URL` foi configurada corretamente.
- Veja os logs em "Logs" no painel do serviço no Render para identificar o erro.

**Erro relacionado a "psycopg2":**
- Confirme que o arquivo `requirements.txt` foi enviado para o GitHub e
  contém a linha `psycopg2-binary`.

**Login não funciona / página de login não carrega dados:**
- O banco é populado automaticamente na primeira inicialização. Aguarde o
  deploy terminar completamente (status "Live") e tente novamente.
