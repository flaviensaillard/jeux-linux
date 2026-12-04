import type {
  BabyCareOption,
  BabyRecord,
  ContraceptionMethod,
  FinisherType,
  LeaveReason,
  PendingBirth,
  StiInfection,
  UnifiedGameState,
  UnifiedGirl,
} from '../types/game';

export const PREGNANCY_DURATION_DAYS = 10;
export const MATERNITY_LEAVE_DAYS = 2;
export const LACTATION_DEFAULT_DAYS = 14;
export const LACTATION_NURSERY_DAYS = 21;

export const CONTRACEPTION_INFO: Record<
  ContraceptionMethod,
  {
    label: string;
    dailyCost: number;
    setupCost: number;
    pregnancyProtection: number; // 0 à 1
    stiProtection: number;       // 0 à 1
    description: string;
  }
> = {
  none: {
    label: 'Aucune',
    dailyCost: 0,
    setupCost: 0,
    pregnancyProtection: 0,
    stiProtection: 0,
    description: 'Aucune protection : fort risque de grossesse et de MST.',
  },
  condoms: {
    label: 'Préservatifs',
    dailyCost: 12,
    setupCost: 0,
    pregnancyProtection: 0.92,
    stiProtection: 0.9,
    description: 'Protège très bien contre grossesse et MST (12$/j).',
  },
  pill: {
    label: 'Pilule quotidienne',
    dailyCost: 18,
    setupCost: 40,
    pregnancyProtection: 0.98,
    stiProtection: 0.05,
    description: 'Bloque quasi totalement les grossesses, mais ne protège pas des MST.',
  },
  implant: {
    label: 'Implant / Stérilet',
    dailyCost: 0,
    setupCost: 280,
    pregnancyProtection: 0.995,
    stiProtection: 0.05,
    description: 'Protection longue durée (30 jours) sans coût quotidien.',
  },
};

export const STI_CATALOG: Array<{
  id: string;
  name: string;
  severity: StiInfection['severity'];
  treatmentDays: number;
  treatmentCost: number;
}> = [
  { id: 'chlamydia', name: 'Infection bénigne (Chlamydia)', severity: 'mild', treatmentDays: 2, treatmentCost: 120 },
  { id: 'mycoplasma', name: 'Inflammation bactérienne', severity: 'mild', treatmentDays: 2, treatmentCost: 140 },
  { id: 'gonorrhea', name: 'Infection aiguë (Gonorrhée)', severity: 'moderate', treatmentDays: 3, treatmentCost: 220 },
  { id: 'herpes_flare', name: 'Poussée virale contagieuse', severity: 'serious', treatmentDays: 4, treatmentCost: 340 },
];

export const LEAVE_REASON_LABELS: Record<LeaveReason, string> = {
  rest: 'Repos / Vacances',
  maternity_recovery: 'Congé post-accouchement',
  sti_quarantine: 'Quarantaine médicale (MST)',
  disciplinary: 'Mise à pied disciplinaire',
};

export function resolveBoothMedicalOutcome(
  girl: UnifiedGirl,
  finisher: FinisherType,
  securityLevel: number,
  currentDay: number,
  fatherLabel: string,
): {
  girl: UnifiedGirl;
  conceived: boolean;
  contractedSti: StiInfection | null;
  clientExposedToSti: boolean;
} {
  const method = girl.health.contraception;
  const info = CONTRACEPTION_INFO[method];

  // Si elle travaille avec une MST active sans préservatif -> risque de contaminer / plainte client
  const hasActiveSti = girl.health.stis.some((s) => s.treatmentDaysLeft === 0);
  const clientExposedToSti = hasActiveSti && method !== 'condoms' && Math.random() < 0.45;

  // Risque de conception (seulement si pas déjà enceinte et finisher vaginal/groupe)
  let conceived = false;
  if (!girl.health.isPregnant) {
    const isRiskyFinisher =
      finisher === 'creampie' || finisher === 'threesome_finish' || finisher === 'group_finish';
    const basePregChance = isRiskyFinisher ? 0.34 : 0.03;
    const finalPregChance = basePregChance * (1 - info.pregnancyProtection);
    if (Math.random() < finalPregChance) {
      conceived = true;
    }
  }

  // Risque de MST (réduit par sécurité du Club et préservatifs)
  let contractedSti: StiInfection | null = null;
  const secFactor = Math.max(0.25, 1 - securityLevel * 0.14);
  const baseStiChance = 0.09 * secFactor * (1 - info.stiProtection);
  if (Math.random() < baseStiChance) {
    const tpl = STI_CATALOG[Math.floor(Math.random() * STI_CATALOG.length)];
    if (!girl.health.stis.some((s) => s.id === tpl.id)) {
      contractedSti = {
        id: tpl.id,
        name: tpl.name,
        severity: tpl.severity,
        contractedDay: currentDay,
        detected: false, // Nécessite un test de dépistage (ou révélation tardive)
        treatmentDaysLeft: 0,
        treatmentCost: tpl.treatmentCost,
      };
    }
  }

  if (!conceived && !contractedSti) {
    return { girl, conceived: false, contractedSti: null, clientExposedToSti };
  }

  const nextHealth = {
    ...girl.health,
    ...(conceived
      ? {
          isPregnant: true,
          pregnancyDay: 1,
          pregnancyConfirmed: false,
          pregnancyFather: fatherLabel,
        }
      : {}),
    stis: contractedSti ? [...girl.health.stis, contractedSti] : girl.health.stis,
  };

  return {
    girl: { ...girl, health: nextHealth },
    conceived,
    contractedSti,
    clientExposedToSti,
  };
}

export function processDailyHealthAndLeave(
  state: UnifiedGameState,
  pendingBirthQueue: PendingBirth[],
): { state: UnifiedGameState; newBirths: PendingBirth[]; dailyHealthCost: number; notices: string[] } {
  const notices: string[] = [];
  const newBirths: PendingBirth[] = [...pendingBirthQueue];
  let dailyHealthCost = 0;
  let extraSuspicion = 0;
  const hasPtaShield = state.subscribedCrimeServiceIds.includes('pta_shield');

  const girls = state.girls.map((g) => {
    let nextHealth = { ...g.health };
    let nextLeave = { ...g.leave };
    let nextAcademy = { ...g.academy };
    let nextClub = { ...g.club };
    let nextMemory = { ...g.memory };

    // 1. Coût contraception quotidienne (si active au club ou académie)
    if (g.stage === 'club' || g.stage === 'academy') {
      dailyHealthCost += CONTRACEPTION_INFO[nextHealth.contraception].dailyCost;
      if (nextHealth.contraception === 'implant' && nextHealth.implantExpiryDay && state.day >= nextHealth.implantExpiryDay) {
        nextHealth.contraception = 'none';
        nextHealth.implantExpiryDay = undefined;
        notices.push(`L'implant contraceptif de ${g.fullName} a expiré.`);
      }
    }

    // 2. Coût des bébés (nurserie ou mères)
    for (const baby of nextHealth.babies) {
      dailyHealthCost += baby.dailyCost;
    }

    // 3. Congés en cours
    if (nextLeave.onLeave) {
      if (nextLeave.reason === 'rest') {
        nextClub = {
          ...nextClub,
          energy: Math.min(nextClub.maxEnergy, nextClub.energy + 35),
        };
        nextAcademy = {
          ...nextAcademy,
          affection: Math.min(100, nextAcademy.affection + 2),
        };
      }
      const left = nextLeave.daysRemaining - 1;
      if (left <= 0) {
        nextLeave = { onLeave: false, daysRemaining: 0, paid: true };
        notices.push(`${g.fullName} revient de congé et est de nouveau disponible !`);
      } else {
        nextLeave = { ...nextLeave, daysRemaining: left };
      }
    }

    // 4. MST & Traitements (apparition des symptômes à J+3 si non testée)
    if (nextHealth.stis.length > 0) {
      const updatedStis: StiInfection[] = [];
      for (const sti of nextHealth.stis) {
        if (sti.treatmentDaysLeft > 0) {
          const rem = sti.treatmentDaysLeft - 1;
          if (rem === 0) {
            notices.push(`${g.fullName} est totalement guérie de : ${sti.name}.`);
            continue;
          }
          updatedStis.push({ ...sti, treatmentDaysLeft: rem });
        } else {
          // Symptômes deviennent visibles au bout de 3 jours sans dépistage
          const becameVisible = !sti.detected && state.day - sti.contractedDay >= 3;
          if (becameVisible) {
            notices.push(`Alerte médicale : ${g.fullName} présente des symptômes (${sti.name}) !`);
          }
          updatedStis.push({ ...sti, detected: sti.detected || becameVisible });
        }
      }
      nextHealth = { ...nextHealth, stis: updatedStis };
    }

    // 5. Grossesse (cycle exact de 10 jours — travaille autorisé !)
    if (nextHealth.isPregnant) {
      const nextPregDay = nextHealth.pregnancyDay + 1;
      if (nextPregDay > PREGNANCY_DURATION_DAYS) {
        // ACCOUCHEMENT !
        nextHealth = {
          ...nextHealth,
          isPregnant: false,
          pregnancyDay: 0,
          pregnancyConfirmed: false,
          isLactating: true,
          lactationDaysLeft: LACTATION_DEFAULT_DAYS,
          childrenCount: nextHealth.childrenCount + 1,
        };
        const fatherLabel = g.health.pregnancyFather || 'Client VIP';
        nextHealth.pregnancyFather = undefined;

        // Congé post-accouchement de 2 jours
        nextLeave = {
          onLeave: true,
          reason: 'maternity_recovery',
          daysRemaining: MATERNITY_LEAVE_DAYS,
          paid: true,
          notes: 'Récupération post-accouchement avant reprise en lactation',
        };
        nextMemory = {
          ...nextMemory,
          lifeEvents: [
            `Jour ${state.day + 1} : A donné naissance (père : ${fatherLabel}) et démarre sa période de lactation.`,
            ...nextMemory.lifeEvents,
          ].slice(0, 30),
        };
        newBirths.push({
          girlId: g.id,
          girlName: g.fullName,
          fatherLabel,
          birthDay: state.day + 1,
        });
        notices.push(
          `Naissance ! ${g.fullName} a accouché (congé de ${MATERNITY_LEAVE_DAYS}j, puis reprise avec statut Lactation) !`,
        );
      } else {
        const confirmed = nextHealth.pregnancyConfirmed || nextPregDay >= 4;
        if (confirmed && !nextHealth.pregnancyConfirmed) {
          notices.push(`Grossesse confirmée pour ${g.fullName} (Jour ${nextPregDay}/10).`);
          nextMemory = {
            ...nextMemory,
            lifeEvents: [
              `Jour ${state.day + 1} : Grossesse confirmée (Jour ${nextPregDay}/10).`,
              ...nextMemory.lifeEvents,
            ].slice(0, 30),
          };
        }
        // Si élève visiblement enceinte à l'Académie sans congé ni bouclier PTA -> hausse suspicion
        if (g.stage === 'academy' && confirmed && !nextLeave.onLeave && !hasPtaShield) {
          extraSuspicion += 5;
        }
        nextHealth = {
          ...nextHealth,
          pregnancyDay: nextPregDay,
          pregnancyConfirmed: confirmed,
        };
      }
    } else if (nextHealth.isLactating) {
      const remLac = nextHealth.lactationDaysLeft - 1;
      if (remLac <= 0) {
        nextHealth = { ...nextHealth, isLactating: false, lactationDaysLeft: 0 };
        notices.push(`Fin de la période de lactation pour ${g.fullName}.`);
      } else {
        nextHealth = { ...nextHealth, lactationDaysLeft: remLac };
      }
    }

    return {
      ...g,
      health: nextHealth,
      leave: nextLeave,
      academy: nextAcademy,
      club: nextClub,
      memory: nextMemory,
    };
  });

  const nextState: UnifiedGameState = {
    ...state,
    money: Math.max(0, state.money - dailyHealthCost),
    ptaSuspicion: Math.min(100, state.ptaSuspicion + extraSuspicion),
    girls,
  };

  return { state: nextState, newBirths, dailyHealthCost, notices };
}

export function resolveBabyChoice(
  state: UnifiedGameState,
  birth: PendingBirth,
  option: BabyCareOption,
  guardianName?: string,
): UnifiedGameState {
  const babyCostOnce =
    option === 'club_nursery' && !state.unlockedAcademyUpgradeIds.includes('club_nursery_built')
      ? 450
      : 0;
  const vipBonusMoney = option === 'vip_adoption' ? 250 : 0;

  const baby: BabyRecord = {
    id: `baby-${Date.now()}-${Math.random().toString(36).slice(2, 6)}`,
    birthDay: birth.birthDay,
    fatherLabel: birth.fatherLabel,
    careOption: option,
    guardianName: option === 'academy_mothers' ? guardianName || 'Cherie Deville' : undefined,
    dailyCost: option === 'club_nursery' ? 35 : option === 'academy_mothers' ? 10 : 0,
  };

  const girls = state.girls.map((g) => {
    if (g.id !== birth.girlId) return g;
    const affectionDelta =
      option === 'club_nursery'
        ? 8
        : option === 'academy_mothers'
          ? 4
          : g.academy.corruption >= 50
            ? 0
            : -6;
    const lactationDaysLeft =
      option === 'club_nursery'
        ? LACTATION_NURSERY_DAYS
        : option === 'academy_mothers'
          ? LACTATION_DEFAULT_DAYS
          : 5;

    const optionLabel =
      option === 'club_nursery'
        ? 'Nurserie Privée du Club'
        : option === 'academy_mothers'
          ? `Confié à ${baby.guardianName} (Mères Académie)`
          : 'Placement / Adoption VIP';

    return {
      ...g,
      academy: {
        ...g.academy,
        affection: Math.max(0, Math.min(100, g.academy.affection + affectionDelta)),
      },
      health: {
        ...g.health,
        lactationDaysLeft,
        babies: [...g.health.babies, baby],
      },
      memory: {
        ...g.memory,
        lifeEvents: [
          `Jour ${birth.birthDay} : Bébé pris en charge via « ${optionLabel} ».`,
          ...g.memory.lifeEvents,
        ].slice(0, 30),
      },
    };
  });

  const nextUnlocked =
    option === 'club_nursery' && !state.unlockedAcademyUpgradeIds.includes('club_nursery_built')
      ? [...state.unlockedAcademyUpgradeIds, 'club_nursery_built']
      : state.unlockedAcademyUpgradeIds;

  const extraPta =
    option === 'academy_mothers' && !state.subscribedCrimeServiceIds.includes('pta_shield') ? 3 : 0;

  const nextState: UnifiedGameState = {
    ...state,
    money: Math.max(0, state.money - babyCostOnce + vipBonusMoney),
    ptaSuspicion: Math.min(100, state.ptaSuspicion + extraPta),
    unlockedAcademyUpgradeIds: nextUnlocked,
    girls,
  };

  const msg =
    option === 'club_nursery'
      ? `Bébé de ${birth.girlName} accueilli à la Nurserie du Club (+Affection, Lactation prolongée à ${LACTATION_NURSERY_DAYS}j).`
      : option === 'academy_mothers'
        ? `Bébé de ${birth.girlName} confié à ${baby.guardianName} (Mères de l'Académie).`
        : `Bébé de ${birth.girlName} placé via le réseau VIP (+250$).`;

  return {
    ...nextState,
    notifications: [
      {
        id: `birth-${Date.now()}-${Math.random().toString(36).slice(2, 6)}`,
        time: `J${nextState.day}`,
        type: 'synergy' as const,
        message: msg,
      },
      ...nextState.notifications,
    ].slice(0, 40),
  };
}
