import fs from 'fs'
import path from 'path'
import { supabase } from '../lib/supabase'

// Simple seeding script: reads data/patients.json and inserts into 'patients' table.
// Usage: node -r ts-node/register scripts/seed_supabase.ts
// Ensure your .env.local contains NEXT_PUBLIC_SUPABASE_URL and NEXT_PUBLIC_SUPABASE_ANON_KEY

async function main() {
  const file = path.join(__dirname, '..', 'data', 'patients.json')
  if (!fs.existsSync(file)) {
    console.error('patients.json not found at', file)
    process.exit(1)
  }

  const raw = fs.readFileSync(file, 'utf-8')
  const patients = JSON.parse(raw)

  console.log(`Found ${patients.length} patients. Inserting...`)

  for (const p of patients) {
    // Map to database columns — adjust field names if your table differs
    const { data, error } = await supabase.from('patients').upsert(p, { onConflict: 'id' })
    if (error) {
      console.error('Insert error for', p.id, error.message)
    } else {
      console.log('Upserted', p.id)
    }
  }

  console.log('Seeding finished')
}

main().catch((err) => {
  console.error(err)
  process.exit(1)
})
