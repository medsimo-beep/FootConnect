-- FootConnect Chat : exécuter dans Supabase > SQL Editor > New query > Run
create table if not exists chat_messages (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users on delete cascade,
  author_name text not null,
  content text not null,
  created_at timestamptz default now()
);

alter table chat_messages enable row level security;

create policy "read chat messages" on chat_messages for select using (true);
create policy "insert own chat messages" on chat_messages for insert with check (auth.uid() = user_id);
