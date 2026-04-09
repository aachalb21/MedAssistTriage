const fs = require('fs')
const path = require('path')
// Provide a global fetch implementation for Supabase (Node older versions may not have fetch)
try {
  if (typeof globalThis.fetch !== 'function') {
    // node-fetch v2 supports CommonJS require
    globalThis.fetch = require('node-fetch')
  }
} catch (e) {
  // if node-fetch is not installed, Supabase client will fail; user should install node-fetch@2
}

const { createClient } = require('@supabase/supabase-js')

// Load simple .env.local parser (no external deps). It ignores comments and blank lines.
function loadEnvLocal(envPath) {
  if (!fs.existsSync(envPath)) return
  const raw = fs.readFileSync(envPath, 'utf8')
  for (const line of raw.split(/\r?\n/)) {
    const trimmed = line.trim()
    if (!trimmed || trimmed.startsWith('#')) continue
    const eq = trimmed.indexOf('=')
    if (eq === -1) continue
    const key = trimmed.substring(0, eq).trim()
    let val = trimmed.substring(eq + 1).trim()
    // strip surrounding quotes
    if ((val.startsWith("\"") && val.endsWith("\"")) || (val.startsWith("'") && val.endsWith("'"))) {
      val = val.substring(1, val.length - 1)
    }
    process.env[key] = val
  }
}

const envPath = path.join(__dirname, '..', '.env.local')
loadEnvLocal(envPath)

const SUPABASE_URL = process.env.NEXT_PUBLIC_SUPABASE_URL
const SUPABASE_KEY = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY
if (!SUPABASE_URL || !SUPABASE_KEY) {
  console.error('Missing NEXT_PUBLIC_SUPABASE_URL or NEXT_PUBLIC_SUPABASE_ANON_KEY in .env.local')
  process.exit(1)
}

const supabase = createClient(SUPABASE_URL, SUPABASE_KEY)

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
  console.error('Fatal error', err.message || err)
  process.exit(1)
})
