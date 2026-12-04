import type { SupabaseCloudConfig, UnifiedGameState } from '../types/game';
import { migrateGameState } from './gameStore';

export const SUPABASE_SETUP_SQL = `-- Exécute ce script une seule fois dans le SQL Editor de ton projet Supabase
CREATE TABLE IF NOT EXISTS public.jeux_linux_saves (
  slot_name text PRIMARY KEY,
  day integer NOT NULL DEFAULT 1,
  money integer NOT NULL DEFAULT 0,
  reputation integer NOT NULL DEFAULT 0,
  payload jsonb NOT NULL,
  updated_at timestamptz NOT NULL DEFAULT now()
);

ALTER TABLE public.jeux_linux_saves ENABLE ROW LEVEL SECURITY;

-- Politique simple pour usage personnel (clé anon)
CREATE POLICY "Allow anon read write saves"
  ON public.jeux_linux_saves
  FOR ALL
  TO anon
  USING (true)
  WITH CHECK (true);`;

function cleanBaseUrl(url: string): string {
  return url.trim().replace(/\/+$/, '');
}

function buildHeaders(anonKey: string): Record<string, string> {
  return {
    apikey: anonKey.trim(),
    Authorization: `Bearer ${anonKey.trim()}`,
    'Content-Type': 'application/json',
  };
}

export async function testSupabaseConnection(
  cfg: SupabaseCloudConfig,
): Promise<{ ok: boolean; message: string }> {
  if (!cfg.url.trim() || !cfg.anonKey.trim()) {
    return { ok: false, message: 'Renseigne ton URL Supabase et ta clé Anon.' };
  }
  try {
    const table = cfg.tableName.trim() || 'jeux_linux_saves';
    const res = await fetch(
      `${cleanBaseUrl(cfg.url)}/rest/v1/${encodeURIComponent(table)}?select=slot_name,day,updated_at&limit=5`,
      { headers: buildHeaders(cfg.anonKey) },
    );
    if (!res.ok) {
      const txt = await res.text();
      return {
        ok: false,
        message: `HTTP ${res.status} — Vérifie l’URL, la clé Anon ou si la table "${table}" a bien été créée.`,
      };
    }
    const rows = (await res.json()) as Array<{ slot_name: string; day: number }>;
    return {
      ok: true,
      message: `Connexion Supabase OK ! ${rows.length} sauvegarde(s) cloud trouvée(s).`,
    };
  } catch (err) {
    return {
      ok: false,
      message: `Erreur réseau : ${err instanceof Error ? err.message : String(err)}`,
    };
  }
}

export async function uploadSaveToSupabase(
  state: UnifiedGameState,
): Promise<{ ok: boolean; message: string; syncedAt?: string }> {
  const cfg = state.supabase;
  if (!cfg.url.trim() || !cfg.anonKey.trim()) {
    return { ok: false, message: 'Configure ton URL et clé Anon Supabase d’abord.' };
  }
  try {
    const table = cfg.tableName.trim() || 'jeux_linux_saves';
    const slot = cfg.slotName.trim() || 'default';
    const nowIso = new Date().toISOString();

    const res = await fetch(
      `${cleanBaseUrl(cfg.url)}/rest/v1/${encodeURIComponent(table)}?on_conflict=slot_name`,
      {
        method: 'POST',
        headers: {
          ...buildHeaders(cfg.anonKey),
          Prefer: 'resolution=merge-duplicates,return=minimal',
        },
        body: JSON.stringify({
          slot_name: slot,
          day: state.day,
          money: state.money,
          reputation: state.reputation,
          payload: state,
          updated_at: nowIso,
        }),
      },
    );
    if (!res.ok) {
      const txt = await res.text();
      return { ok: false, message: `Échec upload HTTP ${res.status}: ${txt.slice(0, 140)}` };
    }
    return {
      ok: true,
      syncedAt: new Date().toLocaleString('fr-FR'),
      message: `Sauvegarde Cloud envoyée sur le slot « ${slot} » (Jour ${state.day}) !`,
    };
  } catch (err) {
    return {
      ok: false,
      message: `Erreur réseau : ${err instanceof Error ? err.message : String(err)}`,
    };
  }
}

export async function downloadSaveFromSupabase(
  cfg: SupabaseCloudConfig,
): Promise<{ ok: boolean; message: string; state?: UnifiedGameState }> {
  if (!cfg.url.trim() || !cfg.anonKey.trim()) {
    return { ok: false, message: 'Configure ton URL et clé Anon Supabase d’abord.' };
  }
  try {
    const table = cfg.tableName.trim() || 'jeux_linux_saves';
    const slot = cfg.slotName.trim() || 'default';
    const res = await fetch(
      `${cleanBaseUrl(cfg.url)}/rest/v1/${encodeURIComponent(table)}?slot_name=eq.${encodeURIComponent(slot)}&select=payload,day,updated_at&limit=1`,
      { headers: buildHeaders(cfg.anonKey) },
    );
    if (!res.ok) {
      return { ok: false, message: `Échec lecture HTTP ${res.status}.` };
    }
    const rows = (await res.json()) as Array<{ payload: Partial<UnifiedGameState>; day: number }>;
    if (!rows.length || !rows[0].payload) {
      return { ok: false, message: `Aucune sauvegarde trouvée sur le slot « ${slot} ».` };
    }
    const restored = migrateGameState(rows[0].payload);
    return {
      ok: true,
      state: {
        ...restored,
        supabase: { ...cfg, lastSyncAt: new Date().toLocaleString('fr-FR') },
      },
      message: `Sauvegarde Cloud restaurée (Jour ${restored.day}, ${restored.money}$) !`,
    };
  } catch (err) {
    return {
      ok: false,
      message: `Erreur réseau : ${err instanceof Error ? err.message : String(err)}`,
    };
  }
}
