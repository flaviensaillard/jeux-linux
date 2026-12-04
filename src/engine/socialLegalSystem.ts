import type {
  ClientComplaint,
  GirlConflict,
  Lawsuit,
  UnifiedGameState,
  UnifiedGirl,
} from '../types/game';

const CONFLICT_REASONS = [
  'Jalousie sur les pourboires des clients VIP',
  'Dispute en loge à propos d’une tenue ou d’un créneau',
  'Rivalité personnelle et remarques piquantes',
  'Désaccord sur la répartition des tâches Back Office',
  'Tension suite à une rumeur venue de l’Académie',
];

export function createComplaint(
  state: UnifiedGameState,
  opts: {
    clientName: string;
    reason: string;
    severity: ClientComplaint['severity'];
    girlId?: string;
  },
): UnifiedGameState {
  const hostess = state.girls.find(
    (g) => g.stage === 'club' && !g.leave.onLeave && g.backOfficeRole === 'hostess',
  );
  // Une Hôtesse VIP active calme automatiquement 45% des plaintes mineures
  if (opts.severity === 'minor' && hostess && Math.random() < 0.45) {
    return {
      ...state,
      notifications: [
        {
          id: `cmp-auto-${Date.now()}`,
          time: `J${state.day}`,
          type: 'info' as const,
          message: `${hostess.firstName} (Hôtesse VIP) a calmé le client ${opts.clientName} avant qu'il ne dépose plainte !`,
        },
        ...state.notifications,
      ].slice(0, 40),
    };
  }

  const complaint: ClientComplaint = {
    id: `cmp-${Date.now()}-${Math.random().toString(36).slice(2, 6)}`,
    day: state.day,
    clientName: opts.clientName,
    girlId: opts.girlId,
    reason: opts.reason,
    severity: opts.severity,
    escalatedToLawsuit: false,
    resolved: false,
  };

  const riskDelta = opts.severity === 'critical' ? 18 : opts.severity === 'major' ? 10 : 5;
  const nextRisk = Math.min(100, (state.legalRisk ?? 0) + riskDelta);

  return {
    ...state,
    legalRisk: nextRisk,
    complaints: [complaint, ...(state.complaints ?? [])].slice(0, 30),
    notifications: [
      {
        id: `cmp-not-${Date.now()}`,
        time: `J${state.day}`,
        type: 'warning' as const,
        message: `Plainte client (${opts.severity.toUpperCase()}) de ${opts.clientName} : ${opts.reason} (+${riskDelta}% Risque juridique).`,
      },
      ...state.notifications,
    ].slice(0, 40),
  };
}

export function resolveComplaint(
  state: UnifiedGameState,
  complaintId: string,
  method: 'refund' | 'hostess' | 'dismiss',
): UnifiedGameState {
  const cmp = state.complaints.find((c) => c.id === complaintId && !c.resolved);
  if (!cmp) return state;

  const hasHostessOrSec = state.girls.some(
    (g) =>
      g.stage === 'club' &&
      !g.leave.onLeave &&
      (g.backOfficeRole === 'hostess' || g.backOfficeRole === 'secretary'),
  );

  const baseCost = cmp.severity === 'critical' ? 350 : cmp.severity === 'major' ? 200 : 110;
  const refundCost = hasHostessOrSec ? Math.round(baseCost * 0.6) : baseCost;

  if (method === 'refund' && state.money < refundCost) return state;
  if (method === 'hostess' && !hasHostessOrSec) return state;

  const cost = method === 'refund' ? refundCost : 0;
  const riskReduction =
    method === 'dismiss' ? 0 : cmp.severity === 'critical' ? 14 : cmp.severity === 'major' ? 8 : 5;
  const repPenalty = method === 'dismiss' ? 2 : 0;

  return {
    ...state,
    money: Math.max(0, state.money - cost),
    reputation: Math.max(0, state.reputation - repPenalty),
    legalRisk: Math.max(0, (state.legalRisk ?? 0) - riskReduction),
    complaints: state.complaints.map((c) => (c.id === complaintId ? { ...c, resolved: true } : c)),
    notifications: [
      {
        id: `cmp-res-${Date.now()}`,
        time: `J${state.day}`,
        type: method === 'dismiss' ? ('warning' as const) : ('success' as const),
        message:
          method === 'hostess'
            ? `Plainte de ${cmp.clientName} classée grâce à votre Secrétaire / Hôtesse VIP.`
            : method === 'refund'
              ? `Plainte de ${cmp.clientName} réglée par dédommagement (-${cost}$).`
              : `Plainte de ${cmp.clientName} ignorée (risque de poursuite si ça s'accumule).`,
      },
      ...state.notifications,
    ].slice(0, 40),
  };
}

export function resolveLawsuit(
  state: UnifiedGameState,
  lawsuitId: string,
  method: 'settle' | 'influence' | 'crime',
): UnifiedGameState {
  const law = state.lawsuits.find((l) => l.id === lawsuitId && l.status === 'active');
  if (!law) return state;

  if (method === 'settle') {
    if (state.money < law.settlementCost) return state;
    return {
      ...state,
      money: state.money - law.settlementCost,
      legalRisk: Math.max(0, state.legalRisk - 25),
      lawsuits: state.lawsuits.map((l) => (l.id === lawsuitId ? { ...l, status: 'settled' } : l)),
      notifications: [
        {
          id: `law-set-${Date.now()}`,
          time: `J${state.day}`,
          type: 'success' as const,
          message: `Poursuite « ${law.title} » réglée à l'amiable (-${law.settlementCost}$).`,
        },
        ...state.notifications,
      ].slice(0, 40),
    };
  }

  if (method === 'influence') {
    const reducedMoney = Math.round(law.settlementCost * 0.25);
    if (state.influence < law.influenceNeeded || state.money < reducedMoney) return state;
    return {
      ...state,
      money: state.money - reducedMoney,
      influence: state.influence - Math.max(1, Math.floor(law.influenceNeeded / 2)),
      legalRisk: Math.max(0, state.legalRisk - 28),
      lawsuits: state.lawsuits.map((l) => (l.id === lawsuitId ? { ...l, status: 'defended' } : l)),
      notifications: [
        {
          id: `law-inf-${Date.now()}`,
          time: `J${state.day}`,
          type: 'synergy' as const,
          message: `Vos avocats & contacts d'Influence ont fait classer « ${law.title} » (-${reducedMoney}$).`,
        },
        ...state.notifications,
      ].slice(0, 40),
    };
  }

  // Méthode Crime Service / Connexions
  if (state.connection < law.connectionNeeded) return state;
  return {
    ...state,
    connection: Math.max(0, state.connection - Math.max(1, Math.floor(law.connectionNeeded / 2))),
    legalRisk: Math.max(0, state.legalRisk - 22),
    reputation: Math.max(0, state.reputation - 1),
    lawsuits: state.lawsuits.map((l) => (l.id === lawsuitId ? { ...l, status: 'intimidated' } : l)),
    notifications: [
      {
        id: `law-crm-${Date.now()}`,
        time: `J${state.day}`,
        type: 'warning' as const,
        message: `Le réseau criminel a fait retirer « ${law.title} » (0$ dépensé).`,
      },
      ...state.notifications,
    ].slice(0, 40),
  };
}

export function resolveConflict(
  state: UnifiedGameState,
  conflictId: string,
  method: 'mediate' | 'gift' | 'separate',
): UnifiedGameState {
  const conf = state.conflicts.find((c) => c.id === conflictId && !c.resolved);
  if (!conf) return state;

  const cost = method === 'gift' ? 220 : method === 'mediate' ? 80 : 0;
  if (state.money < cost) return state;

  const affinityBoost = method === 'gift' ? 35 : method === 'mediate' ? 25 : 10;

  const girls = state.girls.map((g) => {
    if (g.id !== conf.girlAId && g.id !== conf.girlBId) return g;
    const otherId = g.id === conf.girlAId ? conf.girlBId : conf.girlAId;
    const curAff = g.relationships[otherId] ?? 0;
    const nextRel = { ...g.relationships, [otherId]: Math.min(100, curAff + affinityBoost) };
    const nextLeave =
      method === 'separate' && g.id === conf.girlBId
        ? { onLeave: true, reason: 'rest' as const, daysRemaining: 1, paid: true }
        : g.leave;
    const nextAcademy =
      method === 'gift'
        ? { ...g.academy, affection: Math.min(100, g.academy.affection + 4) }
        : g.academy;
    return {
      ...g,
      relationships: nextRel,
      leave: nextLeave,
      academy: nextAcademy,
      memory: {
        ...g.memory,
        lifeEvents: [
          `Jour ${state.day} : Conflit résolu (${method === 'gift' ? 'prime/cadeau' : method === 'mediate' ? 'médiation' : 'séparation'}).`,
          ...g.memory.lifeEvents,
        ].slice(0, 30),
      },
    };
  });

  return {
    ...state,
    money: state.money - cost,
    girls,
    conflicts: state.conflicts.map((c) => (c.id === conflictId ? { ...c, resolved: true } : c)),
    notifications: [
      {
        id: `conf-res-${Date.now()}`,
        time: `J${state.day}`,
        type: 'success' as const,
        message: `Conflit apaisé entre les deux filles (${cost > 0 ? `-${cost}$` : '1 jour de repos'}).`,
      },
      ...state.notifications,
    ].slice(0, 40),
  };
}

export function getActiveConflictsForGirl(state: UnifiedGameState, girlId: string): GirlConflict[] {
  return (state.conflicts ?? []).filter(
    (c) => !c.resolved && (c.girlAId === girlId || c.girlBId === girlId),
  );
}

export function processDailySocialAndLegal(state: UnifiedGameState): {
  state: UnifiedGameState;
  notices: string[];
} {
  const notices: string[] = [];
  let nextGirls: UnifiedGirl[] = [...state.girls];
  let nextConflicts: GirlConflict[] = [...(state.conflicts ?? [])];
  let nextComplaints: ClientComplaint[] = [...(state.complaints ?? [])];
  let nextLawsuits: Lawsuit[] = [...(state.lawsuits ?? [])];
  let moneyDelta = 0;
  let repDelta = 0;
  let ptaDelta = 0;
  let nextLegalRisk = state.legalRisk ?? 0;

  // 1. Évolution des conflits existants & risque de nouveau conflit (Club ou Académie)
  const activeClub = nextGirls.filter((g) => g.stage === 'club' && !g.leave.onLeave);
  const activeAcad = nextGirls.filter((g) => g.stage === 'academy' && !g.leave.onLeave);

  // Dégâts si conflit sévère non réglé
  nextConflicts = nextConflicts.map((c) => {
    if (c.resolved) return c;
    const nextSev = Math.min(100, c.severity + 6);
    if (nextSev >= 80 && Math.random() < 0.4) {
      moneyDelta -= 90;
      notices.push(`Dispute sérieuse en loge ! Dégâts matériels (-90$).`);
      nextGirls = nextGirls.map((g) =>
        g.id === c.girlAId || g.id === c.girlBId
          ? { ...g, club: { ...g.club, energy: Math.max(10, g.club.energy - 15) } }
          : g,
      );
    }
    return { ...c, severity: nextSev };
  });

  // Chance modérée de nouveau conflit entre 2 filles actives
  const trySpawnConflict = (pool: UnifiedGirl[], contextLabel: string) => {
    if (pool.length < 2) return;
    if (nextConflicts.filter((c) => !c.resolved).length >= 3) return;
    if (Math.random() > 0.22) return;
    const a = pool[Math.floor(Math.random() * pool.length)];
    const candidates = pool.filter((b) => b.id !== a.id);
    const b = candidates[Math.floor(Math.random() * candidates.length)];
    const already = nextConflicts.some(
      (c) =>
        !c.resolved &&
        ((c.girlAId === a.id && c.girlBId === b.id) || (c.girlAId === b.id && c.girlBId === a.id)),
    );
    if (already) return;

    const reason = CONFLICT_REASONS[Math.floor(Math.random() * CONFLICT_REASONS.length)];
    const conflict: GirlConflict = {
      id: `conf-${Date.now()}-${Math.random().toString(36).slice(2, 6)}`,
      girlAId: a.id,
      girlBId: b.id,
      severity: 45,
      reason: `${reason} (${contextLabel})`,
      createdDay: state.day,
      resolved: false,
    };
    nextConflicts.unshift(conflict);
    nextGirls = nextGirls.map((g) => {
      if (g.id === a.id) {
        return {
          ...g,
          relationships: { ...g.relationships, [b.id]: Math.max(-100, (g.relationships[b.id] ?? 0) - 25) },
          memory: {
            ...g.memory,
            lifeEvents: [`Jour ${state.day} : Conflit avec ${b.fullName} (${reason}).`, ...g.memory.lifeEvents].slice(0, 30),
          },
        };
      }
      if (g.id === b.id) {
        return {
          ...g,
          relationships: { ...g.relationships, [a.id]: Math.max(-100, (g.relationships[a.id] ?? 0) - 25) },
          memory: {
            ...g.memory,
            lifeEvents: [`Jour ${state.day} : Conflit avec ${a.fullName} (${reason}).`, ...g.memory.lifeEvents].slice(0, 30),
          },
        };
      }
      return g;
    });
    notices.push(`Nouveau conflit entre ${a.firstName} et ${b.firstName} : ${reason}.`);
  };

  trySpawnConflict(activeClub, 'Venus’s Club');
  trySpawnConflict(activeAcad, 'Corrupted Academy');

  // 2. Escalade des plaintes non résolues -> Poursuites juridiques
  const unresolvedComplaints = nextComplaints.filter((c) => !c.resolved && !c.escalatedToLawsuit);
  const triggerLawsuit =
    unresolvedComplaints.some((c) => c.severity === 'critical') ||
    unresolvedComplaints.length >= 2 ||
    nextLegalRisk >= 60;

  if (triggerLawsuit && unresolvedComplaints.length > 0 && nextLawsuits.filter((l) => l.status === 'active').length < 3) {
    const src = unresolvedComplaints[0];
    const settlementCost =
      src.severity === 'critical' ? 1400 : src.severity === 'major' ? 850 : 500;
    const lawsuit: Lawsuit = {
      id: `law-${Date.now()}-${Math.random().toString(36).slice(2, 6)}`,
      title: `Dossier ${src.clientName} (${src.severity === 'critical' ? 'Sanitaire / Grave' : 'Litige Client'})`,
      description: `Suite à la plainte non réglée (« ${src.reason} »), une mise en demeure a été déposée contre votre établissement.`,
      openedDay: state.day,
      deadlineDay: state.day + 4,
      settlementCost,
      influenceNeeded: src.severity === 'critical' ? 10 : 6,
      connectionNeeded: src.severity === 'critical' ? 8 : 5,
      status: 'active',
    };
    nextLawsuits.unshift(lawsuit);
    nextComplaints = nextComplaints.map((c) =>
      c.id === src.id ? { ...c, escalatedToLawsuit: true } : c,
    );
    notices.push(`POURSUITE JUDICIAIRE ouverte : ${lawsuit.title} (échéance Jour ${lawsuit.deadlineDay}) !`);
  }

  // 3. Vérifier échéances des poursuites actives
  nextLawsuits = nextLawsuits.map((l) => {
    if (l.status !== 'active') return l;
    if (state.day >= l.deadlineDay) {
      const fine = Math.round(l.settlementCost * 1.45);
      moneyDelta -= fine;
      repDelta -= 5;
      ptaDelta += 8;
      notices.push(`Jugement perdu pour « ${l.title} » : amende -${fine}$, -5 Réputation, +8% Suspicion PTA !`);
      return { ...l, status: 'lost' as const };
    }
    return l;
  });

  // Baisse naturelle légère du risque juridique s'il n'y a plus de plaintes en attente
  if (nextComplaints.every((c) => c.resolved) && nextLawsuits.every((l) => l.status !== 'active')) {
    nextLegalRisk = Math.max(0, nextLegalRisk - 4);
  }

  return {
    state: {
      ...state,
      money: Math.max(0, state.money + moneyDelta),
      reputation: Math.max(0, state.reputation + repDelta),
      ptaSuspicion: Math.min(100, state.ptaSuspicion + ptaDelta),
      legalRisk: nextLegalRisk,
      girls: nextGirls,
      conflicts: nextConflicts.slice(0, 30),
      complaints: nextComplaints.slice(0, 30),
      lawsuits: nextLawsuits.slice(0, 20),
    },
    notices,
  };
}
