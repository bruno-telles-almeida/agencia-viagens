# Agência de Viagens — Tarefa Aula 3

Duas aplicações Python que operam sobre a mesma base de dados relacional
(Supabase/PostgreSQL) e uma base não-relacional (MongoDB Atlas):

- `app_gradio.py` — interface web para o cliente final: cadastra clientes,
  destinos e vendas (Supabase) e cadastra/visualiza comentários (MongoDB Atlas).
- `app_tkinter.py` — interface desktop de administração: CRUD completo
  (Create, Read, Update, Delete) sobre clientes, destinos e vendas no Supabase.

## 1. Criar a conta e o projeto no Supabase

1. Acesse https://supabase.com e clique em **Start your project** / **Sign up**
   (pode entrar com sua conta do GitHub ou Google).
2. Crie uma **New project**: escolha um nome (ex: `agencia-viagens`), uma senha
   para o banco (guarde-a) e a região mais próxima. Aguarde alguns minutos até
   o projeto ficar pronto.
3. No menu lateral, vá em **SQL Editor** → **New query**, cole o conteúdo do
   arquivo [`schema.sql`](schema.sql) deste projeto e clique em **Run**. Isso
   cria as tabelas `clientes`, `destinos` e `vendas`.
4. Vá em **Project Settings** (ícone de engrenagem) → **API**. Copie:
   - **Project URL** → vai em `SUPABASE_URL`
   - **anon public key** → vai em `SUPABASE_KEY`

## 2. Criar a conta e o cluster no MongoDB Atlas

1. Acesse https://www.mongodb.com/cloud/atlas/register e crie uma conta
   gratuita.
2. Crie um cluster gratuito (**M0 Free**). Escolha qualquer provedor/região.
3. Em **Database Access**, crie um usuário de banco (usuário + senha) — guarde
   essa senha.
4. Em **Network Access**, clique em **Add IP Address** → **Allow Access from
   Anywhere** (0.0.0.0/0) para simplificar o desenvolvimento local.
5. Em **Database** → **Connect** → **Drivers**, copie a *connection string*
   (algo como `mongodb+srv://usuario:<password>@cluster0.xxxxx.mongodb.net/...`)
   e substitua `<password>` pela senha criada. Isso vai em `MONGODB_URI`.
6. Não é necessário criar a coleção `comentarios` manualmente — o MongoDB a
   cria automaticamente no primeiro comentário inserido.

## 3. Configurar as credenciais localmente

Copie o arquivo de exemplo e preencha com os valores obtidos acima:

```bash
cp .env.example .env
```

Edite `.env` e preencha `SUPABASE_URL`, `SUPABASE_KEY` e `MONGODB_URI`.

## 4. Ambiente Python

Já existe um ambiente virtual configurado em `.venv` com todas as
dependências instaladas (`gradio`, `supabase`, `pymongo`, `python-dotenv`,
`pandas`). Para usá-lo:

```bash
source .venv/bin/activate
```

Se precisar recriar do zero:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 5. Rodar a aplicação web (Gradio)

```bash
.venv/bin/python app_gradio.py
```

Abra o link mostrado no terminal (geralmente http://127.0.0.1:7860). Fluxo
sugerido: aba **Clientes** → cadastrar → aba **Destinos** → cadastrar → aba
**Vendas** → atualizar listas → registrar venda → aba **Comentários** →
atualizar listas → escrever e enviar comentário → **Ver comentários**.

## 6. Rodar a aplicação desktop (Tkinter)

```bash
.venv/bin/python app_tkinter.py
```

Use as abas **Clientes**, **Destinos** e **Vendas**. Clique em um registro na
lista para carregar os campos e usar **Atualizar** ou **Excluir**; use
**Cadastrar** para inserir um novo registro e **Atualizar Lista** para
recarregar os dados do Supabase.

## Estrutura do projeto

```
agencia-viagens/
├── app_gradio.py        # Parte 1 — interface web
├── app_tkinter.py        # Parte 2 — interface desktop CRUD
├── db/
│   ├── supabase_client.py  # CRUD de clientes, destinos, vendas (Postgres)
│   └── mongo_client.py     # criar/listar comentários (MongoDB)
├── schema.sql             # script para criar as tabelas no Supabase
├── requirements.txt
├── .env.example
└── .venv/                 # ambiente virtual (não versionar)
```
