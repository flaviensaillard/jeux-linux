import React, { useState } from 'react';
import { Cloud, CloudDownload, CloudUpload, Download, FolderCog, Image, Keyboard, Save, Sliders, Upload } from 'lucide-react';
import { listSaveSlots, saveToSlot, type SaveSlot } from '../../engine/gameStore';
import { getPortraitForOpenness } from '../../engine/statBridge';
import { GAME_PRESETS } from '../../engine/narrativeEventsEngine';
import {
  SUPABASE_SETUP_SQL,
  downloadSaveFromSupabase,
  testSupabaseConnection,
  uploadSaveToSupabase,
} from '../../engine/supabaseCloudSave';
import type { GamePreset, LifeStage, UnifiedGameState } from '../../types/game';

interface Props {
  state: UnifiedGameState;
  onUpdateState: (updater: (prev: UnifiedGameState) => UnifiedGameState) => void;
  onLoadFullState: (loaded: UnifiedGameState) => void;
}

export const GallerySettingsView: React.FC<Props> = ({
  state,
  onUpdateState,
  onLoadFullState,
}) => {
  const [filter, setFilter] = useState<'all' | LifeStage>('all');
  const [slots, setSlots] = useState<SaveSlot[]>(() => listSaveSlots());
  const [msg, setMsg] = useState<string>('');
  const [cloudBusy, setCloudBusy] = useState<boolean>(false);
  const [showSql, setShowSql] = useState<boolean>(false);

  const filteredGirls =
    filter === 'all' ? state.girls : state.girls.filter((g) => g.stage === filter);

  const handleSaveSlot = (slot: number) => {
    const next = saveToSlot(slot, state);
    setSlots(next);
    setMsg(`Partie sauvegardée dans l'emplacement #${slot}.`);
  };

  const handleLoadSlot = (slot: SaveSlot) => {
    onLoadFullState(slot.state);
    setMsg(`Emplacement #${slot.slot} (Jour ${slot.day}) chargé !`);
  };

  const handleExportSave = () => {
    const blob = new Blob([JSON.stringify(state, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `save_corrupted_club_jour_${state.day}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const handleTestSupabase = async () => {
    setCloudBusy(true);
    const res = await testSupabaseConnection(state.supabase);
    setCloudBusy(false);
    setMsg(res.message);
  };

  const handleUploadSupabase = async () => {
    setCloudBusy(true);
    const res = await uploadSaveToSupabase(state);
    setCloudBusy(false);
    if (res.ok && res.syncedAt) {
      onUpdateState((prev) => ({
        ...prev,
        supabase: { ...prev.supabase, lastSyncAt: res.syncedAt },
      }));
    }
    setMsg(res.message);
  };

  const handleDownloadSupabase = async () => {
    setCloudBusy(true);
    const res = await downloadSaveFromSupabase(state.supabase);
    setCloudBusy(false);
    if (res.ok && res.state) {
      onLoadFullState(res.state);
    }
    setMsg(res.message);
  };

  const handleImportSave = (e: React.ChangeEvent<HTMLInputElement>) => {
    const f = e.target.files?.[0];
    if (!f) return;
    const reader = new FileReader();
    reader.onload = () => {
      try {
        const parsed = JSON.parse(String(reader.result || '')) as UnifiedGameState;
        if (!parsed.girls || !parsed.day) throw new Error('Format de sauvegarde invalide');
        onLoadFullState(parsed);
        setMsg(`Sauvegarde importée (Jour ${parsed.day}) !`);
      } catch (err) {
        setMsg(`Erreur import : ${err instanceof Error ? err.message : 'invalide'}`);
      }
    };
    reader.readAsText(f);
  };

  return (
    <div className="mx-auto max-w-[1600px] space-y-6 p-4">
      {msg && (
        <div className="rounded-xl border border-indigo-400/40 bg-indigo-500/15 px-4 py-2.5 text-xs font-semibold text-indigo-200">
          {msg}
        </div>
      )}

      {/* Sauvegardes & Config Linux Mint */}
      <div className="grid grid-cols-1 gap-5 lg:grid-cols-2">
        <div className="rounded-2xl border border-white/10 bg-slate-900/90 p-5 space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-bold text-white flex items-center gap-2">
              <Save className="h-5 w-5 text-emerald-400" />
              Sauvegardes (Navigateur & Fichier JSON)
            </h2>
            <div className="flex gap-2">
              <button
                onClick={handleExportSave}
                className="flex items-center gap-1 rounded-lg bg-emerald-500 px-3 py-1.5 text-xs font-bold text-slate-950"
              >
                <Download className="h-3.5 w-3.5" /> Export .json
              </button>
              <label className="flex cursor-pointer items-center gap-1 rounded-lg border border-white/15 bg-white/5 px-3 py-1.5 text-xs font-bold text-white hover:bg-white/10">
                <Upload className="h-3.5 w-3.5" /> Import .json
                <input type="file" accept=".json" onChange={handleImportSave} className="hidden" />
              </label>
            </div>
          </div>

          <div className="space-y-2">
            {[1, 2, 3].map((slotNum) => {
              const found = slots.find((s) => s.slot === slotNum);
              return (
                <div
                  key={slotNum}
                  className="flex items-center justify-between rounded-xl border border-white/10 bg-slate-950/70 px-3.5 py-2.5 text-xs"
                >
                  <div>
                    <div className="font-bold text-white">Emplacement #{slotNum}</div>
                    <div className="text-slate-400">
                      {found
                        ? `Jour ${found.day} · ${found.money}$ · Rep ${found.reputation} · ${found.savedAt}`
                        : 'Vide'}
                    </div>
                  </div>
                  <div className="flex gap-2">
                    <button
                      onClick={() => handleSaveSlot(slotNum)}
                      className="rounded-lg bg-sky-500 px-3 py-1.5 font-bold text-slate-950"
                    >
                      Sauver
                    </button>
                    {found && (
                      <button
                        onClick={() => handleLoadSlot(found)}
                        className="rounded-lg bg-rose-500 px-3 py-1.5 font-bold text-white"
                      >
                        Charger
                      </button>
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Liaison Vidéos Locales Linux Mint */}
        <div className="rounded-2xl border border-white/10 bg-slate-900/90 p-5 space-y-3">
          <h2 className="text-lg font-bold text-white flex items-center gap-2">
            <FolderCog className="h-5 w-5 text-amber-400" />
            Vidéos Locales sur Linux Mint (Optionnel)
          </h2>
          <p className="text-xs text-slate-300">
            Si tu lances le jeu sur ton PC Linux Mint via <code className="text-amber-300">./lancer-jeu.sh</code>,
            renseigne les dossiers d’origine de tes deux jeux pour lire directement tes vidéos locales
            sans avoir à les copier.
          </p>
          <div className="space-y-2 text-xs">
            <label className="block text-slate-400">
              Dossier `game/` de CorruptedSchool :
              <input
                value={state.localPaths.corruptedSchoolDir}
                onChange={(e) =>
                  onUpdateState((prev) => ({
                    ...prev,
                    localPaths: { ...prev.localPaths, corruptedSchoolDir: e.target.value },
                  }))
                }
                className="mt-1 w-full rounded-lg border border-white/15 bg-slate-950 px-3 py-1.5 text-white"
              />
            </label>
            <label className="block text-slate-400">
              Dossier racine de Club-liberté :
              <input
                value={state.localPaths.clubLiberteDir}
                onChange={(e) =>
                  onUpdateState((prev) => ({
                    ...prev,
                    localPaths: { ...prev.localPaths, clubLiberteDir: e.target.value },
                  }))
                }
                className="mt-1 w-full rounded-lg border border-white/15 bg-slate-950 px-3 py-1.5 text-white"
              />
            </label>
            <label className="block text-slate-400">
              Dossier des fiches GirlPacks éditables :
              <input
                value={state.localPaths.girlpacksDir}
                onChange={(e) =>
                  onUpdateState((prev) => ({
                    ...prev,
                    localPaths: { ...prev.localPaths, girlpacksDir: e.target.value },
                  }))
                }
                className="mt-1 w-full rounded-lg border border-white/15 bg-slate-950 px-3 py-1.5 text-white font-mono"
              />
            </label>
            <label className="flex items-center gap-2 pt-1 font-semibold text-white">
              <input
                type="checkbox"
                checked={state.localPaths.enableLocalVideos}
                onChange={(e) =>
                  onUpdateState((prev) => ({
                    ...prev,
                    localPaths: { ...prev.localPaths, enableLocalVideos: e.target.checked },
                  }))
                }
              />
              Activer la lecture des vidéos locales dans les Cabines & la Galerie
            </label>
            <label className="flex items-center gap-2 pt-1 font-semibold text-amber-200">
              <input
                type="checkbox"
                checked={state.cheatsEnabled}
                onChange={(e) =>
                  onUpdateState((prev) => ({
                    ...prev,
                    cheatsEnabled: e.target.checked,
                  }))
                }
              />
              Activer le panneau de Triche centralisé (barre supérieure + Alt+T)
            </label>
          </div>
        </div>
      </div>

      {/* Configuration Alpaca IA (Linux Mint) */}
      <div className="rounded-2xl border border-purple-500/30 bg-slate-900/90 p-5 space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2 className="text-lg font-bold text-white">
            IA Locale Alpaca / Ollama (Linux Mint — préparé pour la Phase 5)
          </h2>
          <label className="flex items-center gap-2 text-xs font-bold text-purple-200">
            <input
              type="checkbox"
              checked={state.alpaca.enabled}
              onChange={(e) =>
                onUpdateState((prev) => ({
                  ...prev,
                  alpaca: { ...prev.alpaca, enabled: e.target.checked },
                }))
              }
            />
            Activer la connexion Alpaca
          </label>
        </div>
        <div className="grid grid-cols-1 gap-3 text-xs sm:grid-cols-3">
          <label className="text-slate-400">
            URL locale Ollama / Alpaca :
            <input
              value={state.alpaca.baseUrl}
              onChange={(e) =>
                onUpdateState((prev) => ({
                  ...prev,
                  alpaca: { ...prev.alpaca, baseUrl: e.target.value },
                }))
              }
              className="mt-1 w-full rounded-lg border border-white/15 bg-slate-950 px-3 py-1.5 text-white font-mono"
            />
          </label>
          <label className="text-slate-400">
            Modèle local (ex. llama3.1:8b, mistral) :
            <input
              value={state.alpaca.model}
              onChange={(e) =>
                onUpdateState((prev) => ({
                  ...prev,
                  alpaca: { ...prev.alpaca, model: e.target.value },
                }))
              }
              className="mt-1 w-full rounded-lg border border-white/15 bg-slate-950 px-3 py-1.5 text-white font-mono"
            />
          </label>
          <label className="text-slate-400">
            Température ({state.alpaca.temperature}) :
            <input
              type="range"
              min={0.2}
              max={1.2}
              step={0.1}
              value={state.alpaca.temperature}
              onChange={(e) =>
                onUpdateState((prev) => ({
                  ...prev,
                  alpaca: { ...prev.alpaca, temperature: Number(e.target.value) },
                }))
              }
              className="mt-2 w-full"
            />
          </label>
        </div>
      </div>

      {/* Presets UX & Raccourcis Clavier */}
      <div className="grid grid-cols-1 gap-5 lg:grid-cols-2">
        <div className="rounded-2xl border border-amber-500/30 bg-slate-900/90 p-5 space-y-3">
          <h2 className="text-lg font-bold text-white flex items-center gap-2">
            <Sliders className="h-5 w-5 text-amber-400" />
            Preset d’Expérience (Difficulté & Rythme)
          </h2>
          <div className="grid grid-cols-1 gap-2 sm:grid-cols-3 text-xs">
            {(Object.keys(GAME_PRESETS) as GamePreset[]).map((key) => {
              const p = GAME_PRESETS[key];
              const active = state.preset === key;
              return (
                <button
                  key={key}
                  onClick={() => {
                    onUpdateState((prev) => ({ ...prev, preset: key }));
                    setMsg(`Preset activé : ${p.label}`);
                  }}
                  className={`rounded-xl border p-3 text-left transition ${
                    active
                      ? 'border-amber-400 bg-amber-500/15 text-white'
                      : 'border-white/10 bg-slate-950/70 text-slate-300 hover:bg-white/5'
                  }`}
                >
                  <div className="font-bold">{p.label}</div>
                  <div className="mt-1 text-[11px] text-slate-400">{p.description}</div>
                </button>
              );
            })}
          </div>
        </div>

        <div className="rounded-2xl border border-sky-500/30 bg-slate-900/90 p-5 space-y-3">
          <h2 className="text-lg font-bold text-white flex items-center gap-2">
            <Keyboard className="h-5 w-5 text-sky-400" />
            Raccourcis Clavier Rapides
          </h2>
          <div className="grid grid-cols-2 gap-2 text-xs text-slate-300">
            <div className="rounded-lg bg-slate-950 px-2.5 py-1.5"><kbd className="font-mono text-amber-300">Alt + P</kbd> · Parler (IA Alpaca)</div>
            <div className="rounded-lg bg-slate-950 px-2.5 py-1.5"><kbd className="font-mono text-amber-300">Alt + A</kbd> · Bureau Académie</div>
            <div className="rounded-lg bg-slate-950 px-2.5 py-1.5"><kbd className="font-mono text-amber-300">Alt + C</kbd> · Club Hub</div>
            <div className="rounded-lg bg-slate-950 px-2.5 py-1.5"><kbd className="font-mono text-amber-300">Alt + S</kbd> · Infirmerie / Santé</div>
            <div className="rounded-lg bg-slate-950 px-2.5 py-1.5"><kbd className="font-mono text-amber-300">Alt + L</kbd> · Litiges & Procès</div>
            <div className="rounded-lg bg-slate-950 px-2.5 py-1.5"><kbd className="font-mono text-amber-300">Alt + N</kbd> · Phase suivante</div>
            <div className="rounded-lg bg-slate-950 px-2.5 py-1.5 col-span-2"><kbd className="font-mono text-amber-300">Alt + T</kbd> · Ouvrir / Fermer la Console de Triche</div>
          </div>
        </div>
      </div>

      {/* Sauvegarde Cloud Supabase (Optionnelle) */}
      <div className="rounded-2xl border border-emerald-500/30 bg-slate-900/90 p-5 space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2 className="text-lg font-bold text-white flex items-center gap-2">
            <Cloud className="h-5 w-5 text-emerald-400" />
            Sauvegarde Cloud Supabase (Optionnelle)
          </h2>
          <div className="flex items-center gap-3 text-xs">
            {state.supabase.lastSyncAt && (
              <span className="text-emerald-300">Dernière sync : {state.supabase.lastSyncAt}</span>
            )}
            <button
              onClick={() => setShowSql((v) => !v)}
              className="rounded-lg border border-white/15 bg-white/5 px-2.5 py-1 font-semibold text-slate-200 hover:bg-white/10"
            >
              {showSql ? 'Masquer SQL' : 'Voir SQL table'}
            </button>
          </div>
        </div>
        <div className="grid grid-cols-1 gap-3 text-xs sm:grid-cols-4">
          <label className="text-slate-400">
            URL Projet Supabase :
            <input
              placeholder="https://xxxx.supabase.co"
              value={state.supabase.url}
              onChange={(e) =>
                onUpdateState((prev) => ({
                  ...prev,
                  supabase: { ...prev.supabase, url: e.target.value },
                }))
              }
              className="mt-1 w-full rounded-lg border border-white/15 bg-slate-950 px-3 py-1.5 text-white font-mono"
            />
          </label>
          <label className="text-slate-400">
            Clé Anon publique :
            <input
              type="password"
              placeholder="eyJhbGciOi..."
              value={state.supabase.anonKey}
              onChange={(e) =>
                onUpdateState((prev) => ({
                  ...prev,
                  supabase: { ...prev.supabase, anonKey: e.target.value },
                }))
              }
              className="mt-1 w-full rounded-lg border border-white/15 bg-slate-950 px-3 py-1.5 text-white font-mono"
            />
          </label>
          <label className="text-slate-400">
            Nom du slot Cloud :
            <input
              value={state.supabase.slotName}
              onChange={(e) =>
                onUpdateState((prev) => ({
                  ...prev,
                  supabase: { ...prev.supabase, slotName: e.target.value },
                }))
              }
              className="mt-1 w-full rounded-lg border border-white/15 bg-slate-950 px-3 py-1.5 text-white font-mono"
            />
          </label>
          <div className="flex items-end gap-2">
            <button
              disabled={cloudBusy}
              onClick={handleTestSupabase}
              className="rounded-lg border border-white/15 bg-white/5 px-2.5 py-2 font-bold text-white hover:bg-white/10 disabled:opacity-50"
            >
              Tester
            </button>
            <button
              disabled={cloudBusy}
              onClick={handleUploadSupabase}
              className="flex items-center gap-1 rounded-lg bg-emerald-500 px-3 py-2 font-bold text-slate-950 hover:bg-emerald-400 disabled:opacity-50"
            >
              <CloudUpload className="h-3.5 w-3.5" /> Sauver
            </button>
            <button
              disabled={cloudBusy}
              onClick={handleDownloadSupabase}
              className="flex items-center gap-1 rounded-lg bg-sky-500 px-3 py-2 font-bold text-slate-950 hover:bg-sky-400 disabled:opacity-50"
            >
              <CloudDownload className="h-3.5 w-3.5" /> Charger
            </button>
          </div>
        </div>
        {showSql && (
          <pre className="overflow-x-auto rounded-xl border border-white/10 bg-slate-950 p-3 text-[11px] text-emerald-300">
            {SUPABASE_SETUP_SQL}
          </pre>
        )}
      </div>

      {/* Galerie unifiée */}
      <div className="rounded-2xl border border-white/10 bg-slate-900/90 p-5 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <h2 className="text-lg font-bold text-white flex items-center gap-2">
            <Image className="h-5 w-5 text-fuchsia-400" />
            Galerie Unifiée ({filteredGirls.length})
          </h2>
          <div className="flex flex-wrap gap-1.5 text-xs">
            {(
              [
                ['all', 'Toutes'],
                ['academy', 'Académie'],
                ['alumni', 'Diplômées'],
                ['club', 'Venus’s Club'],
                ['street', 'Rue / Vivier'],
                ['mother', 'Mères PTA'],
              ] as const
            ).map(([k, lbl]) => (
              <button
                key={k}
                onClick={() => setFilter(k)}
                className={`rounded-lg px-3 py-1 font-bold ${
                  filter === k ? 'bg-fuchsia-500 text-white' : 'bg-white/5 text-slate-300'
                }`}
              >
                {lbl}
              </button>
            ))}
          </div>
        </div>

        <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 md:grid-cols-4 xl:grid-cols-6">
          {filteredGirls.map((g) => (
            <div key={g.id} className="overflow-hidden rounded-xl border border-white/10 bg-slate-950">
              <img
                src={getPortraitForOpenness(g, g.stage === 'club' ? 'club' : 'academy')}
                alt={g.fullName}
                className="h-52 w-full object-cover object-top"
              />
              <div className="p-2.5 text-xs">
                <div className="truncate font-bold text-white">{g.fullName}</div>
                <div className="text-[10px] text-slate-400">
                  {g.stage} · Corrup {g.academy.corruption}% · Ouv {g.club.openness}%
                </div>
                {g.club.moneyEarned > 0 && (
                  <div className="text-[10px] text-emerald-300 font-semibold">
                    +{g.club.moneyEarned}$ générés
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
