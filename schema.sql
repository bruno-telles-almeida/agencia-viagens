-- Execute este script no SQL Editor do Supabase (Project > SQL Editor > New query)
-- Cria as três tabelas relacionais usadas pelas aplicações Gradio e Tkinter.

create table if not exists clientes (
    id bigint generated always as identity primary key,
    nome text not null,
    email text not null
);

create table if not exists destinos (
    id bigint generated always as identity primary key,
    nome text not null,
    pais text not null,
    preco numeric(10, 2) not null
);

create table if not exists vendas (
    id bigint generated always as identity primary key,
    cliente_id bigint not null references clientes(id) on delete cascade,
    destino_id bigint not null references destinos(id) on delete cascade,
    data_viagem date not null
);
