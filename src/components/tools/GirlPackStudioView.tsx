import React, { useState } from 'react';
import { Download, Layers, Plus, Sparkles, Upload } from 'lucide-react';
import {
  computeClubStatsFromAcademy,
  getPortraitForOpenness,
  parseImportedGirlPack,
} from '../../engine/statBridge';
import type { BustType, HairColor, LifeStage, UnifiedGameState, UnifiedGirl } from '../../types/game';

interface Props {
  state: UnifiedGameState;
  onUpdateState: (updater: (prev: UnifiedGameState) => UnifiedGameState) => void;
}

export const GirlPackStudioView: React.FC<Props> = ({ state, onUpdateState }) => {
  const [selectedId, setSelectedId] = useState<string>(state.girls[0]?.id ?? 'elsa_jean');
  const [importJson, setImportJson] = useState<string>('');
  const [importBio, setImportBio] = useState<string>('');
  const [importTargetStage, setImportTargetStage] = useState<LifeStage>('academy');
  const [status, setStatus] = useState<string>('');

  // Créateur rapide
  const [newFirst, setNewFirst] = useState('Elena');
  const [newLast, setNewLast] = useState('Vance');
  const [newAge, setNewAge] = useState(21);
  const [newHair, setNewHair] = useState<HairColor>('BRUNETTE');
  const [newBust, setNewBust] = useState<BustType>('MEDIUM');
  const [newCorruption, setNewCorruption] = useState(25);
  const [newNaturism, setNewNaturism] = useState(20);
  const [newStage, setNewStage] = useState<LifeStage>('academy');

  const activeGirl = state.girls.find((g) => g.id === selectedId) ?? state.girls[0];
  const bridge = activeGirl
    ? computeClubStatsFromAcademy(activeGirl.academy, activeGirl.physical, activeGirl.club)
    : null;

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
      format: 'corrupted-club-unified-v1',
      exportedAt: new Date().toISOString(),
      girl: activeGirl,
    };
    const blob = new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${activeGirl.id}_unified_girlpack.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="mx-auto max-w-[1600px] space-y-6 p-4">
      <div className="rounded-2xl border border-emerald-500/30 bg-slate-900/90 p-5">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-xl font-extrabold text-white flex items-center gap-2">
              <Layers className="h-5 w-5 text-emerald-400" />
              Studio & Fusionneur de GirlPacks Unifiés
            </h2>
            <p className="text-xs text-slate-300 mt-0.5">
              Inspecte la formule exacte de passerelle entre Corrupted Academy et Venus’s Club,
              importe un JSON d’un des deux jeux (`girl_config.json` ou `Description.json`), ou crée
              tes propres recrues.
            </p>
          </div>
          {activeGirl && (
            <button
              onClick={handleExportUnified}
              className="flex items-center gap-1.5 rounded-xl bg-emerald-500 px-4 py-2 text-xs font-bold text-slate-950 hover:bg-emerald-400"
            >
              <Download className="h-4 w-4" />
              Exporter GirlPack Unifié (.json)
            </button>
          )}
        </div>

        {status && (
          <div className="mt-3 rounded-xl border border-emerald-400/30 bg-emerald-500/15 px-3 py-2 text-xs text-emerald-200">
            {status}
          </div>
        )}
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        {/* Inspecteur de Passerelle */}
        <div className="lg:col-span-7 rounded-2xl border border-white/10 bg-slate-900/90 p-4 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h3 className="text-sm font-bold text-white">Inspecteur de Cohérence des Stats</h3>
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

          {activeGirl && bridge && (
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
                    <strong className="text-amber-300">{activeGirl.stage}</strong>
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
        </div>

        {/* Importateur & Créateur */}
        <div className="lg:col-span-5 space-y-5">
          <div className="rounded-2xl border border-white/10 bg-slate-900/90 p-4 space-y-3">
            <h3 className="text-sm font-bold text-white flex items-center gap-2">
              <Upload className="h-4 w-4 text-sky-400" />
              Importer un GirlPack (`girl_config.json` ou `Description.json`)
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
              placeholder='Colle ici le contenu de girl_config.json (CorruptedSchool) ou Description.json (Club-liberté)…'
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
        </div>
      </div>
    </div>
  );
};
