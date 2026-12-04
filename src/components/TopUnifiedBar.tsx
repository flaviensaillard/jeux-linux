import React, { useState } from 'react';
import {
  AlertTriangle,
  Award,
  Building2,
  ChevronDown,
  ChevronRight,
  Clock,
  Coins,
  FolderCog,
  GraduationCap,
  HeartPulse,
  Home,
  Layers,
  MapPin,
  MessageCircle,
  Save,
  Scale,
  Sparkles,
  Wrench,
} from 'lucide-react';
import type { GameMode, UnifiedGameState } from '../types/game';

interface Props {
  state: UnifiedGameState;
  mode: GameMode;
  onNavigate: (mode: GameMode) => void;
  onAdvancePhase: () => void;
  onQuickSave: () => void;
  onOpenCheats: () => void;
}

const PHASE_LABELS: Record<UnifiedGameState['phase'], { label: string; icon: string }> = {
  morning: { label: 'Matin', icon: '🌅' },
  afternoon: { label: 'Après-midi', icon: '☀️' },
  evening: { label: 'Soir', icon: '🍸' },
  night: { label: 'Nuit', icon: '🌙' },
};

export const TopUnifiedBar: React.FC<Props> = ({
  state,
  mode,
  onNavigate,
  onAdvancePhase,
  onQuickSave,
  onOpenCheats,
}) => {
  const [toolsOpen, setToolsOpen] = useState(false);

  const phaseMeta = PHASE_LABELS[state.phase];
  const isAcademy = mode.startsWith('academy_');
  const isClub = mode.startsWith('club_');

  const readyToGraduate = state.girls.filter(
    (g) =>
      g.stage === 'academy' &&
      g.academy.grades >= 55 &&
      g.academy.corruption >= 35 &&
      g.academy.examsCompleted >= 2,
  ).length;

  const medicalAlerts = state.girls.filter(
    (g) => g.health.stis.some((s) => s.detected) || g.health.isPregnant || g.leave.onLeave,
  ).length;

  const legalAlerts =
    (state.conflicts ?? []).filter((c) => !c.resolved).length +
    (state.complaints ?? []).filter((c) => !c.resolved).length +
    (state.lawsuits ?? []).filter((l) => l.status === 'active').length;

  return (
    <header className="sticky top-0 z-40 border-b border-white/10 bg-[#080912]/90 backdrop-blur-md">
      <div className="mx-auto flex h-12 max-w-[1800px] items-center justify-between gap-2 px-3">
        {/* Gauche : Retour Menu & Switch Monde */}
        <div className="flex items-center gap-1.5">
          <button
            onClick={() => onNavigate('menu')}
            title="Menu Principal"
            className="flex h-8 w-8 items-center justify-center rounded-lg border border-white/10 bg-white/5 text-slate-300 hover:bg-white/15 hover:text-white"
          >
            <Home className="h-4 w-4" />
          </button>

          <div className="flex items-center rounded-lg border border-white/10 bg-black/40 p-0.5 text-xs">
            <button
              onClick={() => onNavigate('academy_map')}
              className={`flex items-center gap-1 rounded-md px-2.5 py-1 font-bold transition ${
                mode === 'academy_map'
                  ? 'bg-sky-500 text-slate-950'
                  : 'text-slate-300 hover:text-white'
              }`}
            >
              <MapPin className="h-3.5 w-3.5" />
              <span className="hidden sm:inline">Ville</span>
            </button>
            <button
              onClick={() => onNavigate('academy_office')}
              className={`flex items-center gap-1 rounded-md px-2.5 py-1 font-bold transition ${
                isAcademy && mode !== 'academy_map'
                  ? 'bg-sky-500 text-slate-950'
                  : 'text-slate-300 hover:text-white'
              }`}
            >
              <GraduationCap className="h-3.5 w-3.5" />
              <span className="hidden sm:inline">Académie</span>
              {readyToGraduate > 0 && (
                <span className="rounded-full bg-amber-400 px-1.5 text-[10px] font-black text-slate-950">
                  {readyToGraduate}
                </span>
              )}
            </button>
            <button
              onClick={() => onNavigate('club_hub')}
              className={`flex items-center gap-1 rounded-md px-2.5 py-1 font-bold transition ${
                isClub
                  ? 'bg-rose-500 text-white'
                  : 'text-slate-300 hover:text-white'
              }`}
            >
              <Building2 className="h-3.5 w-3.5" />
              <span className="hidden sm:inline">Venus’s Club</span>
            </button>
          </div>

          <button
            onClick={() => onNavigate('club_booths')}
            className={`hidden md:flex items-center gap-1 rounded-lg border px-2.5 py-1 text-xs font-bold transition ${
              mode === 'club_booths'
                ? 'border-rose-400 bg-rose-500/25 text-rose-200'
                : 'border-rose-500/30 bg-rose-500/10 text-rose-200 hover:bg-rose-500/20'
            }`}
          >
            🔥 Cabines
          </button>
        </div>

        {/* Centre : Horloge + Ressources vitales */}
        <div className="flex items-center gap-2 text-xs">
          <div className="flex items-center gap-1 rounded-lg border border-amber-400/25 bg-amber-500/10 px-2.5 py-1">
            <span>{phaseMeta.icon}</span>
            <span className="font-bold text-amber-200">
              J{state.day} · {phaseMeta.label}
            </span>
            <button
              onClick={onAdvancePhase}
              title="Phase suivante (Alt+N)"
              className="ml-1 flex items-center gap-0.5 rounded bg-amber-400 px-2 py-0.5 text-[11px] font-black text-slate-950 hover:bg-amber-300"
            >
              <Clock className="h-3 w-3" />
              <span>▸</span>
            </button>
          </div>

          <div className="flex items-center gap-2.5 rounded-lg border border-white/10 bg-black/40 px-3 py-1">
            <span className="flex items-center gap-1 font-bold text-emerald-300" title="Trésorerie">
              <Coins className="h-3.5 w-3.5" />
              {state.money.toLocaleString()}$
            </span>
            <span className="hidden lg:inline text-sky-300 font-semibold" title="Prestige Académie">
              🎓 {state.academyPrestige}
            </span>
            <span className="hidden lg:inline text-fuchsia-300 font-semibold" title="Réputation Club">
              ★ {state.reputation}
            </span>
            <span className="hidden xl:inline text-purple-300 font-semibold" title="Points Nicole (AP)">
              ♥ {state.assistantPoints} AP
            </span>
            {(state.ptaSuspicion >= 35 || state.legalRisk >= 25) && (
              <span
                className="flex items-center gap-1 font-bold text-orange-300"
                title={`Suspicion PTA ${state.ptaSuspicion}% · Risque légal ${state.legalRisk}%`}
              >
                <AlertTriangle className="h-3.5 w-3.5" />
                {Math.max(state.ptaSuspicion, state.legalRisk)}%
              </span>
            )}
          </div>
        </div>

        {/* Droite : Actions rapides & Menu Outils */}
        <div className="relative flex items-center gap-1.5 text-xs">
          <button
            onClick={() => onNavigate('girl_chat')}
            title="Parler aux filles (Alt+P)"
            className={`flex items-center gap-1 rounded-lg px-2.5 py-1.5 font-bold transition ${
              mode === 'girl_chat'
                ? 'bg-purple-500 text-white'
                : 'border border-purple-500/30 bg-purple-500/15 text-purple-200 hover:bg-purple-500/25'
            }`}
          >
            <MessageCircle className="h-3.5 w-3.5" />
            <span className="hidden md:inline">Parler</span>
          </button>

          <button
            onClick={() => onNavigate('health_clinic')}
            title="Infirmerie & Santé (Alt+S)"
            className={`flex items-center gap-1 rounded-lg px-2 py-1.5 font-bold transition ${
              mode === 'health_clinic'
                ? 'bg-teal-500 text-slate-950'
                : 'border border-white/10 bg-white/5 text-slate-200 hover:bg-white/15'
            }`}
          >
            <HeartPulse className="h-3.5 w-3.5 text-teal-300" />
            {medicalAlerts > 0 && (
              <span className="rounded-full bg-teal-400 px-1 text-[10px] font-black text-slate-950">
                {medicalAlerts}
              </span>
            )}
          </button>

          <button
            onClick={() => onNavigate('social_legal')}
            title="Litiges & Conflits (Alt+L)"
            className={`flex items-center gap-1 rounded-lg px-2 py-1.5 font-bold transition ${
              mode === 'social_legal'
                ? 'bg-amber-500 text-slate-950'
                : 'border border-white/10 bg-white/5 text-slate-200 hover:bg-white/15'
            }`}
          >
            <Scale className="h-3.5 w-3.5 text-amber-300" />
            {legalAlerts > 0 && (
              <span className="rounded-full bg-rose-500 px-1 text-[10px] font-black text-white">
                {legalAlerts}
              </span>
            )}
          </button>

          <button
            onClick={onQuickSave}
            title="Sauvegarde rapide"
            className="flex items-center justify-center rounded-lg border border-emerald-500/30 bg-emerald-500/15 p-1.5 text-emerald-300 hover:bg-emerald-500/25"
          >
            <Save className="h-3.5 w-3.5" />
          </button>

          <button
            onClick={() => setToolsOpen((v) => !v)}
            className="flex items-center gap-1 rounded-lg border border-white/15 bg-white/5 px-2.5 py-1.5 font-semibold text-slate-200 hover:bg-white/15"
          >
            <Wrench className="h-3.5 w-3.5" />
            <span className="hidden sm:inline">Menu</span>
            <ChevronDown className="h-3 w-3" />
          </button>

          {toolsOpen && (
            <div
              onMouseLeave={() => setToolsOpen(false)}
              className="absolute right-0 top-10 z-50 w-56 overflow-hidden rounded-xl border border-white/15 bg-[#0d0f1d] p-1.5 shadow-2xl"
            >
              {[
                { m: 'academy_exam' as GameMode, label: 'Salle d’Examen', icon: Sparkles },
                { m: 'academy_graduation' as GameMode, label: `Diplômes (${readyToGraduate})`, icon: Award },
                { m: 'club_booths' as GameMode, label: 'Booth Game (Cabines)', icon: Building2 },
                { m: 'club_recruitment' as GameMode, label: 'Recrutement & Vivier', icon: ChevronRight },
                { m: 'club_planning' as GameMode, label: 'Planning & Back-Office', icon: ChevronRight },
                { m: 'studio_packs' as GameMode, label: 'Studio GirlPacks', icon: Layers },
                { m: 'gallery_settings' as GameMode, label: 'Galerie, Saves & Config', icon: FolderCog },
              ].map((item) => {
                const Icon = item.icon;
                return (
                  <button
                    key={item.m}
                    onClick={() => {
                      setToolsOpen(false);
                      onNavigate(item.m);
                    }}
                    className="flex w-full items-center gap-2 rounded-lg px-2.5 py-2 text-left text-xs font-semibold text-slate-200 hover:bg-white/10"
                  >
                    <Icon className="h-3.5 w-3.5 text-rose-400" />
                    <span>{item.label}</span>
                  </button>
                );
              })}

              {state.cheatsEnabled && (
                <button
                  onClick={() => {
                    setToolsOpen(false);
                    onOpenCheats();
                  }}
                  className="mt-1 flex w-full items-center gap-2 rounded-lg border border-amber-400/30 bg-amber-500/15 px-2.5 py-2 text-left text-xs font-bold text-amber-200 hover:bg-amber-500/25"
                >
                  <Wrench className="h-3.5 w-3.5" />
                  <span>Console de Triche (Alt+T)</span>
                </button>
              )}
            </div>
          )}
        </div>
      </div>
    </header>
  );
};
