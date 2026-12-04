import {
  computeAcademyStatsFromClub,
  computeClubStatsFromAcademy,
  createDefaultGirlHealth,
  createDefaultGirlLeave,
  createDefaultGirlMemory,
} from '../engine/statBridge';
import type { AcademyStats, PhysicalProfile, UnifiedGirl } from '../types/game';

function makeAcademyGirl(
  id: string,
  firstName: string,
  lastName: string,
  bio: string,
  physical: PhysicalProfile,
  initial: Partial<AcademyStats>,
  stage: 'academy' | 'mother' = 'academy',
  clubExtras?: { portrait?: string; portrait25?: string; portrait50?: string; portrait75?: string; portrait100?: string },
): UnifiedGirl {
  const academy: AcademyStats = {
    affection: initial.affection ?? 12,
    corruption: initial.corruption ?? 10,
    discipline: initial.discipline ?? 18,
    fear: initial.fear ?? 14,
    intellect: initial.intellect ?? 40,
    naturism: initial.naturism ?? 12,
    grades: initial.grades ?? 42,
    fame: initial.fame ?? 10,
    shootProficiency: initial.shootProficiency ?? 15,
    shootAcceptance: initial.shootAcceptance ?? 15,
    tolerance: 100,
    arousal: 0,
    motivation: initial.motivation ?? 48,
    obedience: initial.obedience ?? 22,
    examsCompleted: initial.examsCompleted ?? 0,
    daysEnrolled: 1,
  };

  const { club, consents } = computeClubStatsFromAcademy(academy, physical);

  const portraitFallbacks: Record<string, Partial<Record<'clothed' | 'bikini' | 'underwear' | 'topless' | 'bare', string>>> = {
    kira_noir: { topless: `/assets/academy/girls/kira_noir/underwear.webp` },
    cherie_deville: { topless: `/assets/academy/girls/cherie_deville/underwear.webp` },
    penny_barber: { bikini: `/assets/academy/girls/penny_barber/underwear.webp` },
    phoenix_marie: { bare: `/assets/academy/girls/phoenix_marie/topless.webp` },
  };
  const overrides = portraitFallbacks[id] ?? {};

  return {
    id,
    firstName,
    lastName,
    fullName: `${firstName} ${lastName}`.trim(),
    origin: 'corrupted_school',
    stage,
    bio,
    physical,
    academy,
    club,
    consents,
    portraits: {
      clothed: overrides.clothed ?? `/assets/academy/girls/${id}/clothed.webp`,
      bikini: overrides.bikini ?? `/assets/academy/girls/${id}/bikini.webp`,
      underwear: overrides.underwear ?? `/assets/academy/girls/${id}/underwear.webp`,
      topless: overrides.topless ?? `/assets/academy/girls/${id}/topless.webp`,
      bare: overrides.bare ?? `/assets/academy/girls/${id}/bare.webp`,
      ...clubExtras,
    },
    moneyCost: stage === 'mother' ? 2200 : 600,
    reputationCost: stage === 'mother' ? 5 : 0,
    influenceCost: 0,
    connectionCost: 0,
    inLottery: false,
    revealedInScrambled: true,
    schedule: { morning: 'rest', evening: 'work', night: 'rest' },
    backOfficeRole: 'none',
    equippedCostumeId: null,
    alumniDiscountApplied: false,
    lessonsTakenToday: 0,
    videoFolderAcademy: `girls/${id}/vids`,
    health: createDefaultGirlHealth(),
    leave: createDefaultGirlLeave(),
    relationships: {},
    memory: createDefaultGirlMemory(`${firstName} ${lastName}`.trim(), bio),
  };
}

function makeClubGirl(opts: {
  id: string;
  name: string;
  age: number;
  height: number;
  bustType: PhysicalProfile['bustType'];
  eyeColor: PhysicalProfile['eyeColor'];
  hairColor: PhysicalProfile['hairColor'];
  bodyType: PhysicalProfile['bodyType'];
  skinComplexion: PhysicalProfile['skinComplexion'];
  bio: string;
  moneyCost: number;
  reputationCost?: number;
  influenceCost?: number;
  connectionCost?: number;
  inLottery?: boolean;
  openness?: number;
  dancing?: number;
  posing?: number;
  foreplay?: number;
  oral?: number;
  sex?: number;
  group?: number;
  popularity?: number;
  specialSkill?: number;
  hasStages?: boolean;
  stage?: 'street' | 'club';
}): UnifiedGirl {
  const [firstName, ...rest] = opts.name.split(' ');
  const lastName = rest.join(' ');
  const physical: PhysicalProfile = {
    age: opts.age,
    height: opts.height,
    bustType: opts.bustType,
    eyeColor: opts.eyeColor,
    hairColor: opts.hairColor,
    bodyType: opts.bodyType,
    skinComplexion: opts.skinComplexion,
    traits: [
      `${opts.hairColor.toLowerCase()}_hair`,
      `${opts.eyeColor.toLowerCase()}_eyes`,
      'club_pack',
    ],
  };
  const club = {
    openness: opts.openness ?? 20,
    dancing: opts.dancing ?? 25,
    posing: opts.posing ?? 25,
    foreplay: opts.foreplay ?? 15,
    oral: opts.oral ?? 12,
    sex: opts.sex ?? 10,
    group: opts.group ?? 5,
    popularity: opts.popularity ?? 15,
    energy: 100,
    maxEnergy: 100,
    specialSkill: opts.specialSkill ?? 5,
    specialty: 'DANCING' as const,
    moneyEarned: 0,
    clientsServed: 0,
  };
  const academy = computeAcademyStatsFromClub(club);
  const synced = computeClubStatsFromAcademy(academy, physical, club);

  return {
    id: opts.id,
    firstName,
    lastName,
    fullName: opts.name,
    origin: 'club_liberte',
    stage: opts.stage ?? 'street',
    bio: opts.bio,
    locationFound: 'Vivier Venus’s Club',
    physical,
    academy,
    club: synced.club,
    consents: synced.consents,
    portraits: {
      clothed: `/assets/club/girls/${opts.id}/portrait.webp`,
      portrait: `/assets/club/girls/${opts.id}/portrait.webp`,
      small: `/assets/club/girls/${opts.id}/portrait_small.webp`,
      ...(opts.hasStages
        ? {
            ...(opts.id !== 'piper_perri' ? { portrait25: `/assets/club/girls/${opts.id}/portrait25.webp` } : {}),
            portrait50: `/assets/club/girls/${opts.id}/portrait50.webp`,
            portrait75: `/assets/club/girls/${opts.id}/portrait75.webp`,
            portrait100: `/assets/club/girls/${opts.id}/portrait100.webp`,
          }
        : {}),
    },
    moneyCost: opts.moneyCost,
    reputationCost: opts.reputationCost ?? 0,
    influenceCost: opts.influenceCost ?? 0,
    connectionCost: opts.connectionCost ?? 0,
    inLottery: opts.inLottery ?? false,
    revealedInScrambled: false,
    schedule: { morning: 'rest', evening: 'work', night: 'rest' },
    backOfficeRole: 'none',
    equippedCostumeId: null,
    alumniDiscountApplied: false,
    lessonsTakenToday: 0,
    videoFolderClub: `Girlpacks/${opts.name}/videos`,
    health: createDefaultGirlHealth(),
    leave: createDefaultGirlLeave(),
    relationships: {},
    memory: createDefaultGirlMemory(opts.name, opts.bio),
  };
}

export function createInitialGirls(): UnifiedGirl[] {
  // 1. Élèves de CorruptedSchool (dont Elsa Jean qui fusionne les 2 packs !)
  const students: UnifiedGirl[] = [
    makeAcademyGirl(
      'elsa_jean',
      'Elsa',
      'Jean',
      "Élève vedette présente dans les deux univers : formée à Corrupted Academy avant de briller sous les néons du Venus's Club.",
      {
        age: 20,
        height: 160,
        bustType: 'TINY',
        eyeColor: 'BLUE',
        hairColor: 'BLOND',
        bodyType: 'PETITE',
        skinComplexion: 'LIGHT',
        traits: ['blonde_hair', 'blue_eyes', 'small_boobs', 'crossover_star'],
      },
      { affection: 22, corruption: 18, naturism: 16, grades: 50, fame: 18, motivation: 58 },
      'academy',
      {
        portrait: '/assets/club/girls/elsa_jean/portrait.webp',
        portrait25: '/assets/club/girls/elsa_jean/portrait25.webp',
        portrait50: '/assets/club/girls/elsa_jean/portrait50.webp',
        portrait75: '/assets/club/girls/elsa_jean/portrait75.webp',
        portrait100: '/assets/club/girls/elsa_jean/portrait100.webp',
      },
    ),
    makeAcademyGirl(
      'alexa_flexy',
      'Alexa',
      'Flexy',
      "Souple, ambitieuse et très à l'aise devant les objectifs du studio. Excellente candidate pour la danse et la pose.",
      {
        age: 19,
        height: 168,
        bustType: 'MEDIUM',
        eyeColor: 'BLUE',
        hairColor: 'BLOND',
        bodyType: 'ATHLETIC',
        skinComplexion: 'LIGHT',
        traits: ['blonde_hair', 'blue_eyes', 'average_boobs', 'exhibitionist'],
      },
      { affection: 18, corruption: 14, naturism: 22, discipline: 26, grades: 48, shootProficiency: 25 },
    ),
    makeAcademyGirl(
      'alice_green',
      'Alice',
      'Green',
      "Rousse discrète au premier abord, mais dotée d'une grande curiosité et d'une tolérance élevée aux cours pratiques.",
      {
        age: 19,
        height: 163,
        bustType: 'SMALL',
        eyeColor: 'BROWN',
        hairColor: 'RED',
        bodyType: 'PETITE',
        skinComplexion: 'PALE',
        traits: ['red_hair', 'brown_eyes', 'small_boobs'],
      },
      { affection: 20, corruption: 12, intellect: 55, grades: 52, obedience: 28 },
    ),
    makeAcademyGirl(
      'dakota_tyler',
      'Dakota',
      'Tyler',
      'Énergique et joueuse, très réceptive aux défis et aux règles progressives de l’académie.',
      {
        age: 20,
        height: 164,
        bustType: 'SMALL',
        eyeColor: 'BROWN',
        hairColor: 'BRUNETTE',
        bodyType: 'ATHLETIC',
        skinComplexion: 'LIGHT',
        traits: ['brown_hair', 'brown_eyes', 'small_boobs'],
      },
      { affection: 16, corruption: 16, discipline: 20, motivation: 60, grades: 44 },
    ),
    makeAcademyGirl(
      'gina_valentina',
      'Gina',
      'Valentina',
      'Charme latino indéniable, très populaire auprès des sponsors et redoutable pour fidéliser les clients VIP.',
      {
        age: 20,
        height: 162,
        bustType: 'SMALL',
        eyeColor: 'BROWN',
        hairColor: 'BLACK',
        bodyType: 'PETITE',
        skinComplexion: 'OLIVE',
        traits: ['latina', 'black_hair', 'brown_eyes', 'small_boobs'],
      },
      { affection: 15, corruption: 20, fame: 24, naturism: 18, grades: 46 },
    ),
    makeAcademyGirl(
      'kira_noir',
      'Kira',
      'Noir',
      'Confiante, disciplinée et charismatique. Son assurance fait des merveilles lors des réunions et en cabine.',
      {
        age: 21,
        height: 167,
        bustType: 'SMALL',
        eyeColor: 'BROWN',
        hairColor: 'BLACK',
        bodyType: 'ATHLETIC',
        skinComplexion: 'DARK',
        traits: ['black_hair', 'brown_eyes', 'small_boobs', 'black'],
      },
      { affection: 14, corruption: 18, discipline: 32, grades: 54, obedience: 25 },
    ),
  ];

  // 2. Mères de CorruptedSchool (PTA / influence / recrutables aussi au Club ou en partenariat !)
  const mothers: UnifiedGirl[] = [
    makeAcademyGirl(
      'cherie_deville',
      'Cherie',
      'Deville',
      'Mère influente au conseil PTA. Peut être convaincue lors des réunions ou rejoindre le carré VIP du Club.',
      {
        age: 38,
        height: 169,
        bustType: 'BIG',
        eyeColor: 'BLUE',
        hairColor: 'BLOND',
        bodyType: 'VOLUPTUOUS',
        skinComplexion: 'LIGHT',
        traits: ['blonde_hair', 'blue_eyes', 'big_boobs', 'mother'],
      },
      { affection: 20, corruption: 28, fame: 35, grades: 70, naturism: 25 },
      'mother',
    ),
    makeAcademyGirl(
      'phoenix_marie',
      'Phoenix',
      'Marie',
      'Figure imposante et exigeante de l’association des parents. Très sensible aux arguments d’influence.',
      {
        age: 39,
        height: 173,
        bustType: 'BIG',
        eyeColor: 'BLUE',
        hairColor: 'BLOND',
        bodyType: 'VOLUPTUOUS',
        skinComplexion: 'LIGHT',
        traits: ['blonde_hair', 'blue_eyes', 'big_boobs', 'mother'],
      },
      { affection: 14, corruption: 22, discipline: 45, fame: 30, grades: 68 },
      'mother',
    ),
    makeAcademyGirl(
      'penny_barber',
      'Penny',
      'Barber',
      'Mère élégante et ouverte d’esprit, prête à négocier les arrangements de scolarité.',
      {
        age: 36,
        height: 166,
        bustType: 'BIG',
        eyeColor: 'BROWN',
        hairColor: 'BLACK',
        bodyType: 'VOLUPTUOUS',
        skinComplexion: 'LIGHT',
        traits: ['black_hair', 'brown_eyes', 'big_boobs', 'mother'],
      },
      { affection: 22, corruption: 24, grades: 65, naturism: 20 },
      'mother',
    ),
  ];

  // 3. Filles natives de Club-liberté (Venus's Club Happy Hour)
  const clubRoster: UnifiedGirl[] = [
    makeClubGirl({
      id: 'piper_perri',
      name: 'Piper Perri',
      age: 25,
      height: 155,
      bustType: 'TINY',
      eyeColor: 'BLUE',
      hairColor: 'BLOND',
      bodyType: 'PETITE',
      skinComplexion: 'LIGHT',
      bio: 'Petite tornade blonde du Venus’s Club : polyvalente, endurante et favorite des habitués.',
      moneyCost: 300,
      openness: 30,
      dancing: 38,
      posing: 35,
      foreplay: 28,
      oral: 25,
      sex: 20,
      popularity: 28,
      specialSkill: 6,
      hasStages: true,
      stage: 'club', // Démarre au Club pour que le joueur puisse tester les Booths dès le Jour 1 !
    }),
    makeClubGirl({
      id: 'coco_lovelock',
      name: 'Coco Lovelock',
      age: 23,
      height: 160,
      bustType: 'SMALL',
      eyeColor: 'GREEN',
      hairColor: 'BRUNETTE',
      bodyType: 'PETITE',
      skinComplexion: 'LIGHT',
      bio: 'Sourire ravageur et progression rapide : un pilier idéal pour le Back Office ou les cabines.',
      moneyCost: 300,
      openness: 25,
      dancing: 32,
      posing: 34,
      foreplay: 22,
      oral: 20,
      sex: 16,
      popularity: 24,
      specialSkill: 5,
      hasStages: true,
      stage: 'club', // 2e recrue de départ au Club
    }),
    makeClubGirl({
      id: 'alecia_fox',
      name: 'Alecia Fox',
      age: 23,
      height: 164,
      bustType: 'TINY',
      eyeColor: 'HAZEL',
      hairColor: 'BRUNETTE',
      bodyType: 'PETITE',
      skinComplexion: 'LIGHT',
      bio: 'Artiste confirmée au tarif élevé, capable d’attirer la clientèle haut de gamme dès son arrivée.',
      moneyCost: 5400,
      openness: 55,
      dancing: 60,
      posing: 62,
      foreplay: 50,
      oral: 48,
      sex: 45,
      popularity: 52,
      specialSkill: 8,
    }),
    makeClubGirl({
      id: 'alex_tanner',
      name: 'Alex Tanner',
      age: 26,
      height: 166,
      bustType: 'SMALL',
      eyeColor: 'BLUE',
      hairColor: 'BLOND',
      bodyType: 'PETITE',
      skinComplexion: 'LIGHT',
      bio: 'Recrue de prestige demandant de la Réputation, très performante en danse et shows privés.',
      moneyCost: 3000,
      reputationCost: 5,
      openness: 45,
      dancing: 55,
      posing: 48,
      foreplay: 42,
      oral: 38,
      sex: 32,
      popularity: 45,
      specialSkill: 7,
    }),
    makeClubGirl({
      id: 'alice_pink',
      name: 'Alice Pink',
      age: 21,
      height: 162,
      bustType: 'SMALL',
      eyeColor: 'BLUE',
      hairColor: 'RED',
      bodyType: 'PETITE',
      skinComplexion: 'PALE',
      bio: 'Jeune recrue flamboyante aux cheveux cuivrés, très appréciée pour son enthousiasme.',
      moneyCost: 3000,
      openness: 40,
      dancing: 44,
      posing: 50,
      foreplay: 38,
      oral: 32,
      sex: 28,
      popularity: 36,
      specialSkill: 6,
    }),
    makeClubGirl({
      id: 'lily_rader',
      name: 'Lily Rader',
      age: 22,
      height: 165,
      bustType: 'SMALL',
      eyeColor: 'BROWN',
      hairColor: 'BRUNETTE',
      bodyType: 'PETITE',
      skinComplexion: 'LIGHT',
      bio: 'Accessible et fiable, parfaite pour renforcer les rotations du soir dès la première semaine.',
      moneyCost: 300,
      openness: 28,
      dancing: 30,
      posing: 28,
      foreplay: 25,
      oral: 22,
      sex: 18,
      popularity: 22,
      specialSkill: 5,
      inLottery: true,
    }),
  ];

  return [...students, ...mothers, ...clubRoster];
}
