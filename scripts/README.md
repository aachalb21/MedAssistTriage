Seeding scripts

This folder contains helper scripts to seed demo data.

scripts/seed_supabase.ts
- Reads `data/patients.json` and upserts rows into the `patients` table in Supabase.

How to run (local machine)
1. Ensure `.env.local` contains valid Supabase values:
   - NEXT_PUBLIC_SUPABASE_URL
   - NEXT_PUBLIC_SUPABASE_ANON_KEY
2. Install dependencies (project root):

```powershell
npm install
npm i -D ts-node typescript @types/node
```

3. Run the seed script:

```powershell
npx ts-node scripts/seed_supabase.ts
```

Notes
- The script uses `upsert` keyed by `id`. Make sure your `patients` table has `id` as primary key or unique.
- The demo `patients.json` contains sample fields; match them to your DB schema or edit the mapping in the script.
