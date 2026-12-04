import type {
  AcademyStats,
  BodyType,
  BustType,
  ClubStats,
  EyeColor,
  GirlConsents,
  GirlHealthState,
  GirlLeaveState,
  GirlMemoryState,
  HairColor,
  PhysicalProfile,
  SkinComplexion,
  Specialty,
  UnifiedGirl,
} from '../types/game';

export function createDefaultGirlHealth(): GirlHealthState {
  return {
    contraception: 'condoms',
    isPregnant: false,
    pregnancyDay: 0,
    pregnancyConfirmed: false,
    isLactating: false,
    lactationDaysLeft: 0,
    childrenCount: 0,
    babies: [],
    stis: [],
  };
}

export function createDefaultGirlLeave(): GirlLeaveState {
  return {
    onLeave: false,
    daysRemaining: 0,
    paid: true,
  };
}

export function createDefaultGirlMemory(fullName: string, bio: string): GirlMemoryState {
  return {
    personalityPrompt: `Tu incarnes ${fullName}. ${bio}`,
    speakingStyle: 'Naturelle, expressive, tutoie le directeur/patron selon son affection.',
    lifeEvents: [],
    memorySummary: '',
    chatHistory: [],
    promises: [],
  };
}

export function ensureGirlDefaults(g: UnifiedGirl): UnifiedGirl {
  return {
    ...g,
    health: g.health ?? createDefaultGirlHealth(),
    leave: g.leave ?? createDefaultGirlLeave(),
    relationships: g.relationships ?? {},
    memory: g.memory ?? createDefaultGirlMemory(g.fullName, g.bio),
  };
}

const clamp = (v: number, min = 0, max = 100) => Math.max(min, Math.min(max, Math.round(v)));

export function getDominantSpecialty(club: Pick<ClubStats, 'dancing' | 'posing' | 'foreplay' | 'oral' | 'sex' | 'group'>): Specialty {
  const entries: [Specialty, number][] = [
    ['DANCING', club.dancing],
    ['POSING', club.posing],
    ['FOREPLAY', club.foreplay],
    ['ORAL', club.oral],
    ['SEX', club.sex],
    ['GROUP', club.group],
  ];
  entries.sort((a, b) => b[1] - a[1]);
  return entries[0][0];
}

/**
 * Calcule des stats Club parfaitement cohérentes à partir des stats et traits de Corrupted Academy.
 * Utilisé en temps réel pour prévisualiser le potentiel Club d'une élève, et lors de son Diplôme / Recrutement.
 */
export function computeClubStatsFromAcademy(
  academy: AcademyStats,
  physical: PhysicalProfile,
  existingClub?: Partial<ClubStats>,
): { club: ClubStats; consents: GirlConsents; breakdown: Record<string, string> } {
  const traits = new Set(physical.traits);
  const traitBonusOpenness =
    (traits.has('cum_slut') ? 10 : 0) +
    (traits.has('anal_slut') ? 10 : 0) +
    (traits.has('cum_dumpster') ? 15 : 0) +
    (traits.has('exhibitionist') ? 8 : 0);

  const openness = clamp(
    0.52 * academy.corruption +
      0.28 * academy.naturism +
      0.12 * academy.affection +
      0.08 * academy.obedience +
      traitBonusOpenness,
  );

  const dancing = clamp(
    0.42 * academy.discipline +
      0.33 * academy.motivation +
      0.25 * (100 - academy.fear),
  );

  const posing = clamp(
    0.48 * academy.naturism +
      0.34 * academy.shootProficiency +
      0.18 * academy.fame,
  );

  const foreplay = clamp(
    0.45 * academy.corruption +
      0.3 * academy.affection +
      0.25 * academy.shootAcceptance,
  );

  const oral = clamp(
    0.58 * academy.corruption +
      0.22 * academy.obedience +
      0.2 * academy.shootAcceptance +
      (traits.has('cum_slut') ? 12 : 0),
  );

  const sex = clamp(
    0.64 * academy.corruption +
      0.2 * academy.affection +
      0.16 * academy.obedience +
      (traits.has('anal_slut') ? 10 : 0),
  );

  const group = clamp(
    openness >= 35
      ? 0.55 * academy.corruption + 0.25 * academy.fame + 0.2 * academy.naturism
      : 0.2 * academy.corruption,
  );

  const popularity = clamp(
    0.55 * academy.fame +
      0.25 * academy.grades +
      0.2 * academy.affection +
      (academy.graduatedWithHonors ? 12 : 0),
  );

  const specialSkill = Math.max(
    1,
    Math.min(10, Math.round((academy.grades + academy.shootProficiency + academy.discipline) / 30)),
  );

  const mergedClub: ClubStats = {
    openness: Math.max(existingClub?.openness ?? 0, openness),
    dancing: Math.max(existingClub?.dancing ?? 0, dancing),
    posing: Math.max(existingClub?.posing ?? 0, posing),
    foreplay: Math.max(existingClub?.foreplay ?? 0, foreplay),
    oral: Math.max(existingClub?.oral ?? 0, oral),
    sex: Math.max(existingClub?.sex ?? 0, sex),
    group: Math.max(existingClub?.group ?? 0, group),
    popularity: Math.max(existingClub?.popularity ?? 0, popularity),
    energy: existingClub?.energy ?? 100,
    maxEnergy: existingClub?.maxEnergy ?? 100,
    specialSkill,
    specialty: 'DANCING',
    moneyEarned: existingClub?.moneyEarned ?? 0,
    clientsServed: existingClub?.clientsServed ?? 0,
  };
  mergedClub.specialty = getDominantSpecialty(mergedClub);

  const o = mergedClub.openness;
  const hasBigBust = physical.bustType === 'BIG' || physical.bustType === 'VERY_BIG';

  const consents: GirlConsents = {
    doDance: true,
    doDanceCloser: o >= 6,
    doDanceTopless: o >= 12 || academy.naturism >= 25,
    doPoseNaked: o >= 18 || academy.naturism >= 35,
    doSoloFingering: o >= 24,
    doToysMasturbation: o >= 30,
    doHandjob: o >= 34 || academy.corruption >= 35,
    doFootjob: o >= 40,
    doTitsjob: (o >= 45 && (hasBigBust || physical.bustType === 'MEDIUM')) || traits.has('tit_lover'),
    doBlowjob: o >= 50 || academy.corruption >= 50,
    doDeepthroat: o >= 56,
    doFacefuck: o >= 62,
    doFacingVaginal: o >= 66 || academy.corruption >= 65,
    doBackVaginal: o >= 72,
    doAnal: o >= 78 || traits.has('anal_slut'),
    doThreesome: o >= 83,
    doFoursome: o >= 88,
    doOrgy: o >= 94,
    doBodyCumshot: o >= 35,
    doTitsCumshot: o >= 45,
    doFacial: o >= 50 || traits.has('cum_slut'),
    doSwallow: o >= 60 || traits.has('cum_slut'),
    doCreampie: o >= 72,
    doAnalCreampie: o >= 83 || traits.has('anal_slut'),
    doThreesomeFinish: o >= 88,
    doGroupFinish: o >= 94,
  };

  const breakdown = {
    Ouverture: `52% Corruption (${academy.corruption}) + 28% Naturisme (${academy.naturism}) + 12% Affection (${academy.affection}) + 8% Obéissance (${academy.obedience}) + Traits (+${traitBonusOpenness})`,
    Danse: `42% Discipline (${academy.discipline}) + 33% Motivation (${academy.motivation}) + 25% Sang-froid (${100 - academy.fear})`,
    Pose: `48% Naturisme (${academy.naturism}) + 34% Shooting (${academy.shootProficiency}) + 18% Notoriété (${academy.fame})`,
    Préliminaires: `45% Corruption + 30% Affection + 25% Acceptation Shoot (${academy.shootAcceptance})`,
    Oral: `58% Corruption + 22% Obéissance + 20% Acceptation Shoot`,
    Sexe: `64% Corruption + 20% Affection + 16% Obéissance`,
    Groupe: `55% Corruption + 25% Notoriété + 20% Naturisme (seuil Ouverture ≥ 35)`,
    Popularité: `55% Notoriété + 25% Notes (${academy.grades}) + 20% Affection`,
  };

  return { club: mergedClub, consents, breakdown };
}

/**
 * Calcule des stats Académie cohérentes si une fille vient d'abord de Club-liberté ou d'un GirlPack Club.
 */
export function computeAcademyStatsFromClub(club: ClubStats): AcademyStats {
  return {
    affection: clamp(club.openness * 0.4 + club.popularity * 0.3 + 20),
    corruption: clamp(club.openness * 0.85 + club.sex * 0.15),
    discipline: clamp(club.dancing * 0.5 + club.specialSkill * 5),
    fear: clamp(Math.max(5, 35 - club.openness * 0.3)),
    intellect: clamp(35 + club.specialSkill * 5),
    naturism: clamp(club.posing * 0.65 + club.openness * 0.35),
    grades: clamp(40 + club.specialSkill * 5),
    fame: clamp(club.popularity),
    shootProficiency: clamp(club.posing * 0.8 + 10),
    shootAcceptance: clamp(club.openness * 0.9),
    tolerance: 90,
    arousal: 0,
    motivation: clamp(45 + club.dancing * 0.3),
    obedience: clamp(30 + club.openness * 0.5),
    examsCompleted: 0,
    daysEnrolled: 0,
  };
}

/**
 * Remise Alumni quand une fille a été diplômée de l'Académie :
 * -50 % sur son coût en argent, et -100 % si elle atteint Affection >= 65 & Corruption >= 55 !
 */
export function computeClubRecruitmentCost(girl: UnifiedGirl): {
  money: number;
  reputation: number;
  influence: number;
  connection: number;
  isFreeAlumni: boolean;
} {
  if (girl.stage === 'alumni') {
    const isFree = girl.academy.affection >= 65 && girl.academy.corruption >= 55;
    if (isFree) {
      return { money: 0, reputation: 0, influence: 0, connection: 0, isFreeAlumni: true };
    }
    return {
      money: Math.round(girl.moneyCost * 0.5),
      reputation: Math.max(0, Math.floor(girl.reputationCost * 0.5)),
      influence: Math.max(0, Math.floor(girl.influenceCost * 0.5)),
      connection: Math.max(0, Math.floor(girl.connectionCost * 0.5)),
      isFreeAlumni: false,
    };
  }
  return {
    money: girl.moneyCost,
    reputation: girl.reputationCost,
    influence: girl.influenceCost,
    connection: girl.connectionCost,
    isFreeAlumni: false,
  };
}

export function getPortraitForOpenness(girl: UnifiedGirl, context: 'academy' | 'club' = 'club'): string {
  const o = context === 'academy' ? Math.max(girl.academy.corruption, girl.academy.naturism) : girl.club.openness;
  if (context === 'academy') {
    if (o >= 80 && girl.portraits.bare) return girl.portraits.bare;
    if (o >= 55 && girl.portraits.topless) return girl.portraits.topless;
    if (o >= 35 && girl.portraits.underwear) return girl.portraits.underwear;
    if (o >= 20 && girl.portraits.bikini) return girl.portraits.bikini;
    return girl.portraits.clothed || girl.portraits.portrait || '/assets/club/ui/client_01.webp';
  }
  if (o >= 85 && girl.portraits.portrait100) return girl.portraits.portrait100;
  if (o >= 65 && girl.portraits.portrait75) return girl.portraits.portrait75;
  if (o >= 40 && girl.portraits.portrait50) return girl.portraits.portrait50;
  if (o >= 20 && girl.portraits.portrait25) return girl.portraits.portrait25;
  return girl.portraits.portrait || girl.portraits.clothed || '/assets/club/ui/client_01.webp';
}

export function isEligibleForGraduation(girl: UnifiedGirl): { eligible: boolean; reasons: string[] } {
  const reasons: string[] = [];
  if (girl.academy.grades < 55) reasons.push(`Notes ${girl.academy.grades}/55`);
  if (girl.academy.corruption < 35) reasons.push(`Corruption ${girl.academy.corruption}/35`);
  if (girl.academy.examsCompleted < 2) reasons.push(`Examens ${girl.academy.examsCompleted}/2`);
  return { eligible: reasons.length === 0, reasons };
}

/**
/**
 * Importe un JSON CorruptedSchool (girl_config.json), Club-liberté (Description.json),
 * une fiche disque (`fiche.json` / `corrupted-club-unified-v2`) ou `corrupted-club-unified-v1`.
 */
export function parseImportedGirlPack(rawJson: string, bioText = ''): UnifiedGirl {
  const data = JSON.parse(rawJson);

  // Format unifié v1 ou v2 (fiche.json sur disque)
  if ((data.format === 'corrupted-club-unified-v1' || data.format === 'corrupted-club-unified-v2') && data.girl) {
    const g = data.girl as UnifiedGirl;
    const synced = computeClubStatsFromAcademy(g.academy, g.physical, g.club);
    return ensureGirlDefaults({
      ...g,
      fullName: `${g.firstName} ${g.lastName}`.trim() || g.fullName,
      club: synced.club,
      consents: synced.consents,
    });
  }

  // Fiche simplifiée directe sur disque (sans wrapper `{ format, girl }`, ou avec `physical` directement)
  if (data.firstName && data.physical && (data.academy || data.club)) {
    const partial = data as Partial<UnifiedGirl>;
    const physical: PhysicalProfile = {
      age: Number(partial.physical?.age ?? 20),
      height: Number(partial.physical?.height ?? 165),
      bustType: partial.physical?.bustType ?? 'MEDIUM',
      eyeColor: partial.physical?.eyeColor ?? 'BROWN',
      hairColor: partial.physical?.hairColor ?? 'BRUNETTE',
      bodyType: partial.physical?.bodyType ?? 'AVERAGE',
      skinComplexion: partial.physical?.skinComplexion ?? 'LIGHT',
      traits: Array.isArray(partial.physical?.traits) ? partial.physical!.traits : [],
    };
    const academy: AcademyStats = {
      affection: 15,
      corruption: 10,
      discipline: 15,
      fear: 15,
      intellect: 35,
      naturism: 15,
      grades: 40,
      fame: 10,
      shootProficiency: 15,
      shootAcceptance: 15,
      tolerance: 100,
      arousal: 0,
      motivation: 45,
      obedience: 20,
      examsCompleted: 0,
      daysEnrolled: 1,
      ...(partial.academy ?? {}),
    };
    const synced = computeClubStatsFromAcademy(academy, physical, partial.club);
    const fullName = `${partial.firstName} ${partial.lastName ?? ''}`.trim();
    return ensureGirlDefaults({
      id: partial.id || fullName.toLowerCase().replace(/[^a-z0-9]+/g, '_'),
      firstName: partial.firstName!,
      lastName: partial.lastName ?? '',
      fullName,
      origin: partial.origin ?? 'custom_pack',
      stage: partial.stage ?? 'academy',
      bio: bioText || partial.bio || `${fullName}`,
      locationFound: partial.locationFound,
      physical,
      academy,
      club: synced.club,
      consents: partial.consents ? { ...synced.consents, ...partial.consents } : synced.consents,
      portraits: partial.portraits ?? {
        clothed: '/assets/academy/girls/elsa_jean/clothed.webp',
      },
      moneyCost: partial.moneyCost ?? 800,
      reputationCost: partial.reputationCost ?? 0,
      influenceCost: partial.influenceCost ?? 0,
      connectionCost: partial.connectionCost ?? 0,
      inLottery: partial.inLottery ?? false,
      revealedInScrambled: partial.revealedInScrambled ?? true,
      schedule: partial.schedule ?? { morning: 'rest', evening: 'work', night: 'rest' },
      backOfficeRole: partial.backOfficeRole ?? 'none',
      equippedCostumeId: partial.equippedCostumeId ?? null,
      alumniDiscountApplied: partial.alumniDiscountApplied ?? false,
      lessonsTakenToday: partial.lessonsTakenToday ?? 0,
      daughterId: partial.daughterId,
      videoFolderAcademy: partial.videoFolderAcademy,
      videoFolderClub: partial.videoFolderClub,
      health: partial.health ?? createDefaultGirlHealth(),
      leave: partial.leave ?? createDefaultGirlLeave(),
      relationships: partial.relationships ?? {},
      memory: partial.memory ?? createDefaultGirlMemory(fullName, bioText || partial.bio || ''),
      diskFolder: partial.diskFolder,
    });
  }

  // Format CorruptedSchool girl_config.json
  if (data.first_name || data.id) {
    const traits: string[] = Array.isArray(data.traits) ? data.traits : [];
    const hairColor: HairColor = traits.includes('blonde_hair')
      ? 'BLOND'
      : traits.includes('red_hair')
        ? 'RED'
        : traits.includes('black_hair')
          ? 'BLACK'
          : 'BRUNETTE';
    const eyeColor: EyeColor = traits.includes('blue_eyes')
      ? 'BLUE'
      : traits.includes('green_eyes')
        ? 'GREEN'
        : 'BROWN';
    const bustType: BustType = traits.includes('big_boobs')
      ? 'BIG'
      : traits.includes('small_boobs')
        ? 'SMALL'
        : 'MEDIUM';
    const skinComplexion: SkinComplexion = traits.includes('black')
      ? 'DARK'
      : traits.includes('latina')
        ? 'OLIVE'
        : 'LIGHT';

    const physical: PhysicalProfile = {
      age: data.age ?? 19,
      height: data.height ?? 165,
      bustType,
      eyeColor,
      hairColor,
      bodyType: 'AVERAGE',
      skinComplexion,
      traits,
    };

    const academy: AcademyStats = {
      affection: 15,
      corruption: 10,
      discipline: 15,
      fear: 15,
      intellect: 30,
      naturism: 10,
      grades: 35,
      fame: 10,
      shootProficiency: 15,
      shootAcceptance: 15,
      tolerance: 100,
      arousal: 0,
      motivation: 40,
      obedience: 20,
      examsCompleted: 0,
      daysEnrolled: 0,
    };

    const { club, consents } = computeClubStatsFromAcademy(academy, physical);
    const fullName = `${data.first_name ?? 'Nouvelle'} ${data.last_name ?? 'Recrue'}`.trim();

    return {
      id: data.id || fullName.toLowerCase().replace(/[^a-z0-9]+/g, '_'),
      firstName: data.first_name ?? fullName.split(' ')[0],
      lastName: data.last_name ?? fullName.split(' ').slice(1).join(' '),
      fullName,
      origin: 'custom_pack',
      stage: 'academy',
      bio: bioText || `${fullName} est issue d'un GirlPack Corrupted Academy importé.`,
      physical,
      academy,
      club,
      consents,
      portraits: {
        clothed: '/assets/academy/girls/elsa_jean/clothed.webp',
        bikini: '/assets/academy/girls/elsa_jean/bikini.webp',
        underwear: '/assets/academy/girls/elsa_jean/underwear.webp',
        topless: '/assets/academy/girls/elsa_jean/topless.webp',
        bare: '/assets/academy/girls/elsa_jean/bare.webp',
      },
      moneyCost: 800,
      reputationCost: 0,
      influenceCost: 0,
      connectionCost: 0,
      inLottery: false,
      revealedInScrambled: true,
      schedule: { morning: 'rest', evening: 'work', night: 'rest' },
      backOfficeRole: 'none',
      equippedCostumeId: null,
      alumniDiscountApplied: false,
      lessonsTakenToday: 0,
      health: createDefaultGirlHealth(),
      leave: createDefaultGirlLeave(),
      relationships: {},
      memory: createDefaultGirlMemory(fullName, bioText || `${fullName} est issue d'un GirlPack Corrupted Academy importé.`),
    };
  }

  // Format Club-liberté Description.json
  const name = String(data.name || 'Nouvelle Recrue');
  const [firstName, ...rest] = name.split(' ');
  const lastName = rest.join(' ');
  const norm = <T extends string>(val: string | undefined, fallback: T): T =>
    (val ? val.toUpperCase().replace(/\s+/g, '_') : fallback) as T;

  const physical: PhysicalProfile = {
    age: Number(data.age || 22),
    height: Number(data.height || 165),
    bustType: norm<BustType>(data.bustType, 'MEDIUM'),
    eyeColor: norm<EyeColor>(data.eyeColor, 'BROWN'),
    hairColor: norm<HairColor>(data.hairColor, 'BRUNETTE'),
    bodyType: norm<BodyType>(data.bodyType, 'AVERAGE'),
    skinComplexion: norm<SkinComplexion>(data.skinComplexion, 'LIGHT'),
    traits: [
      `${norm(data.hairColor, 'BRUNETTE').toLowerCase()}_hair`,
      `${norm(data.eyeColor, 'BROWN').toLowerCase()}_eyes`,
    ],
  };

  const club: ClubStats = {
    openness: Number(data.openness ?? 15),
    dancing: Number(data.dancing ?? 15),
    posing: Number(data.posing ?? 15),
    foreplay: Number(data.foreplay ?? 10),
    oral: Number(data.oral ?? 10),
    sex: Number(data.sex ?? 5),
    group: Number(data.group ?? 0),
    popularity: Number(data.popularity ?? 10),
    energy: 100,
    maxEnergy: 100,
    specialSkill: Number(data.specialSkill ?? 3),
    specialty: 'DANCING',
    moneyEarned: 0,
    clientsServed: 0,
  };
  club.specialty = getDominantSpecialty(club);

  const academy = computeAcademyStatsFromClub(club);
  const consents: GirlConsents = {
    doDance: Boolean(data.doDance ?? true),
    doDanceCloser: Boolean(data.doDanceCloser ?? true),
    doDanceTopless: Boolean(data.doDanceTopless ?? false),
    doPoseNaked: Boolean(data.doPoseNaked ?? false),
    doSoloFingering: Boolean(data.doSoloFingering ?? false),
    doToysMasturbation: Boolean(data.doToysMasturbation ?? false),
    doHandjob: Boolean(data.doHandjob ?? false),
    doFootjob: Boolean(data.doFootjob ?? false),
    doTitsjob: Boolean(data.doTitsjob ?? false),
    doBlowjob: Boolean(data.doBlowjob ?? false),
    doDeepthroat: Boolean(data.doDeepthroat ?? false),
    doFacefuck: Boolean(data.doFacefuck ?? false),
    doFacingVaginal: Boolean(data.doFacingVaginal ?? false),
    doBackVaginal: Boolean(data.doBackVaginal ?? false),
    doAnal: Boolean(data.doAnal ?? false),
    doThreesome: Boolean(data.doThreesome ?? false),
    doFoursome: Boolean(data.doFoursome ?? false),
    doOrgy: Boolean(data.doOrgy ?? false),
    doBodyCumshot: Boolean(data.doBodyCumshot ?? false),
    doTitsCumshot: Boolean(data.doTitsCumshot ?? false),
    doFacial: Boolean(data.doFacial ?? false),
    doSwallow: Boolean(data.doSwallow ?? false),
    doCreampie: Boolean(data.doCreampie ?? false),
    doAnalCreampie: Boolean(data.doAnalCreampie ?? false),
    doThreesomeFinish: Boolean(data.doThreesomeFinish ?? false),
    doGroupFinish: Boolean(data.doGroupFinish ?? false),
  };

  return {
    id: name.toLowerCase().replace(/[^a-z0-9]+/g, '_'),
    firstName,
    lastName,
    fullName: name,
    origin: 'custom_pack',
    stage: 'street',
    bio: bioText || `${name} provient d'un GirlPack Venus's Club importé.`,
    physical,
    academy,
    club,
    consents,
    portraits: {
      clothed: '/assets/club/girls/piper_perri/portrait.webp',
      portrait: '/assets/club/girls/piper_perri/portrait.webp',
      portrait25: '/assets/club/girls/piper_perri/portrait.webp',
      portrait50: '/assets/club/girls/piper_perri/portrait50.webp',
      portrait75: '/assets/club/girls/piper_perri/portrait75.webp',
      portrait100: '/assets/club/girls/piper_perri/portrait100.webp',
    },
    moneyCost: Number(data.moneyCost ?? 1000),
    reputationCost: Number(data.reputationCost ?? 0),
    influenceCost: Number(data.influenceCost ?? 0),
    connectionCost: Number(data.connectionCost ?? 0),
    inLottery: Boolean(data.inLottery ?? false),
    revealedInScrambled: false,
    schedule: { morning: 'rest', evening: 'work', night: 'rest' },
    backOfficeRole: 'none',
    equippedCostumeId: null,
    alumniDiscountApplied: false,
    lessonsTakenToday: 0,
    health: createDefaultGirlHealth(),
    leave: createDefaultGirlLeave(),
    relationships: {},
    memory: createDefaultGirlMemory(name, bioText || `${name} provient d'un GirlPack Venus's Club importé.`),
  };
}

const STREET_FIRST_NAMES = [
  'Clara', 'Léa', 'Camille', 'Sofia', 'Mila', 'Jade', 'Chloé', 'Zoé',
  'Elena', 'Maya', 'Lina', 'Eva', 'Nora', 'Inès', 'Ambre', 'Victoria',
];
const STREET_LAST_NAMES = [
  'Moreau', 'Laurent', 'Valmont', 'Rousseau', 'Mercier', 'Delacroix',
  'Vidal', 'Fontaine', 'Belmont', 'Chevalier', 'Dumont', 'Vasseur',
];
const PORTRAIT_POOLS = [
  {
    clothed: '/assets/academy/girls/alexa_flexy/clothed.webp',
    bikini: '/assets/academy/girls/alexa_flexy/bikini.webp',
    underwear: '/assets/academy/girls/alexa_flexy/underwear.webp',
    topless: '/assets/academy/girls/alexa_flexy/topless.webp',
    bare: '/assets/academy/girls/alexa_flexy/bare.webp',
    hair: 'BLOND' as HairColor,
    eyes: 'BLUE' as EyeColor,
    bust: 'MEDIUM' as BustType,
  },
  {
    clothed: '/assets/academy/girls/alice_green/clothed.webp',
    bikini: '/assets/academy/girls/alice_green/bikini.webp',
    underwear: '/assets/academy/girls/alice_green/underwear.webp',
    topless: '/assets/academy/girls/alice_green/topless.webp',
    bare: '/assets/academy/girls/alice_green/bare.webp',
    hair: 'RED' as HairColor,
    eyes: 'BROWN' as EyeColor,
    bust: 'SMALL' as BustType,
  },
  {
    clothed: '/assets/academy/girls/dakota_tyler/clothed.webp',
    bikini: '/assets/academy/girls/dakota_tyler/bikini.webp',
    underwear: '/assets/academy/girls/dakota_tyler/underwear.webp',
    topless: '/assets/academy/girls/dakota_tyler/topless.webp',
    bare: '/assets/academy/girls/dakota_tyler/bare.webp',
    hair: 'BRUNETTE' as HairColor,
    eyes: 'BROWN' as EyeColor,
    bust: 'SMALL' as BustType,
  },
  {
    clothed: '/assets/academy/girls/gina_valentina/clothed.webp',
    bikini: '/assets/academy/girls/gina_valentina/bikini.webp',
    underwear: '/assets/academy/girls/gina_valentina/underwear.webp',
    topless: '/assets/academy/girls/gina_valentina/topless.webp',
    bare: '/assets/academy/girls/gina_valentina/bare.webp',
    hair: 'BLACK' as HairColor,
    eyes: 'BROWN' as EyeColor,
    bust: 'SMALL' as BustType,
  },
  {
    clothed: '/assets/academy/girls/kira_noir/clothed.webp',
    bikini: '/assets/academy/girls/kira_noir/bikini.webp',
    underwear: '/assets/academy/girls/kira_noir/underwear.webp',
    topless: '/assets/academy/girls/kira_noir/underwear.webp',
    bare: '/assets/academy/girls/kira_noir/bare.webp',
    hair: 'BLACK' as HairColor,
    eyes: 'BROWN' as EyeColor,
    bust: 'SMALL' as BustType,
  },
];

export function generateStreetRecruit(locationId: string, locationName: string, day: number): UnifiedGirl {
  const fn = STREET_FIRST_NAMES[Math.floor(Math.random() * STREET_FIRST_NAMES.length)];
  const ln = STREET_LAST_NAMES[Math.floor(Math.random() * STREET_LAST_NAMES.length)];
  const pool = PORTRAIT_POOLS[Math.floor(Math.random() * PORTRAIT_POOLS.length)];
  const id = `street_${fn.toLowerCase()}_${ln.toLowerCase()}_${day}_${Math.floor(Math.random() * 999)}`;

  const baseCorr = locationId === 'bar' ? 25 : locationId === 'beach' ? 20 : 10;
  const baseNat = locationId === 'beach' || locationId === 'pier' ? 28 : 12;

  const physical: PhysicalProfile = {
    age: 18 + Math.floor(Math.random() * 7),
    height: 158 + Math.floor(Math.random() * 18),
    bustType: pool.bust,
    eyeColor: pool.eyes,
    hairColor: pool.hair,
    bodyType: Math.random() > 0.5 ? 'PETITE' : 'ATHLETIC',
    skinComplexion: 'LIGHT',
    traits: ['street_recruit', ...(Math.random() > 0.6 ? ['exhibitionist'] : [])],
  };

  const academy: AcademyStats = {
    affection: 10 + Math.floor(Math.random() * 15),
    corruption: baseCorr + Math.floor(Math.random() * 15),
    discipline: 15 + Math.floor(Math.random() * 20),
    fear: 10 + Math.floor(Math.random() * 15),
    intellect: 25 + Math.floor(Math.random() * 35),
    naturism: baseNat + Math.floor(Math.random() * 15),
    grades: 30 + Math.floor(Math.random() * 30),
    fame: 5 + Math.floor(Math.random() * 15),
    shootProficiency: 12 + Math.floor(Math.random() * 20),
    shootAcceptance: 15 + Math.floor(Math.random() * 20),
    tolerance: 95,
    arousal: 0,
    motivation: 40 + Math.floor(Math.random() * 25),
    obedience: 20 + Math.floor(Math.random() * 20),
    examsCompleted: 0,
    daysEnrolled: 0,
  };

  const { club, consents } = computeClubStatsFromAcademy(academy, physical);

  return {
    id,
    firstName: fn,
    lastName: ln,
    fullName: `${fn} ${ln}`,
    origin: 'street_generated',
    stage: 'street',
    locationFound: locationName,
    bio: `Rencontrée à ${locationName} (Jour ${day}). Cherche une opportunité entre études à l'Académie et soirées au Venus's Club.`,
    physical,
    academy,
    club,
    consents,
    portraits: {
      clothed: pool.clothed,
      bikini: pool.bikini,
      underwear: pool.underwear,
      topless: pool.topless,
      bare: pool.bare,
    },
    moneyCost: 450 + Math.floor(Math.random() * 650),
    reputationCost: 0,
    influenceCost: 0,
    connectionCost: 0,
    inLottery: true,
    revealedInScrambled: false,
    schedule: { morning: 'rest', evening: 'work', night: 'rest' },
    backOfficeRole: 'none',
    equippedCostumeId: null,
    alumniDiscountApplied: false,
    lessonsTakenToday: 0,
    health: createDefaultGirlHealth(),
    leave: createDefaultGirlLeave(),
    relationships: {},
    memory: createDefaultGirlMemory(
      `${fn} ${ln}`,
      `Rencontrée à ${locationName} (Jour ${day}). Cherche une opportunité entre études à l'Académie et soirées au Venus's Club.`,
    ),
  };
}
