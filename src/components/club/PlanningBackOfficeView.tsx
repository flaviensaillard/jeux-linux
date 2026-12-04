import React from 'react';
import { BookOpen, Briefcase, CalendarClock, CalendarOff, HeartPulse } from 'lucide-react';
import { LEAVE_REASON_LABELS, PREGNANCY_DURATION_DAYS } from '../../engine/healthSystem';
import { getPortraitForOpenness } from '../../engine/statBridge';
import type { BackOfficeRole, GameMode, ScheduleSlot, UnifiedGameState } from '../../types/game';

interface Props {
  state: UnifiedGameState;
  onUpdateState: (updater: (prev: UnifiedGameState) => UnifiedGameState) => void;
  onNavigate: (mode: GameMode) => void;
}

const BACK_OFFICE_ROLES: { id: BackOfficeRole; label: string; bonus: string }[] = [
  { id: 'none', label: 'Aucun (Cabines)', bonus: 'Disponible pour les clients en cabine' },
  { id: 'advertising', label: 'Publicité', bonus: '+3 Réputation/jour & meilleurs clients' },
  { id: 'training', label: 'Entraîneuse', bonus: '+1 Danse & Pose/jour pour toute l’équipe' },
  { id: 'morale', label: 'Moral & Soins', bonus: '+12 Énergie récupérée par phase de repos' },
  { id: 'secretary', label: 'Secrétaire', bonus: '+2 Réputation & +1 Connexion/jour' },
  { id: 'accounting', label: 'Comptabilité', bonus: '+220$ à +600$/jour (selon Intellect)' },
  { id: 'hostess', label: 'Hôtesse VIP', bonus: 'Optimise l’accueil des cabines' },
];

export const PlanningBackOfficeView: React.FC<Props> = ({ state, onUpdateState, onNavigate }) => {
  const clubGirls = state.girls.filter((g) => g.stage === 'club');
  const maxLessonsPerDay = Math.max(1, state.improvementLevels.lounge ?? 1);

  const setScheduleSlot = (
    girlId: string,
    period: 'morning' | 'evening' | 'night',
    slot: ScheduleSlot,
  ) => {
    onUpdateState((prev) => ({
      ...prev,
      girls: prev.girls.map((g) =>
        g.id === girlId ? { ...g, schedule: { ...g.schedule, [period]: slot } } : g,
      ),
    }));
  };

  const setBackOfficeRole = (girlId: string, role: BackOfficeRole) => {
    onUpdateState((prev) => ({
      ...prev,
      girls: prev.girls.map((g) => {
        if (g.id === girlId) return { ...g, backOfficeRole: role };
        if (role !== 'none' && g.backOfficeRole === role) return { ...g, backOfficeRole: 'none' };
        return g;
      }),
    }));
  };

  const giveLesson = (girlId: string) => {
    const lessonCost = 180;
    if (state.money < lessonCost) return;
    onUpdateState((prev) => ({
      ...prev,
      money: prev.money - lessonCost,
      girls: prev.girls.map((g) => {
        if (g.id !== girlId || g.lessonsTakenToday >= maxLessonsPerDay) return g;
        return {
          ...g,
          lessonsTakenToday: g.lessonsTakenToday + 1,
          club: {
            ...g.club,
            openness: Math.min(100, g.club.openness + 5),
            dancing: Math.min(100, g.club.dancing + 4),
            posing: Math.min(100, g.club.posing + 4),
            oral: Math.min(100, g.club.oral + 3),
          },
        };
      }),
    }));
  };

  return (
    <div className="mx-auto max-w-[1600px] space-y-5 p-4">
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-white/10 bg-slate-900/90 p-4">
        <div>
          <h2 className="text-xl font-extrabold text-white flex items-center gap-2">
            <CalendarClock className="h-5 w-5 text-sky-400" />
            Planning, Back Office & Leçons Privées
          </h2>
          <p className="text-xs text-slate-400">
            1 fille peut occuper chaque poste du Back Office (elle ne passe plus en cabine tant
            qu’elle est au bureau). Leçons disponibles par fille aujourd’hui : {maxLessonsPerDay}.
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <button
            onClick={() => onNavigate('health_clinic')}
            className="flex items-center gap-1.5 rounded-xl border border-emerald-400/40 bg-emerald-500/15 px-3.5 py-2 text-xs font-bold text-emerald-200 hover:bg-emerald-500/25"
          >
            <HeartPulse className="h-4 w-4" />
            Infirmerie & Congés
          </button>
          <button
            onClick={() => onNavigate('club_hub')}
            className="rounded-xl border border-white/15 bg-white/5 px-4 py-2 text-xs font-bold text-slate-200 hover:bg-white/10"
          >
            Retour Hub
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        {clubGirls.map((g) => (
          <div key={g.id} className="rounded-2xl border border-white/10 bg-slate-900/90 p-4 space-y-3">
            <div className="flex items-center gap-3.5">
              <img
                src={getPortraitForOpenness(g, 'club')}
                alt={g.fullName}
                className="h-20 w-16 rounded-xl object-cover object-top"
              />
              <div className="flex-1 text-xs">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex flex-wrap items-center gap-1.5">
                    <h3 className="text-base font-bold text-white">{g.fullName}</h3>
                    {g.health.isPregnant && g.health.pregnancyConfirmed && (
                      <span className="rounded-full bg-pink-500/25 px-2 py-0.5 text-[10px] font-bold text-pink-200">
                        Enceinte J{g.health.pregnancyDay}/{PREGNANCY_DURATION_DAYS}
                      </span>
                    )}
                    {g.health.isLactating && (
                      <span className="rounded-full bg-sky-500/25 px-2 py-0.5 text-[10px] font-bold text-sky-200">
                        Lactation ({g.health.lactationDaysLeft}j)
                      </span>
                    )}
                    {g.leave.onLeave && (
                      <span className="rounded-full bg-amber-500/25 px-2 py-0.5 text-[10px] font-bold text-amber-200">
                        En congé ({g.leave.daysRemaining}j)
                      </span>
                    )}
                  </div>
                  <span className="text-emerald-300 font-bold">Énergie {g.club.energy}%</span>
                </div>
                <div className="text-slate-400 mt-0.5">
                  Ouverture {g.club.openness}% · Intellect {g.academy.intellect} · Danse{' '}
                  {g.club.dancing} · Pose {g.club.posing}
                </div>
              </div>
            </div>

            {g.leave.onLeave && (
              <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-amber-400/30 bg-amber-500/10 px-3 py-2 text-xs text-amber-200">
                <span>
                  <CalendarOff className="mr-1 inline h-3.5 w-3.5" />
                  {g.leave.reason ? LEAVE_REASON_LABELS[g.leave.reason] : 'En congé'} ·{' '}
                  {g.leave.daysRemaining} jour(s) restant(s)
                </span>
                <div className="flex gap-2">
                  {g.backOfficeRole !== 'none' && (
                    <button
                      onClick={() => {
                        const replacement = clubGirls.find(
                          (other) => other.id !== g.id && !other.leave.onLeave && other.backOfficeRole === 'none',
                        );
                        if (replacement) setBackOfficeRole(replacement.id, g.backOfficeRole);
                      }}
                      className="rounded-lg bg-sky-500 px-2.5 py-1 font-bold text-slate-950"
                    >
                      Remplacer au Back Office
                    </button>
                  )}
                  <button
                    onClick={() =>
                      onUpdateState((prev) => ({
                        ...prev,
                        girls: prev.girls.map((girl) =>
                          girl.id === g.id
                            ? { ...girl, leave: { onLeave: false, daysRemaining: 0, paid: true } }
                            : girl,
                        ),
                      }))
                    }
                    className="rounded-lg bg-amber-400 px-2.5 py-1 font-bold text-slate-950"
                  >
                    Rappeler
                  </button>
                </div>
              </div>
            )}

            {/* Planning Matin / Soir / Nuit */}
            <div className="grid grid-cols-3 gap-2 text-xs">
              {(['morning', 'evening', 'night'] as const).map((period) => (
                <div key={period} className="rounded-xl bg-slate-950/70 p-2">
                  <div className="mb-1 text-[10px] font-bold uppercase text-slate-400">
                    {period === 'morning' ? 'Matin' : period === 'evening' ? 'Soir' : 'Nuit'}
                  </div>
                  <select
                    value={g.schedule[period]}
                    onChange={(e) => setScheduleSlot(g.id, period, e.target.value as ScheduleSlot)}
                    className="w-full rounded-lg border border-white/10 bg-slate-900 px-2 py-1 text-xs text-white"
                  >
                    <option value="work">Travail Cabine</option>
                    <option value="rest">Repos (+Énergie)</option>
                    <option value="train">Entraînement</option>
                  </select>
                </div>
              ))}
            </div>

            {/* Back Office + Leçon */}
            <div className="flex flex-wrap items-center justify-between gap-2 border-t border-white/10 pt-3 text-xs">
              <div className="flex items-center gap-2">
                <Briefcase className="h-4 w-4 text-amber-300" />
                <select
                  value={g.backOfficeRole}
                  onChange={(e) => setBackOfficeRole(g.id, e.target.value as BackOfficeRole)}
                  className="rounded-lg border border-white/15 bg-slate-950 px-2.5 py-1.5 text-xs text-white"
                >
                  {BACK_OFFICE_ROLES.map((r) => (
                    <option key={r.id} value={r.id}>
                      {r.label} — {r.bonus}
                    </option>
                  ))}
                </select>
              </div>

              <button
                disabled={g.lessonsTakenToday >= maxLessonsPerDay || state.money < 180 || g.leave.onLeave}
                onClick={() => giveLesson(g.id)}
                className="flex items-center gap-1.5 rounded-xl bg-fuchsia-500 px-3 py-1.5 font-bold text-white hover:bg-fuchsia-400 disabled:opacity-40"
              >
                <BookOpen className="h-3.5 w-3.5" />
                Leçon privée (180 $) [{g.lessonsTakenToday}/{maxLessonsPerDay}]
              </button>

              {!g.leave.onLeave && (
                <button
                  onClick={() =>
                    onUpdateState((prev) => ({
                      ...prev,
                      girls: prev.girls.map((girl) =>
                        girl.id === g.id
                          ? {
                              ...girl,
                              leave: { onLeave: true, reason: 'rest', daysRemaining: 2, paid: true },
                            }
                          : girl,
                      ),
                    }))
                  }
                  className="rounded-xl border border-white/15 bg-white/5 px-2.5 py-1.5 font-semibold text-slate-300 hover:bg-white/10"
                >
                  Mettre en repos (2j)
                </button>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
