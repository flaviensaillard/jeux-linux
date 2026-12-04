import React, { useEffect, useState } from 'react';
import {
  Check,
  Download,
  FolderOpen,
  Layers,
  Pencil,
  Plus,
  RefreshCw,
  Save,
  Sparkles,
  Upload,
} from 'lucide-react';
import {
  exportAllGirlPacksToDisk,
  saveGirlPackToDisk,
  syncGirlPacksFromDisk,
} from '../../engine/girlpackSync';
import {
  computeClubStatsFromAcademy,
  getPortraitForOpenness,
  parseImportedGirlPack,
} from '../../engine/statBridge';
import type {
  BodyType,
  BustType,
  EyeColor,
  HairColor,
  LifeStage,
  SkinComplexion,
  UnifiedGameState,
  UnifiedGirl,
} from '../../types/game';

interface Props {
  state: UnifiedGameState;
  onUpdateState: (updater: (prev: UnifiedGameState) => UnifiedGameState) => void;
}

export const GirlPackStudioView: React.FC<Props> = ({ state, onUpdateState }) => {
  const [selectedId, setSelectedId] = useState<string>(state.girls[0]?.id ?? 'elsa_jean');
  const [editMode, setEditMode] = useState<boolean>(false);
  const [importJson, setImportJson] = useState<string>('');
  const [importBio, setImportBio] = useState<string>('');
  const [importTargetStage, setImportTargetStage] = useState<LifeStage>('academy');
  const [status, setStatus] = useState<string>('');
  const [busyDisk, setBusyDisk] = useState<boolean>(false);
  const [overwriteStatsOnReload, setOverwriteStatsOnReload] = useState<boolean>(false);

  // Champs d'édition directe de la fiche sélectionnée
  const activeGirl = state.girls.find((g) => g.id === selectedId) ?? state.girls[0];
  const [draftFirst, setDraftFirst] = useState('');
  const [draftLast, setDraftLast] = useState('');
  const [draftAge, setDraftAge] = useState(20);
  const [draftHeight, setDraftHeight] = useState(165);
  const [draftEyes, setDraftEyes] = useState<EyeColor>('BROWN');
  const [draftHair, setDraftHair] = useState<HairColor>('BRUNETTE');
  const [draftBust, setDraftBust] = useState<BustType>('MEDIUM');
  const [draftBody, setDraftBody] = useState<BodyType>('AVERAGE');
  const [draftSkin, setDraftSkin] = useState<SkinComplexion>('LIGHT');
  const [draftTraits, setDraftTraits] = useState('');
  const [draftBio, setDraftBio] = useState('');
  const [draftPersonality, setDraftPersonality] = useState('');
  const [draftSpeakingStyle, setDraftSpeakingStyle] = useState('');

  useEffect(() => {
    if (!activeGirl) return;
    setDraftFirst(activeGirl.firstName);
    setDraftLast(activeGirl.lastName);
    setDraftAge(activeGirl.physical.age);
    setDraftHeight(activeGirl.physical.height);
    setDraftEyes(activeGirl.physical.eyeColor);
    setDraftHair(activeGirl.physical.hairColor);
    setDraftBust(activeGirl.physical.bustType);
    setDraftBody(activeGirl.physical.bodyType);
    setDraftSkin(activeGirl.physical.skinComplexion);
    setDraftTraits(activeGirl.physical.traits.join(', '));
    setDraftBio(activeGirl.bio);
    setDraftPersonality(activeGirl.memory?.personalityPrompt ?? '');
    setDraftSpeakingStyle(activeGirl.memory?.speakingStyle ?? '');
  }, [activeGirl?.id]);

  // Créateur rapide
  const [newFirst, setNewFirst] = useState('Elena');
  const [newLast, setNewLast] = useState('Vance');
  const [newAge, setNewAge] = useState(21);
  const [newHair, setNewHair] = useState<HairColor>('BRUNETTE');
  const [newBust, setNewBust] = useState<BustType>('MEDIUM');
  const [newCorruption, setNewCorruption] = useState(25);
  const [newNaturism, setNewNaturism] = useState(20);
  const [newStage, setNewStage] = useState<LifeStage>('academy');

  const bridge = activeGirl
    ? computeClubStatsFromAcademy(activeGirl.academy, activeGirl.physical, activeGirl.club)
    : null;

  const buildEditedGirl = (): UnifiedGirl | null => {
    if (!activeGirl) return null;
    const traits = draftTraits
      .split(',')
      .map((s) => s.trim())
      .filter(Boolean);
    const nextPhysical = {
      age: Math.max(18, Math.min(60, Number(draftAge) || 18)),
      height: Math.max(140, Math.min(200, Number(draftHeight) || 165)),
      eyeColor: draftEyes,
      hairColor: draftHair,
      bustType: draftBust,
      bodyType: draftBody,
      skinComplexion: draftSkin,
      traits,
    };
    const synced = computeClubStatsFromAcademy(activeGirl.academy, nextPhysical, activeGirl.club);
    const fullName = `${draftFirst.trim()} ${draftLast.trim()}`.trim() || activeGirl.fullName;
    return {
      ...activeGirl,
      firstName: draftFirst.trim() || activeGirl.firstName,
      lastName: draftLast.trim(),
      fullName,
      bio: draftBio,
      physical: nextPhysical,
      club: synced.club,
      consents: synced.consents,
      memory: {
        ...activeGirl.memory,
        personalityPrompt: draftPersonality,
        speakingStyle: draftSpeakingStyle,
      },
    };
  };

  const handleApplyEdit = async (alsoSaveToDisk: boolean) => {
    const edited = buildEditedGirl();
    if (!edited) return;
    onUpdateState((prev) => ({
      ...prev,
      girls: prev.girls.map((g) => (g.id === edited.id ? edited : g)),
    }));
    if (alsoSaveToDisk) {
      try {
        setBusyDisk(true);
        const res = await saveGirlPackToDisk(edited, state.localPaths.girlpacksDir);
        onUpdateState((prev) => ({
          ...prev,
          girls: prev.girls.map((g) => (g.id === edited.id ? { ...g, diskFolder: res.folder } : g)),
        }));
        setStatus(`Fiche de « ${edited.fullName} » appliquée en jeu et enregistrée dans ${res.path} !`);
      } catch (err) {
        setStatus(`Appliqué en jeu, mais erreur disque : ${err instanceof Error ? err.message : 'erreur'}`);
      } finally {
        setBusyDisk(false);
      }
    } else {
      setStatus(`Modifications appliquées en direct sur « ${edited.fullName} » !`);
    }
  };

  const handleReloadFromDisk = async () => {
    try {
      setBusyDisk(true);
      const result = await syncGirlPacksFromDisk(state, { overwriteStats: overwriteStatsOnReload });
      if (result.loadedCount === 0) {
        setStatus(
          `Aucune fiche trouvée dans ${result.dir}. Clique d'abord sur « Générer les dossiers sur disque » pour créer les fiches initiales !`,
        );
        return;
      }
      onUpdateState(() => result.nextState);
      setStatus(
        `Synchronisation réussie depuis ${result.dir} : ${result.loadedCount} fiche(s) lue(s) (${result.updatedCount} mise(s) à jour, ${result.createdCount} ajoutée(s)).`,
      );
    } catch (err) {
      setStatus(`Erreur lecture dossier : ${err instanceof Error ? err.message : 'inconnue'}`);
    } finally {
      setBusyDisk(false);
    }
  };

  const handleExportAllDisk = async () => {
    try {
      setBusyDisk(true);
      const res = await exportAllGirlPacksToDisk(state.girls, state.localPaths.girlpacksDir);
      setStatus(
        `${res.count} fiche(s) générée(s) dans ${res.dir}/<id>/fiche.json ! Tu peux maintenant modifier les yeux, l'âge, la taille, etc. dans n'importe quel éditeur de texte.`,
      );
    } catch (err) {
      setStatus(`Erreur génération dossiers : ${err instanceof Error ? err.message : 'inconnue'}`);
    } finally {
      setBusyDisk(false);
    }
  };

  const handleImportPack = () => {
    try {
      const parsed = parseImportedGirlPack(importJson, importBio);
      const girl: UnifiedGirl = { ...parsed, stage: importTargetStage };
      onUpdateState((prev) => ({
        ...prev,
        girls: [...prev.girls.filter((g) => g.id !== girl.id), girl],
      }));
      setSelectedId(girl.id);
      setStatus(
        `GirlPack « ${girl.fullName} » importé et converti avec succès (Ouverture Club calculée : ${girl.club.openness}%) !`,
      );
      setImportJson('');
      setImportBio('');
    } catch (e) {
      setStatus(`JSON invalide : ${e instanceof Error ? e.message : 'Erreur de lecture'}`);
    }
  };

  const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => setImportJson(String(reader.result || ''));
    reader.readAsText(file);
  };

  const handleDropJson = (e: React.DragEvent<HTMLTextAreaElement>) => {
    e.preventDefault();
    const file = e.dataTransfer.files?.[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => setImportJson(String(reader.result || ''));
    reader.readAsText(file);
  };

  const handleCreateCustom = () => {
    const template = JSON.stringify({
      id: `${newFirst}_${newLast}_${Date.now()}`.toLowerCase(),
      first_name: newFirst,
      last_name: newLast,
      age: newAge,
      traits: [
        newHair === 'BLOND'
          ? 'blonde_hair'
          : newHair === 'RED'
            ? 'red_hair'
            : newHair === 'BLACK'
              ? 'black_hair'
              : 'brown_hair',
        newBust === 'BIG' || newBust === 'VERY_BIG' ? 'big_boobs' : 'small_boobs',
      ],
    });
    const base = parseImportedGirlPack(
      template,
      `${newFirst} ${newLast}, créée dans le Studio GirlPack Unifié.`,
    );
    const nextAcademy = {
      ...base.academy,
      corruption: newCorruption,
      naturism: newNaturism,
    };
    const synced = computeClubStatsFromAcademy(nextAcademy, base.physical, base.club);
    const created: UnifiedGirl = {
      ...base,
      stage: newStage,
      academy: nextAcademy,
      club: synced.club,
      consents: synced.consents,
    };
    onUpdateState((prev) => ({ ...prev, girls: [...prev.girls, created] }));
    setSelectedId(created.id);
    setStatus(`Nouvelle fille « ${created.fullName} » créée et ajoutée (${newStage}) !`);
  };

  const handleExportUnified = () => {
    if (!activeGirl) return;
    const payload = {
      format: 'corrupted-club-unified-v2',
      exportedAt: new Date().toISOString(),
      girl: activeGirl,
    };
    const blob = new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${activeGirl.id}_fiche.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="mx-auto max-w-[1600px] space-y-6 p-4">
      {/* Bandeau principal + Synchro Disque */}
      <div className="rounded-2xl border border-emerald-500/30 bg-slate-900/90 p-5 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-xl font-extrabold text-white flex items-center gap-2">
              <Layers className="h-5 w-5 text-emerald-400" />
              Studio, Fiches Disque & Fusionneur de GirlPacks
            </h2>
            <p className="text-xs text-slate-300 mt-0.5">
              Édite les fiches directement en jeu ou dans{' '}
              <code className="text-emerald-300">{state.localPaths.girlpacksDir}/&lt;id&gt;/fiche.json</code>{' '}
              (yeux, âge, taille, traits, personnalité IA…) puis recharge-les à chaud sans relancer le serveur.
            </p>
          </div>
          <div className="flex flex-wrap gap-2">
            <button
              disabled={busyDisk}
              onClick={handleExportAllDisk}
              className="flex items-center gap-1.5 rounded-xl border border-amber-400/40 bg-amber-500/15 px-3.5 py-2 text-xs font-bold text-amber-200 hover:bg-amber-500/25 disabled:opacity-50"
            >
              <FolderOpen className="h-4 w-4" />
              Générer les dossiers sur disque
            </button>
            <button
              disabled={busyDisk}
              onClick={handleReloadFromDisk}
              className="flex items-center gap-1.5 rounded-xl bg-sky-500 px-3.5 py-2 text-xs font-bold text-slate-950 hover:bg-sky-400 disabled:opacity-50"
            >
              <RefreshCw className={`h-4 w-4 ${busyDisk ? 'animate-spin' : ''}`} />
              Recharger les fiches depuis les dossiers
            </button>
            {activeGirl && (
              <button
                onClick={handleExportUnified}
                className="flex items-center gap-1.5 rounded-xl bg-emerald-500 px-3.5 py-2 text-xs font-bold text-slate-950 hover:bg-emerald-400"
              >
                <Download className="h-4 w-4" />
                Télécharger .json
              </button>
            )}
          </div>
        </div>

        <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-white/10 bg-slate-950/60 px-3.5 py-2 text-xs">
          <label className="flex items-center gap-2 text-slate-300">
            <span>Dossier des fiches :</span>
            <input
              value={state.localPaths.girlpacksDir}
              onChange={(e) =>
                onUpdateState((prev) => ({
                  ...prev,
                  localPaths: { ...prev.localPaths, girlpacksDir: e.target.value },
                }))
              }
              className="w-56 rounded-lg border border-white/15 bg-slate-900 px-2.5 py-1 text-white font-mono"
            />
          </label>
          <label className="flex items-center gap-2 text-slate-300 cursor-pointer">
            <input
              type="checkbox"
              checked={overwriteStatsOnReload}
              onChange={(e) => setOverwriteStatsOnReload(e.target.checked)}
            />
            <span>Écraser aussi les stats & le stade lors du rechargement (sinon physique/bio uniquement)</span>
          </label>
        </div>

        {status && (
          <div className="rounded-xl border border-emerald-400/30 bg-emerald-500/15 px-3 py-2 text-xs text-emerald-200">
            {status}
          </div>
        )}
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        {/* Inspecteur + Éditeur en direct de Fiche */}
        <div className="lg:col-span-7 rounded-2xl border border-white/10 bg-slate-900/90 p-4 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h3 className="text-sm font-bold text-white">
              {editMode ? 'Éditeur de Fiche (Modifications prises en compte en jeu)' : 'Inspecteur de Cohérence des Stats'}
            </h3>
            <div className="flex items-center gap-2">
              <button
                onClick={() => setEditMode((v) => !v)}
                className={`flex items-center gap-1 rounded-xl px-3 py-1.5 text-xs font-bold transition ${
                  editMode
                    ? 'bg-amber-400 text-slate-950'
                    : 'border border-amber-400/40 bg-amber-500/10 text-amber-200 hover:bg-amber-500/20'
                }`}
              >
                <Pencil className="h-3.5 w-3.5" />
                {editMode ? 'Voir Passerelle' : 'Modifier cette fiche'}
              </button>
              <select
                value={activeGirl?.id ?? ''}
                onChange={(e) => setSelectedId(e.target.value)}
                className="rounded-xl border border-white/15 bg-slate-950 px-3 py-1.5 text-xs font-bold text-white"
              >
                {state.girls.map((g) => (
                  <option key={g.id} value={g.id}>
                    {g.fullName} [{g.stage}] ({g.origin})
                  </option>
                ))}
              </select>
            </div>
          </div>

          {activeGirl && bridge && !editMode && (
            <div className="space-y-4">
              <div className="flex gap-4">
                <img
                  src={getPortraitForOpenness(activeGirl, activeGirl.stage === 'club' ? 'club' : 'academy')}
                  alt={activeGirl.fullName}
                  className="h-44 w-32 shrink-0 rounded-xl border border-white/10 object-cover object-top"
                />
                <div className="flex-1 space-y-2 text-xs">
                  <div className="text-lg font-bold text-white">{activeGirl.fullName}</div>
                  <div className="text-slate-400">
                    Origine : <strong>{activeGirl.origin}</strong> · Statut :{' '}
                    <strong className="text-amber-300">{activeGirl.stage}</strong> ·{' '}
                    <span>{activeGirl.physical.age} ans · {activeGirl.physical.height} cm</span>
                  </div>
                  <div className="text-slate-400">
                    Yeux : <strong className="text-slate-200">{activeGirl.physical.eyeColor}</strong> ·
                    Cheveux : <strong className="text-slate-200">{activeGirl.physical.hairColor}</strong> ·
                    Poitrine : <strong className="text-slate-200">{activeGirl.physical.bustType}</strong>
                  </div>
                  <p className="text-slate-300">{activeGirl.bio}</p>
                  <div className="flex flex-wrap gap-1.5">
                    {activeGirl.physical.traits.map((t) => (
                      <span key={t} className="rounded bg-white/10 px-2 py-0.5 text-[10px] text-slate-200">
                        {t}
                      </span>
                    ))}
                  </div>
                </div>
              </div>

              <div className="space-y-2 rounded-xl bg-slate-950/80 p-3.5 text-xs">
                <div className="font-bold text-fuchsia-300 flex items-center gap-1.5">
                  <Sparkles className="h-4 w-4" />
                  Détail des formules de passerelle (Académie → Club)
                </div>
                {Object.entries(bridge.breakdown).map(([statName, formula]) => (
                  <div key={statName} className="flex flex-col sm:flex-row sm:justify-between border-b border-white/5 py-1 text-[11px]">
                    <span className="font-bold text-white">{statName}</span>
                    <span className="text-slate-400">{formula}</span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {activeGirl && editMode && (
            <div className="space-y-3 text-xs">
              <div className="grid grid-cols-2 gap-2.5 sm:grid-cols-3">
                <label className="text-slate-300">
                  Prénom
                  <input
                    value={draftFirst}
                    onChange={(e) => setDraftFirst(e.target.value)}
                    className="mt-1 w-full rounded-lg border border-white/15 bg-slate-950 px-2.5 py-1.5 text-white"
                  />
                </label>
                <label className="text-slate-300">
                  Nom
                  <input
                    value={draftLast}
                    onChange={(e) => setDraftLast(e.target.value)}
                    className="mt-1 w-full rounded-lg border border-white/15 bg-slate-950 px-2.5 py-1.5 text-white"
                  />
                </label>
                <label className="text-slate-300">
                  Âge (ans)
                  <input
                    type="number"
                    min={18}
                    max={60}
                    value={draftAge}
                    onChange={(e) => setDraftAge(Number(e.target.value))}
                    className="mt-1 w-full rounded-lg border border-white/15 bg-slate-950 px-2.5 py-1.5 text-white"
                  />
                </label>
                <label className="text-slate-300">
                  Taille (cm)
                  <input
                    type="number"
                    min={140}
                    max={200}
                    value={draftHeight}
                    onChange={(e) => setDraftHeight(Number(e.target.value))}
                    className="mt-1 w-full rounded-lg border border-white/15 bg-slate-950 px-2.5 py-1.5 text-white"
                  />
                </label>
                <label className="text-slate-300">
                  Couleur des yeux
                  <select
                    value={draftEyes}
                    onChange={(e) => setDraftEyes(e.target.value as EyeColor)}
                    className="mt-1 w-full rounded-lg border border-white/15 bg-slate-950 px-2.5 py-1.5 text-white"
                  >
                    <option value="BLUE">Bleus (BLUE)</option>
                    <option value="GREEN">Verts (GREEN)</option>
                    <option value="BROWN">Marrons (BROWN)</option>
                    <option value="HAZEL">Noisette (HAZEL)</option>
                    <option value="GREY">Gris (GREY)</option>
                    <option value="BLACK">Noirs (BLACK)</option>
                  </select>
                </label>
                <label className="text-slate-300">
                  Cheveux
                  <select
                    value={draftHair}
                    onChange={(e) => setDraftHair(e.target.value as HairColor)}
                    className="mt-1 w-full rounded-lg border border-white/15 bg-slate-950 px-2.5 py-1.5 text-white"
                  >
                    <option value="BLOND">Blonds</option>
                    <option value="BRUNETTE">Bruns</option>
                    <option value="BLACK">Noirs</option>
                    <option value="RED">Roux</option>
                    <option value="AUBURN">Auburn</option>
                    <option value="WHITE">Blancs / Platine</option>
                  </select>
                </label>
                <label className="text-slate-300">
                  Poitrine
                  <select
                    value={draftBust}
                    onChange={(e) => setDraftBust(e.target.value as BustType)}
                    className="mt-1 w-full rounded-lg border border-white/15 bg-slate-950 px-2.5 py-1.5 text-white"
                  >
                    <option value="TINY">Très Petite (TINY)</option>
                    <option value="SMALL">Petite (SMALL)</option>
                    <option value="MEDIUM">Moyenne (MEDIUM)</option>
                    <option value="BIG">Généreuse (BIG)</option>
                    <option value="VERY_BIG">Très Généreuse (VERY_BIG)</option>
                  </select>
                </label>
                <label className="text-slate-300">
                  Silhouette
                  <select
                    value={draftBody}
                    onChange={(e) => setDraftBody(e.target.value as BodyType)}
                    className="mt-1 w-full rounded-lg border border-white/15 bg-slate-950 px-2.5 py-1.5 text-white"
                  >
                    <option value="PETITE">Menue (PETITE)</option>
                    <option value="ATHLETIC">Athlétique (ATHLETIC)</option>
                    <option value="AVERAGE">Équilibrée (AVERAGE)</option>
                    <option value="VOLUPTUOUS">Pulpeuse (VOLUPTUOUS)</option>
                    <option value="THICK">Généreuse (THICK)</option>
                  </select>
                </label>
                <label className="text-slate-300">
                  Teint
                  <select
                    value={draftSkin}
                    onChange={(e) => setDraftSkin(e.target.value as SkinComplexion)}
                    className="mt-1 w-full rounded-lg border border-white/15 bg-slate-950 px-2.5 py-1.5 text-white"
                  >
                    <option value="PALE">Très clair (PALE)</option>
                    <option value="LIGHT">Clair (LIGHT)</option>
                    <option value="OLIVE">Mat / Olive (OLIVE)</option>
                    <option value="MEDIUM">Hâlé (MEDIUM)</option>
                    <option value="DARK">Foncé (DARK)</option>
                  </select>
                </label>
              </div>

              <label className="block text-slate-300">
                Traits (séparés par des virgules)
                <input
                  value={draftTraits}
                  onChange={(e) => setDraftTraits(e.target.value)}
                  className="mt-1 w-full rounded-lg border border-white/15 bg-slate-950 px-2.5 py-1.5 text-white font-mono"
                />
              </label>

              <label className="block text-slate-300">
                Biographie
                <textarea
                  rows={2}
                  value={draftBio}
                  onChange={(e) => setDraftBio(e.target.value)}
                  className="mt-1 w-full rounded-lg border border-white/15 bg-slate-950 p-2 text-white"
                />
              </label>

              <div className="grid grid-cols-1 gap-2 sm:grid-cols-2">
                <label className="block text-slate-300">
                  Personnalité IA (Alpaca)
                  <textarea
                    rows={2}
                    value={draftPersonality}
                    onChange={(e) => setDraftPersonality(e.target.value)}
                    className="mt-1 w-full rounded-lg border border-white/15 bg-slate-950 p-2 text-white"
                  />
                </label>
                <label className="block text-slate-300">
                  Style de langage IA
                  <textarea
                    rows={2}
                    value={draftSpeakingStyle}
                    onChange={(e) => setDraftSpeakingStyle(e.target.value)}
                    className="mt-1 w-full rounded-lg border border-white/15 bg-slate-950 p-2 text-white"
                  />
                </label>
              </div>

              <div className="flex flex-wrap gap-2 pt-1">
                <button
                  onClick={() => handleApplyEdit(false)}
                  className="flex items-center gap-1.5 rounded-xl bg-emerald-500 px-4 py-2 font-bold text-slate-950 hover:bg-emerald-400"
                >
                  <Check className="h-4 w-4" /> Appliquer en jeu
                </button>
                <button
                  disabled={busyDisk}
                  onClick={() => handleApplyEdit(true)}
                  className="flex items-center gap-1.5 rounded-xl bg-amber-400 px-4 py-2 font-bold text-slate-950 hover:bg-amber-300 disabled:opacity-50"
                >
                  <Save className="h-4 w-4" /> Appliquer + Sauver dans `fiche.json`
                </button>
              </div>
            </div>
          )}
        </div>

        {/* Importateur & Créateur */}
        <div className="lg:col-span-5 space-y-5">
          <div className="rounded-2xl border border-white/10 bg-slate-900/90 p-4 space-y-3">
            <h3 className="text-sm font-bold text-white flex items-center gap-2">
              <Upload className="h-4 w-4 text-sky-400" />
              Importer un GirlPack (`fiche.json`, `girl_config.json` ou `Description.json`)
            </h3>
            <input
              type="file"
              accept=".json"
              onChange={handleFileUpload}
              className="block w-full text-xs text-slate-300 file:mr-3 file:rounded-lg file:border-0 file:bg-sky-500 file:px-3 file:py-1.5 file:text-xs file:font-bold file:text-slate-950"
            />
            <textarea
              rows={5}
              value={importJson}
              onChange={(e) => setImportJson(e.target.value)}
              onDrop={handleDropJson}
              onDragOver={(e) => e.preventDefault()}
              placeholder='Glisse-dépose un fichier .json ici ou colle le contenu de fiche.json / girl_config.json / Description.json…'
              className="w-full rounded-xl border border-white/15 bg-slate-950 p-2.5 text-xs text-white font-mono"
            />
            <div className="flex items-center justify-between gap-2">
              <select
                value={importTargetStage}
                onChange={(e) => setImportTargetStage(e.target.value as LifeStage)}
                className="rounded-lg border border-white/15 bg-slate-950 px-2.5 py-1.5 text-xs text-white"
              >
                <option value="academy">Placer à l’Académie</option>
                <option value="alumni">Placer en Diplômée (Vivier Club)</option>
                <option value="club">Placer directement au Club</option>
                <option value="street">Placer dans la Rue</option>
              </select>
              <button
                disabled={!importJson.trim()}
                onClick={handleImportPack}
                className="rounded-xl bg-sky-500 px-4 py-2 text-xs font-bold text-slate-950 disabled:opacity-40"
              >
                Importer & Convertir
              </button>
            </div>
          </div>

          <div className="rounded-2xl border border-white/10 bg-slate-900/90 p-4 space-y-3">
            <h3 className="text-sm font-bold text-white flex items-center gap-2">
              <Plus className="h-4 w-4 text-rose-400" />
              Créer une nouvelle recrue unifiée
            </h3>
            <div className="grid grid-cols-2 gap-2 text-xs">
              <input
                value={newFirst}
                onChange={(e) => setNewFirst(e.target.value)}
                placeholder="Prénom"
                className="rounded-lg border border-white/15 bg-slate-950 px-2.5 py-1.5 text-white"
              />
              <input
                value={newLast}
                onChange={(e) => setNewLast(e.target.value)}
                placeholder="Nom"
                className="rounded-lg border border-white/15 bg-slate-950 px-2.5 py-1.5 text-white"
              />
              <input
                type="number"
                value={newAge}
                onChange={(e) => setNewAge(Number(e.target.value))}
                placeholder="Âge"
                className="rounded-lg border border-white/15 bg-slate-950 px-2.5 py-1.5 text-white"
              />
              <select
                value={newHair}
                onChange={(e) => setNewHair(e.target.value as HairColor)}
                className="rounded-lg border border-white/15 bg-slate-950 px-2.5 py-1.5 text-white"
              >
                <option value="BLOND">Cheveux Blonds</option>
                <option value="BRUNETTE">Cheveux Bruns</option>
                <option value="BLACK">Cheveux Noirs</option>
                <option value="RED">Cheveux Roux</option>
              </select>
              <select
                value={newBust}
                onChange={(e) => setNewBust(e.target.value as BustType)}
                className="rounded-lg border border-white/15 bg-slate-950 px-2.5 py-1.5 text-white"
              >
                <option value="TINY">Poitrine Très Petite</option>
                <option value="SMALL">Poitrine Petite</option>
                <option value="MEDIUM">Poitrine Moyenne</option>
                <option value="BIG">Poitrine Généreuse</option>
              </select>
              <select
                value={newStage}
                onChange={(e) => setNewStage(e.target.value as LifeStage)}
                className="rounded-lg border border-white/15 bg-slate-950 px-2.5 py-1.5 text-white"
              >
                <option value="academy">Départ : Académie</option>
                <option value="street">Départ : Dans la Rue</option>
                <option value="club">Départ : Venus’s Club</option>
              </select>
              <label className="text-slate-300">
                Corruption initiale ({newCorruption}%)
                <input
                  type="range"
                  min={0}
                  max={100}
                  value={newCorruption}
                  onChange={(e) => setNewCorruption(Number(e.target.value))}
                  className="w-full"
                />
              </label>
              <label className="text-slate-300">
                Naturisme initial ({newNaturism}%)
                <input
                  type="range"
                  min={0}
                  max={100}
                  value={newNaturism}
                  onChange={(e) => setNewNaturism(Number(e.target.value))}
                  className="w-full"
                />
              </label>
            </div>
            <button
              onClick={handleCreateCustom}
              className="w-full rounded-xl bg-rose-500 py-2 text-xs font-bold text-white hover:bg-rose-400"
            >
              Ajouter au jeu
            </button>
          </div>

          <div className="rounded-2xl border border-purple-500/30 bg-slate-900/90 p-4 space-y-2 text-xs">
            <h3 className="text-sm font-bold text-purple-200 flex items-center gap-2">
              <FolderOpen className="h-4 w-4 text-purple-400" />
              Outil externe de fusion (Corrupted Academy + Venus’s Club)
            </h3>
            <p className="text-slate-300">
              Pour fusionner en local des dossiers téléchargés des deux jeux (actrices communes,
              portraits, vidéos liées sans duplication), lance sur ton terminal Linux Mint :
            </p>
            <pre className="overflow-x-auto rounded-lg bg-slate-950 p-2.5 text-[11px] text-emerald-300 font-mono">
{`node tools/merge-girlpacks.mjs \\
  --academy "${state.localPaths.corruptedSchoolDir}" \\
  --club "${state.localPaths.clubLiberteDir}/Girlpacks" \\
  --out "${state.localPaths.girlpacksDir}" --videos=symlink`}
            </pre>
            <p className="text-[11px] text-slate-400">
              Puis clique sur <strong>« Recharger les fiches depuis les dossiers »</strong> ci-dessus.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};
