-- FootConnect: run this once in Supabase > SQL Editor > New query > Run

-- 1. Tables
create table profiles (
  id uuid primary key references auth.users on delete cascade,
  name text not null,
  role text not null default 'Player' check (role in ('Player','Scout','Team','Manager')),
  city text default '',
  position text default '',
  club text default '',
  age int
);

create table clips (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users on delete cascade,
  author_name text not null,
  title text not null,
  pos text not null,
  link text default '',
  video_url text default '',
  created_at timestamptz default now()
);

create table likes (
  user_id uuid references auth.users on delete cascade,
  clip_id uuid references clips on delete cascade,
  primary key (user_id, clip_id)
);

create table listings (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users on delete cascade,
  kind text not null check (kind in ('Team','Scout','Manager')),
  name text not null,
  city text default '',
  level text default '',
  looking text default '',
  style text default '',
  exp int default 0,
  created_at timestamptz default now()
);

create table connections (
  user_id uuid references auth.users on delete cascade,
  target_id uuid references auth.users on delete cascade,
  primary key (user_id, target_id)
);

-- 2. Security: everyone can read public content, you can only change your own
alter table profiles enable row level security;
alter table clips enable row level security;
alter table likes enable row level security;
alter table listings enable row level security;
alter table connections enable row level security;

create policy "read profiles" on profiles for select using (true);
create policy "update own profile" on profiles for update using (auth.uid() = id) with check (auth.uid() = id);

create policy "read clips" on clips for select using (true);
create policy "insert own clips" on clips for insert with check (auth.uid() = user_id);
create policy "delete own clips" on clips for delete using (auth.uid() = user_id);

create policy "read likes" on likes for select using (true);
create policy "insert own likes" on likes for insert with check (auth.uid() = user_id);
create policy "delete own likes" on likes for delete using (auth.uid() = user_id);

create policy "read listings" on listings for select using (true);
create policy "insert own listings" on listings for insert with check (auth.uid() = user_id);
create policy "delete own listings" on listings for delete using (auth.uid() = user_id);

create policy "read own connections" on connections for select using (auth.uid() = user_id);
create policy "insert own connections" on connections for insert with check (auth.uid() = user_id);
create policy "delete own connections" on connections for delete using (auth.uid() = user_id);

-- 3. Create a profile automatically when someone signs up
create function public.handle_new_user() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  insert into public.profiles (id, name, role)
  values (
    new.id,
    coalesce(new.raw_user_meta_data->>'name', 'Player'),
    coalesce(new.raw_user_meta_data->>'role', 'Player')
  );
  return new;
end;
$$;

create trigger on_auth_user_created
  after insert on auth.users
  for each row execute function public.handle_new_user();

-- 4. Video storage (public bucket, each user uploads only in their own folder)
insert into storage.buckets (id, name, public) values ('clips', 'clips', true)
on conflict (id) do nothing;

create policy "read clip videos" on storage.objects for select using (bucket_id = 'clips');
create policy "upload own clip videos" on storage.objects for insert to authenticated
  with check (bucket_id = 'clips' and (storage.foldername(name))[1] = auth.uid()::text);
create policy "delete own clip videos" on storage.objects for delete to authenticated
  using (bucket_id = 'clips' and (storage.foldername(name))[1] = auth.uid()::text);
