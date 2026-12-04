import React, { useState } from 'react';
import {
  Award,
  Building2,
  CheckCircle2,
  GraduationCap,
  Lock,
  MessageCircle,
  ShieldAlert,
  Sparkles,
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

  const pcApps = [
    {
      id: 'students' as OfficeTab,
      label: `Dossiers Élèves (${students.length})`,
      iconImg: '/assets/academy/icons/pc_student.webp',
    },
    {
      id: 'rules' as OfficeTab,
      label: 'Règlement Intérieur',
      iconImg: '/assets/academy/icons/pc_management_menu.webp',
    },
    {
      id: 'upgrades' as OfficeTab,
      label: 'Travaux & Sponsors',
      iconImg: '/assets/academy/icons/pc_sponsors.webp',
    },
    {
      id: 'pta' as OfficeTab,
      label: `PTA & Mères (${state.ptaSuspicion}%)`,
      iconImg: '/assets/academy/icons/pc_player_stats.webp',
    },
  ];

  return (
    <div className="relative min-h-[calc(100vh-49px)] w-full overflow-hidden bg-black">
      {/* Vrai décor plein écran du bureau */}
      <div
        className="fixed inset-0 top-12 bg-cover bg-center"
        style={{ backgroundImage: "url('/assets/academy/bg/office.webp')" }}
      />
      <div className="fixed inset-0 top-12 bg-gradient-to-b from-black/55 via-black/45 to-black/85" />

      <div className="relative z-10 mx-auto max-w-[1600px] space-y-5 p-4 md:p-6">
        {/* Barre haute Bureau du Directeur + Dock PC */}
        <div className="game-glass flex flex-wrap items-center justify-between gap-4 rounded-2xl px-5 py-3.5">
          <div>
            <div className="text-[11px] font-bold uppercase tracking-[0.2em] text-sky-300">
              Bureau du Proviseur · {state.academyName}
            </div>
            <h2 className="text-xl font-black text-white game-text-shadow">
              PC de Direction & Dossiers Scolaires
            </h2>
          </div>

          {/* Dock des applications du PC avec les vraies icônes */}
          <div className="flex flex-wrap items-center gap-2">
            {pcApps.map((app) => {
              const active = tab === app.id;
              return (
                <button
                  key={app.id}
                  onClick={() => setTab(app.id)}
                  className={`flex items-center gap-2 rounded-xl border px-3 py-1.5 text-xs font-bold transition ${
                    active
                      ? 'border-sky-400 bg-sky-500/30 text-white shadow-lg shadow-sky-500/20'
                      : 'border-white/15 bg-black/50 text-slate-300 hover:bg-white/10 hover:text-white'
                  }`}
                >
                  <img src={app.iconImg} alt="" className="h-7 w-7 rounded object-contain" />
                  <span>{app.label}</span>
                </button>
              );
            })}

            <button
              onClick={() => onNavigate('academy_exam')}
              className="flex items-center gap-1.5 rounded-xl bg-rose-600 px-3.5 py-2 text-xs font-black text-white shadow-lg hover:bg-rose-500"
            >
              <GraduationCap className="h-4 w-4" />
              Salle d’Examen
            </button>
            <button
              onClick={() => onNavigate('academy_graduation')}
              className="flex items-center gap-1.5 rounded-xl bg-amber-400 px-3.5 py-2 text-xs font-black text-slate-950 shadow-lg hover:bg-amber-300"
            >
              <Award className="h-4 w-4" />
              Diplômes
            </button>
          </div>
        </div>

        {/* Onglet Élèves : Cartes visuelles avec grands portraits */}
        {tab === 'students' && (
          <div className="space-y-4">
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
              {students.map((g) => {
                const grad = isEligibleForGraduation(g);
                return (
                  <div
                    key={g.id}
                    className="group relative flex flex-col justify-between overflow-hidden rounded-2xl border border-white/15 bg-black/75 backdrop-blur-md transition hover:border-sky-400/60"
                  >
                    {/* Grand portrait haut */}
                    <div className="relative h-64 w-full overflow-hidden bg-gradient-to-b from-slate-800/40 to-black">
                      <img
                        src={getPortraitForOpenness(g, 'academy')}
                        alt={g.fullName}
                        className="h-full w-full object-cover object-top transition duration-300 group-hover:scale-105"
                      />
                      <div className="absolute inset-0 bg-gradient-to-t from-black via-black/20 to-transparent" />
                      <div className="absolute right-2.5 top-2.5">
                        {grad.eligible ? (
                          <span className="rounded-full bg-amber-400 px-2.5 py-0.5 text-[10px] font-black text-slate-950 shadow">
                            Prête pour Diplôme ★
                          </span>
                        ) : (
                          <span className="rounded-full bg-black/75 px-2.5 py-0.5 text-[10px] font-bold text-sky-200 border border-white/15">
                            Élève
                          </span>
                        )}
                      </div>
                      <div className="absolute bottom-2.5 left-3 right-3">
                        <div className="text-base font-black text-white game-text-shadow">
                          {g.fullName}
                        </div>
                        <div className="text-[11px] text-slate-300">
                          {g.physical.age} ans · Notes {g.academy.grades}% · Corrup {g.academy.corruption}% · Nat {g.academy.naturism}%
                        </div>
                      </div>
                    </div>

                    <div className="space-y-2.5 p-3.5 text-xs">
                      <div className="flex items-center justify-between rounded-lg bg-fuchsia-500/15 px-2.5 py-1.5 text-[11px] text-fuchsia-200">
                        <span>Futur Club : Ouv. {g.club.openness}%</span>
                        <span>Danse {g.club.dancing} · Pose {g.club.posing}</span>
                      </div>

                      <div className="text-[11px] text-slate-400 truncate">
                        {grad.eligible ? 'Éligible pour la Cérémonie !' : `Manque : ${grad.reasons.join(' · ')}`}
                      </div>

                      <div className="flex gap-2">
                        {onOpenChat && (
                          <button
                            onClick={() => onOpenChat(g.id)}
                            className="flex items-center justify-center gap-1 rounded-xl border border-purple-400/40 bg-purple-500/20 px-3 py-2 text-xs font-bold text-purple-200 hover:bg-purple-500/35"
                          >
                            <MessageCircle className="h-3.5 w-3.5" /> Parler
                          </button>
                        )}
                        <button
                          onClick={() => onSelectStudentForExam(g.id)}
                          className="flex-1 rounded-xl bg-rose-600 py-2 text-xs font-black text-white hover:bg-rose-500"
                        >
                          Examiner en classe
                        </button>
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>

            {alumniAndClub.length > 0 && (
              <div className="game-glass rounded-2xl p-4">
                <h3 className="text-xs font-bold uppercase tracking-wider text-emerald-300 flex items-center gap-2">
                  <Sparkles className="h-4 w-4" />
                  Anciennes Élèves passées au Venus’s Club ({alumniAndClub.length})
                </h3>
                <div className="mt-2.5 flex flex-wrap gap-2">
                  {alumniAndClub.map((g) => (
                    <div
                      key={g.id}
                      className="flex items-center gap-2 rounded-xl border border-emerald-400/25 bg-black/50 px-3 py-1.5 text-xs"
                    >
                      <span className="font-bold text-white">{g.fullName}</span>
                      <span className="text-emerald-300">
                        {g.stage === 'alumni' ? 'Diplômée' : 'Au Club'}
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
                  className={`game-glass rounded-2xl p-4 ${
                    active ? 'border-emerald-400/50' : ''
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
                        <CheckCircle2 className="h-3.5 w-3.5" /> Active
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
              <h3 className="text-xs font-bold uppercase tracking-wider text-sky-300">
                Améliorations de l’Académie
              </h3>
              {ACADEMY_UPGRADES.map((u) => {
                const owned = state.unlockedAcademyUpgradeIds.includes(u.id);
                const alumniOk = alumniCount >= u.requiredAlumni;
                const canBuy = !owned && alumniOk && state.money >= u.cost;
                return (
                  <div key={u.id} className="game-glass rounded-xl p-3.5">
                    <div className="flex items-start justify-between gap-2">
                      <div>
                        <div className="font-bold text-white text-sm">{u.name}</div>
                        <p className="text-xs text-slate-300 mt-0.5">{u.description}</p>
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
              <h3 className="text-xs font-bold uppercase tracking-wider text-amber-300">
                Sponsors Communs (École + Club)
              </h3>
              {ACADEMY_SPONSORS.map((sp) => {
                const signed = state.activeSponsorIds.includes(sp.id);
                const ok = state.academyPrestige >= sp.requiredPrestige;
                return (
                  <div
                    key={sp.id}
                    className="game-glass flex items-center justify-between gap-3 rounded-xl p-3.5"
                  >
                    <div className="flex items-center gap-3">
                      <img src={sp.icon} alt="" className="h-11 w-11 rounded-lg object-contain" />
                      <div>
                        <div className="text-sm font-bold text-white">{sp.name}</div>
                        <p className="text-xs text-slate-300">{sp.description}</p>
                        <div className="text-[11px] text-amber-300 mt-1">
                          +{sp.weeklyPayout} $/sem · +{sp.clubRepBonus} Rep Club · Prestige {sp.requiredPrestige}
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
            <div className="game-glass lg:col-span-5 rounded-2xl p-5 space-y-4">
              <div className="flex items-center gap-2 text-amber-300 font-bold">
                <ShieldAlert className="h-5 w-5" />
                Gestion du Risque PTA ({state.ptaSuspicion}%)
              </div>
              <p className="text-xs text-slate-200">
                Calme le conseil des parents grâce aux fonds de l’école, ton Influence ou le réseau
                du Venus’s Club.
              </p>
              <div className="space-y-2">
                <button
                  disabled={state.money < 500}
                  onClick={() => handleCalmPTA('money')}
                  className="w-full rounded-xl border border-white/15 bg-black/50 px-4 py-2.5 text-left text-xs font-semibold text-white hover:bg-white/10 disabled:opacity-40"
                >
                  Don au PTA (500 $) → -20% suspicion
                </button>
                <button
                  disabled={state.influence < 4}
                  onClick={() => handleCalmPTA('influence')}
                  className="w-full rounded-xl border border-amber-500/30 bg-amber-500/15 px-4 py-2.5 text-left text-xs font-semibold text-amber-200 hover:bg-amber-500/25 disabled:opacity-40"
                >
                  Influence politique (4 Inf) → -25% suspicion
                </button>
                <button
                  disabled={state.connection < 3}
                  onClick={() => handleCalmPTA('club_shield')}
                  className="w-full rounded-xl border border-rose-500/30 bg-rose-500/15 px-4 py-2.5 text-left text-xs font-semibold text-rose-200 hover:bg-rose-500/25 disabled:opacity-40"
                >
                  Réseau Police/Mafia du Club (3 Con) → -35% suspicion
                </button>
              </div>
            </div>

            <div className="lg:col-span-7 grid grid-cols-1 gap-3 sm:grid-cols-2">
              {mothers.map((m) => (
                <div key={m.id} className="game-glass flex gap-3 rounded-2xl p-3.5">
                  <img
                    src={getPortraitForOpenness(m, 'academy')}
                    alt={m.fullName}
                    className="h-32 w-24 rounded-xl object-cover object-top"
                  />
                  <div className="flex-1 space-y-1.5">
                    <div className="font-bold text-white text-sm">{m.fullName}</div>
                    <div className="text-[11px] text-slate-300 line-clamp-3">{m.bio}</div>
                    <div className="text-[11px] text-fuchsia-300">
                      Ouv. Club {m.club.openness}% · {m.moneyCost}$ / Rep {m.reputationCost}
                    </div>
                    <button
                      disabled={state.money < m.moneyCost || state.reputation < m.reputationCost}
                      onClick={() => handleRecruitMotherToClub(m.id)}
                      className="flex items-center gap-1 rounded-lg bg-rose-600 px-3 py-1.5 text-xs font-bold text-white hover:bg-rose-500 disabled:opacity-40"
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
    </div>
  );
};
