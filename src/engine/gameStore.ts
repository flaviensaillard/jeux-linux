import { INITIAL_MISSIONS, INVESTMENTS } from '../data/clubCatalog';
import { ACADEMY_RULES, ACADEMY_SPONSORS } from '../data/academyCatalog';
import { createInitialGirls } from '../data/girlsDatabase';
import { computeClubStatsFromAcademy, ensureGirlDefaults } from './statBridge';
import { processDailyHealthAndLeave } from './healthSystem';
import { processDailySocialAndLegal } from './socialLegalSystem';
import { processDailyPromises } from './aiDialogueEngine';
import { getPresetMultipliers, maybeGenerateNarrativeEvent } from './narrativeEventsEngine';
import type { DayPhase, GameNotification, UnifiedGameState, UnifiedGirl } from '../types/game';

export const SAVE_STORAGE_KEY = 'corrupted_club_unified_saves_v1';

export function createInitialGameState(): UnifiedGameState {
  return {
    version: '1.1.0',
    academyName: 'Corrupted Academy',
    clubName: "Venus's Club Happy Hour",
    day: 1,
    phase: 'morning',
    money: 2800,
    academyPrestige: 20,
    ptaSuspicion: 8,
    legalRisk: 0,
    reputation: 12,
    influence: 5,
    connection: 3,
    assistantPoints: 35,
    girls: createInitialGirls(),
    activeAcademyRuleIds: [],
    unlockedAcademyUpgradeIds: [],
    activeSponsorIds: [],
    unlockedPolicyIds: ['dance', 'dance_closer', 'dance_topless', 'pose_naked'],
    improvementLevels: {
      new_booths: 0,
      bar: 1,
      security: 1,
      advertisements: 1,
      lounge: 1,
      dressing_room: 1,
      maid: 0,
      secretary: 0,
      broker: 0,
    },
    unlockedCrimeServiceIds: [],
    subscribedCrimeServiceIds: [],
    ownedCostumeIds: [],
    assistantItemLevels: {},
    personalImprovementLevels: {},
    activeInvestmentIds: [],
    missions: INITIAL_MISSIONS.map((m) => ({ ...m })),
    preset: 'balanced',
    pendingBirths: [],
    pendingEvent: null,
    lastNightSummary: null,
    conflicts: [],
    complaints: [],
    lawsuits: [],
    cheatsEnabled: true,
    alpaca: {
      enabled: false,
      baseUrl: 'http://127.0.0.1:11434',
      model: 'llama3.1:8b',
      temperature: 0.8,
      fallbackOffline: true,
    },
    supabase: {
      enabled: false,
      url: '',
      anonKey: '',
      tableName: 'jeux_linux_saves',
      slotName: 'default',
    },
    localPaths: {
      corruptedSchoolDir: '/home/anonym/Téléchargements/CorruptedSchool/game',
      clubLiberteDir: '/home/anonym/Téléchargements/Club-liberté',
      girlpacksDir: './girlpacks',
      enableLocalVideos: false,
    },
    notifications: [
      {
        id: 'welcome-1',
        time: 'Jour 1 · Matin',
        type: 'synergy',
        message:
          "Bienvenue ! Formez vos élèves à Corrupted Academy, recrutez dans la rue, puis faites-les diplômer pour qu'elles rejoignent Venus's Club avec leurs stats synchronisées.",
      },
    ],
    stats: {
      totalClientsServed: 0,
      totalClubEarnings: 0,
      totalGraduates: 0,
      totalStreetRecruits: 0,
      totalExamsRun: 0,
      bestMatch3Score: 0,
      bestDodgingScore: 0,
    },
  };
}

export function migrateGameState(raw: Partial<UnifiedGameState>): UnifiedGameState {
  const base = createInitialGameState();
  return {
    ...base,
    ...raw,
    version: '1.1.0',
    preset: raw.preset ?? 'balanced',
    legalRisk: raw.legalRisk ?? 0,
    pendingBirths: Array.isArray(raw.pendingBirths) ? raw.pendingBirths : [],
    pendingEvent: raw.pendingEvent ?? null,
    lastNightSummary: raw.lastNightSummary ?? null,
    conflicts: Array.isArray(raw.conflicts) ? raw.conflicts : [],
    complaints: Array.isArray(raw.complaints) ? raw.complaints : [],
    lawsuits: Array.isArray(raw.lawsuits) ? raw.lawsuits : [],
    cheatsEnabled: raw.cheatsEnabled ?? true,
    alpaca: { ...base.alpaca, ...(raw.alpaca ?? {}) },
    supabase: { ...base.supabase, ...(raw.supabase ?? {}) },
    localPaths: { ...base.localPaths, ...(raw.localPaths ?? {}) },
    girls: Array.isArray(raw.girls) ? raw.girls.map(ensureGirlDefaults) : base.girls,
  };
}

export function addNotification(
  state: UnifiedGameState,
  type: GameNotification['type'],
  message: string,
): GameNotification[] {
  const phaseLabel =
    state.phase === 'morning'
      ? 'Matin'
      : state.phase === 'afternoon'
        ? 'Après-midi'
        : state.phase === 'evening'
          ? 'Soir'
          : 'Nuit';
  const entry: GameNotification = {
    id: `${Date.now()}-${Math.random().toString(36).slice(2, 7)}`,
    time: `J${state.day} · ${phaseLabel}`,
    type,
    message,
  };
  return [entry, ...state.notifications].slice(0, 40);
}

export function updateMissions(
  state: UnifiedGameState,
  type: 'serve_clients' | 'earn_money' | 'graduate_girl' | 'recruit_street' | 'pass_rule' | 'date_score',
  amount: number,
): UnifiedGameState {
  let bonusMoney = 0;
  let bonusAP = 0;
  const completedTitles: string[] = [];

  const missions = state.missions.map((m) => {
    if (m.completed || m.targetType !== type) return m;
    const nextProgress = type === 'date_score' ? Math.max(m.progress, amount) : m.progress + amount;
    if (nextProgress >= m.targetValue) {
      bonusMoney += m.rewardMoney;
      bonusAP += m.rewardAP;
      completedTitles.push(m.title);
      return { ...m, progress: m.targetValue, completed: true };
    }
    return { ...m, progress: nextProgress };
  });

  let nextState: UnifiedGameState = {
    ...state,
    money: state.money + bonusMoney,
    assistantPoints: state.assistantPoints + bonusAP,
    missions,
  };

  for (const title of completedTitles) {
    nextState = {
      ...nextState,
      notifications: addNotification(nextState, 'success', `Mission accomplie : « ${title} » !`),
    };
  }
  return nextState;
}

const PHASE_ORDER: DayPhase[] = ['morning', 'afternoon', 'evening', 'night'];

export function advancePhaseOrDay(state: UnifiedGameState): UnifiedGameState {
  const idx = PHASE_ORDER.indexOf(state.phase);
  if (idx < PHASE_ORDER.length - 1) {
    const nextPhase = PHASE_ORDER[idx + 1];
    // Récupération d'énergie selon le planning et le Back Office Moral
    const moraleGirl = state.girls.find((g) => g.stage === 'club' && g.backOfficeRole === 'morale');
    const dressingLvl = state.improvementLevels.dressing_room ?? 0;
    const restRecovery = 22 + dressingLvl * 8 + (moraleGirl ? 12 : 0);

    const slotKey =
      nextPhase === 'afternoon' ? 'morning' : nextPhase === 'evening' ? 'evening' : 'night';

    const girls = state.girls.map((g) => {
      if (g.stage !== 'club') return g;
      const slot = g.schedule[slotKey as keyof UnifiedGirl['schedule']];
      if (slot === 'rest') {
        return {
          ...g,
          club: { ...g.club, energy: Math.min(g.club.maxEnergy, g.club.energy + restRecovery) },
        };
      }
      if (slot === 'train') {
        const nextClub = {
          ...g.club,
          dancing: Math.min(100, g.club.dancing + 2),
          posing: Math.min(100, g.club.posing + 2),
          energy: Math.max(10, g.club.energy - 10),
        };
        return { ...g, club: nextClub };
      }
      return g;
    });

    const baseIntermediate: UnifiedGameState = {
      ...state,
      phase: nextPhase,
      girls,
      notifications: addNotification(
        state,
        'info',
        nextPhase === 'evening'
          ? 'La soirée commence : le Venus’s Club ouvre ses cabines !'
          : `Passage à la phase : ${nextPhase === 'afternoon' ? 'Après-midi' : 'Nuit'}.`,
      ),
    };
    const nextEvent =
      nextPhase === 'evening' && !baseIntermediate.pendingEvent
        ? maybeGenerateNarrativeEvent(baseIntermediate)
        : baseIntermediate.pendingEvent;
    return {
      ...baseIntermediate,
      pendingEvent: nextEvent,
    };
  }

  // Fin de journée -> Jour suivant : calcul des revenus/frais croisés Académie + Club !
  const nextDay = state.day + 1;
  const students = state.girls.filter((g) => g.stage === 'academy');
  const clubGirls = state.girls.filter((g) => g.stage === 'club');

  const tuitionPerStudent = state.activeAcademyRuleIds.includes('rule_tuition_1') ? 140 : 65;
  const academyIncome = students.length * tuitionPerStudent;

  const sponsorIncome = ACADEMY_SPONSORS.filter((s) => state.activeSponsorIds.includes(s.id)).reduce(
    (sum, s) => sum + Math.round(s.weeklyPayout / 7),
    0,
  );
  const sponsorRep = ACADEMY_SPONSORS.filter((s) => state.activeSponsorIds.includes(s.id)).reduce(
    (sum, s) => sum + Math.max(1, Math.round(s.clubRepBonus / 3)),
    0,
  );

  const invIncome = INVESTMENTS.filter((i) => state.activeInvestmentIds.includes(i.id)).reduce(
    (sum, i) => sum + i.dailyMoneyReturn,
    0,
  );
  const invInf = INVESTMENTS.filter((i) => state.activeInvestmentIds.includes(i.id)).reduce(
    (sum, i) => sum + i.dailyInfluenceReturn,
    0,
  );

  // Back office Accounting & Advertising & Secretary
  const accountingGirl = clubGirls.find((g) => g.backOfficeRole === 'accounting');
  const advGirl = clubGirls.find((g) => g.backOfficeRole === 'advertising');
  const secGirl = clubGirls.find((g) => g.backOfficeRole === 'secretary');
  const trainerGirl = clubGirls.find((g) => g.backOfficeRole === 'training');

  const backOfficeBonusMoney = accountingGirl ? 220 + accountingGirl.academy.intellect * 4 : 0;
  const backOfficeRep = (advGirl ? 3 : 0) + (secGirl ? 2 : 0);
  const backOfficeCon = secGirl ? 1 : 0;

  // Frais journaliers Crime Services + Règles
  const crimeFees = state.subscribedCrimeServiceIds.length * 140;
  const ruleFees = ACADEMY_RULES.filter((r) => state.activeAcademyRuleIds.includes(r.id)).reduce(
    (s, r) => s + Math.round(r.weeklyCost / 7),
    0,
  );

  // Suspicion PTA réduite si Couverture Police & PTA ou Connexions élevées
  const hasPtaShield = state.subscribedCrimeServiceIds.includes('pta_shield');
  const suspicionReduction = (hasPtaShield ? 12 : 3) + Math.floor(state.connection / 5);
  const nextSuspicion = Math.max(0, state.ptaSuspicion - suspicionReduction);

  // Récupération de nuit + reset examens/leçons du jour + progression entraîneur
  const girls = state.girls.map((g) => {
    const nextAcademy = {
      ...g.academy,
      tolerance: 100,
      arousal: Math.max(0, g.academy.arousal - 35),
      daysEnrolled: g.stage === 'academy' ? g.academy.daysEnrolled + 1 : g.academy.daysEnrolled,
    };
    let nextClub = {
      ...g.club,
      energy: Math.min(g.club.maxEnergy, g.club.energy + 45),
    };
    if (g.stage === 'club' && trainerGirl && g.id !== trainerGirl.id) {
      nextClub = {
        ...nextClub,
        dancing: Math.min(100, nextClub.dancing + 1),
        posing: Math.min(100, nextClub.posing + 1),
      };
    }
    const synced =
      g.stage === 'academy' || g.stage === 'alumni'
        ? computeClubStatsFromAcademy(nextAcademy, g.physical, nextClub)
        : { club: nextClub, consents: g.consents };

    return {
      ...g,
      academy: nextAcademy,
      club: synced.club,
      consents: synced.consents,
      lessonsTakenToday: 0,
    };
  });

  const presetMult = getPresetMultipliers(state.preset);
  const netMoney = Math.round(
    (academyIncome + sponsorIncome + invIncome + backOfficeBonusMoney) * presetMult.payoutMult -
      crimeFees -
      ruleFees,
  );

  const preHealthState: UnifiedGameState = {
    ...state,
    day: nextDay,
    phase: 'morning',
    money: Math.max(0, state.money + netMoney),
    reputation: state.reputation + sponsorRep + backOfficeRep,
    influence: state.influence + invInf,
    connection: state.connection + backOfficeCon,
    ptaSuspicion: nextSuspicion,
    girls,
  };

  const healthOutcome = processDailyHealthAndLeave(preHealthState, state.pendingBirths ?? []);
  const postHealthState: UnifiedGameState = {
    ...healthOutcome.state,
    pendingBirths: healthOutcome.newBirths,
  };

  const socialOutcome = processDailySocialAndLegal(postHealthState);
  const promisesOutcome = processDailyPromises(socialOutcome.state);
  const finalState = promisesOutcome.state;

  const allNotices = [
    ...promisesOutcome.notices,
    ...socialOutcome.notices,
    ...healthOutcome.notices,
  ];
  const nextEvent = !finalState.pendingEvent ? maybeGenerateNarrativeEvent(finalState) : finalState.pendingEvent;

  const lastNightSummary = {
    day: state.day,
    netMoney,
    academyIncome,
    sponsorIncome,
    investmentIncome: invIncome,
    backOfficeBonus: backOfficeBonusMoney,
    expenses: crimeFees + ruleFees,
    healthCost: healthOutcome.dailyHealthCost,
    activePregnancies: finalState.girls.filter((g) => g.health.isPregnant).length,
    activeConflicts: finalState.conflicts.filter((c) => !c.resolved).length,
    activeLawsuits: finalState.lawsuits.filter((l) => l.status === 'active').length,
    notices: allNotices.slice(0, 6),
  };

  const healthPart = healthOutcome.dailyHealthCost > 0 ? `, Santé/Nurserie -${healthOutcome.dailyHealthCost}$` : '';
  const extraNotices = allNotices
    .slice(0, 4)
    .map((msg, i) => ({
      id: `daily-${Date.now()}-${i}`,
      time: `J${nextDay} · Matin`,
      type: 'info' as const,
      message: msg,
    }));

  return {
    ...finalState,
    pendingEvent: nextEvent,
    lastNightSummary,
    notifications: [
      ...extraNotices,
      ...addNotification(
        finalState,
        'synergy',
        `Jour ${nextDay} — Bilan : ${netMoney >= 0 ? '+' : ''}${netMoney}$ (Scolarité +${academyIncome}$, Sponsors +${sponsorIncome}$, Invest. +${invIncome}$, BackOffice +${backOfficeBonusMoney}$, Frais -${crimeFees + ruleFees}$${healthPart}).`,
      ),
    ].slice(0, 40),
  };
}

export function resolveLocalVideoUrl(
  state: UnifiedGameState,
  source: 'academy' | 'club',
  relativePath: string,
): string | null {
  if (!state.localPaths.enableLocalVideos || !relativePath) return null;
  const base =
    source === 'academy' ? state.localPaths.corruptedSchoolDir : state.localPaths.clubLiberteDir;
  const params = new URLSearchParams({ source, rel: relativePath, base });
  return `/api/local-video?${params.toString()}`;
}

export interface LocalVideoItem {
  url: string;
  name: string;
  side: string;
}

export async function fetchGirlLocalVideos(
  state: UnifiedGameState,
  girl: UnifiedGirl,
  context: 'academy' | 'club',
  hint = '',
): Promise<LocalVideoItem[]> {
  if (!state.localPaths.enableLocalVideos) return [];
  try {
    const params = new URLSearchParams({
      girlId: girl.id,
      diskFolder: girl.diskFolder || girl.id,
      fullName: girl.fullName,
      context,
      girlpacksDir: state.localPaths.girlpacksDir || './girlpacks',
      academyDir: state.localPaths.corruptedSchoolDir || '',
      clubDir: state.localPaths.clubLiberteDir || '',
      hint,
    });
    const res = await fetch(`/api/girl-videos?${params.toString()}`);
    if (!res.ok) return [];
    const data = (await res.json()) as { videos?: LocalVideoItem[] };
    return Array.isArray(data.videos) ? data.videos : [];
  } catch {
    return [];
  }
}

export interface SaveSlot {
  slot: number;
  savedAt: string;
  day: number;
  money: number;
  academyPrestige: number;
  reputation: number;
  graduates: number;
  state: UnifiedGameState;
}

export function listSaveSlots(): SaveSlot[] {
  try {
    const raw = localStorage.getItem(SAVE_STORAGE_KEY);
    if (!raw) return [];
    const parsed = JSON.parse(raw) as SaveSlot[];
    return parsed.map((slot) => ({
      ...slot,
      state: migrateGameState(slot.state),
    }));
  } catch {
    return [];
  }
}

export function saveToSlot(slot: number, state: UnifiedGameState): SaveSlot[] {
  const existing = listSaveSlots().filter((s) => s.slot !== slot);
  const entry: SaveSlot = {
    slot,
    savedAt: new Date().toLocaleString('fr-FR'),
    day: state.day,
    money: state.money,
    academyPrestige: state.academyPrestige,
    reputation: state.reputation,
    graduates: state.stats.totalGraduates,
    state,
  };
  const next = [...existing, entry].sort((a, b) => a.slot - b.slot);
  localStorage.setItem(SAVE_STORAGE_KEY, JSON.stringify(next));
  return next;
}
