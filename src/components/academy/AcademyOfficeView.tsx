import React, { useState } from 'react';
import {
  Building2,
  CheckCircle2,
  GraduationCap,
  Lock,
  Phone,
  ShieldAlert,
  Sparkles,
  Users,
  Wrench,
} from 'lucide-react';
import { ACADEMY_RULES, ACADEMY_SPONSORS, ACADEMY_UPGRADES } from '../../data/academyCatalog';
import {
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
  onSelectStudentForExam: (girlId: string) => void;
  onOpenChat?: (girlId: string) => void;
}

type OfficeTab = 'students' | 'rules' | 'upgrades' | 'pta';

export const AcademyOfficeView: React.FC<Props> = ({
  state,
  onUpdateState,
  onNavigate,
  onSelectStudentForExam,
  onOpenChat,
}) => {
  const [tab, setTab] = useState<OfficeTab>('students');

  const students = state.girls.filter((g) => g.stage === 'academy');
  const mothers = state.girls.filter((g) => g.stage === 'mother');
  const alumniAndClub = state.girls.filter(
    (g) => g.stage === 'alumni' || (g.stage === 'club' && g.origin === 'corrupted_school'),
  );
  const alumniCount = state.stats.totalGraduates;

  const handlePassRule = (ruleId: string) => {
    const rule = ACADEMY_RULES.find((r) => r.id === ruleId);
    if (!rule || state.activeAcademyRuleIds.includes(rule.id)) return;
    if (state.money < rule.cost) return;

    onUpdateState((prev) => {
      const girls = prev.girls.map((g) => {
        if (g.stage !== 'academy') return g;
        const nextAcademy = {
          ...g.academy,
          corruption: Math.min(100, g.academy.corruption + rule.corruptionDelta),
          naturism: Math.min(100, g.academy.naturism + rule.naturismDelta),
        };
        const synced = computeClubStatsFromAcademy(nextAcademy, g.physical, g.club);
        if (rule.unlocksConsent) {
          synced.consents[rule.unlocksConsent] = true;
        }
        return { ...g, academy: nextAcademy, club: synced.club, consents: synced.consents };
      });
      const base: UnifiedGameState = {
        ...prev,
        money: prev.money - rule.cost,
        ptaSuspicion: Math.min(100, prev.ptaSuspicion + rule.ptaSuspicionDelta),
        activeAcademyRuleIds: [...prev.activeAcademyRuleIds, rule.id],
        girls,
        notifications: [
          {
            id: `rule-${Date.now()}`,
            time: `J${prev.day}`,
            type: 'synergy' as const,
            message: `Règle adoptée : « ${rule.name} ». Les élèves et leurs futures compétences Club progressent !`,
          },
          ...prev.notifications,
        ].slice(0, 40),
      };
      return updateMissions(base, 'pass_rule', 1);
    });
  };

  const handleBuyUpgrade = (upgId: string) => {
    const upg = ACADEMY_UPGRADES.find((u) => u.id === upgId);
    if (!upg || state.unlockedAcademyUpgradeIds.includes(upg.id)) return;
    if (state.money < upg.cost || alumniCount < upg.requiredAlumni) return;

    onUpdateState((prev) => {
      const girls = prev.girls.map((g) => {
        if (g.stage !== 'academy') return g;
        if (upg.id === 'upg_music_dance') {
          const nextClub = { ...g.club, dancing: Math.min(100, g.club.dancing + 15) };
          return { ...g, club: nextClub };
        }
        if (upg.id === 'upg_shoot_studio') {
          const nextAcademy = {
            ...g.academy,
            shootProficiency: Math.min(100, g.academy.shootProficiency + 12),
            fame: Math.min(100, g.academy.fame + 10),
          };
          const synced = computeClubStatsFromAcademy(nextAcademy, g.physical, g.club);
          return { ...g, academy: nextAcademy, club: synced.club, consents: synced.consents };
        }
        return g;
      });
      return {
        ...prev,
        money: prev.money - upg.cost,
        academyPrestige: prev.academyPrestige + upg.prestigeBonus,
        unlockedAcademyUpgradeIds: [...prev.unlockedAcademyUpgradeIds, upg.id],
        girls,
      };
    });
  };

  const handleSignSponsor = (spId: string) => {
    const sp = ACADEMY_SPONSORS.find((s) => s.id === spId);
    if (!sp || state.activeSponsorIds.includes(sp.id)) return;
    onUpdateState((prev) => ({
      ...prev,
      activeSponsorIds: [...prev.activeSponsorIds, sp.id],
      reputation: prev.reputation + sp.clubRepBonus,
      notifications: [
          {
            id: `sp-${Date.now()}`,
            time: `J${prev.day}`,
            type: 'synergy' as const,
            message: `Sponsor signé : ${sp.name} (+${sp.weeklyPayout}$/semaine à l'Académie et +${sp.clubRepBonus} Réputation au Club) !`,
          },
        ...prev.notifications,
      ].slice(0, 40),
    }));
  };

  const handleCalmPTA = (method: 'money' | 'influence' | 'club_shield') => {
    if (method === 'money' && state.money >= 500) {
      onUpdateState((prev) => ({
        ...prev,
        money: prev.money - 500,
        ptaSuspicion: Math.max(0, prev.ptaSuspicion - 20),
      }));
    } else if (method === 'influence' && state.influence >= 4) {
      onUpdateState((prev) => ({
        ...prev,
        influence: prev.influence - 4,
        ptaSuspicion: Math.max(0, prev.ptaSuspicion - 25),
      }));
    } else if (method === 'club_shield' && state.connection >= 3) {
      onUpdateState((prev) => ({
        ...prev,
        connection: prev.connection - 3,
        ptaSuspicion: Math.max(0, prev.ptaSuspicion - 35),
      }));
    }
  };

  const handleRecruitMotherToClub = (motherId: string) => {
    const mother = state.girls.find((g) => g.id === motherId);
    if (!mother) return;
    if (state.money < mother.moneyCost || state.reputation < mother.reputationCost) return;
    onUpdateState((prev) => ({
      ...prev,
      money: prev.money - mother.moneyCost,
      reputation: prev.reputation - mother.reputationCost,
      girls: prev.girls.map((g) => (g.id === motherId ? { ...g, stage: 'club' } : g)),
      notifications: [
          {
            id: `mom-${Date.now()}`,
            time: `J${prev.day}`,
            type: 'synergy' as const,
            message: `${mother.fullName} (ex-membre PTA) rejoint le carré VIP du Venus's Club !`,
          },
        ...prev.notifications,
      ].slice(0, 40),
    }));
  };

  return (
    <div className="mx-auto max-w-[1600px] space-y-5 p-4">
      {/* Banner Bureau du Directeur */}
      <div className="relative overflow-hidden rounded-2xl border border-white/10 bg-slate-900">
        <div
          className="h-36 w-full bg-cover bg-center opacity-45"
          style={{ backgroundImage: "url('/assets/academy/bg/office.webp')" }}
        />
        <div className="absolute inset-0 bg-gradient-to-r from-slate-950 via-slate-950/80 to-transparent" />
        <div className="absolute inset-0 flex flex-wrap items-center justify-between gap-4 px-6">
          <div>
            <div className="text-xs font-bold uppercase tracking-widest text-sky-400">
              PC du Directeur · {state.academyName}
            </div>
            <h2 className="text-2xl font-extrabold text-white">
              Administration, Règles & Passerelle Diplômes
            </h2>
            <p className="mt-1 text-xs text-slate-300">
              {students.length} élève(s) inscrite(s) · {alumniCount} diplômée(s) transférée(s) ·
              Suspicion PTA : {state.ptaSuspicion}%
            </p>
          </div>

          <div className="flex flex-wrap gap-2">
            <button
              onClick={() => onNavigate('academy_exam')}
              className="rounded-xl bg-rose-500 px-4 py-2 text-xs font-bold text-white hover:bg-rose-400"
            >
              Ouvrir la Salle d’Examen
            </button>
            <button
              onClick={() => onNavigate('academy_graduation')}
              className="rounded-xl bg-amber-400 px-4 py-2 text-xs font-bold text-slate-950 hover:bg-amber-300"
            >
              Cérémonie des Diplômes
            </button>
          </div>
        </div>
      </div>

      {/* Onglets PC */}
      <div className="flex flex-wrap gap-2">
        {[
          { id: 'students', label: `Élèves (${students.length})`, icon: Users },
          { id: 'rules', label: 'Règles de l’Académie', icon: GraduationCap },
          { id: 'upgrades', label: 'Travaux & Sponsors', icon: Wrench },
          { id: 'pta', label: `Téléphone PTA & Mères (${mothers.length})`, icon: Phone },
        ].map((t) => {
          const Icon = t.icon;
          const active = tab === t.id;
          return (
            <button
              key={t.id}
              onClick={() => setTab(t.id as OfficeTab)}
              className={`flex items-center gap-2 rounded-xl px-4 py-2 text-xs font-bold transition ${
                active
                  ? 'bg-sky-500 text-slate-950'
                  : 'border border-white/10 bg-slate-900 text-slate-300 hover:bg-slate-800'
              }`}
            >
              <Icon className="h-4 w-4" />
              {t.label}
            </button>
          );
        })}
      </div>

      {/* Onglet Élèves */}
      {tab === 'students' && (
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-3">
          {students.map((g) => {
            const grad = isEligibleForGraduation(g);
            return (
              <div
                key={g.id}
                className="flex flex-col justify-between rounded-2xl border border-white/10 bg-slate-900/90 p-4"
              >
                <div className="flex gap-3.5">
                  <img
                    src={getPortraitForOpenness(g, 'academy')}
                    alt={g.fullName}
                    className="h-36 w-24 shrink-0 rounded-xl border border-white/10 object-cover object-top bg-slate-950"
                  />
                  <div className="flex-1 space-y-1.5">
                    <div className="flex items-start justify-between gap-2">
                      <div>
                        <h3 className="font-bold text-white">{g.fullName}</h3>
                        <div className="text-[11px] text-slate-400">
                          {g.physical.age} ans · {g.physical.hairColor} · {g.physical.bustType}
                        </div>
                      </div>
                      {grad.eligible ? (
                        <span className="rounded-full bg-amber-500/20 px-2 py-0.5 text-[10px] font-bold text-amber-300">
                          Diplômable
                        </span>
                      ) : (
                        <span className="rounded-full bg-sky-500/15 px-2 py-0.5 text-[10px] text-sky-300">
                          En formation
                        </span>
                      )}
                    </div>

                    <div className="grid grid-cols-2 gap-1 text-[11px]">
                      <div className="rounded bg-white/5 px-2 py-0.5">Notes: {g.academy.grades}%</div>
                      <div className="rounded bg-white/5 px-2 py-0.5 text-rose-300">
                        Corrup: {g.academy.corruption}%
                      </div>
                      <div className="rounded bg-white/5 px-2 py-0.5 text-amber-300">
                        Naturisme: {g.academy.naturism}%
                      </div>
                      <div className="rounded bg-white/5 px-2 py-0.5 text-sky-300">
                        Affection: {g.academy.affection}%
                      </div>
                    </div>

                    <div className="rounded-lg border border-fuchsia-500/25 bg-fuchsia-500/10 px-2.5 py-1.5 text-[11px] text-fuchsia-200">
                      Projection Club → <strong>Ouv. {g.club.openness}%</strong> · Danse{' '}
                      {g.club.dancing} · Pose {g.club.posing} · Oral {g.club.oral}
                    </div>
                  </div>
                </div>

                <div className="mt-3 flex items-center justify-between gap-2 border-t border-white/10 pt-3">
                  <div className="text-[11px] text-slate-400">
                    {grad.eligible ? 'Prête pour la Cérémonie !' : `Manque : ${grad.reasons.join(' · ')}`}
                  </div>
                  <div className="flex gap-1.5">
                    {onOpenChat && (
                      <button
                        onClick={() => onOpenChat(g.id)}
                        className="shrink-0 rounded-lg border border-purple-400/40 bg-purple-500/15 px-2.5 py-1.5 text-xs font-bold text-purple-200 hover:bg-purple-500/25"
                      >
                        Parler
                      </button>
                    )}
                    <button
                      onClick={() => onSelectStudentForExam(g.id)}
                      className="shrink-0 rounded-lg bg-rose-500 px-3 py-1.5 text-xs font-bold text-white hover:bg-rose-400"
                    >
                      Examiner
                    </button>
                  </div>
                </div>
              </div>
            );
          })}

          {alumniAndClub.length > 0 && (
            <div className="rounded-2xl border border-emerald-500/25 bg-emerald-500/5 p-4">
              <h3 className="text-sm font-bold text-emerald-300 flex items-center gap-2">
                <Sparkles className="h-4 w-4" />
                Anciennes Élèves (Passerelle Club)
              </h3>
              <div className="mt-3 space-y-2">
                {alumniAndClub.map((g) => (
                  <div
                    key={g.id}
                    className="flex items-center justify-between rounded-lg bg-slate-950/60 px-3 py-2 text-xs"
                  >
                    <span className="font-semibold text-white">{g.fullName}</span>
                    <span className="text-emerald-300">
                      {g.stage === 'alumni' ? 'En attente de recrutement Club' : 'Active au Venus’s Club'}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* Onglet Règles */}
      {tab === 'rules' && (
        <div className="grid grid-cols-1 gap-3 md:grid-cols-2">
          {ACADEMY_RULES.map((rule) => {
            const active = state.activeAcademyRuleIds.includes(rule.id);
            const depsMet = rule.dependencies.every((d) => state.activeAcademyRuleIds.includes(d));
            const prestigeMet = state.academyPrestige >= rule.requiredPrestige;
            const canBuy = !active && depsMet && prestigeMet && state.money >= rule.cost;

            return (
              <div
                key={rule.id}
                className={`rounded-2xl border p-4 ${
                  active
                    ? 'border-emerald-500/40 bg-emerald-500/10'
                    : 'border-white/10 bg-slate-900/90'
                }`}
              >
                <div className="flex items-start justify-between gap-3">
                  <div>
                    <div className="text-sm font-bold text-white">{rule.name}</div>
                    <p className="mt-1 text-xs text-slate-300">{rule.description}</p>
                    <div className="mt-2 flex flex-wrap gap-2 text-[11px] text-slate-400">
                      <span>Coût : {rule.cost} $</span>
                      <span>Prestige req : {rule.requiredPrestige}</span>
                      <span className="text-amber-300">+{rule.ptaSuspicionDelta}% PTA</span>
                      {rule.unlocksConsent && (
                        <span className="text-fuchsia-300">Débloque acte Club</span>
                      )}
                    </div>
                  </div>
                  {active ? (
                    <span className="flex items-center gap-1 rounded-lg bg-emerald-500/20 px-2.5 py-1 text-xs font-bold text-emerald-300">
                      <CheckCircle2 className="h-3.5 w-3.5" />
                      Active
                    </span>
                  ) : (
                    <button
                      disabled={!canBuy}
                      onClick={() => handlePassRule(rule.id)}
                      className={`shrink-0 rounded-lg px-3 py-1.5 text-xs font-bold ${
                        canBuy
                          ? 'bg-sky-500 text-slate-950 hover:bg-sky-400'
                          : 'cursor-not-allowed bg-white/5 text-slate-500'
                      }`}
                    >
                      {depsMet && prestigeMet ? `Adopter (${rule.cost}$)` : 'Verrouillée'}
                    </button>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      )}

      {/* Onglet Travaux & Sponsors */}
      {tab === 'upgrades' && (
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          <div className="space-y-3">
            <h3 className="text-sm font-bold uppercase tracking-wider text-sky-300">
              Améliorations de l’Académie
            </h3>
            {ACADEMY_UPGRADES.map((u) => {
              const owned = state.unlockedAcademyUpgradeIds.includes(u.id);
              const alumniOk = alumniCount >= u.requiredAlumni;
              const canBuy = !owned && alumniOk && state.money >= u.cost;
              return (
                <div key={u.id} className="rounded-xl border border-white/10 bg-slate-900/90 p-3.5">
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <div className="font-bold text-white text-sm">{u.name}</div>
                      <p className="text-xs text-slate-400 mt-0.5">{u.description}</p>
                      <div className="mt-1.5 text-[11px] text-emerald-300">{u.effectLabel}</div>
                    </div>
                    {owned ? (
                      <span className="text-xs font-bold text-emerald-400">Installé</span>
                    ) : (
                      <button
                        disabled={!canBuy}
                        onClick={() => handleBuyUpgrade(u.id)}
                        className={`rounded-lg px-3 py-1.5 text-xs font-bold ${
                          canBuy ? 'bg-sky-500 text-slate-950' : 'bg-white/5 text-slate-500'
                        }`}
                      >
                        {alumniOk ? `${u.cost} $` : `Req ${u.requiredAlumni} diplômée`}
                      </button>
                    )}
                  </div>
                </div>
              );
            })}
          </div>

          <div className="space-y-3">
            <h3 className="text-sm font-bold uppercase tracking-wider text-amber-300">
              Sponsors Communs (Financent l’École + Réputation Club)
            </h3>
            {ACADEMY_SPONSORS.map((sp) => {
              const signed = state.activeSponsorIds.includes(sp.id);
              const ok = state.academyPrestige >= sp.requiredPrestige;
              return (
                <div
                  key={sp.id}
                  className="flex items-center justify-between gap-3 rounded-xl border border-white/10 bg-slate-900/90 p-3.5"
                >
                  <div className="flex items-center gap-3">
                    <img src={sp.icon} alt="" className="h-11 w-11 rounded-lg object-contain" />
                    <div>
                      <div className="text-sm font-bold text-white">{sp.name}</div>
                      <p className="text-xs text-slate-400">{sp.description}</p>
                      <div className="text-[11px] text-amber-300 mt-1">
                        +{sp.weeklyPayout} $/semaine · +{sp.clubRepBonus} Rep Club · Prestige req {sp.requiredPrestige}
                      </div>
                    </div>
                  </div>
                  {signed ? (
                    <span className="text-xs font-bold text-emerald-400">Signé</span>
                  ) : (
                    <button
                      disabled={!ok}
                      onClick={() => handleSignSponsor(sp.id)}
                      className={`shrink-0 rounded-lg px-3 py-1.5 text-xs font-bold ${
                        ok ? 'bg-amber-400 text-slate-950' : 'bg-white/5 text-slate-500'
                      }`}
                    >
                      {ok ? 'Signer' : <Lock className="h-3.5 w-3.5" />}
                    </button>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* Onglet PTA & Mères */}
      {tab === 'pta' && (
        <div className="grid grid-cols-1 gap-5 lg:grid-cols-12">
          <div className="lg:col-span-5 rounded-2xl border border-white/10 bg-slate-900/90 p-4 space-y-4">
            <div className="flex items-center gap-2 text-amber-300 font-bold">
              <ShieldAlert className="h-5 w-5" />
              Gestion du Risque PTA ({state.ptaSuspicion}%)
            </div>
            <p className="text-xs text-slate-300">
              Plus les règles de l’académie deviennent osées, plus le conseil des parents (PTA)
              s’inquiète. Utilise l’Influence ou directement les{' '}
              <strong className="text-rose-300">Connexions du Venus’s Club</strong> pour étouffer les
              plaintes !
            </p>
            <div className="space-y-2">
              <button
                disabled={state.money < 500}
                onClick={() => handleCalmPTA('money')}
                className="w-full rounded-xl border border-white/10 bg-white/5 px-4 py-2.5 text-left text-xs font-semibold text-white hover:bg-white/10 disabled:opacity-40"
              >
                Don exceptionnel au PTA (500 $) → -20% suspicion
              </button>
              <button
                disabled={state.influence < 4}
                onClick={() => handleCalmPTA('influence')}
                className="w-full rounded-xl border border-amber-500/30 bg-amber-500/10 px-4 py-2.5 text-left text-xs font-semibold text-amber-200 hover:bg-amber-500/20 disabled:opacity-40"
              >
                User de votre Influence (4 Inf) → -25% suspicion
              </button>
              <button
                disabled={state.connection < 3}
                onClick={() => handleCalmPTA('club_shield')}
                className="w-full rounded-xl border border-rose-500/30 bg-rose-500/15 px-4 py-2.5 text-left text-xs font-semibold text-rose-200 hover:bg-rose-500/25 disabled:opacity-40"
              >
                Faire jouer le réseau Police/Mafia du Club (3 Con) → -35% suspicion
              </button>
            </div>
          </div>

          <div className="lg:col-span-7 grid grid-cols-1 gap-3 sm:grid-cols-2">
            {mothers.map((m) => (
              <div key={m.id} className="flex gap-3 rounded-2xl border border-white/10 bg-slate-900/90 p-3.5">
                <img
                  src={getPortraitForOpenness(m, 'academy')}
                  alt={m.fullName}
                  className="h-28 w-20 rounded-xl object-cover object-top"
                />
                <div className="flex-1 space-y-1.5">
                  <div className="font-bold text-white text-sm">{m.fullName}</div>
                  <div className="text-[11px] text-slate-400">{m.bio}</div>
                  <div className="text-[11px] text-fuchsia-300">
                    Ouverture Club: {m.club.openness}% · Coût VIP: {m.moneyCost}$ / Rep {m.reputationCost}
                  </div>
                  <button
                    disabled={state.money < m.moneyCost || state.reputation < m.reputationCost}
                    onClick={() => handleRecruitMotherToClub(m.id)}
                    className="flex items-center gap-1 rounded-lg bg-rose-500 px-3 py-1.5 text-xs font-bold text-white hover:bg-rose-400 disabled:opacity-40"
                  >
                    <Building2 className="h-3.5 w-3.5" />
                    Inviter au Venus’s Club
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};
