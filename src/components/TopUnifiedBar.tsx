import React from 'react';
import {
  Award,
  Building2,
  Coins,
  Compass,
  FastForward,
  Flame,
  FolderCog,
  GraduationCap,
  HeartHandshake,
  HeartPulse,
  Home,
  Layers,
  MessageCircle,
  Scale,
  ShieldAlert,
  Sparkles,
  Users,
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

const PHASE_META: Record<UnifiedGameState['phase'], { label: string; color: string; hint: string }> = {
  morning: { label: 'Matin', color: 'text-amber-300', hint: 'Cours & Ville' },
  afternoon: { label: 'Après-midi', color: 'text-sky-300', hint: 'Rue & Bureau' },
  evening: { label: 'Soirée', color: 'text-rose-400', hint: 'Ouverture du Club' },
  night: { label: 'Nuit', color: 'text-purple-300', hint: 'VIP & Rendez-vous' },
};

export const TopUnifiedBar: React.FC<Props> = ({
  state,
  mode,
  onNavigate,
  onAdvancePhase,
  onQuickSave,
  onOpenCheats,
}) => {
  const phase = PHASE_META[state.phase];
  const academyCount = state.girls.filter((g) => g.stage === 'academy').length;
  const alumniCount = state.girls.filter((g) => g.stage === 'alumni').length;
  const clubCount = state.girls.filter((g) => g.stage === 'club').length;
  const medicalAlerts = state.girls.filter(
    (g) => g.health.stis.some((s) => s.detected) || g.health.isPregnant,
  ).length;
  const socialLegalAlerts =
    (state.conflicts ?? []).filter((c) => !c.resolved).length +
    (state.complaints ?? []).filter((c) => !c.resolved).length +
    (state.lawsuits ?? []).filter((l) => l.status === 'active').length;

  const isAcademySection = mode.startsWith('academy_');
  const isClubSection = mode.startsWith('club_');

  return (
    <header className="sticky top-0 z-40 border-b border-white/10 bg-slate-950/90 backdrop-blur-md">
      <div className="mx-auto flex max-w-[1600px] flex-wrap items-center justify-between gap-2 px-3 py-2">
        {/* Brand + Main Switcher */}
        <div className="flex flex-wrap items-center gap-1.5">
          <button
            onClick={() => onNavigate('menu')}
            title="Menu Principal"
            className="flex items-center gap-1.5 rounded-lg border border-white/10 bg-white/5 px-2.5 py-1.5 text-xs font-semibold text-slate-200 hover:bg-white/10"
          >
            <Home className="h-3.5 w-3.5 text-rose-400" />
            <span className="hidden sm:inline">Menu</span>
          </button>

          <div className="mx-1 h-5 w-px bg-white/10" />

          {/* Univers Académie */}
          <button
            onClick={() => onNavigate('academy_map')}
            className={`flex items-center gap-1.5 rounded-lg px-2.5 py-1.5 text-xs font-semibold transition ${
              mode === 'academy_map'
                ? 'bg-sky-500 text-slate-950 shadow-lg shadow-sky-500/25'
                : isAcademySection
                  ? 'border border-sky-400/50 bg-sky-500/15 text-sky-200'
                  : 'border border-white/10 bg-white/5 text-slate-300 hover:bg-white/10'
            }`}
          >
            <Compass className="h-3.5 w-3.5" />
            <span>Ville & Rue</span>
          </button>

          <button
            onClick={() => onNavigate('academy_office')}
            className={`flex items-center gap-1.5 rounded-lg px-2.5 py-1.5 text-xs font-semibold transition ${
              mode === 'academy_office'
                ? 'bg-sky-500 text-slate-950 shadow-lg shadow-sky-500/25'
                : 'border border-white/10 bg-white/5 text-slate-300 hover:bg-white/10'
            }`}
          >
            <GraduationCap className="h-3.5 w-3.5" />
            <span>Académie ({academyCount})</span>
          </button>

          <button
            onClick={() => onNavigate('academy_graduation')}
            className={`flex items-center gap-1.5 rounded-lg px-2.5 py-1.5 text-xs font-semibold transition ${
              mode === 'academy_graduation'
                ? 'bg-amber-400 text-slate-950 shadow-lg shadow-amber-400/25'
                : 'border border-amber-400/30 bg-amber-500/10 text-amber-200 hover:bg-amber-500/20'
            }`}
          >
            <Award className="h-3.5 w-3.5" />
            <span>Diplômes{alumniCount > 0 ? ` (${alumniCount} prêt·es)` : ''}</span>
          </button>

          <div className="mx-1 h-5 w-px bg-white/10" />

          {/* Univers Venus's Club */}
          <button
            onClick={() => onNavigate('club_hub')}
            className={`flex items-center gap-1.5 rounded-lg px-2.5 py-1.5 text-xs font-semibold transition ${
              mode === 'club_hub'
                ? 'bg-rose-500 text-white shadow-lg shadow-rose-500/25'
                : isClubSection
                  ? 'border border-rose-400/50 bg-rose-500/15 text-rose-200'
                  : 'border border-white/10 bg-white/5 text-slate-300 hover:bg-white/10'
            }`}
          >
            <Building2 className="h-3.5 w-3.5" />
            <span>Venus’s Club ({clubCount})</span>
          </button>

          <button
            onClick={() => onNavigate('club_booths')}
            className={`flex items-center gap-1.5 rounded-lg px-2.5 py-1.5 text-xs font-semibold transition ${
              mode === 'club_booths'
                ? 'bg-gradient-to-r from-rose-500 to-fuchsia-500 text-white shadow-lg shadow-rose-500/30'
                : 'border border-rose-500/40 bg-rose-500/15 text-rose-200 hover:bg-rose-500/25'
            }`}
          >
            <Flame className="h-3.5 w-3.5" />
            <span>Cabines (Live)</span>
          </button>

          <div className="mx-1 h-5 w-px bg-white/10" />

          {/* Outils Unifiés */}
          <button
            onClick={() => onNavigate('health_clinic')}
            className={`flex items-center gap-1.5 rounded-lg px-2.5 py-1.5 text-xs font-semibold transition ${
              mode === 'health_clinic'
                ? 'bg-emerald-400 text-slate-950'
                : 'border border-emerald-500/30 bg-emerald-500/10 text-emerald-200 hover:bg-emerald-500/20'
            }`}
          >
            <HeartPulse className="h-3.5 w-3.5" />
            <span>Santé{medicalAlerts > 0 ? ` (${medicalAlerts})` : ''}</span>
          </button>

          <button
            onClick={() => onNavigate('social_legal')}
            className={`flex items-center gap-1.5 rounded-lg px-2.5 py-1.5 text-xs font-semibold transition ${
              mode === 'social_legal'
                ? 'bg-amber-400 text-slate-950'
                : socialLegalAlerts > 0
                  ? 'border border-orange-500/50 bg-orange-500/15 text-orange-200 hover:bg-orange-500/25'
                  : 'border border-white/10 bg-white/5 text-slate-300 hover:bg-white/10'
            }`}
          >
            <Scale className="h-3.5 w-3.5" />
            <span>Litiges{socialLegalAlerts > 0 ? ` (${socialLegalAlerts})` : ''}</span>
          </button>

          <button
            onClick={() => onNavigate('girl_chat')}
            className={`flex items-center gap-1.5 rounded-lg px-2.5 py-1.5 text-xs font-semibold transition ${
              mode === 'girl_chat'
                ? 'bg-purple-500 text-white shadow-lg shadow-purple-500/25'
                : 'border border-purple-500/30 bg-purple-500/10 text-purple-200 hover:bg-purple-500/20'
            }`}
          >
            <MessageCircle className="h-3.5 w-3.5" />
            <span>Parler</span>
          </button>

          <button
            onClick={() => onNavigate('studio_packs')}
            className={`flex items-center gap-1.5 rounded-lg px-2.5 py-1.5 text-xs font-semibold transition ${
              mode === 'studio_packs'
                ? 'bg-emerald-400 text-slate-950'
                : 'border border-emerald-500/30 bg-emerald-500/10 text-emerald-200 hover:bg-emerald-500/20'
            }`}
          >
            <Layers className="h-3.5 w-3.5" />
            <span className="hidden xl:inline">GirlPacks & Stats</span>
            <span className="xl:hidden">Packs</span>
          </button>

          <button
            onClick={() => onNavigate('gallery_settings')}
            className={`flex items-center gap-1.5 rounded-lg px-2.5 py-1.5 text-xs font-semibold transition ${
              mode === 'gallery_settings'
                ? 'bg-indigo-400 text-slate-950'
                : 'border border-white/10 bg-white/5 text-slate-300 hover:bg-white/10'
            }`}
          >
            <FolderCog className="h-3.5 w-3.5" />
            <span className="hidden xl:inline">Galerie / Saves</span>
          </button>
        </div>

        {/* Ressources Partagées + Temps */}
        <div className="flex flex-wrap items-center gap-2 text-xs">
          <div className="flex items-center gap-3 rounded-lg border border-white/10 bg-slate-900/90 px-3 py-1.5">
            <span className="flex items-center gap-1 font-bold text-emerald-400" title="Trésorerie commune Académie + Club">
              <Coins className="h-3.5 w-3.5" />
              {state.money.toLocaleString('fr-FR')} $
            </span>
            <span className="flex items-center gap-1 text-sky-300" title="Prestige Académie">
              <GraduationCap className="h-3.5 w-3.5" />
              {state.academyPrestige}
            </span>
            <span
              className={`flex items-center gap-1 ${
                state.ptaSuspicion >= 65 ? 'font-bold text-red-400' : 'text-slate-300'
              }`}
              title="Suspicion PTA (réduite par le Club / Police)"
            >
              <ShieldAlert className="h-3.5 w-3.5" />
              {state.ptaSuspicion}%
            </span>
            <span className="flex items-center gap-1 text-rose-300" title="Réputation Club">
              <Sparkles className="h-3.5 w-3.5" />
              Rep {state.reputation}
            </span>
            <span className="hidden md:flex items-center gap-1 text-amber-300" title="Influence">
              <Users className="h-3.5 w-3.5" />
              Inf {state.influence}
            </span>
            <span className="hidden md:flex items-center gap-1 text-purple-300" title="Connexions">
              <HeartHandshake className="h-3.5 w-3.5" />
              Con {state.connection}
            </span>
            <span className="hidden lg:flex items-center gap-1 text-fuchsia-300" title="Points d'Assistante (Nicole)">
              PA {state.assistantPoints}
            </span>
          </div>

          <div className="flex items-center gap-1.5 rounded-lg border border-white/10 bg-slate-900/90 px-2.5 py-1">
            <div className="text-right leading-tight">
              <div className="text-[11px] font-bold text-white">
                Jour {state.day} · <span className={phase.color}>{phase.label}</span>
              </div>
              <div className="text-[10px] text-slate-400">{phase.hint}</div>
            </div>
            <button
              onClick={onAdvancePhase}
              className="ml-1 flex items-center gap-1 rounded-md bg-gradient-to-r from-amber-500 to-rose-500 px-2.5 py-1.5 text-xs font-bold text-white hover:brightness-110"
              title="Avancer à la phase suivante / Jour suivant"
            >
              <FastForward className="h-3.5 w-3.5" />
              <span>Suivant</span>
            </button>
          </div>

          <button
            onClick={onQuickSave}
            className="rounded-lg border border-emerald-500/40 bg-emerald-500/15 px-2.5 py-1.5 text-xs font-semibold text-emerald-200 hover:bg-emerald-500/25"
          >
            Sauver
          </button>

          {state.cheatsEnabled && (
            <button
              onClick={onOpenCheats}
              title="Ouvrir la Console de Triche (Alt+T)"
              className="flex items-center gap-1 rounded-lg border border-amber-400/40 bg-amber-500/15 px-2.5 py-1.5 text-xs font-bold text-amber-200 hover:bg-amber-500/25"
            >
              <Wrench className="h-3.5 w-3.5" />
              <span className="hidden sm:inline">Triche</span>
            </button>
          )}
        </div>
      </div>

      {/* Dernière notification synergique */}
      {state.notifications[0] && (
        <div className="border-t border-white/5 bg-slate-900/70 px-4 py-1 text-[11px] text-slate-300">
          <div className="mx-auto flex max-w-[1600px] items-center justify-between gap-3">
            <span className="truncate">
              <strong className="mr-2 text-rose-300">[{state.notifications[0].time}]</strong>
              {state.notifications[0].message}
            </span>
            <span className="shrink-0 text-[10px] text-slate-500">
              {state.stats.totalGraduates} diplômée(s) · {state.stats.totalClientsServed} clients servis
            </span>
          </div>
        </div>
      )}
    </header>
  );
};
