import React, { useState } from 'react';
import {
  Award,
  Coins,
  FastForward,
  HeartPulse,
  ShieldCheck,
  Sparkles,
  Unlock,
  UserCheck,
  Wrench,
  X,
} from 'lucide-react';
import { ACADEMY_RULES, ACADEMY_SPONSORS, ACADEMY_UPGRADES } from '../../data/academyCatalog';
import {
  CLUB_COSTUMES,
  CLUB_IMPROVEMENTS,
  CLUB_POLICIES,
  CRIME_SERVICES,
} from '../../data/clubCatalog';
import { addNotification, advancePhaseOrDay } from '../../engine/gameStore';
import { computeClubStatsFromAcademy } from '../../engine/statBridge';
import type { GirlConsents, LifeStage, UnifiedGameState, UnifiedGirl } from '../../types/game';

interface Props {
  open: boolean;
  state: UnifiedGameState;
  onClose: () => void;
  onUpdateState: (updater: (prev: UnifiedGameState) => UnifiedGameState) => void;
}

type CheatTab = 'resources' | 'unlocks' | 'girl';

export const CheatConsoleModal: React.FC<Props> = ({ open, state, onClose, onUpdateState }) => {
  const [tab, setTab] = useState<CheatTab>('resources');
  const [selectedGirlId, setSelectedGirlId] = useState<string>(state.girls[0]?.id ?? 'elsa_jean');
  const [lastFeedback, setLastFeedback] = useState<string>('');

  if (!open) return null;

  const targetGirl = state.girls.find((g) => g.id === selectedGirlId) ?? state.girls[0];

  const notify = (msg: string, fn: (prev: UnifiedGameState) => UnifiedGameState) => {
    setLastFeedback(msg);
    onUpdateState((prev) => {
      const next = fn(prev);
      return {
        ...next,
        notifications: addNotification(next, 'info', `[TRICHE] ${msg}`),
      };
    });
  };

  const updateTargetGirl = (msg: string, transform: (g: UnifiedGirl) => UnifiedGirl) => {
    if (!targetGirl) return;
    notify(`${targetGirl.fullName} — ${msg}`, (prev) => ({
      ...prev,
      girls: prev.girls.map((g) => (g.id === targetGirl.id ? transform(g) : g)),
    }));
  };

  const unlockAllConsents = (c: GirlConsents): GirlConsents => {
    const out = { ...c };
    (Object.keys(out) as Array<keyof GirlConsents>).forEach((k) => {
      out[k] = true;
    });
    return out;
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/75 p-4 backdrop-blur-sm">
      <div className="flex max-h-[90vh] w-full max-w-3xl flex-col overflow-hidden rounded-2xl border border-amber-400/40 bg-slate-900 shadow-2xl">
        {/* Header */}
        <div className="flex items-center justify-between border-b border-white/10 bg-gradient-to-r from-amber-500/20 via-rose-500/15 to-slate-900 px-5 py-3.5">
          <div className="flex items-center gap-2.5">
            <Wrench className="h-5 w-5 text-amber-400" />
            <div>
              <h2 className="text-base font-extrabold text-white">
                Console de Triche Centralisée
              </h2>
              <p className="text-[11px] text-slate-300">
                Toutes les options de test, ressources, déblocages et édition rapide au même endroit.
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="rounded-lg border border-white/10 bg-white/5 p-1.5 text-slate-300 hover:bg-white/15 hover:text-white"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        {/* Tabs */}
        <div className="flex border-b border-white/10 bg-slate-950/60 px-4 pt-2 gap-2 text-xs">
          <button
            onClick={() => setTab('resources')}
            className={`rounded-t-lg px-3 py-2 font-bold transition ${
              tab === 'resources'
                ? 'border-b-2 border-amber-400 bg-slate-900 text-amber-300'
                : 'text-slate-400 hover:text-white'
            }`}
          >
            Ressources & Temps
          </button>
          <button
            onClick={() => setTab('unlocks')}
            className={`rounded-t-lg px-3 py-2 font-bold transition ${
              tab === 'unlocks'
                ? 'border-b-2 border-rose-400 bg-slate-900 text-rose-300'
                : 'text-slate-400 hover:text-white'
            }`}
          >
            Déblocages Globaux
          </button>
          <button
            onClick={() => setTab('girl')}
            className={`rounded-t-lg px-3 py-2 font-bold transition ${
              tab === 'girl'
                ? 'border-b-2 border-emerald-400 bg-slate-900 text-emerald-300'
                : 'text-slate-400 hover:text-white'
            }`}
          >
            Fille ciblée
          </button>
        </div>

        {lastFeedback && (
          <div className="border-b border-emerald-500/20 bg-emerald-500/10 px-5 py-2 text-xs font-semibold text-emerald-300">
            ✓ {lastFeedback}
          </div>
        )}

        {/* Body */}
        <div className="flex-1 overflow-y-auto p-5 space-y-5 text-xs">
          {tab === 'resources' && (
            <>
              <div className="space-y-2">
                <h3 className="font-bold text-amber-300 flex items-center gap-1.5">
                  <Coins className="h-4 w-4" /> Argent & Devises unifiées
                </h3>
                <div className="grid grid-cols-2 gap-2 sm:grid-cols-4">
                  <button
                    onClick={() =>
                      notify('+1 000 $ ajoutés', (p) => ({ ...p, money: p.money + 1000 }))
                    }
                    className="rounded-xl border border-emerald-500/30 bg-emerald-500/15 py-2 font-bold text-emerald-200 hover:bg-emerald-500/25"
                  >
                    +1 000 $
                  </button>
                  <button
                    onClick={() =>
                      notify('+10 000 $ ajoutés', (p) => ({ ...p, money: p.money + 10000 }))
                    }
                    className="rounded-xl border border-emerald-500/30 bg-emerald-500/15 py-2 font-bold text-emerald-200 hover:bg-emerald-500/25"
                  >
                    +10 000 $
                  </button>
                  <button
                    onClick={() =>
                      notify('+50 000 $ ajoutés', (p) => ({ ...p, money: p.money + 50000 }))
                    }
                    className="rounded-xl border border-emerald-500/30 bg-emerald-500/15 py-2 font-bold text-emerald-200 hover:bg-emerald-500/25"
                  >
                    +50 000 $
                  </button>
                  <button
                    onClick={() =>
                      notify('+50 Points Assistante (Nicole)', (p) => ({
                        ...p,
                        assistantPoints: p.assistantPoints + 50,
                      }))
                    }
                    className="rounded-xl border border-fuchsia-500/30 bg-fuchsia-500/15 py-2 font-bold text-fuchsia-200 hover:bg-fuchsia-500/25"
                  >
                    +50 PA (Nicole)
                  </button>
                  <button
                    onClick={() =>
                      notify('+25 Prestige Académie', (p) => ({
                        ...p,
                        academyPrestige: p.academyPrestige + 25,
                      }))
                    }
                    className="rounded-xl border border-sky-500/30 bg-sky-500/15 py-2 font-bold text-sky-200 hover:bg-sky-500/25"
                  >
                    +25 Prestige
                  </button>
                  <button
                    onClick={() =>
                      notify('+25 Réputation Club', (p) => ({
                        ...p,
                        reputation: p.reputation + 25,
                      }))
                    }
                    className="rounded-xl border border-rose-500/30 bg-rose-500/15 py-2 font-bold text-rose-200 hover:bg-rose-500/25"
                  >
                    +25 Réputation
                  </button>
                  <button
                    onClick={() =>
                      notify('+15 Influence', (p) => ({ ...p, influence: p.influence + 15 }))
                    }
                    className="rounded-xl border border-amber-500/30 bg-amber-500/15 py-2 font-bold text-amber-200 hover:bg-amber-500/25"
                  >
                    +15 Influence
                  </button>
                  <button
                    onClick={() =>
                      notify('+15 Connexions', (p) => ({ ...p, connection: p.connection + 15 }))
                    }
                    className="rounded-xl border border-purple-500/30 bg-purple-500/15 py-2 font-bold text-purple-200 hover:bg-purple-500/25"
                  >
                    +15 Connexions
                  </button>
                </div>
              </div>

              <div className="space-y-2">
                <h3 className="font-bold text-sky-300 flex items-center gap-1.5">
                  <ShieldCheck className="h-4 w-4" /> Risques, Suspicion & Temps
                </h3>
                <div className="grid grid-cols-2 gap-2 sm:grid-cols-3">
                  <button
                    onClick={() =>
                      notify('Suspicion PTA remise à 0 %', (p) => ({ ...p, ptaSuspicion: 0 }))
                    }
                    className="rounded-xl border border-white/10 bg-slate-950 py-2 font-bold text-slate-200 hover:bg-white/10"
                  >
                    Suspicion PTA → 0 %
                  </button>
                  <button
                    onClick={() =>
                      notify('Risque juridique & plaintes nettoyés', (p) => ({
                        ...p,
                        legalRisk: 0,
                        complaints: p.complaints.map((c) => ({ ...c, resolved: true })),
                        lawsuits: p.lawsuits.map((l) =>
                          l.status === 'active' ? { ...l, status: 'settled' } : l,
                        ),
                      }))
                    }
                    className="rounded-xl border border-white/10 bg-slate-950 py-2 font-bold text-slate-200 hover:bg-white/10"
                  >
                    Risque Juridique → 0 %
                  </button>
                  <button
                    onClick={() =>
                      notify('Énergie de toutes les filles restaurée à 100 %', (p) => ({
                        ...p,
                        girls: p.girls.map((g) => ({
                          ...g,
                          academy: { ...g.academy, tolerance: 100, arousal: 0 },
                          club: { ...g.club, energy: g.club.maxEnergy },
                        })),
                      }))
                    }
                    className="rounded-xl border border-white/10 bg-slate-950 py-2 font-bold text-slate-200 hover:bg-white/10"
                  >
                    Énergie toutes → 100 %
                  </button>
                  <button
                    onClick={() =>
                      notify('Phase avancée', (p) => advancePhaseOrDay(p))
                    }
                    className="flex items-center justify-center gap-1 rounded-xl border border-amber-500/30 bg-amber-500/15 py-2 font-bold text-amber-200 hover:bg-amber-500/25"
                  >
                    <FastForward className="h-3.5 w-3.5" /> +1 Phase
                  </button>
                  <button
                    onClick={() =>
                      notify('+1 Jour complet simulé', (p) => {
                        let cur = p;
                        for (let i = 0; i < 4; i++) cur = advancePhaseOrDay(cur);
                        return cur;
                      })
                    }
                    className="flex items-center justify-center gap-1 rounded-xl border border-amber-500/30 bg-amber-500/15 py-2 font-bold text-amber-200 hover:bg-amber-500/25"
                  >
                    <FastForward className="h-3.5 w-3.5" /> +1 Jour
                  </button>
                  <button
                    onClick={() =>
                      notify('+7 Jours simulés', (p) => {
                        let cur = p;
                        for (let i = 0; i < 28; i++) cur = advancePhaseOrDay(cur);
                        return cur;
                      })
                    }
                    className="flex items-center justify-center gap-1 rounded-xl border border-amber-500/30 bg-amber-500/15 py-2 font-bold text-amber-200 hover:bg-amber-500/25"
                  >
                    <FastForward className="h-3.5 w-3.5" /> +7 Jours
                  </button>
                </div>
              </div>
            </>
          )}

          {tab === 'unlocks' && (
            <div className="space-y-3">
              <button
                onClick={() =>
                  notify('TOUT débloqué (Règles, Travaux, Sponsors, Politiques, Améliorations, Costumes, Crime)', (p) => {
                    const maxImp: Record<string, number> = { ...p.improvementLevels };
                    CLUB_IMPROVEMENTS.forEach((imp) => {
                      maxImp[imp.id] = imp.maxLevel;
                    });
                    return {
                      ...p,
                      activeAcademyRuleIds: ACADEMY_RULES.map((r) => r.id),
                      unlockedAcademyUpgradeIds: ACADEMY_UPGRADES.map((u) => u.id),
                      activeSponsorIds: ACADEMY_SPONSORS.map((s) => s.id),
                      unlockedPolicyIds: CLUB_POLICIES.map((pol) => pol.id),
                      improvementLevels: maxImp,
                      ownedCostumeIds: CLUB_COSTUMES.map((c) => c.id),
                      unlockedCrimeServiceIds: CRIME_SERVICES.map((c) => c.id),
                      missions: p.missions.map((m) => ({
                        ...m,
                        progress: m.targetValue,
                        completed: true,
                      })),
                    };
                  })
                }
                className="flex w-full items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-amber-500 to-rose-500 py-3 font-extrabold text-white shadow-lg hover:brightness-110"
              >
                <Sparkles className="h-4 w-4" /> TOUT DÉBLOQUER D’UN COUP
              </button>

              <div className="grid grid-cols-1 gap-2 sm:grid-cols-2">
                <button
                  onClick={() =>
                    notify('Toutes les Règles Académie activées', (p) => ({
                      ...p,
                      activeAcademyRuleIds: ACADEMY_RULES.map((r) => r.id),
                    }))
                  }
                  className="flex items-center gap-2 rounded-xl border border-sky-500/30 bg-sky-500/15 px-3 py-2.5 font-bold text-sky-200 hover:bg-sky-500/25"
                >
                  <Unlock className="h-4 w-4" /> Toutes les Règles Académie ({ACADEMY_RULES.length})
                </button>
                <button
                  onClick={() =>
                    notify('Travaux & Sponsors Académie débloqués', (p) => ({
                      ...p,
                      unlockedAcademyUpgradeIds: ACADEMY_UPGRADES.map((u) => u.id),
                      activeSponsorIds: ACADEMY_SPONSORS.map((s) => s.id),
                    }))
                  }
                  className="flex items-center gap-2 rounded-xl border border-sky-500/30 bg-sky-500/15 px-3 py-2.5 font-bold text-sky-200 hover:bg-sky-500/25"
                >
                  <Unlock className="h-4 w-4" /> Travaux & Sponsors Académie
                </button>
                <button
                  onClick={() =>
                    notify('Toutes les 26 Politiques Club débloquées', (p) => ({
                      ...p,
                      unlockedPolicyIds: CLUB_POLICIES.map((pol) => pol.id),
                    }))
                  }
                  className="flex items-center gap-2 rounded-xl border border-rose-500/30 bg-rose-500/15 px-3 py-2.5 font-bold text-rose-200 hover:bg-rose-500/25"
                >
                  <Unlock className="h-4 w-4" /> Toutes les 26 Politiques Club
                </button>
                <button
                  onClick={() =>
                    notify('Toutes les Améliorations Club au max', (p) => {
                      const maxImp: Record<string, number> = { ...p.improvementLevels };
                      CLUB_IMPROVEMENTS.forEach((imp) => {
                        maxImp[imp.id] = imp.maxLevel;
                      });
                      return { ...p, improvementLevels: maxImp };
                    })
                  }
                  className="flex items-center gap-2 rounded-xl border border-rose-500/30 bg-rose-500/15 px-3 py-2.5 font-bold text-rose-200 hover:bg-rose-500/25"
                >
                  <Unlock className="h-4 w-4" /> Améliorations Club Max (6 cabines…)
                </button>
                <button
                  onClick={() =>
                    notify('Tous les Costumes & Services Criminels débloqués', (p) => ({
                      ...p,
                      ownedCostumeIds: CLUB_COSTUMES.map((c) => c.id),
                      unlockedCrimeServiceIds: CRIME_SERVICES.map((c) => c.id),
                    }))
                  }
                  className="flex items-center gap-2 rounded-xl border border-purple-500/30 bg-purple-500/15 px-3 py-2.5 font-bold text-purple-200 hover:bg-purple-500/25"
                >
                  <Unlock className="h-4 w-4" /> Costumes & Crime Services
                </button>
                <button
                  onClick={() =>
                    notify('Toutes les filles rendues visibles dans le catalogue Scrambled', (p) => ({
                      ...p,
                      girls: p.girls.map((g) => ({ ...g, revealedInScrambled: true })),
                    }))
                  }
                  className="flex items-center gap-2 rounded-xl border border-emerald-500/30 bg-emerald-500/15 px-3 py-2.5 font-bold text-emerald-200 hover:bg-emerald-500/25"
                >
                  <UserCheck className="h-4 w-4" /> Révéler toutes les recrues Mystère
                </button>
              </div>
            </div>
          )}

          {tab === 'girl' && targetGirl && (
            <div className="space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-white/10 bg-slate-950/80 p-3">
                <span className="font-bold text-slate-300">Personnage ciblé :</span>
                <select
                  value={targetGirl.id}
                  onChange={(e) => setSelectedGirlId(e.target.value)}
                  className="rounded-lg border border-white/15 bg-slate-900 px-3 py-1.5 font-bold text-white"
                >
                  {state.girls.map((g) => (
                    <option key={g.id} value={g.id}>
                      {g.fullName} [{g.stage}] (Ouv. {g.club.openness}%)
                    </option>
                  ))}
                </select>
              </div>

              <div className="grid grid-cols-1 gap-2 sm:grid-cols-2">
                <button
                  onClick={() =>
                    updateTargetGirl('Stats Académie à 100 %', (g) => {
                      const nextAc = {
                        ...g.academy,
                        affection: 100,
                        corruption: 100,
                        discipline: 100,
                        intellect: 100,
                        naturism: 100,
                        grades: 100,
                        fame: 100,
                        shootProficiency: 100,
                        shootAcceptance: 100,
                        motivation: 100,
                        obedience: 100,
                        tolerance: 100,
                        examsCompleted: Math.max(3, g.academy.examsCompleted),
                      };
                      const synced = computeClubStatsFromAcademy(nextAc, g.physical, g.club);
                      return {
                        ...g,
                        academy: nextAc,
                        club: synced.club,
                        consents: synced.consents,
                      };
                    })
                  }
                  className="rounded-xl border border-sky-500/30 bg-sky-500/15 py-2.5 font-bold text-sky-200 hover:bg-sky-500/25"
                >
                  Stats Académie → 100 %
                </button>

                <button
                  onClick={() =>
                    updateTargetGirl('Stats Club à 100 % + tous consentements', (g) => ({
                      ...g,
                      club: {
                        ...g.club,
                        openness: 100,
                        dancing: 100,
                        posing: 100,
                        foreplay: 100,
                        oral: 100,
                        sex: 100,
                        group: 100,
                        popularity: 100,
                        specialSkill: 10,
                        energy: g.club.maxEnergy,
                      },
                      consents: unlockAllConsents(g.consents),
                    }))
                  }
                  className="rounded-xl border border-rose-500/30 bg-rose-500/15 py-2.5 font-bold text-rose-200 hover:bg-rose-500/25"
                >
                  Stats Club → 100 % + 26 Actes
                </button>

                <button
                  onClick={() =>
                    updateTargetGirl('Éligible au Diplôme immédiatement', (g) => {
                      const nextAc = {
                        ...g.academy,
                        grades: Math.max(80, g.academy.grades),
                        corruption: Math.max(60, g.academy.corruption),
                        affection: Math.max(70, g.academy.affection),
                        examsCompleted: Math.max(2, g.academy.examsCompleted),
                      };
                      const synced = computeClubStatsFromAcademy(nextAc, g.physical, g.club);
                      return { ...g, academy: nextAc, club: synced.club, consents: synced.consents };
                    })
                  }
                  className="flex items-center justify-center gap-1.5 rounded-xl border border-amber-500/30 bg-amber-500/15 py-2.5 font-bold text-amber-200 hover:bg-amber-500/25"
                >
                  <Award className="h-4 w-4" /> Prête pour le Diplôme (Gratuit Club)
                </button>

                <button
                  onClick={() =>
                    updateTargetGirl('26 Consentements débloqués', (g) => ({
                      ...g,
                      consents: unlockAllConsents(g.consents),
                    }))
                  }
                  className="rounded-xl border border-fuchsia-500/30 bg-fuchsia-500/15 py-2.5 font-bold text-fuchsia-200 hover:bg-fuchsia-500/25"
                >
                  Débloquer les 26 Consentements
                </button>
              </div>

              {/* Changement de stade */}
              <div className="rounded-xl border border-white/10 bg-slate-950/70 p-3 space-y-2">
                <div className="font-bold text-slate-300">Forcer le stade de vie :</div>
                <div className="flex flex-wrap gap-2">
                  {(
                    [
                      ['street', 'Rue / Vivier'],
                      ['academy', 'Académie'],
                      ['alumni', 'Diplômée (Alumni)'],
                      ['club', 'Venus’s Club'],
                      ['mother', 'Mère'],
                    ] as Array<[LifeStage, string]>
                  ).map(([st, label]) => (
                    <button
                      key={st}
                      onClick={() =>
                        updateTargetGirl(`Stade → ${label}`, (g) => ({ ...g, stage: st }))
                      }
                      className={`rounded-lg px-3 py-1.5 font-bold ${
                        targetGirl.stage === st
                          ? 'bg-emerald-500 text-slate-950'
                          : 'border border-white/15 bg-white/5 text-slate-200 hover:bg-white/10'
                      }`}
                    >
                      {label}
                    </button>
                  ))}
                </div>
              </div>

              {/* Tests Santé / Grossesse / Congés / Conflits */}
              <div className="rounded-xl border border-white/10 bg-slate-950/70 p-3 space-y-2">
                <div className="font-bold text-emerald-300 flex items-center gap-1.5">
                  <HeartPulse className="h-4 w-4" /> Outils de test Santé, Grossesse & Congés
                </div>
                <div className="grid grid-cols-2 gap-2">
                  <button
                    onClick={() =>
                      updateTargetGirl(
                        targetGirl.health.isPregnant ? 'Grossesse annulée' : 'Grossesse déclenchée (J1/10)',
                        (g) => ({
                          ...g,
                          health: {
                            ...g.health,
                            isPregnant: !g.health.isPregnant,
                            pregnancyDay: !g.health.isPregnant ? 1 : 0,
                            pregnancyConfirmed: !g.health.isPregnant,
                            pregnancyFather: !g.health.isPregnant ? 'Joueur (Test)' : undefined,
                          },
                        }),
                      )
                    }
                    className="rounded-lg border border-white/15 bg-white/5 py-2 font-semibold text-slate-200 hover:bg-white/10"
                  >
                    {targetGirl.health.isPregnant ? 'Annuler grossesse' : 'Simuler grossesse (10j)'}
                  </button>
                  <button
                    onClick={() =>
                      updateTargetGirl(
                        targetGirl.health.isLactating ? 'Lactation arrêtée' : 'Lactation activée (14j)',
                        (g) => ({
                          ...g,
                          health: {
                            ...g.health,
                            isLactating: !g.health.isLactating,
                            lactationDaysLeft: !g.health.isLactating ? 14 : 0,
                          },
                        }),
                      )
                    }
                    className="rounded-lg border border-white/15 bg-white/5 py-2 font-semibold text-slate-200 hover:bg-white/10"
                  >
                    {targetGirl.health.isLactating ? 'Retirer Lactation' : 'Activer Lactation'}
                  </button>
                  <button
                    onClick={() =>
                      updateTargetGirl('MST guéries', (g) => ({
                        ...g,
                        health: { ...g.health, stis: [] },
                      }))
                    }
                    className="rounded-lg border border-white/15 bg-white/5 py-2 font-semibold text-slate-200 hover:bg-white/10"
                  >
                    Guérir MST
                  </button>
                  <button
                    onClick={() =>
                      updateTargetGirl(
                        targetGirl.leave.onLeave ? 'Retour de congé' : 'Mise en congé (3j)',
                        (g) => ({
                          ...g,
                          leave: {
                            onLeave: !g.leave.onLeave,
                            reason: !g.leave.onLeave ? 'rest' : undefined,
                            daysRemaining: !g.leave.onLeave ? 3 : 0,
                            paid: true,
                          },
                        }),
                      )
                    }
                    className="rounded-lg border border-white/15 bg-white/5 py-2 font-semibold text-slate-200 hover:bg-white/10"
                  >
                    {targetGirl.leave.onLeave ? 'Terminer congé' : 'Mettre en congé (3j)'}
                  </button>
                  <button
                    onClick={() =>
                      notify(`Tous les conflits impliquant ${targetGirl.firstName} résolus`, (p) => ({
                        ...p,
                        conflicts: (p.conflicts ?? []).map((c) =>
                          c.girlAId === targetGirl.id || c.girlBId === targetGirl.id
                            ? { ...c, resolved: true }
                            : c,
                        ),
                      }))
                    }
                    className="rounded-lg border border-white/15 bg-white/5 py-2 font-semibold text-slate-200 hover:bg-white/10"
                  >
                    Résoudre ses conflits
                  </button>
                  <button
                    onClick={() => {
                      const other = state.girls.find((g) => g.id !== targetGirl.id);
                      if (!other) return;
                      notify(`Conflit de test créé : ${targetGirl.firstName} vs ${other.firstName}`, (p) => ({
                        ...p,
                        conflicts: [
                          {
                            id: `conf-test-${Date.now()}`,
                            girlAId: targetGirl.id,
                            girlBId: other.id,
                            severity: 55,
                            reason: 'Jalousie sur un client VIP (Test)',
                            createdDay: p.day,
                            resolved: false,
                          },
                          ...(p.conflicts ?? []),
                        ],
                      }));
                    }}
                    className="rounded-lg border border-orange-500/30 bg-orange-500/15 py-2 font-semibold text-orange-200 hover:bg-orange-500/25"
                  >
                    Simuler un conflit
                  </button>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
