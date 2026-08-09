-- ═══════════════════════════════════════════════════════════════
-- 014: Team Members Table — Enterprise User Management
-- ═══════════════════════════════════════════════════════════════

CREATE TABLE IF NOT EXISTS public.team_members (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    merchant_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'STAFF', -- ADMIN, STAFF, DESIGNER
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- RLS: Only the owner (merchant) can see or manage their team
ALTER TABLE public.team_members ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Merchant manages own team" ON public.team_members
    FOR ALL USING (auth.uid() = merchant_id);

-- Initial seed for demonstration (if desired)
-- INSERT INTO public.team_members (merchant_id, full_name, email, role)
-- VALUES ('...', 'Sarah Chen', 'sarah@example.com', 'ADMIN');
