import { generateStreetRecruit, computeClubStatsFromAcademy } from './statBridge';
import type {
  GamePreset,
  NarrativeEvent,
  UnifiedGameState,
  UnifiedGirl,
} from '../types/game';

export interface PresetMultipliers {
  label: string;
  description: string;
  payoutMult: number;
  patienceDrainMult: number;
  riskMult: number;
}

export const GAME_PRESETS: Record<GamePreset, PresetMultipliers> = {
  balanced: {
    label: 'Équilibré (Recommandé)',
    description: 'Économie standard, santé et litiges actifs à rythme réaliste.',
    payoutMult: 1.0,
    patienceDrainMult: 1.0,
    riskMult: 1.0,
  },
  sandbox: {
    label: 'Sandbox / Détente',
    description: 'Revenus +40 %, patience clients renforcée, risques légaux/IST réduits de moitié.',
    payoutMult: 1.4,
    patienceDrainMult: 0.65,
    riskMult: 0.45,
  },
  hardcore: {
    label: 'Hardcore Management',
    description: 'Clients exigeants, inspections fréquentes, gestion serrée de la trésorerie.',
    payoutMult: 0.85,
    patienceDrainMult: 1.35,
    riskMult: 1.4,
  },
};

export function getPresetMultipliers(preset: GamePreset): PresetMultipliers {
  return GAME_PRESETS[preset] ?? GAME_PRESETS.balanced;
}

export function maybeGenerateNarrativeEvent(state: UnifiedGameState): NarrativeEvent | null {
  if (state.pendingEvent) return state.pendingEvent;

  // 1. Double vie d'élève (élève très corrompue pas encore au club)
  const doubleLifeCandidate = state.girls.find(
    (g) =>
      g.stage === 'academy' &&
      !g.leave.onLeave &&
      g.academy.corruption >= 50 &&
      Math.random() < 0.35,
  );
  if (doubleLifeCandidate) {
    return {
      id: `evt-dl-${state.day}-${doubleLifeCandidate.id}`,
      title: `Double vie secrète : ${doubleLifeCandidate.fullName}`,
      category: 'double_life',
      description: `${doubleLifeCandidate.fullName} (corruption ${doubleLifeCandidate.academy.corruption}%) te glisse à l'oreille qu'elle aimerait déjà goûter à l'ambiance du ${state.clubName} dès ce soir en loge VIP masquée, avant même son diplôme.`,
      involvedGirlIds: [doubleLifeCandidate.id],
      choices: [
        {
          id: 'accept_vip_night',
          label: 'Lui ouvrir une loge VIP masquée (+650$, +12 Ouv.)',
          description: 'Gros gain immédiat et boost rapide d’ouverture, mais +10 % suspicion PTA.',
        },
        {
          id: 'coach_academy',
          label: 'Canaliser son envie à l’Académie (+15 Affection, +5 Prestige)',
          description: 'Pas de risque PTA, améliore son attachement et prépare un diplôme exemplaire.',
        },
        {
          id: 'decline',
          label: 'Reporter après le diplôme (-3 Suspicion PTA)',
          description: 'Joue la sécurité totale vis-à-vis des parents.',
        },
      ],
    };
  }

  // 2. Synergie Mère / Fille (ou Mère PTA corrompue)
  const motherCandidate = state.girls.find(
    (g) =>
      g.stage === 'mother' &&
      (g.academy.corruption >= 40 || g.academy.affection >= 45) &&
      Math.random() < 0.35,
  );
  if (motherCandidate) {
    const clubDaughter = state.girls.find(
      (g) => g.stage === 'club' && g.origin === 'corrupted_school',
    );
    return {
      id: `evt-mf-${state.day}-${motherCandidate.id}`,
      title: `Synergie PTA & Club : ${motherCandidate.fullName}`,
      category: 'mother_daughter',
      description: clubDaughter
        ? `${motherCandidate.fullName} (mère PTA) a découvert la réussite de ${clubDaughter.fullName} au ${state.clubName}. Loin d'être scandalisée, elle propose une soirée duo exclusive Mère & Ancienne Élève pour tes plus gros VIP !`
        : `${motherCandidate.fullName} (représentante des parents) propose de couvrir tes arrières face à la commission en échange d'une place en loge privée.`,
      involvedGirlIds: clubDaughter
        ? [motherCandidate.id, clubDaughter.id]
        : [motherCandidate.id],
      choices: [
        {
          id: 'vip_duo',
          label: 'Organiser la Soirée Duo VIP (+900$, +6 Rép.)',
          description: 'Revenus exceptionnels et réduction durable des suspicions PTA (-14 %).',
        },
        {
          id: 'pta_alliance',
          label: 'Sceller une alliance politique (-20 % Suspicion PTA, +3 Influence)',
          description: 'Utilise son poids au conseil des parents pour protéger l’Académie.',
        },
      ],
    };
  }

  // 3. Inspection surprise si suspicion ou risque légal élevé
  if ((state.ptaSuspicion >= 48 || state.legalRisk >= 40) && Math.random() < 0.5) {
    return {
      id: `evt-insp-${state.day}`,
      title: 'Inspection Surprise Commission & Police',
      category: 'inspection',
      description: `Un contrôleur académique accompagné d'un agent municipal se présente sans prévenir. Suspicion PTA : ${state.ptaSuspicion} %, Risque légal : ${state.legalRisk} %.`,
      involvedGirlIds: [],
      choices: [
        {
          id: 'bribe',
          label: 'Enveloppe discrète (-550$)',
          description: 'Fait disparaître le dossier immédiatement (-20 Suspicion, -15 Risque légal).',
          costMoney: 550,
        },
        {
          id: 'influence_shield',
          label: 'Jouer tes relations (nécessite Influence >= 10)',
          description: 'Bloque l’inspection sans dépenser un dollar.',
          minInfluence: 10,
        },
        {
          id: 'audit',
          label: 'Subir le contrôle officiel',
          description: 'Risque d’amende (-300$) et perte de réputation (-4), mais remet les compteurs à plat.',
        },
      ],
    };
  }

  // 4. Événements positifs aléatoires (Gala VIP ou Parrainage)
  const roll = Math.random();
  if (roll < 0.25) {
    const clubGirls = state.girls.filter((g) => g.stage === 'club' && !g.leave.onLeave);
    const sponsorGirl = clubGirls[Math.floor(Math.random() * clubGirls.length)];
    if (sponsorGirl) {
      return {
        id: `evt-gala-${state.day}`,
        title: `Soirée Gala Privée portée par ${sponsorGirl.fullName}`,
        category: 'vip_gala',
        description: `Des mécènes fortunés veulent privatiser le salon ce soir avec ${sponsorGirl.fullName} comme maîtresse de cérémonie.`,
        involvedGirlIds: [sponsorGirl.id],
        choices: [
          {
            id: 'host_gala',
            label: 'Accepter la privatisation (+750$, +5 Rép., +4 Connexion)',
            description: `${sponsorGirl.fullName} perd 20 d’énergie mais devient une star locale (+10 Fame).`,
          },
          {
            id: 'recruit_friend',
            label: 'Lui demander de parrainer une amie de la rue',
            description: 'Ajoute immédiatement une nouvelle recrue prometteuse dans le vivier du Club !',
          },
        ],
      };
    }
  }

  return null;
}

export function resolveNarrativeEventChoice(
  state: UnifiedGameState,
  choiceId: string,
): { nextState: UnifiedGameState; summary: string } {
  const evt = state.pendingEvent;
  if (!evt) return { nextState: state, summary: '' };

  let next = { ...state, pendingEvent: null as NarrativeEvent | null };
  let summary = 'Événement résolu.';

  const updateGirl = (id: string, fn: (g: UnifiedGirl) => UnifiedGirl) => {
    next = {
      ...next,
      girls: next.girls.map((g) => (g.id === id ? fn(g) : g)),
    };
  };

  if (evt.category === 'double_life') {
    const girlId = evt.involvedGirlIds[0];
    if (choiceId === 'accept_vip_night') {
      next.money += 650;
      next.ptaSuspicion = Math.min(100, next.ptaSuspicion + 10);
      next.reputation += 3;
      updateGirl(girlId, (g) => {
        const academy = {
          ...g.academy,
          corruption: Math.min(100, g.academy.corruption + 8),
          fame: Math.min(100, g.academy.fame + 10),
        };
        const synced = computeClubStatsFromAcademy(academy, g.physical, {
          ...g.club,
          openness: Math.min(100, g.club.openness + 12),
          moneyEarned: g.club.moneyEarned + 650,
        });
        return { ...g, academy, club: synced.club, consents: synced.consents };
      });
      summary = 'Soirée VIP masquée réussie : +650$, +12 Ouverture, +10 % Suspicion PTA.';
    } else if (choiceId === 'coach_academy') {
      next.academyPrestige += 5;
      updateGirl(girlId, (g) => ({
        ...g,
        academy: {
          ...g.academy,
          affection: Math.min(100, g.academy.affection + 15),
          discipline: Math.min(100, g.academy.discipline + 6),
        },
      }));
      summary = 'Tu as canalisé son énergie à l’Académie : +15 Affection, +5 Prestige.';
    } else {
      next.ptaSuspicion = Math.max(0, next.ptaSuspicion - 3);
      summary = 'Prudence récompensée : -3 % Suspicion PTA.';
    }
  } else if (evt.category === 'mother_daughter') {
    const motherId = evt.involvedGirlIds[0];
    if (choiceId === 'vip_duo') {
      next.money += 900;
      next.reputation += 6;
      next.ptaSuspicion = Math.max(0, next.ptaSuspicion - 14);
      updateGirl(motherId, (g) => ({
        ...g,
        academy: {
          ...g.academy,
          corruption: Math.min(100, g.academy.corruption + 10),
          affection: Math.min(100, g.academy.affection + 10),
        },
        club: { ...g.club, moneyEarned: g.club.moneyEarned + 900 },
      }));
      summary = 'Duo VIP triomphal ! +900$, +6 Réputation et -14 % Suspicion PTA.';
    } else {
      next.ptaSuspicion = Math.max(0, next.ptaSuspicion - 20);
      next.influence += 3;
      updateGirl(motherId, (g) => ({
        ...g,
        academy: { ...g.academy, affection: Math.min(100, g.academy.affection + 12) },
      }));
      summary = 'Alliance PTA scellée : -20 % Suspicion PTA et +3 Influence.';
    }
  } else if (evt.category === 'inspection') {
    if (choiceId === 'bribe') {
      if (next.money < 550) {
        return { nextState: state, summary: 'Pas assez de fonds (550$ requis) !' };
      }
      next.money -= 550;
      next.ptaSuspicion = Math.max(0, next.ptaSuspicion - 20);
      next.legalRisk = Math.max(0, next.legalRisk - 15);
      summary = 'Contrôle classé sans suite moyennant 550$.';
    } else if (choiceId === 'influence_shield') {
      if (next.influence < 10) {
        return { nextState: state, summary: 'Influence insuffisante (10 requis) !' };
      }
      next.ptaSuspicion = Math.max(0, next.ptaSuspicion - 18);
      next.legalRisk = Math.max(0, next.legalRisk - 12);
      summary = 'Tes appuis politiques ont stoppé net le contrôle !';
    } else {
      next.money = Math.max(0, next.money - 300);
      next.reputation = Math.max(0, next.reputation - 4);
      next.ptaSuspicion = Math.max(0, next.ptaSuspicion - 15);
      next.legalRisk = Math.max(0, next.legalRisk - 15);
      summary = 'Amende officielle payée (-300$, -4 Rép.), dossier remis à plat.';
    }
  } else if (evt.category === 'vip_gala') {
    const girlId = evt.involvedGirlIds[0];
    if (choiceId === 'host_gala') {
      next.money += 750;
      next.reputation += 5;
      next.connection += 4;
      updateGirl(girlId, (g) => ({
        ...g,
        academy: { ...g.academy, fame: Math.min(100, g.academy.fame + 10) },
        club: {
          ...g.club,
          energy: Math.max(10, g.club.energy - 20),
          moneyEarned: g.club.moneyEarned + 750,
        },
      }));
      summary = 'Gala privé réussi : +750$, +5 Réputation, +4 Connexion !';
    } else {
      const newbie = generateStreetRecruit('club_gala', "Parrainage Gala VIP", next.day);
      newbie.stage = 'club';
      newbie.club.openness = Math.max(newbie.club.openness, 42);
      next.girls = [...next.girls, newbie];
      next.stats = { ...next.stats, totalStreetRecruits: next.stats.totalStreetRecruits + 1 };
      summary = `${newbie.fullName} a été parrainée et rejoint directement le Club !`;
    }
  }

  next.notifications = [
    {
      id: `evt-res-${Date.now()}`,
      time: `J${next.day}`,
      type: 'synergy' as const,
      message: summary,
    },
    ...next.notifications,
  ].slice(0, 40);

  return { nextState: next, summary };
}
