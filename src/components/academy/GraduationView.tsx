import React, { useState } from 'react';
import { ArrowRight, Award, Building2, CheckCircle2, Sparkles } from 'lucide-react';
import {
  computeClubRecruitmentCost,
  computeClubStatsFromAcademy,
  getPortraitForOpenness,
  isEligibleForGraduation,
} from '../../engine/statBridge';
import { updateMissions } from '../../engine/gameStore';
import type { GameMode, UnifiedGameState } from '../../types/game';

interface Props {
  state: UnifiedGameState;
  onUpdateState: (updater: (prev: UnifiedGameState) => UnifiedGameState) => void;
  onNavigate: (mode: GameMode) => void;
}

export const GraduationView: React.FC<Props> = ({ state, onUpdateState, onNavigate }) => {
  const [ceremonyBanner, setCeremonyBanner] = useState<string | null>(null);

  const students = state.girls.filter((g) => g.stage === 'academy');
  const alumni = state.girls.filter((g) => g.stage === 'alumni');

  const handleGraduate = (girlId: string, directToClub: boolean) => {
    const girl = state.girls.find((g) => g.id === girlId);
    if (!girl) return;
    const honors = girl.academy.grades >= 80 && girl.academy.corruption >= 55;

    onUpdateState((prev) => {
      const nextGirls = prev.girls.map((g) => {
        if (g.id !== girlId) return g;
        const nextAcademy = {
          ...g.academy,
          graduatedDay: prev.day,
          graduatedWithHonors: honors,
        };
        const traits = g.physical.traits.includes('alumni_bonus')
          ? g.physical.traits
          : [...g.physical.traits, 'alumni_bonus'];
        const physical = { ...g.physical, traits };
        const synced = computeClubStatsFromAcademy(nextAcademy, physical, g.club);

        return {
          ...g,
          stage: directToClub ? ('club' as const) : ('alumni' as const),
          physical,
          academy: nextAcademy,
          club: synced.club,
          consents: synced.consents,
          alumniDiscountApplied: true,
        };
      });

      const base: UnifiedGameState = {
        ...prev,
        academyPrestige: prev.academyPrestige + (honors ? 12 : 7),
        reputation: prev.reputation + (honors ? 5 : 3),
        girls: nextGirls,
        stats: { ...prev.stats, totalGraduates: prev.stats.totalGraduates + 1 },
        notifications: [
          {
            id: `grad-${Date.now()}`,
            time: `J${prev.day}`,
            type: 'synergy' as const,
            message: `${girl.fullName} est diplômée${honors ? ' avec Mention' : ''} ! Ses stats Académie ont été converties et elle est prête pour le Venus's Club.`,
          },
          ...prev.notifications,
        ].slice(0, 40),
      };
      return updateMissions(base, 'graduate_girl', 1);
    });

    setCeremonyBanner(
      `${girl.fullName} a reçu son diplôme${honors ? ' avec Mention' : ''} ! ${
        directToClub
          ? "Elle a immédiatement rejoint le roster actif du Venus's Club !"
          : "Elle t'attend maintenant dans l'onglet « Diplômées » du Recrutement du Venus's Club !"
      }`,
    );
  };

  return (
    <div className="relative min-h-[calc(100vh-49px)] w-full overflow-hidden bg-black">
      <div
        className="fixed inset-0 top-12 bg-cover bg-center"
        style={{ backgroundImage: "url('/assets/academy/bg/graduation.webp')" }}
      />
      <div className="fixed inset-0 top-12 bg-black/70" />
      <div className="relative z-10 mx-auto max-w-[1600px] space-y-6 p-4">
      {/* Banner Cérémonie */}
      <div className="relative overflow-hidden rounded-2xl border border-amber-500/30 bg-slate-900">
        <div
          className="h-44 w-full bg-cover bg-center opacity-50"
          style={{ backgroundImage: "url('/assets/academy/bg/graduation.webp')" }}
        />
        <div className="absolute inset-0 bg-gradient-to-r from-slate-950 via-slate-950/80 to-transparent" />
        <div className="absolute inset-0 flex flex-wrap items-center justify-between gap-4 px-6">
          <div className="max-w-2xl">
            <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-widest text-amber-300">
              <Award className="h-4 w-4" />
              Passerelle Officielle · Corrupted Academy → Venus’s Club
            </div>
            <h2 className="mt-1 text-2xl font-extrabold text-white">
              Cérémonie de Remise des Diplômes
            </h2>
            <p className="mt-1 text-xs text-slate-200">
              Lorsqu’une élève obtient son diplôme (Notes ≥ 55%, Corruption ≥ 35%, 2+ examens),
              toutes ses compétences et actes débloqués sont transférés dans le vivier du Venus’s
              Club avec un rabais Alumni de -50% à -100% !
            </p>
          </div>

          <button
            onClick={() => onNavigate('club_recruitment')}
            className="flex items-center gap-2 rounded-xl bg-rose-500 px-4 py-2.5 text-xs font-bold text-white hover:bg-rose-400"
          >
            <Building2 className="h-4 w-4" />
            Aller recruter au Venus’s Club ({alumni.length} prête·s)
          </button>
        </div>
      </div>

      {ceremonyBanner && (
        <div className="flex items-center justify-between rounded-xl border border-emerald-500/40 bg-emerald-500/15 px-4 py-3 text-sm font-semibold text-emerald-200">
          <span className="flex items-center gap-2">
            <CheckCircle2 className="h-5 w-5 text-emerald-400" />
            {ceremonyBanner}
          </span>
          <button
            onClick={() => onNavigate('club_booths')}
            className="rounded-lg bg-rose-500 px-3 py-1.5 text-xs font-bold text-white"
          >
            Tester en Cabine →
          </button>
        </div>
      )}

      {/* Élèves de l'Académie */}
      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        {students.map((g) => {
          const check = isEligibleForGraduation(g);
          const simulated = computeClubStatsFromAcademy(g.academy, g.physical, g.club);
          const previewAlumni = { ...g, stage: 'alumni' as const };
          const cost = computeClubRecruitmentCost(previewAlumni);
          const unlockedActsCount = Object.values(simulated.consents).filter(Boolean).length;

          return (
            <div
              key={g.id}
              className={`rounded-2xl border p-4 ${
                check.eligible
                  ? 'border-amber-400/50 bg-slate-900/95 shadow-lg shadow-amber-500/10'
                  : 'border-white/10 bg-slate-900/75'
              }`}
            >
              <div className="flex flex-col gap-4 sm:flex-row">
                <img
                  src={getPortraitForOpenness(g, 'academy')}
                  alt={g.fullName}
                  className="h-44 w-32 shrink-0 rounded-xl border border-white/10 object-cover object-top"
                />
                <div className="flex-1 space-y-2.5">
                  <div className="flex items-center justify-between">
                    <h3 className="text-lg font-bold text-white">{g.fullName}</h3>
                    {check.eligible ? (
                      <span className="rounded-full bg-amber-400/20 px-2.5 py-0.5 text-xs font-bold text-amber-300">
                        Prête pour le Diplôme
                      </span>
                    ) : (
                      <span className="rounded-full bg-white/10 px-2.5 py-0.5 text-[11px] text-slate-300">
                        Prérequis : {check.reasons.join(' · ')}
                      </span>
                    )}
                  </div>

                  {/* Pont visuel Académie -> Club */}
                  <div className="grid grid-cols-11 items-center gap-2 rounded-xl bg-slate-950/80 p-3 text-xs">
                    <div className="col-span-5 space-y-1">
                      <div className="text-[10px] font-bold uppercase text-sky-400">Académie</div>
                      <div>Notes : {g.academy.grades}%</div>
                      <div>Corruption : {g.academy.corruption}%</div>
                      <div>Naturisme : {g.academy.naturism}%</div>
                      <div>Notoriété : {g.academy.fame}%</div>
                    </div>
                    <div className="col-span-1 flex justify-center text-amber-400">
                      <ArrowRight className="h-5 w-5" />
                    </div>
                    <div className="col-span-5 space-y-1">
                      <div className="text-[10px] font-bold uppercase text-rose-400">Venus’s Club</div>
                      <div>Ouverture : {simulated.club.openness}%</div>
                      <div>
                        Danse {simulated.club.dancing} · Pose {simulated.club.posing}
                      </div>
                      <div>
                        Oral {simulated.club.oral} · Sexe {simulated.club.sex}
                      </div>
                      <div className="text-fuchsia-300">{unlockedActsCount}/26 actes débloqués</div>
                    </div>
                  </div>

                  <div className="flex flex-wrap items-center justify-between gap-2 pt-1">
                    <span className="text-xs text-emerald-300 font-semibold">
                      {cost.isFreeAlumni
                        ? 'Recrutement Club GRATUIT (Affection & Corruption élevées) !'
                        : `Tarif Alumni Club : ${cost.money} $ (-50% sur ${g.moneyCost} $)`}
                    </span>

                    {check.eligible && (
                      <div className="flex gap-2">
                        <button
                          onClick={() => handleGraduate(g.id, false)}
                          className="rounded-xl bg-amber-400 px-3 py-1.5 text-xs font-bold text-slate-950 hover:bg-amber-300"
                        >
                          Diplômer (Vivier Club)
                        </button>
                        {cost.isFreeAlumni && (
                          <button
                            onClick={() => handleGraduate(g.id, true)}
                            className="flex items-center gap-1 rounded-xl bg-rose-500 px-3 py-1.5 text-xs font-bold text-white hover:bg-rose-400"
                          >
                            <Sparkles className="h-3.5 w-3.5" />
                            Diplômer & Engager
                          </button>
                        )}
                      </div>
                    )}
                  </div>
                </div>
              </div>
            </div>
          );
        })}
      </div>
      </div>
    </div>
  );
};
