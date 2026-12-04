import React from 'react';
import {
  Briefcase,
  CalendarClock,
  Flame,
  Gavel,
  HeartHandshake,
  HeartPulse,
  Scale,
  Shield,
  Shirt,
  Sparkles,
  UserPlus,
  Wrench,
} from 'lucide-react';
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
    subtitle: string;
    badge?: string;
    icon: React.FC<{ className?: string }>;
    accent: string;
    bg?: string;
  }[] = [
    {
      mode: 'club_booths',
      title: 'Cabines en Direct (Booth Game)',
      subtitle: `Gère tes ${boothCount} cabines en temps réel, glisse-dépose tes filles, sers les clients et choisis les finishers.`,
      badge: 'Temps Réel',
      icon: Flame,
      accent: 'border-rose-500/50 bg-gradient-to-br from-rose-500/20 to-fuchsia-600/15',
      bg: '/assets/club/bg/booth_area.webp',
    },
    {
      mode: 'club_recruitment',
      title: 'Recrutement & Vivier Diplômées',
      subtitle:
        'Recrute les diplômées de Corrupted Academy (-50% à -100%), les filles du Club, le mode Mystère ou la Loterie.',
      badge: alumniCount > 0 ? `${alumniCount} Diplômée(s)` : `${clubGirls.length} actives`,
      icon: UserPlus,
      accent: 'border-amber-500/40 bg-amber-500/10',
    },
    {
      mode: 'club_planning',
      title: 'Planning & Back Office',
      subtitle:
        'Organise les rotations Matin / Soir / Nuit et affecte les 6 postes clés (Pub, Moral, Comptabilité…).',
      icon: CalendarClock,
      accent: 'border-sky-500/40 bg-sky-500/10',
      bg: '/assets/club/bg/back_office.webp',
    },
    {
      mode: 'club_policies',
      title: 'Politiques du Club (26)',
      subtitle: `Débloque de nouvelles prestations et finitions (${state.unlockedPolicyIds.length}/26 actives).`,
      icon: Gavel,
      accent: 'border-purple-500/40 bg-purple-500/10',
    },
    {
      mode: 'club_improvements',
      title: 'Travaux & Améliorations',
      subtitle: 'Construis jusqu’à 6 cabines, améliore Bar, Sécurité, Salon, Loges et Secrétariat.',
      icon: Wrench,
      accent: 'border-emerald-500/40 bg-emerald-500/10',
    },
    {
      mode: 'club_crime',
      title: 'Crime Services, Broker & Investissements',
      subtitle:
        'Automatismes en cabine, Loterie, Bouclier PTA pour l’Académie et placements quotidiens.',
      badge: 'Synergie PTA',
      icon: Shield,
      accent: 'border-red-500/40 bg-red-500/10',
      bg: '/assets/club/bg/crime_office.webp',
    },
    {
      mode: 'club_wardrobe',
      title: 'Garde-robe & Costumes',
      subtitle: `Achète et équipe des tenues à bonus (+Gains, +Réputation, -Fatigue) — ${state.ownedCostumeIds.length} possédée(s).`,
      icon: Shirt,
      accent: 'border-pink-500/40 bg-pink-500/10',
    },
    {
      mode: 'club_assistant',
      title: 'Bureau de Nicole (Assistante & Dates)',
      subtitle: `Missions (${state.missions.filter((m) => !m.completed).length} en cours), Boutique PA et Rendez-vous (Match-3 & Esquive).`,
      badge: `${state.assistantPoints} PA`,
      icon: Briefcase,
      accent: 'border-fuchsia-500/40 bg-fuchsia-500/10',
      bg: '/assets/club/bg/office.webp',
    },
    {
      mode: 'health_clinic',
      title: 'Infirmerie, Grossesses & Congés',
      subtitle:
        'Contraception, grossesses (10j), lactation, choix pour les bébés, dépistage MST et congés.',
      badge: 'Santé',
      icon: HeartPulse,
      accent: 'border-emerald-500/40 bg-emerald-500/10',
    },
    {
      mode: 'social_legal',
      title: 'Conflits & Litiges Juridiques',
      subtitle:
        'Médiation des rivalités entre filles, gestion des plaintes clients et défense contre les poursuites.',
      badge: `${state.legalRisk ?? 0}% risque`,
      icon: Scale,
      accent: 'border-orange-500/40 bg-orange-500/10',
    },
  ];

  return (
    <div className="mx-auto max-w-[1600px] space-y-5 p-4">
      {/* Banner Main Club */}
      <div className="relative overflow-hidden rounded-2xl border border-rose-500/30 bg-slate-900">
        <div
          className="h-44 w-full bg-cover bg-center opacity-50"
          style={{ backgroundImage: "url('/assets/club/bg/main_club.webp')" }}
        />
        <div className="absolute inset-0 bg-gradient-to-r from-slate-950 via-slate-950/75 to-transparent" />
        <div className="absolute inset-0 flex flex-wrap items-center justify-between gap-4 px-6">
          <div className="max-w-xl">
            <img src="/assets/club/ui/logo.webp" alt="Venus's Club" className="h-12 object-contain mb-2" />
            <p className="text-xs text-slate-200">
              {clubGirls.length} fille(s) dans votre équipe · {boothCount} cabines actives ·{' '}
              {state.unlockedPolicyIds.length}/26 politiques ·{' '}
              {state.subscribedCrimeServiceIds.length} services spéciaux actifs.
            </p>
          </div>
          <button
            onClick={() => onNavigate('club_booths')}
            className="animate-pulse-glow flex items-center gap-2 rounded-xl bg-gradient-to-r from-rose-500 to-fuchsia-600 px-5 py-3 text-sm font-extrabold text-white"
          >
            <Flame className="h-5 w-5" />
            Ouvrir les Cabines maintenant
          </button>
        </div>
      </div>

      {/* Grille des ailes du Club */}
      <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-4">
        {tiles.map((tile) => {
          const Icon = tile.icon;
          return (
            <button
              key={tile.mode}
              onClick={() => onNavigate(tile.mode)}
              className={`group relative overflow-hidden rounded-2xl border p-5 text-left transition hover:scale-[1.01] ${tile.accent}`}
            >
              {tile.bg && (
                <div
                  className="pointer-events-none absolute inset-0 bg-cover bg-center opacity-15 group-hover:opacity-25 transition"
                  style={{ backgroundImage: `url('${tile.bg}')` }}
                />
              )}
              <div className="relative space-y-2.5">
                <div className="flex items-center justify-between">
                  <div className="rounded-xl bg-slate-950/70 p-2.5 text-white">
                    <Icon className="h-5 w-5" />
                  </div>
                  {tile.badge && (
                    <span className="rounded-full bg-slate-950/80 px-2.5 py-0.5 text-[10px] font-bold text-rose-300">
                      {tile.badge}
                    </span>
                  )}
                </div>
                <h3 className="text-base font-bold text-white">{tile.title}</h3>
                <p className="text-xs leading-relaxed text-slate-300">{tile.subtitle}</p>
              </div>
            </button>
          );
        })}
      </div>

      {/* Résumé rapide du roster Club */}
      <div className="rounded-2xl border border-white/10 bg-slate-900/90 p-4">
        <div className="mb-3 flex items-center justify-between">
          <h3 className="text-sm font-bold text-white flex items-center gap-2">
            <Sparkles className="h-4 w-4 text-rose-400" />
            Équipe active du Venus’s Club ({clubGirls.length})
          </h3>
          <button
            onClick={() => onNavigate('club_recruitment')}
            className="text-xs font-semibold text-rose-300 hover:underline flex items-center gap-1"
          >
            <HeartHandshake className="h-3.5 w-3.5" />
            Recruter plus de filles
          </button>
        </div>

        <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
          {clubGirls.map((g) => (
            <div
              key={g.id}
              className="flex items-center gap-3 rounded-xl border border-white/10 bg-white/5 p-2.5"
            >
              <img
                src={g.portraits.portrait || g.portraits.clothed}
                alt={g.fullName}
                className="h-14 w-12 rounded-lg object-cover object-top"
              />
              <div className="min-w-0 flex-1 text-xs">
                <div className="truncate font-bold text-white">{g.fullName}</div>
                <div className="text-[11px] text-slate-400">
                  Ouv. {g.club.openness}% · Énergie {g.club.energy}%
                </div>
                <div className="text-[10px] text-amber-300">
                  {g.backOfficeRole !== 'none'
                    ? `BackOffice: ${g.backOfficeRole}`
                    : `Spé: ${g.club.specialty}`}
                </div>
              </div>
              {onOpenChat && (
                <button
                  onClick={() => onOpenChat(g.id)}
                  className="shrink-0 rounded-lg border border-purple-400/40 bg-purple-500/15 px-2.5 py-1 text-[11px] font-bold text-purple-200 hover:bg-purple-500/25"
                >
                  Parler
                </button>
              )}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
