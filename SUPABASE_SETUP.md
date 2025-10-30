
# Supabase Setup Instructions

## 1. Create a Supabase Project

1. Go to [supabase.com](https://supabase.com) and sign up/login
2. Create a new project
3. Wait for the database to be provisioned

## 2. Run the Database Schema

1. In your Supabase dashboard, go to the SQL Editor
2. Copy the contents of `supabase_schema.sql`
3. Paste and run the SQL to create all necessary tables

## 3. Get Your Credentials

1. Go to Project Settings → API
2. Copy your `Project URL` (this is your SUPABASE_URL)
3. Copy your `anon/public` key (this is your SUPABASE_KEY)

## 4. Set Environment Variables in Replit

1. Open the Secrets tool in Replit (lock icon in the left sidebar)
2. Add the following secrets:
   - `SUPABASE_URL`: Your Supabase project URL
   - `SUPABASE_KEY`: Your Supabase anon/public key

## 5. Configure Row Level Security (Optional but Recommended)

In Supabase SQL Editor, run:

```sql
-- Enable RLS on all tables
ALTER TABLE api_keys ENABLE ROW LEVEL SECURITY;
ALTER TABLE betting_sites ENABLE ROW LEVEL SECURITY;
ALTER TABLE matches ENABLE ROW LEVEL SECURITY;
ALTER TABLE scraper_patterns ENABLE ROW LEVEL SECURITY;

-- Allow service role to do everything (your backend uses this)
CREATE POLICY "Service role has full access" ON api_keys FOR ALL USING (true);
CREATE POLICY "Service role has full access" ON betting_sites FOR ALL USING (true);
CREATE POLICY "Service role has full access" ON matches FOR ALL USING (true);
CREATE POLICY "Service role has full access" ON scraper_patterns FOR ALL USING (true);
```

## 6. Test the Connection

After setting up environment variables, restart your Repl and check the logs. You should see:
- "Loaded X matches from Supabase"
- No errors about missing Supabase credentials

## Features You Get with Supabase

- **PostgreSQL Database**: Production-ready relational database
- **Real-time subscriptions**: Optional - can get live updates on data changes
- **Storage**: Can store files and images if needed later
- **Authentication**: Built-in auth system if you want to add user accounts
- **Auto-generated REST API**: Can query data directly if needed
- **Dashboard**: Easy data viewing and management
- **Backups**: Automatic daily backups
- **Scalability**: Handles much more traffic than Replit DB
