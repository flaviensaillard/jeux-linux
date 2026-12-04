import React from 'react';
import {
  Briefcase,
  CalendarClock,
  Flame,
  Gavel,
  HeartPulse,
  MessageCircle,
  Scale,
  Shield,
  Shirt,
  Sparkles,
  UserPlus,
  Wrench,
} from 'lucide-react';
import { getPortraitForOpenness } from '../../engine/statBridge';
import type { GameMode, UnifiedGameState } from '../../types/game';

interface Props {
  state: UnifiedGameState;
  onNavigate: (mode: GameMode) => void;
  onOpenChat?: (girlId: string) => void;
}

export const ClubHubView: React.FC<Props> = ({ state, onNavigate, onOpenChat }) => {
  const clubGirls = state.girls.filter((g) => g.stage === 'club');
  const alumniCount = state.girls.filter((g) => g.stage === 'alumni').length;
  const boothCount = 2 + (state.improvementLevels.new_booths ?? 0);

  const tiles: {
    mode: GameMode;
    title: string;
    badge?: string;
    icon: React.FC<{ className?: string }>;
    bg: string;
    highlight?: boolean;
  }[] = [
    {
      mode: 'club_booths',
      title: `Salle des Cabines (${boothCount})`,
      badge: 'Jouer',
      icon: Flame,
      bg: '/assets/club/bg/booth_area.webp',
      highlight: true,
    },
    {
      mode: 'club_recruitment',
      title: 'Recrutement & Diplômées',
      badge: alumniCount > 0 ? `${alumniCount} Alumni` : `${clubGirls.length} actives`,
      icon: UserPlus,
      bg: '/assets/club/bg/powerbroker.webp',
    },
    {
      mode: 'club_planning',
      title: 'Planning & Back-Office',
      icon: CalendarClock,
      bg: '/assets/club/bg/back_office.webp',
    },
    {
      mode: 'club_assistant',
      title: 'Bureau de Nicole',
      badge: `${state.assistantPoints} AP`,
      icon: Briefcase,
      bg: '/assets/club/bg/office.webp',
    },
    {
      mode: 'club_policies',
      title: `Politiques (${state.unlockedPolicyIds.length}/26)`,
      icon: Gavel,
      bg: '/assets/club/bg/main_club.webp',
    },
    {
      mode: 'club_improvements',
      title: 'Travaux & Cabines',
      icon: Wrench,
      bg: '/assets/club/bg/booth_area.webp',
    },
    {
      mode: 'club_crime',
      title: 'Réseau Crime & Broker',
      icon: Shield,
      bg: '/assets/club/bg/crime_office.webp',
    },
    {
      mode: 'club_wardrobe',
      title: `Garde-Robe (${state.ownedCostumeIds.length})`,
      icon: Shirt,
      bg: '/assets/club/bg/back_office.webp',
    },
    {
      mode: 'health_clinic',
      title: 'Infirmerie & Grossesses',
      icon: HeartPulse,
      bg: '/assets/club/bg/office.webp',
    },
    {
      mode: 'social_legal',
      title: 'Conflits & Procès',
      badge: (state.legalRisk ?? 0) > 0 ? `Risque ${state.legalRisk}%` : undefined,
      icon: Scale,
      bg: '/assets/club/bg/crime_office.webp',
    },
  ];

  return (
    <div className="relative min-h-[calc(100vh-49px)] w-full overflow-hidden bg-black">
      {/* Décor Main Club en plein écran */}
      <div
        className="fixed inset-0 top-12 bg-cover bg-center"
        style={{ backgroundImage: "url('/assets/club/bg/main_club.webp')" }}
      />
      <div className="fixed inset-0 top-12 bg-gradient-to-r from-black/85 via-black/55 to-black/35" />

      {/* Nicole Aniston en grand à droite */}
      <div className="pointer-events-none fixed bottom-0 right-4 top-14 z-0 hidden xl:flex items-end">
        <img
          src="/assets/club/girls/nicole_aniston/portrait.webp"
          alt="Nicole Aniston"
          className="h-[84vh] object-contain object-bottom drop-shadow-[0_10px_35px_rgba(0,0,0,0.95)]"
        />
      </div>

      <div className="relative z-10 mx-auto max-w-[1600px] space-y-5 p-4 md:p-6 xl:pr-80">
        {/* En-tête Club avec Logo & Accès Cabines */}
        <div className="game-glass flex flex-wrap items-center justify-between gap-4 rounded-2xl px-6 py-4">
          <div className="flex items-center gap-4">
            <img
              src="/assets/club/ui/logo.webp"
              alt="Venus's Club"
              className="h-14 object-contain drop-shadow-[0_0_20px_rgba(244,63,94,0.6)]"
            />
            <div>
              <div className="text-xs font-bold uppercase tracking-widest text-rose-300">
                Hall Principal · {state.clubName}
              </div>
              <div className="text-sm text-slate-200">
                {clubGirls.length} hôtesses · {boothCount} cabines ·{' '}
                {state.unlockedPolicyIds.length}/26 politiques · Réputation {state.reputation}
              </div>
            </div>
          </div>

          <button
            onClick={() => onNavigate('club_booths')}
            className="animate-pulse-glow flex items-center gap-2 rounded-xl bg-gradient-to-r from-rose-500 to-fuchsia-600 px-6 py-3 text-sm font-black text-white shadow-xl transition hover:scale-[1.02]"
          >
            <Flame className="h-5 w-5" />
            Lancer les Cabines
          </button>
        </div>

        {/* Salles du Club sous forme de vignettes visuelles cliquables */}
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-5">
          {tiles.map((tile) => {
            const Icon = tile.icon;
            return (
              <button
                key={tile.mode}
                onClick={() => onNavigate(tile.mode)}
                className={`group relative h-36 overflow-hidden rounded-2xl border text-left transition duration-200 hover:-translate-y-0.5 ${
                  tile.highlight
                    ? 'border-rose-400 shadow-lg shadow-rose-500/25'
                    : 'border-white/15 hover:border-rose-300/60'
                }`}
              >
                <img
                  src={tile.bg}
                  alt=""
                  className="absolute inset-0 h-full w-full object-cover opacity-55 transition duration-300 group-hover:scale-105 group-hover:opacity-75"
                />
                <div className="absolute inset-0 bg-gradient-to-t from-black via-black/45 to-black/25" />

                <div className="relative flex h-full flex-col justify-between p-3.5">
                  <div className="flex items-center justify-between">
                    <div className="rounded-lg bg-black/70 p-1.5 text-rose-300 border border-white/10">
                      <Icon className="h-4 w-4" />
                    </div>
                    {tile.badge && (
                      <span className="rounded-full bg-rose-500 px-2 py-0.5 text-[10px] font-black text-white shadow">
                        {tile.badge}
                      </span>
                    )}
                  </div>
                  <div className="text-sm font-black text-white game-text-shadow leading-tight">
                    {tile.title}
                  </div>
                </div>
              </button>
            );
          })}
        </div>

        {/* Équipe active du Club (portraits compacts) */}
        <div className="game-glass rounded-2xl p-4">
          <div className="mb-3 flex items-center justify-between">
            <h3 className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-rose-300">
              <Sparkles className="h-4 w-4" />
              Hôtesses du Club ({clubGirls.length})
            </h3>
            <button
              onClick={() => onNavigate('club_recruitment')}
              className="text-xs font-bold text-amber-300 hover:underline"
            >
              + Recruter
            </button>
          </div>

          <div className="flex gap-3 overflow-x-auto pb-1">
            {clubGirls.map((g) => (
              <div
                key={g.id}
                className="flex w-44 shrink-0 flex-col overflow-hidden rounded-xl border border-white/15 bg-black/65"
              >
                <div className="relative h-32 w-full">
                  <img
                    src={getPortraitForOpenness(g, 'club')}
                    alt={g.fullName}
                    className="h-full w-full object-cover object-top"
                  />
                  <div className="absolute inset-0 bg-gradient-to-t from-black via-transparent to-transparent" />
                  <div className="absolute bottom-1.5 left-2 right-2">
                    <div className="truncate text-xs font-black text-white game-text-shadow">
                      {g.fullName}
                    </div>
                    <div className="text-[10px] text-emerald-300">
                      Én. {g.club.energy}% · Ouv {g.club.openness}%
                    </div>
                  </div>
                </div>
                {onOpenChat && (
                  <button
                    onClick={() => onOpenChat(g.id)}
                    className="flex items-center justify-center gap-1 border-t border-white/10 bg-purple-500/20 py-1.5 text-[11px] font-bold text-purple-200 hover:bg-purple-500/35"
                  >
                    <MessageCircle className="h-3 w-3" /> Parler
                  </button>
                )}
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};
