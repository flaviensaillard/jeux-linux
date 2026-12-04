import {
  computeClubStatsFromAcademy,
  ensureGirlDefaults,
  parseImportedGirlPack,
} from './statBridge';
import type { UnifiedGameState, UnifiedGirl } from '../types/game';

interface DiskPackResponse {
  dir: string;
  exists: boolean;
  packs: Array<{
    folder: string;
    raw: string;
    localPortraits: Record<string, string>;
  }>;
}

export async function syncGirlPacksFromDisk(
  state: UnifiedGameState,
  options: { overwriteStats?: boolean } = {},
): Promise<{ nextState: UnifiedGameState; loadedCount: number; createdCount: number; updatedCount: number; dir: string }> {
  const dir = state.localPaths.girlpacksDir || './girlpacks';
  const res = await fetch(`/api/girlpacks?dir=${encodeURIComponent(dir)}`);
  if (!res.ok) {
    throw new Error(`Impossible de lire les fiches (${res.status})`);
  }
  const data = (await res.json()) as DiskPackResponse;
  if (!data.exists || data.packs.length === 0) {
    return { nextState: state, loadedCount: 0, createdCount: 0, updatedCount: 0, dir: data.dir };
  }

  let updatedCount = 0;
  let createdCount = 0;
  const girlsById = new Map<string, UnifiedGirl>(state.girls.map((g) => [g.id, g]));

  for (const pack of data.packs) {
    try {
      const parsed = parseImportedGirlPack(pack.raw);
      const lp = pack.localPortraits || {};

      // Résoudre d'éventuelles images locales dans girlpacks/<folder>/portraits/
      const mergedPortraits = {
        ...parsed.portraits,
        ...(lp.clothed ? { clothed: lp.clothed } : {}),
        ...(lp.bikini ? { bikini: lp.bikini } : {}),
        ...(lp.underwear ? { underwear: lp.underwear } : {}),
        ...(lp.topless ? { topless: lp.topless } : {}),
        ...(lp.bare ? { bare: lp.bare } : {}),
        ...(lp.portrait ? { portrait: lp.portrait } : {}),
        ...(lp.portrait25 ? { portrait25: lp.portrait25 } : {}),
        ...(lp.portrait50 ? { portrait50: lp.portrait50 } : {}),
        ...(lp.portrait75 ? { portrait75: lp.portrait75 } : {}),
        ...(lp.portrait100 ? { portrait100: lp.portrait100 } : {}),
        ...(lp.portrait_small || lp.small ? { small: lp.portrait_small || lp.small } : {}),
      };

      const existing =
        girlsById.get(parsed.id) ??
        Array.from(girlsById.values()).find((g) => g.diskFolder === pack.folder);

      if (existing) {
        const nextPhysical = { ...parsed.physical };
        const nextAcademy = options.overwriteStats ? parsed.academy : existing.academy;
        const baseClub = options.overwriteStats ? parsed.club : existing.club;
        const synced = computeClubStatsFromAcademy(nextAcademy, nextPhysical, baseClub);

        const merged = ensureGirlDefaults({
          ...existing,
          firstName: parsed.firstName,
          lastName: parsed.lastName,
          fullName: `${parsed.firstName} ${parsed.lastName}`.trim(),
          bio: parsed.bio,
          physical: nextPhysical,
          academy: nextAcademy,
          club: options.overwriteStats ? synced.club : existing.club,
          consents: options.overwriteStats ? parsed.consents : existing.consents,
          portraits: mergedPortraits,
          stage: options.overwriteStats ? parsed.stage : existing.stage,
          videoFolderAcademy: parsed.videoFolderAcademy ?? existing.videoFolderAcademy,
          videoFolderClub: parsed.videoFolderClub ?? existing.videoFolderClub,
          diskFolder: pack.folder,
          memory: {
            ...existing.memory,
            personalityPrompt: parsed.memory.personalityPrompt,
            speakingStyle: parsed.memory.speakingStyle,
          },
        });
        girlsById.set(existing.id, merged);
        updatedCount++;
      } else {
        girlsById.set(
          parsed.id,
          ensureGirlDefaults({
            ...parsed,
            portraits: mergedPortraits,
            diskFolder: pack.folder,
          }),
        );
        createdCount++;
      }
    } catch {
      // ignorer une fiche corrompue sans bloquer les autres
    }
  }

  return {
    nextState: { ...state, girls: Array.from(girlsById.values()) },
    loadedCount: data.packs.length,
    createdCount,
    updatedCount,
    dir: data.dir,
  };
}

export async function saveGirlPackToDisk(
  girl: UnifiedGirl,
  dir = './girlpacks',
): Promise<{ path: string; folder: string }> {
  const res = await fetch('/api/girlpacks/save', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ dir, girl }),
  });
  const data = (await res.json()) as { ok?: boolean; path?: string; folder?: string; error?: string };
  if (!res.ok || !data.ok) {
    throw new Error(data.error || 'Erreur lors de la sauvegarde sur disque');
  }
  return { path: data.path || '', folder: data.folder || girl.id };
}

export async function exportAllGirlPacksToDisk(
  girls: UnifiedGirl[],
  dir = './girlpacks',
): Promise<{ dir: string; count: number }> {
  const res = await fetch('/api/girlpacks/export-all', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ dir, girls }),
  });
  const data = (await res.json()) as { ok?: boolean; dir?: string; count?: number; error?: string };
  if (!res.ok || !data.ok) {
    throw new Error(data.error || "Erreur lors de l'export vers le dossier");
  }
  return { dir: data.dir || dir, count: data.count ?? 0 };
}
