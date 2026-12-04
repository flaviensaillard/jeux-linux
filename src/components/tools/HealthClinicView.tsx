import React, { useState } from 'react';
import {
  Activity,
  Baby,
  CalendarOff,
  CheckCircle2,
  Droplets,
  HeartPulse,
  Shield,
  Stethoscope,
  TestTube2,
} from 'lucide-react';
import { addNotification } from '../../engine/gameStore';
import {
  CONTRACEPTION_INFO,
  LEAVE_REASON_LABELS,
  PREGNANCY_DURATION_DAYS,
} from '../../engine/healthSystem';
import { getPortraitForOpenness } from '../../engine/statBridge';
import type {
  ContraceptionMethod,
  LeaveReason,
  LifeStage,
  UnifiedGameState,
} from '../../types/game';

interface Props {
  state: UnifiedGameState;
  onUpdateState: (updater: (prev: UnifiedGameState) => UnifiedGameState) => void;
}

type FilterMode = 'active' | 'pregnant' | 'lactating' | 'leave' | 'sti' | 'all';

export const HealthClinicView: React.FC<Props> = ({ state, onUpdateState }) => {
  const [filter, setFilter] = useState<FilterMode>('active');
  const [feedback, setFeedback] = useState<string>('');

  const activeGirls = state.girls.filter(
    (g) => g.stage === 'academy' || g.stage === 'club' || g.stage === 'alumni',
  );

  const visibleGirls = state.girls.filter((g) => {
    if (filter === 'active') return g.stage === 'academy' || g.stage === 'club';
    if (filter === 'pregnant') return g.health.isPregnant;
    if (filter === 'lactating') return g.health.isLactating;
    if (filter === 'leave') return g.leave.onLeave;
    if (filter === 'sti') return g.health.stis.some((s) => s.detected);
    return true;
  });

  const pregnantCount = state.girls.filter((g) => g.health.isPregnant).length;
  const lactatingCount = state.girls.filter((g) => g.health.isLactating).length;
  const detectedStiCount = state.girls.filter((g) => g.health.stis.some((s) => s.detected)).length;
  const leaveCount = state.girls.filter((g) => g.leave.onLeave).length;
  const totalBabies = state.girls.reduce((sum, g) => sum + g.health.childrenCount, 0);

  const campaignCost = activeGirls.length * 60;

  const handleMassScreening = () => {
    if (state.money < campaignCost || activeGirls.length === 0) return;
    let foundCases = 0;
    onUpdateState((prev) => {
      const girls = prev.girls.map((g) => {
        if (g.stage !== 'academy' && g.stage !== 'club' && g.stage !== 'alumni') return g;
        const hidden = g.health.stis.filter((s) => !s.detected).length;
        foundCases += hidden;
        return {
          ...g,
          health: {
            ...g.health,
            lastScreeningDay: prev.day,
            pregnancyConfirmed: g.health.isPregnant ? true : g.health.pregnancyConfirmed,
            stis: g.health.stis.map((s) => ({ ...s, detected: true })),
          },
        };
      });
      const next = {
        ...prev,
        money: prev.money - campaignCost,
        girls,
      };
      return {
        ...next,
        notifications: addNotification(
          next,
          foundCases > 0 ? 'warning' : 'success',
          `Campagne de dépistage effectuée (${activeGirls.length} filles) : ${foundCases} nouvelle(s) infection(s) détectée(s).`,
        ),
      };
    });
    setFeedback(`Dépistage général terminé (-${campaignCost}$).`);
  };

  const handleSetContraception = (girlId: string, method: ContraceptionMethod) => {
    const info = CONTRACEPTION_INFO[method];
    if (info.setupCost > 0 && state.money < info.setupCost) {
      setFeedback(`Fonds insuffisants (${info.setupCost}$ requis pour ${info.label}).`);
      return;
    }
    onUpdateState((prev) => ({
      ...prev,
      money: prev.money - info.setupCost,
      girls: prev.girls.map((g) =>
        g.id === girlId
          ? {
              ...g,
              health: {
                ...g.health,
                contraception: method,
                implantExpiryDay: method === 'implant' ? prev.day + 30 : undefined,
              },
            }
          : g,
      ),
    }));
    setFeedback(`Contraception mise à jour : ${info.label}.`);
  };

  const handleSinglePregnancyTest = (girlId: string) => {
    const cost = 50;
    if (state.money < cost) return;
    const girl = state.girls.find((g) => g.id === girlId);
    if (!girl) return;
    onUpdateState((prev) => ({
      ...prev,
      money: prev.money - cost,
      girls: prev.girls.map((g) =>
        g.id === girlId
          ? {
              ...g,
              health: {
                ...g.health,
                pregnancyConfirmed: g.health.isPregnant,
              },
            }
          : g,
      ),
    }));
    setFeedback(
      girl.health.isPregnant
        ? `Test positif pour ${girl.fullName} (Jour ${girl.health.pregnancyDay}/${PREGNANCY_DURATION_DAYS}).`
        : `Test négatif pour ${girl.fullName}.`,
    );
  };

  const handleSingleStiTest = (girlId: string) => {
    const cost = 80;
    if (state.money < cost) return;
    const girl = state.girls.find((g) => g.id === girlId);
    if (!girl) return;
    onUpdateState((prev) => ({
      ...prev,
      money: prev.money - cost,
      girls: prev.girls.map((g) =>
        g.id === girlId
          ? {
              ...g,
              health: {
                ...g.health,
                lastScreeningDay: prev.day,
                stis: g.health.stis.map((s) => ({ ...s, detected: true })),
              },
            }
          : g,
      ),
    }));
    setFeedback(
      girl.health.stis.length > 0
        ? `Dépistage ${girl.fullName} : ${girl.health.stis.length} infection(s) détectée(s) !`
        : `Dépistage ${girl.fullName} : RAS, aucune MST détectée.`,
    );
  };

  const handleTreatSti = (girlId: string, stiId: string, withQuarantine: boolean) => {
    const girl = state.girls.find((g) => g.id === girlId);
    const sti = girl?.health.stis.find((s) => s.id === stiId);
    if (!girl || !sti || state.money < sti.treatmentCost) return;

    onUpdateState((prev) => ({
      ...prev,
      money: prev.money - sti.treatmentCost,
      girls: prev.girls.map((g) => {
        if (g.id !== girlId) return g;
        const tplDays = sti.severity === 'serious' ? 4 : sti.severity === 'moderate' ? 3 : 2;
        return {
          ...g,
          health: {
            ...g.health,
            stis: g.health.stis.map((s) =>
              s.id === stiId ? { ...s, detected: true, treatmentDaysLeft: tplDays } : s,
            ),
          },
          leave: withQuarantine
            ? {
                onLeave: true,
                reason: 'sti_quarantine',
                daysRemaining: tplDays,
                paid: true,
                notes: `Traitement ${sti.name}`,
              }
            : g.leave,
        };
      }),
    }));
    setFeedback(`Traitement lancé pour ${girl.fullName} (${sti.name}).`);
  };

  const handleSetLeave = (girlId: string, reason: LeaveReason, days: number) => {
    onUpdateState((prev) => ({
      ...prev,
      girls: prev.girls.map((g) =>
        g.id === girlId
          ? {
              ...g,
              leave: {
                onLeave: true,
                reason,
                daysRemaining: days,
                paid: reason !== 'disciplinary',
              },
            }
          : g,
      ),
    }));
    setFeedback(`Congé attribué (${days} jour(s)).`);
  };

  const handleEndLeave = (girlId: string) => {
    onUpdateState((prev) => ({
      ...prev,
      girls: prev.girls.map((g) =>
        g.id === girlId ? { ...g, leave: { onLeave: false, daysRemaining: 0, paid: true } } : g,
      ),
    }));
    setFeedback('Retour de congé immédiat.');
  };

  const stageLabel = (s: LifeStage) =>
    s === 'academy'
      ? 'Académie'
      : s === 'club'
        ? "Venus's Club"
        : s === 'alumni'
          ? 'Diplômée'
          : s === 'mother'
            ? 'Mère'
            : 'Rue';

  return (
    <div className="mx-auto max-w-[1600px] space-y-5 p-4">
      {/* Header Infirmerie */}
      <div className="rounded-2xl border border-emerald-500/30 bg-slate-900/90 p-5 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h2 className="text-xl font-extrabold text-white flex items-center gap-2">
              <HeartPulse className="h-5 w-5 text-emerald-400" />
              Infirmerie, Contraception, Maternité & Congés
            </h2>
            <p className="text-xs text-slate-300 mt-0.5">
              Suivi complet : contraception, grossesses de {PREGNANCY_DURATION_DAYS} jours (travail
              autorisé !), lactation post-accouchement, dépistage MST et gestion des congés.
            </p>
          </div>
          <button
            disabled={state.money < campaignCost || activeGirls.length === 0}
            onClick={handleMassScreening}
            className="flex items-center gap-2 rounded-xl bg-emerald-500 px-4 py-2 text-xs font-bold text-slate-950 hover:bg-emerald-400 disabled:opacity-40"
          >
            <TestTube2 className="h-4 w-4" />
            Campagne de dépistage MST ({campaignCost} $)
          </button>
        </div>

        {/* Compteurs */}
        <div className="grid grid-cols-2 gap-2.5 sm:grid-cols-5 text-xs">
          <div className="rounded-xl border border-pink-500/30 bg-pink-500/10 px-3 py-2">
            <div className="text-pink-200 font-bold flex items-center gap-1">
              <Baby className="h-3.5 w-3.5" /> Enceintes
            </div>
            <div className="text-lg font-extrabold text-white">{pregnantCount}</div>
          </div>
          <div className="rounded-xl border border-sky-500/30 bg-sky-500/10 px-3 py-2">
            <div className="text-sky-200 font-bold flex items-center gap-1">
              <Droplets className="h-3.5 w-3.5" /> Lactation active
            </div>
            <div className="text-lg font-extrabold text-white">{lactatingCount}</div>
          </div>
          <div className="rounded-xl border border-red-500/30 bg-red-500/10 px-3 py-2">
            <div className="text-red-200 font-bold flex items-center gap-1">
              <Stethoscope className="h-3.5 w-3.5" /> MST détectées
            </div>
            <div className="text-lg font-extrabold text-white">{detectedStiCount}</div>
          </div>
          <div className="rounded-xl border border-amber-500/30 bg-amber-500/10 px-3 py-2">
            <div className="text-amber-200 font-bold flex items-center gap-1">
              <CalendarOff className="h-3.5 w-3.5" /> En congé
            </div>
            <div className="text-lg font-extrabold text-white">{leaveCount}</div>
          </div>
          <div className="rounded-xl border border-purple-500/30 bg-purple-500/10 px-3 py-2">
            <div className="text-purple-200 font-bold flex items-center gap-1">
              <Activity className="h-3.5 w-3.5" /> Naissances totales
            </div>
            <div className="text-lg font-extrabold text-white">{totalBabies}</div>
          </div>
        </div>

        {/* Filtres */}
        <div className="flex flex-wrap gap-2 text-xs">
          {(
            [
              ['active', 'Actives (Académie + Club)'],
              ['pregnant', `Enceintes (${pregnantCount})`],
              ['lactating', `Lactation (${lactatingCount})`],
              ['sti', `MST (${detectedStiCount})`],
              ['leave', `En congé (${leaveCount})`],
              ['all', `Toutes (${state.girls.length})`],
            ] as Array<[FilterMode, string]>
          ).map(([k, lbl]) => (
            <button
              key={k}
              onClick={() => setFilter(k)}
              className={`rounded-lg px-3 py-1.5 font-bold ${
                filter === k ? 'bg-emerald-500 text-slate-950' : 'bg-white/5 text-slate-300 hover:bg-white/10'
              }`}
            >
              {lbl}
            </button>
          ))}
        </div>

        {feedback && (
          <div className="rounded-xl border border-emerald-400/30 bg-emerald-500/15 px-3 py-2 text-xs text-emerald-200">
            {feedback}
          </div>
        )}
      </div>

      {/* Cartes par fille */}
      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        {visibleGirls.map((g) => {
          const detectedStis = g.health.stis.filter((s) => s.detected);
          const hasHiddenRisk = g.health.stis.some((s) => !s.detected) || (g.health.isPregnant && !g.health.pregnancyConfirmed);
          return (
            <div
              key={g.id}
              className="rounded-2xl border border-white/10 bg-slate-900/90 p-4 space-y-3 text-xs"
            >
              <div className="flex gap-3.5">
                <img
                  src={getPortraitForOpenness(g, g.stage === 'club' ? 'club' : 'academy')}
                  alt={g.fullName}
                  className="h-24 w-18 shrink-0 rounded-xl object-cover object-top"
                />
                <div className="flex-1 space-y-1.5">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div>
                      <h3 className="text-base font-bold text-white">{g.fullName}</h3>
                      <span className="text-[11px] text-slate-400">
                        {stageLabel(g.stage)} · Énergie {g.club.energy}% · Enfants : {g.health.childrenCount}
                      </span>
                    </div>

                    <div className="flex flex-wrap gap-1">
                      {g.health.isPregnant && g.health.pregnancyConfirmed && (
                        <span className="rounded-full bg-pink-500/25 px-2.5 py-0.5 text-[10px] font-bold text-pink-200">
                          Enceinte J{g.health.pregnancyDay}/{PREGNANCY_DURATION_DAYS}
                        </span>
                      )}
                      {g.health.isLactating && (
                        <span className="rounded-full bg-sky-500/25 px-2.5 py-0.5 text-[10px] font-bold text-sky-200">
                          Lactation ({g.health.lactationDaysLeft}j)
                        </span>
                      )}
                      {g.leave.onLeave && (
                        <span className="rounded-full bg-amber-500/25 px-2.5 py-0.5 text-[10px] font-bold text-amber-200">
                          Congé ({g.leave.daysRemaining}j)
                        </span>
                      )}
                    </div>
                  </div>

                  {/* Contraception */}
                  <div className="flex flex-wrap items-center gap-2 pt-1">
                    <Shield className="h-3.5 w-3.5 text-emerald-400" />
                    <span className="text-slate-300 font-semibold">Contraception :</span>
                    <select
                      value={g.health.contraception}
                      onChange={(e) =>
                        handleSetContraception(g.id, e.target.value as ContraceptionMethod)
                      }
                      className="rounded-lg border border-white/15 bg-slate-950 px-2.5 py-1 text-white"
                    >
                      {(Object.keys(CONTRACEPTION_INFO) as ContraceptionMethod[]).map((m) => (
                        <option key={m} value={m}>
                          {CONTRACEPTION_INFO[m].label}
                          {CONTRACEPTION_INFO[m].dailyCost > 0
                            ? ` (${CONTRACEPTION_INFO[m].dailyCost}$/j)`
                            : CONTRACEPTION_INFO[m].setupCost > 0
                              ? ` (pose ${CONTRACEPTION_INFO[m].setupCost}$)`
                              : ''}
                        </option>
                      ))}
                    </select>
                  </div>
                </div>
              </div>

              {/* Tests médicaux */}
              <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl bg-slate-950/70 p-2.5">
                <div className="text-[11px] text-slate-400">
                  Dernier dépistage :{' '}
                  <strong className="text-slate-200">
                    {g.health.lastScreeningDay ? `Jour ${g.health.lastScreeningDay}` : 'Jamais'}
                  </strong>
                  {hasHiddenRisk && ' · Examen recommandé'}
                </div>
                <div className="flex gap-2">
                  <button
                    disabled={state.money < 50}
                    onClick={() => handleSinglePregnancyTest(g.id)}
                    className="rounded-lg border border-pink-400/40 bg-pink-500/15 px-2.5 py-1 font-bold text-pink-200 hover:bg-pink-500/25 disabled:opacity-40"
                  >
                    Test grossesse (50$)
                  </button>
                  <button
                    disabled={state.money < 80}
                    onClick={() => handleSingleStiTest(g.id)}
                    className="rounded-lg border border-emerald-400/40 bg-emerald-500/15 px-2.5 py-1 font-bold text-emerald-200 hover:bg-emerald-500/25 disabled:opacity-40"
                  >
                    Test MST (80$)
                  </button>
                </div>
              </div>

              {/* MST détectées */}
              {detectedStis.length > 0 && (
                <div className="space-y-1.5 rounded-xl border border-red-500/30 bg-red-500/10 p-2.5">
                  {detectedStis.map((sti) => (
                    <div key={sti.id} className="flex flex-wrap items-center justify-between gap-2">
                      <div>
                        <strong className="text-red-200">{sti.name}</strong>
                        <span className="ml-2 text-[11px] text-red-300">
                          {sti.treatmentDaysLeft > 0
                            ? `Sous traitement (${sti.treatmentDaysLeft}j restants)`
                            : 'Non traitée (risque plainte client !)'}
                        </span>
                      </div>
                      {sti.treatmentDaysLeft === 0 && (
                        <div className="flex gap-1.5">
                          <button
                            disabled={state.money < sti.treatmentCost}
                            onClick={() => handleTreatSti(g.id, sti.id, false)}
                            className="rounded bg-white/15 px-2 py-1 font-bold text-white hover:bg-white/25 disabled:opacity-40"
                          >
                            Soigner ({sti.treatmentCost}$)
                          </button>
                          <button
                            disabled={state.money < sti.treatmentCost}
                            onClick={() => handleTreatSti(g.id, sti.id, true)}
                            className="rounded bg-amber-400 px-2 py-1 font-bold text-slate-950 hover:bg-amber-300 disabled:opacity-40"
                          >
                            Soigner + Quarantaine
                          </button>
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              )}

              {/* Congés */}
              <div className="flex flex-wrap items-center justify-between gap-2 border-t border-white/10 pt-2.5">
                {g.leave.onLeave ? (
                  <div className="flex w-full items-center justify-between">
                    <span className="text-amber-300 font-semibold">
                      {g.leave.reason ? LEAVE_REASON_LABELS[g.leave.reason] : 'En congé'} ·{' '}
                      {g.leave.daysRemaining} jour(s) restant(s)
                    </span>
                    <button
                      onClick={() => handleEndLeave(g.id)}
                      className="rounded-lg bg-emerald-500 px-3 py-1 font-bold text-slate-950"
                    >
                      Rappeler maintenant
                    </button>
                  </div>
                ) : (
                  <div className="flex w-full flex-wrap items-center justify-between gap-2">
                    <span className="text-slate-400 flex items-center gap-1">
                      <CheckCircle2 className="h-3.5 w-3.5 text-emerald-400" />
                      Disponible pour travailler
                    </span>
                    <div className="flex gap-1.5">
                      <button
                        onClick={() => handleSetLeave(g.id, 'rest', 2)}
                        className="rounded-lg border border-sky-400/40 bg-sky-500/15 px-2.5 py-1 font-bold text-sky-200 hover:bg-sky-500/25"
                      >
                        Repos (2j)
                      </button>
                      <button
                        onClick={() => handleSetLeave(g.id, 'disciplinary', 2)}
                        className="rounded-lg border border-white/15 bg-white/5 px-2.5 py-1 font-semibold text-slate-300 hover:bg-white/10"
                      >
                        Mise à pied (2j)
                      </button>
                    </div>
                  </div>
                )}
              </div>

              {/* Bébés / Lignée */}
              {g.health.babies.length > 0 && (
                <div className="rounded-xl bg-slate-950/70 p-2 text-[11px] text-slate-300">
                  <strong className="text-purple-300">Enfants ({g.health.babies.length}) :</strong>{' '}
                  {g.health.babies
                    .map((b) =>
                      b.careOption === 'club_nursery'
                        ? `J${b.birthDay} (Nurserie Club, ${b.dailyCost}$/j)`
                        : b.careOption === 'academy_mothers'
                          ? `J${b.birthDay} (Chez ${b.guardianName}, ${b.dailyCost}$/j)`
                          : `J${b.birthDay} (Placement VIP)`,
                    )
                    .join(' · ')}
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
};
