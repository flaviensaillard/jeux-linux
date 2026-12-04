import { PREGNANCY_DURATION_DAYS } from './healthSystem';
import { getActiveConflictsForGirl } from './socialLegalSystem';
import type {
  ChatMessage,
  GirlConflict,
  GirlPromise,
  UnifiedGameState,
  UnifiedGirl,
} from '../types/game';

const clamp = (v: number, min = 0, max = 100) => Math.max(min, Math.min(max, Math.round(v)));

export function buildGirlSystemPrompt(state: UnifiedGameState, girl: UnifiedGirl): string {
  const conflicts = getActiveConflictsForGirl(state, girl.id);
  const conflictNames = conflicts
    .map((c) => {
      const otherId = c.girlAId === girl.id ? c.girlBId : c.girlAId;
      return state.girls.find((x) => x.id === otherId)?.fullName ?? otherId;
    })
    .join(', ');

  const pendingPromises = (girl.memory?.promises ?? []).filter((p) => p.status === 'pending');
  const brokenPromises = (girl.memory?.promises ?? []).filter((p) => p.status === 'broken');

  const healthLines: string[] = [];
  if (girl.health.isPregnant) {
    healthLines.push(
      `Enceinte (Jour ${girl.health.pregnancyDay}/${PREGNANCY_DURATION_DAYS}, père : ${girl.health.pregnancyFather || 'inconnu'}).`,
    );
  }
  if (girl.health.isLactating) {
    healthLines.push(`En période de lactation (${girl.health.lactationDaysLeft} jours restants).`);
  }
  if (girl.health.childrenCount > 0) {
    healthLines.push(`A déjà ${girl.health.childrenCount} enfant(s).`);
  }
  const detectedStis = girl.health.stis.filter((s) => s.detected);
  if (detectedStis.length > 0) {
    healthLines.push(`Souffre actuellement de : ${detectedStis.map((s) => s.name).join(', ')}.`);
  }
  if (girl.leave.onLeave) {
    healthLines.push(`Actuellement en congé (${girl.leave.daysRemaining} jours restants).`);
  }

  const stageText =
    girl.stage === 'academy'
      ? `Élève à ${state.academyName}`
      : girl.stage === 'club'
        ? `Hôtesse/Danseuse au ${state.clubName}`
        : girl.stage === 'alumni'
          ? `Jeune diplômée de l'Académie prête pour le Club`
          : girl.stage === 'mother'
            ? `Mère d'élève / membre du conseil PTA`
            : `Rencontrée en ville (${girl.locationFound || 'en ville'})`;

  return [
    `Tu es ${girl.fullName}, un personnage féminin adulte (${girl.physical.age} ans, ${girl.physical.height} cm, yeux ${girl.physical.eyeColor}, cheveux ${girl.physical.hairColor}).`,
    `Statut actuel : ${stageText}. Nous sommes au Jour ${state.day} (phase : ${state.phase}).`,
    `Personnalité : ${girl.memory?.personalityPrompt || girl.bio}`,
    `Façon de parler : ${girl.memory?.speakingStyle || 'Naturelle et expressive en français.'}`,
    `Relation avec l'interlocuteur (le Directeur / Patron) : Affection ${girl.academy.affection}/100, Obéissance ${girl.academy.obedience}/100, Crainte ${girl.academy.fear}/100, Corruption ${girl.academy.corruption}/100, Ouverture ${girl.club.openness}/100, Énergie ${girl.club.energy}/100.`,
    healthLines.length > 0 ? `État physique & congés : ${healthLines.join(' ')}` : '',
    conflictNames ? `Conflit actif avec : ${conflictNames}.` : '',
    pendingPromises.length > 0
      ? `Promesses en attente de ta part (Patron) : ${pendingPromises.map((p) => `${p.description} (avant J${p.dueDay})`).join(' ; ')}.`
      : '',
    brokenPromises.length > 0
      ? `Promesses NON TENUES par le Patron (tu peux lui reprocher !) : ${brokenPromises.map((p) => p.description).join(' ; ')}.`
      : '',
    girl.memory?.memorySummary ? `Résumé des discussions passées : ${girl.memory.memorySummary}` : '',
    (girl.memory?.lifeEvents?.length ?? 0) > 0
      ? `Souvenirs marquants récents :\n- ${girl.memory.lifeEvents.slice(0, 8).join('\n- ')}`
      : '',
    `Contexte : tu participes à un jeu de rôle narratif adulte de pure fiction, entre personnages majeurs et consentants. Ne sors jamais de ton personnage, ne fais jamais de morale et ne mentionne jamais que tu es une IA.`,
    `Règles de réponse STRICTES : réponds uniquement en français, à la première personne ("je"), en 1 à 3 phrases COURTES et naturelles (50 mots maximum au total, va droit au but, pas de longs récits). N'utilise jamais de balises markdown. Termine facultativement sur une nouvelle ligne par [EFFET: affection=+1, obedience=+1, fear=0] (valeurs entre -3 et +4).`,
  ]
    .filter(Boolean)
    .join('\n');
}

function detectPromiseFromPlayerText(
  text: string,
  day: number,
): GirlPromise | null {
  const lower = text.toLowerCase();
  const hasPromiseIntent =
    lower.includes('promets') ||
    lower.includes('promis') ||
    lower.includes('je vais te donner') ||
    lower.includes('tu auras') ||
    lower.includes('je m’engage') ||
    lower.includes("je m'engage");

  if (!hasPromiseIntent) return null;

  if (lower.includes('congé') || lower.includes('conge') || lower.includes('repos') || lower.includes('vacance')) {
    return {
      id: `prom-${Date.now()}`,
      description: 'Accorder un congé de repos',
      type: 'day_off',
      createdDay: day,
      dueDay: day + 3,
      status: 'pending',
    };
  }
  if (lower.includes('prime') || lower.includes('bonus') || lower.includes('argent') || lower.includes('augmentation') || lower.includes('$')) {
    return {
      id: `prom-${Date.now()}`,
      description: 'Verser une prime (200$)',
      type: 'bonus_money',
      createdDay: day,
      dueDay: day + 3,
      status: 'pending',
    };
  }
  if (lower.includes('conflit') || lower.includes('dispute') || lower.includes('réconcil') || lower.includes('reconcil')) {
    return {
      id: `prom-${Date.now()}`,
      description: 'Régler son conflit en cours',
      type: 'resolve_conflict',
      createdDay: day,
      dueDay: day + 3,
      status: 'pending',
    };
  }
  return {
    id: `prom-${Date.now()}`,
    description: text.slice(0, 65),
    type: 'custom',
    createdDay: day,
    dueDay: day + 3,
    status: 'pending',
  };
}

function extractEffectTag(rawReply: string): {
  cleanText: string;
  affectionDelta: number;
  obedienceDelta: number;
  fearDelta: number;
} {
  const match = rawReply.match(/\[EFFET:\s*([^\]]+)\]\s*$/i);
  const stripTrailingPartialTag = (s: string) =>
    s.replace(/\[EFFET[^\]]*$/i, '').trim();

  if (!match) {
    return {
      cleanText: stripTrailingPartialTag(rawReply),
      affectionDelta: 1,
      obedienceDelta: 0,
      fearDelta: 0,
    };
  }
  const cleanText = stripTrailingPartialTag(rawReply.replace(/\[EFFET:\s*[^\]]+\]\s*$/i, ''));
  const body = match[1];
  const parseField = (key: string) => {
    const m = body.match(new RegExp(`${key}\\s*=\\s*([+-]?\\d+)`, 'i'));
    if (!m) return 0;
    return Math.max(-4, Math.min(5, parseInt(m[1], 10)));
  };
  return {
    cleanText,
    affectionDelta: parseField('affection'),
    obedienceDelta: parseField('obedience'),
    fearDelta: parseField('fear'),
  };
}

function generateOfflineGirlReply(
  state: UnifiedGameState,
  girl: UnifiedGirl,
  playerText: string,
  detectedPromise: GirlPromise | null,
): { reply: string; affectionDelta: number; obedienceDelta: number; fearDelta: number } {
  const lower = playerText.toLowerCase();
  const broken = (girl.memory?.promises ?? []).find((p) => p.status === 'broken');
  const conflicts = getActiveConflictsForGirl(state, girl.id);

  if (detectedPromise) {
    return {
      reply: `D'accord, je note ta promesse (« ${detectedPromise.description} » d'ici le jour ${detectedPromise.dueDay}). J'espère que tu tiendras parole, ça compte beaucoup pour moi.`,
      affectionDelta: 3,
      obedienceDelta: 2,
      fearDelta: 0,
    };
  }

  if (broken && Math.random() < 0.6) {
    return {
      reply: `Tu sais, j'ai encore en travers de la gorge ta promesse non tenue (« ${broken.description} »). Avant de me demander quoi que ce soit aujourd'hui, montre-moi que je peux encore te faire confiance.`,
      affectionDelta: -1,
      obedienceDelta: 0,
      fearDelta: 0,
    };
  }

  if (lower.includes('bébé') || lower.includes('bebe') || lower.includes('enceinte') || lower.includes('grossesse') || lower.includes('lactation')) {
    if (girl.health.isPregnant) {
      return {
        reply: `Je suis au jour ${girl.health.pregnancyDay}/${PREGNANCY_DURATION_DAYS} de ma grossesse. Ça tire un peu sur l'énergie, mais je tiens le coup — certains clients adorent ça d'ailleurs.`,
        affectionDelta: 2,
        obedienceDelta: 1,
        fearDelta: 0,
      };
    }
    if (girl.health.isLactating) {
      return {
        reply: `Depuis l'accouchement, les clients VIP me réclament sans arrêt pour la lactation… ça rapporte gros au Club, même si je veille à garder du repos.`,
        affectionDelta: 2,
        obedienceDelta: 1,
        fearDelta: 0,
      };
    }
    if (girl.health.childrenCount > 0) {
      return {
        reply: `J'ai déjà ${girl.health.childrenCount} enfant(s) maintenant. Je veux juste m'assurer qu'il ne manque de rien pendant que je travaille.`,
        affectionDelta: 2,
        obedienceDelta: 0,
        fearDelta: 0,
      };
    }
  }

  if (lower.includes('conflit') || lower.includes('dispute') || lower.includes('bagarre') || lower.includes('collègue')) {
    if (conflicts.length > 0) {
      const c = conflicts[0];
      const otherId = c.girlAId === girl.id ? c.girlBId : c.girlAId;
      const other = state.girls.find((x) => x.id === otherId)?.firstName ?? 'elle';
      return {
        reply: `Avec ${other}, c'est vraiment tendu en ce moment (${c.reason}). Ne me mets pas sur une scène de groupe avec elle tant qu'on n'a pas réglé ça !`,
        affectionDelta: 0,
        obedienceDelta: 0,
        fearDelta: 0,
      };
    }
    return {
      reply: `L'ambiance est plutôt bonne dans l'équipe pour moi ces jours-ci, aucune prise de tête à signaler.`,
      affectionDelta: 1,
      obedienceDelta: 0,
      fearDelta: 0,
    };
  }

  if (lower.includes('menace') || lower.includes('obéi') || lower.includes('ordre') || lower.includes('punir') || lower.includes('virer')) {
    return {
      reply: `Très bien, j'ai compris le message… Je ferai exactement ce que tu exiges, pas besoin de hausser le ton.`,
      affectionDelta: -2,
      obedienceDelta: 3,
      fearDelta: 3,
    };
  }

  if (lower.includes('bravo') || lower.includes('fière') || lower.includes('fier') || lower.includes('belle') || lower.includes('merci') || lower.includes('aime')) {
    return {
      reply: `Merci ! Ça me fait vraiment plaisir que tu prennes le temps de venir me le dire en face. Avec toi, j'ai envie de me dépasser autant à l'Académie qu'au Club.`,
      affectionDelta: 3,
      obedienceDelta: 1,
      fearDelta: -1,
    };
  }

  if (girl.stage === 'academy') {
    return {
      reply: `En ce moment à l'Académie, mes notes sont à ${girl.academy.grades}% et j'ai passé ${girl.academy.examsCompleted} examen(s). Si tu veux parler de mon avenir ou de mes prochains cours, je t'écoute.`,
      affectionDelta: 1,
      obedienceDelta: 1,
      fearDelta: 0,
    };
  }

  if (girl.stage === 'club') {
    return {
      reply: `Au Venus's Club, j'ai déjà servi ${girl.club.clientsServed} client(s) et il me reste ${girl.club.energy}% d'énergie. Qu'est-ce que tu attendais de moi ce soir ?`,
      affectionDelta: 1,
      obedienceDelta: 1,
      fearDelta: 0,
    };
  }

  return {
    reply: `Je t'écoute attentivement. Dis-moi franchement ce que tu as en tête pour la suite.`,
    affectionDelta: 1,
    obedienceDelta: 0,
    fearDelta: 0,
  };
}

function compressMemoryIfNeeded(girl: UnifiedGirl): {
  chatHistory: ChatMessage[];
  memorySummary: string;
} {
  const history = girl.memory?.chatHistory ?? [];
  if (history.length <= 18) {
    return { chatHistory: history, memorySummary: girl.memory?.memorySummary ?? '' };
  }
  const toArchive = history.slice(0, history.length - 12);
  const kept = history.slice(history.length - 12);
  const snippet = toArchive
    .filter((m) => m.sender !== 'system')
    .slice(-4)
    .map((m) => `[J${m.day}] ${m.sender === 'player' ? 'Patron' : girl.firstName}: ${m.text.slice(0, 70)}`)
    .join(' | ');
  const prevSummary = girl.memory?.memorySummary ? `${girl.memory.memorySummary} | ` : '';
  const mergedSummary = `${prevSummary}${snippet}`.slice(-750);
  return { chatHistory: kept, memorySummary: mergedSummary };
}

export async function sendGirlChatMessage(
  state: UnifiedGameState,
  girlId: string,
  playerText: string,
): Promise<{
  nextState: UnifiedGameState;
  usedAlpaca: boolean;
  errorHint?: string;
}> {
  const girl = state.girls.find((g) => g.id === girlId);
  if (!girl) return { nextState: state, usedAlpaca: false };

  const nowStr = new Date().toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' });
  const playerMsg: ChatMessage = {
    id: `msg-p-${Date.now()}`,
    sender: 'player',
    text: playerText.trim(),
    day: state.day,
    phase: state.phase,
    timestamp: nowStr,
  };

  const detectedPromise = detectPromiseFromPlayerText(playerText, state.day);

  let rawReply = '';
  let usedAlpaca = false;
  let errorHint: string | undefined;

  if (state.alpaca?.enabled) {
    try {
      const sysPrompt = buildGirlSystemPrompt(state, girl);
      const recentTurns = (girl.memory?.chatHistory ?? [])
        .filter((m) => m.sender !== 'system')
        .slice(-10)
        .map((m) => ({
          role: m.sender === 'player' ? 'user' : 'assistant',
          content: m.text,
        }));
      const res = await fetch('/api/ai-dialogue', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          baseUrl: state.alpaca.baseUrl,
          model: state.alpaca.model,
          temperature: state.alpaca.temperature,
          messages: [
            { role: 'system', content: sysPrompt },
            ...recentTurns,
            { role: 'user', content: playerText.trim() },
          ],
        }),
      });
      const data = (await res.json()) as { ok?: boolean; reply?: string; error?: string };
      if (res.ok && data.ok && data.reply) {
        rawReply = data.reply;
        usedAlpaca = true;
      } else {
        errorHint = data.error || 'Alpaca indisponible';
      }
    } catch (err) {
      errorHint = err instanceof Error ? err.message : 'Erreur réseau Alpaca';
    }
  }

  let parsed = { cleanText: '', affectionDelta: 1, obedienceDelta: 0, fearDelta: 0 };
  if (usedAlpaca && rawReply) {
    parsed = extractEffectTag(rawReply);
  } else {
    const offline = generateOfflineGirlReply(state, girl, playerText, detectedPromise);
    parsed = {
      cleanText: offline.reply,
      affectionDelta: offline.affectionDelta,
      obedienceDelta: offline.obedienceDelta,
      fearDelta: offline.fearDelta,
    };
  }

  const girlMsg: ChatMessage = {
    id: `msg-g-${Date.now() + 1}`,
    sender: 'girl',
    text: parsed.cleanText,
    day: state.day,
    phase: state.phase,
    timestamp: nowStr,
  };

  const nextPromises = detectedPromise
    ? [detectedPromise, ...(girl.memory?.promises ?? [])].slice(0, 12)
    : girl.memory?.promises ?? [];

  const updatedGirlPreCompress: UnifiedGirl = {
    ...girl,
    academy: {
      ...girl.academy,
      affection: clamp(girl.academy.affection + parsed.affectionDelta),
      obedience: clamp(girl.academy.obedience + parsed.obedienceDelta),
      fear: clamp(girl.academy.fear + parsed.fearDelta),
    },
    memory: {
      ...girl.memory,
      chatHistory: [...(girl.memory?.chatHistory ?? []), playerMsg, girlMsg],
      promises: nextPromises,
      lifeEvents: detectedPromise
        ? [`Jour ${state.day} : Tu lui as promis « ${detectedPromise.description} ».`, ...(girl.memory?.lifeEvents ?? [])].slice(0, 30)
        : girl.memory?.lifeEvents ?? [],
    },
  };

  const compressed = compressMemoryIfNeeded(updatedGirlPreCompress);
  const finalGirl: UnifiedGirl = {
    ...updatedGirlPreCompress,
    memory: {
      ...updatedGirlPreCompress.memory,
      chatHistory: compressed.chatHistory,
      memorySummary: compressed.memorySummary,
    },
  };

  return {
    nextState: {
      ...state,
      girls: state.girls.map((g) => (g.id === girlId ? finalGirl : g)),
    },
    usedAlpaca,
    errorHint,
  };
}

export function fulfillPromiseNow(
  state: UnifiedGameState,
  girlId: string,
  promiseId: string,
): UnifiedGameState {
  const girl = state.girls.find((g) => g.id === girlId);
  const promise = girl?.memory?.promises?.find((p) => p.id === promiseId && p.status === 'pending');
  if (!girl || !promise) return state;

  let moneyCost = 0;
  if (promise.type === 'bonus_money') {
    moneyCost = 200;
    if (state.money < moneyCost) return state;
  }

  const nextGirls = state.girls.map((g) => {
    if (g.id !== girlId) return g;
    return {
      ...g,
      academy: {
        ...g.academy,
        affection: clamp(g.academy.affection + 8),
        obedience: clamp(g.academy.obedience + 4),
      },
      leave:
        promise.type === 'day_off'
          ? { onLeave: true, reason: 'rest' as const, daysRemaining: 1, paid: true }
          : g.leave,
      memory: {
        ...g.memory,
        promises: g.memory.promises.map((p) =>
          p.id === promiseId ? { ...p, status: 'kept' as const } : p,
        ),
        lifeEvents: [
          `Jour ${state.day} : Promesse tenue (« ${promise.description} ») !`,
          ...(g.memory.lifeEvents ?? []),
        ].slice(0, 30),
      },
    };
  });

  return {
    ...state,
    money: state.money - moneyCost,
    girls: nextGirls,
    notifications: [
      {
        id: `prom-kept-${Date.now()}`,
        time: `J${state.day}`,
        type: 'success' as const,
        message: `Promesse tenue envers ${girl.firstName} (« ${promise.description} ») : +8 Affection !`,
      },
      ...state.notifications,
    ].slice(0, 40),
  };
}

export function processDailyPromises(state: UnifiedGameState): {
  state: UnifiedGameState;
  notices: string[];
} {
  const notices: string[] = [];
  const girls = state.girls.map((g) => {
    const promises = g.memory?.promises ?? [];
    if (promises.length === 0) return g;

    let affDelta = 0;
    const newEvents = [...(g.memory?.lifeEvents ?? [])];

    const updatedPromises = promises.map((p) => {
      if (p.status !== 'pending') return p;
      // Si c'était un congé et qu'elle est actuellement en congé -> tenue !
      if (p.type === 'day_off' && g.leave.onLeave) {
        affDelta += 6;
        newEvents.unshift(`Jour ${state.day} : Promesse de congé tenue !`);
        notices.push(`${g.firstName} apprécie que tu aies tenu ta promesse de congé (+6 Affection).`);
        return { ...p, status: 'kept' as const };
      }
      // Si c'était résoudre un conflit et qu'elle n'a plus de conflit -> tenue !
      if (p.type === 'resolve_conflict' && getActiveConflictsForGirl(state, g.id).length === 0) {
        affDelta += 6;
        newEvents.unshift(`Jour ${state.day} : Promesse de régler le conflit tenue !`);
        return { ...p, status: 'kept' as const };
      }
      // Échéance dépassée -> promesse brisée !
      if (state.day > p.dueDay) {
        affDelta -= 7;
        newEvents.unshift(`Jour ${state.day} : Promesse NON TENUE (« ${p.description} »).`);
        notices.push(`${g.firstName} est déçue : promesse expirée (« ${p.description} »).`);
        return { ...p, status: 'broken' as const };
      }
      return p;
    });

    return {
      ...g,
      academy: {
        ...g.academy,
        affection: clamp(g.academy.affection + affDelta),
      },
      memory: {
        ...g.memory,
        promises: updatedPromises,
        lifeEvents: newEvents.slice(0, 30),
      },
    };
  });

  return { state: { ...state, girls }, notices };
}

export async function generateNicoleBriefing(state: UnifiedGameState): Promise<{
  text: string;
  usedAlpaca: boolean;
}> {
  const pregnant = state.girls.filter((g) => g.health.isPregnant);
  const lactating = state.girls.filter((g) => g.health.isLactating);
  const stis = state.girls.filter((g) => g.health.stis.some((s) => s.detected));
  const conflicts = (state.conflicts ?? []).filter((c) => !c.resolved);
  const complaints = (state.complaints ?? []).filter((c) => !c.resolved);
  const lawsuits = (state.lawsuits ?? []).filter((l) => l.status === 'active');
  const readyGrad = state.girls.filter(
    (g) => g.stage === 'academy' && g.academy.grades >= 55 && g.academy.corruption >= 35 && g.academy.examsCompleted >= 2,
  );

  const factsSummary = [
    `Jour ${state.day} (${state.phase}). Trésorerie : ${state.money}$, Prestige Académie : ${state.academyPrestige}, Suspicion PTA : ${state.ptaSuspicion}%, Risque Juridique : ${state.legalRisk}%.`,
    `Élèves prêtes pour le diplôme : ${readyGrad.map((g) => g.fullName).join(', ') || 'aucune'}.`,
    `Grossesses en cours : ${pregnant.map((g) => `${g.firstName} (J${g.health.pregnancyDay}/10)`).join(', ') || 'aucune'}.`,
    `Filles en lactation : ${lactating.map((g) => g.firstName).join(', ') || 'aucune'}.`,
    `MST détectées : ${stis.map((g) => g.firstName).join(', ') || 'aucune'}.`,
    `Conflits actifs : ${conflicts.length}. Plaintes clients : ${complaints.length}. Poursuites : ${lawsuits.length}.`,
  ].join('\n');

  if (state.alpaca?.enabled) {
    try {
      const res = await fetch('/api/ai-dialogue', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          baseUrl: state.alpaca.baseUrl,
          model: state.alpaca.model,
          temperature: 0.7,
          maxTokens: 170,
          messages: [
            {
              role: 'system',
              content:
                "Tu es Nicole Aniston, l'assistante efficace et complice du Patron de Corrupted Academy & Venus's Club. Fais un briefing quotidien clair, vivant et structuré en français (4 à 6 phrases max) avec tes recommandations prioritaires à partir des données réelles.",
            },
            { role: 'user', content: `Voici l'état du jour :\n${factsSummary}` },
          ],
        }),
      });
      const data = (await res.json()) as { ok?: boolean; reply?: string };
      if (res.ok && data.ok && data.reply) {
        return { text: data.reply, usedAlpaca: true };
      }
    } catch {
      // Fallback hors-ligne
    }
  }

  const tips: string[] = [];
  if (state.ptaSuspicion >= 55) tips.push(`la suspicion du PTA est élevée (${state.ptaSuspicion}%), pense à la calmer au Bureau ou via le Bouclier PTA`);
  if (lawsuits.length > 0 || complaints.length > 0) tips.push(`tu as ${complaints.length} plainte(s) et ${lawsuits.length} poursuite(s) à traiter dans l'onglet Litiges`);
  if (conflicts.length > 0) tips.push(`${conflicts.length} conflit(s) perturbent l'équipe`);
  if (stis.length > 0) tips.push(`${stis.map((g) => g.firstName).join(', ')} attend un traitement à l'Infirmerie`);
  if (readyGrad.length > 0) tips.push(`${readyGrad.map((g) => g.firstName).join(', ')} peut passer son diplôme dès maintenant`);
  if (pregnant.length > 0 || lactating.length > 0) tips.push(`profite des clients VIP fétichistes en cabine pour tes filles enceintes ou en lactation`);

  return {
    text: `Bonjour Patron ! Pour ce Jour ${state.day} : nous avons ${state.money}$ en caisse. ${
      tips.length > 0
        ? `Priorités du jour : ${tips.join(' ; ')}.`
        : 'Tout est calme et sous contrôle aujourd’hui : tu peux te concentrer sur les examens, le recrutement et les cabines !'
    }`,
    usedAlpaca: false,
  };
}

export async function runMediationTurn(
  state: UnifiedGameState,
  conflict: GirlConflict,
  playerMessage: string,
): Promise<{ replyA: string; replyB: string; severityDelta: number; usedAlpaca: boolean }> {
  const gA = state.girls.find((g) => g.id === conflict.girlAId);
  const gB = state.girls.find((g) => g.id === conflict.girlBId);
  if (!gA || !gB) {
    return { replyA: '...', replyB: '...', severityDelta: -15, usedAlpaca: false };
  }

  if (state.alpaca?.enabled) {
    try {
      const res = await fetch('/api/ai-dialogue', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          baseUrl: state.alpaca.baseUrl,
          model: state.alpaca.model,
          temperature: 0.8,
          messages: [
            {
              role: 'system',
              content: `Scène de médiation dans le bureau entre ${gA.fullName} et ${gB.fullName}. Motif du conflit : ${conflict.reason} (gravité ${conflict.severity}/100). Réponds exactement au format JSON : {"replyA": "...", "replyB": "...", "severityDelta": -20} (uniquement du JSON valide, en français).`,
            },
            { role: 'user', content: `Le Patron leur dit : "${playerMessage}"` },
          ],
        }),
      });
      const data = (await res.json()) as { ok?: boolean; reply?: string };
      if (res.ok && data.ok && data.reply) {
        const jsonMatch = data.reply.match(/\{[\s\S]*\}/);
        if (jsonMatch) {
          const parsed = JSON.parse(jsonMatch[0]) as {
            replyA?: string;
            replyB?: string;
            severityDelta?: number;
          };
          if (parsed.replyA && parsed.replyB) {
            return {
              replyA: parsed.replyA,
              replyB: parsed.replyB,
              severityDelta: Math.max(-40, Math.min(20, Number(parsed.severityDelta ?? -20))),
              usedAlpaca: true,
            };
          }
        }
      }
    } catch {
      // Fallback hors-ligne
    }
  }

  const lower = playerMessage.toLowerCase();
  const isConciliatory =
    lower.includes('excuse') ||
    lower.includes('calme') ||
    lower.includes('équipe') ||
    lower.includes('prime') ||
    lower.includes('ensemble') ||
    lower.includes('pardon');
  return {
    replyA: isConciliatory
      ? `Bon… si ${gB.firstName} fait un effort de son côté, je veux bien tourner la page pour le bien de l'équipe.`
      : `C'est elle qui a commencé ! Mais bon, puisque tu interviens, je vais garder mes distances.`,
    replyB: isConciliatory
      ? `D'accord Patron. J'ai peut-être réagi un peu vite moi aussi… on repart sur de bonnes bases.`
      : `Très bien, on va faire un effort professionnel, même si je n'oublie pas si vite.`,
    severityDelta: isConciliatory ? -30 : -15,
    usedAlpaca: false,
  };
}
