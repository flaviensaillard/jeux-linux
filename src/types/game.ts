export type DayPhase = 'morning' | 'afternoon' | 'evening' | 'night';

export type GameMode =
  | 'menu'
  | 'academy_map'
  | 'academy_office'
  | 'academy_exam'
  | 'academy_graduation'
  | 'club_hub'
  | 'club_booths'
  | 'club_planning'
  | 'club_recruitment'
  | 'club_policies'
  | 'club_improvements'
  | 'club_crime'
  | 'club_wardrobe'
  | 'club_assistant'
  | 'health_clinic'
  | 'social_legal'
  | 'girl_chat'
  | 'studio_packs'
  | 'gallery_settings';

export type LifeStage = 'street' | 'academy' | 'alumni' | 'club' | 'mother';

export type BustType = 'TINY' | 'SMALL' | 'MEDIUM' | 'BIG' | 'VERY_BIG';
export type EyeColor = 'BLACK' | 'BROWN' | 'BLUE' | 'GREEN' | 'HAZEL' | 'GREY';
export type HairColor = 'BLACK' | 'BRUNETTE' | 'BLOND' | 'RED' | 'AUBURN' | 'WHITE';
export type BodyType = 'PETITE' | 'ATHLETIC' | 'AVERAGE' | 'VOLUPTUOUS' | 'THICK';
export type SkinComplexion = 'LIGHT' | 'OLIVE' | 'MEDIUM' | 'DARK' | 'PALE';
export type Specialty = 'DANCING' | 'POSING' | 'FOREPLAY' | 'ORAL' | 'SEX' | 'GROUP';

export type BackOfficeRole =
  | 'none'
  | 'advertising'
  | 'training'
  | 'morale'
  | 'secretary'
  | 'accounting'
  | 'hostess';

export type ScheduleSlot = 'work' | 'rest' | 'train' | 'backoffice';

// --- Santé, Contraception, Grossesse (10 jours), Lactation, MST & Congés ---
export type ContraceptionMethod = 'none' | 'condoms' | 'pill' | 'implant';

export type BabyCareOption = 'club_nursery' | 'academy_mothers' | 'vip_adoption';

export interface BabyRecord {
  id: string;
  birthDay: number;
  fatherLabel: string; // ex: 'Joueur', 'Client VIP', 'Inconnu'
  careOption: BabyCareOption;
  guardianName?: string; // ex: 'Cherie Deville' si confié aux mères
  dailyCost: number;
}

export interface PendingBirth {
  girlId: string;
  girlName: string;
  fatherLabel: string;
  birthDay: number;
}

export interface StiInfection {
  id: string;
  name: string;
  severity: 'mild' | 'moderate' | 'serious';
  contractedDay: number;
  detected: boolean; // Révélée uniquement après test de dépistage ou apparition de symptômes
  treatmentDaysLeft: number; // > 0 si sous traitement
  treatmentCost: number;
}

export interface GirlHealthState {
  contraception: ContraceptionMethod;
  implantExpiryDay?: number;
  // Grossesse (cycle de 10 jours)
  isPregnant: boolean;
  pregnancyDay: number; // 1 à 10
  pregnancyConfirmed: boolean; // Confirmée via test ou visible à partir du jour 4
  pregnancyFather?: string;
  // Post-partum & Lactation
  isLactating: boolean;
  lactationDaysLeft: number;
  childrenCount: number;
  babies: BabyRecord[];
  // MST & Dépistage
  stis: StiInfection[];
  lastScreeningDay?: number;
}

export type LeaveReason = 'rest' | 'maternity_recovery' | 'sti_quarantine' | 'disciplinary';

export interface GirlLeaveState {
  onLeave: boolean;
  reason?: LeaveReason;
  daysRemaining: number;
  paid: boolean;
  notes?: string;
}

// --- Conflits entre filles ---
export interface GirlConflict {
  id: string;
  girlAId: string;
  girlBId: string;
  severity: number; // 1 à 100
  reason: string;
  createdDay: number;
  resolved: boolean;
}

// --- Plaintes clients & Risques juridiques ---
export interface ClientComplaint {
  id: string;
  day: number;
  clientName: string;
  girlId?: string;
  reason: string;
  severity: 'minor' | 'major' | 'critical';
  escalatedToLawsuit: boolean;
  resolved: boolean;
}

export interface Lawsuit {
  id: string;
  title: string;
  description: string;
  openedDay: number;
  deadlineDay: number;
  settlementCost: number;
  influenceNeeded: number;
  connectionNeeded: number;
  status: 'active' | 'settled' | 'defended' | 'intimidated' | 'lost';
}

// --- IA Alpaca & Mémoire Persistante ---
export interface ChatMessage {
  id: string;
  sender: 'player' | 'girl' | 'system';
  text: string;
  day: number;
  phase: DayPhase;
  timestamp: string;
}

export interface GirlPromise {
  id: string;
  description: string;
  type: 'day_off' | 'bonus_money' | 'contraception_change' | 'resolve_conflict' | 'custom';
  createdDay: number;
  dueDay: number;
  status: 'pending' | 'kept' | 'broken';
}

export interface GirlMemoryState {
  personalityPrompt: string; // Éditable dans la fiche sur disque
  speakingStyle: string;
  lifeEvents: string[]; // Journal factuel auto-alimenté
  memorySummary: string; // Résumé long terme pour ne pas saturer le contexte Alpaca
  chatHistory: ChatMessage[];
  promises: GirlPromise[];
}

export interface AlpacaConfig {
  enabled: boolean;
  baseUrl: string; // ex: http://127.0.0.1:11434
  model: string;   // ex: llama3.1:8b ou mistral
  temperature: number;
  fallbackOffline: boolean;
}

export interface PhysicalProfile {
  age: number;
  height: number; // cm
  bustType: BustType;
  eyeColor: EyeColor;
  hairColor: HairColor;
  bodyType: BodyType;
  skinComplexion: SkinComplexion;
  traits: string[]; // ex: ['blonde_hair', 'blue_eyes', 'cum_slut', 'alumni_bonus']
}

export interface AcademyStats {
  affection: number;       // 0-100
  corruption: number;      // 0-100
  discipline: number;      // 0-100
  fear: number;            // 0-100
  intellect: number;       // 0-100
  naturism: number;        // 0-100
  grades: number;          // 0-100
  fame: number;            // 0-100
  shootProficiency: number;// 0-100
  shootAcceptance: number; // 0-100
  tolerance: number;       // 0-100 (endurance en examen)
  arousal: number;         // 0-100
  motivation: number;      // 0-100
  obedience: number;       // 0-100
  examsCompleted: number;
  daysEnrolled: number;
  graduatedDay?: number;
  graduatedWithHonors?: boolean;
}

export interface ClubStats {
  openness: number;     // 0-100
  dancing: number;      // 0-100
  posing: number;       // 0-100
  foreplay: number;     // 0-100
  oral: number;         // 0-100
  sex: number;          // 0-100
  group: number;        // 0-100
  popularity: number;   // 0-100
  energy: number;       // 0-100 (actuelle)
  maxEnergy: number;    // 100+ selon cuisine
  specialSkill: number; // 1-10
  specialty: Specialty;
  moneyEarned: number;
  clientsServed: number;
}

export interface GirlConsents {
  doDance: boolean;
  doDanceCloser: boolean;
  doDanceTopless: boolean;
  doPoseNaked: boolean;
  doSoloFingering: boolean;
  doToysMasturbation: boolean;
  doHandjob: boolean;
  doFootjob: boolean;
  doTitsjob: boolean;
  doBlowjob: boolean;
  doDeepthroat: boolean;
  doFacefuck: boolean;
  doFacingVaginal: boolean;
  doBackVaginal: boolean;
  doAnal: boolean;
  doThreesome: boolean;
  doFoursome: boolean;
  doOrgy: boolean;
  doBodyCumshot: boolean;
  doTitsCumshot: boolean;
  doFacial: boolean;
  doSwallow: boolean;
  doCreampie: boolean;
  doAnalCreampie: boolean;
  doThreesomeFinish: boolean;
  doGroupFinish: boolean;
}

export interface GirlPortraits {
  clothed: string;
  bikini?: string;
  underwear?: string;
  topless?: string;
  bare?: string;
  portrait?: string;
  portrait25?: string;
  portrait50?: string;
  portrait75?: string;
  portrait100?: string;
  small?: string;
}

export interface UnifiedGirl {
  id: string;
  firstName: string;
  lastName: string;
  fullName: string;
  origin: 'corrupted_school' | 'club_liberte' | 'street_generated' | 'custom_pack';
  stage: LifeStage;
  bio: string;
  locationFound?: string;
  physical: PhysicalProfile;
  academy: AcademyStats;
  club: ClubStats;
  consents: GirlConsents;
  portraits: GirlPortraits;
  // Coût & recrutement Club
  moneyCost: number;
  reputationCost: number;
  influenceCost: number;
  connectionCost: number;
  inLottery: boolean;
  revealedInScrambled: boolean;
  // Planning & Assignation Club
  schedule: {
    morning: ScheduleSlot;
    evening: ScheduleSlot;
    night: ScheduleSlot;
  };
  backOfficeRole: BackOfficeRole;
  equippedCostumeId: string | null;
  // Trace passerelle
  alumniDiscountApplied: boolean;
  lessonsTakenToday: number;
  daughterId?: string; // pour les mères de CorruptedSchool
  videoFolderAcademy?: string;
  videoFolderClub?: string;
  // Extensions unifiées (Phase 1 -> 6)
  health: GirlHealthState;
  leave: GirlLeaveState;
  relationships: Record<string, number>; // affinité -100 à +100 avec les autres filles
  memory: GirlMemoryState;
  diskFolder?: string; // nom du sous-dossier dans girlpacks/ si chargé ou sauvé sur disque
}

export interface AcademyRule {
  id: string;
  name: string;
  category: 'capacity' | 'tuition' | 'dresscode' | 'exams' | 'media';
  description: string;
  cost: number;
  weeklyCost: number;
  difficulty: number;
  requiredPrestige: number;
  dependencies: string[];
  corruptionDelta: number;
  naturismDelta: number;
  ptaSuspicionDelta: number;
  unlocksConsent?: keyof GirlConsents;
}

export interface AcademyUpgrade {
  id: string;
  name: string;
  description: string;
  cost: number;
  weeklyCost: number;
  prestigeBonus: number;
  requiredAlumni: number;
  effectLabel: string;
}

export interface SponsorContract {
  id: string;
  name: string;
  location: string;
  icon: string;
  weeklyPayout: number;
  clubRepBonus: number;
  requiredPrestige: number;
  minCorruption: number;
  description: string;
}

export interface ExamAction {
  id: string;
  name: string;
  category: 'posture' | 'tenue' | 'contact' | 'oral' | 'avance';
  description: string;
  minCorruption: number;
  minAffection: number;
  minNaturism: number;
  toleranceCost: number;
  arousalGain: number;
  corruptionGain: number;
  naturismGain: number;
  disciplineGain: number;
  affectionGain: number;
  fameGain: number;
  unlocksConsent?: keyof GirlConsents;
}

export interface ClubPolicy {
  id: string;
  name: string;
  description: string;
  consentKey: keyof GirlConsents;
  category: 'dance' | 'pose' | 'foreplay' | 'oral' | 'sex' | 'group' | 'finisher';
  priceMoney: number;
  priceReputation: number;
  priceInfluence: number;
  priceConnection: number;
  minOpenness: number;
}

export interface ClubImprovement {
  id: string;
  name: string;
  description: string;
  maxLevel: number;
  subNames: string[];
  priceMoney: number[];
  priceInfluence: number[];
  priceConnection: number[];
  effectPerLevel: string;
}

export interface CrimeService {
  id: string;
  name: string;
  description: string;
  unlockMoney: number;
  unlockConnection: number;
  dailyFee: number;
  autoHelpType?: HelpRequestType;
  ptaShieldBonus?: number;
}

export interface ClubCostume {
  id: string;
  name: string;
  subNames: string[];
  description: string;
  effectType: 'earnings' | 'reputation' | 'energy' | 'skill' | 'helps' | 'duration_down' | 'duration_up' | 'events' | 'all';
  basePrice: number;
}

export interface AssistantItem {
  id: string;
  name: string;
  description: string;
  subNames: string[];
  pricesAP: number[];
  minOpenness: number[];
  type: 'skill' | 'outfit' | 'event';
}

export interface PersonalImprovement {
  id: string;
  name: string;
  description: string;
  maxLevel: number;
  priceMoney: number[];
  priceAP: number[];
}

export interface InvestmentOption {
  id: string;
  name: string;
  description: string;
  costMoney: number;
  costConnection: number;
  dailyMoneyReturn: number;
  dailyInfluenceReturn: number;
  academyPrestigeBoost: number;
}

export interface Mission {
  id: string;
  title: string;
  description: string;
  targetType: 'serve_clients' | 'earn_money' | 'graduate_girl' | 'recruit_street' | 'pass_rule' | 'date_score';
  targetValue: number;
  progress: number;
  rewardAP: number;
  rewardMoney: number;
  completed: boolean;
}

export type ClientType = 'NORMAL' | 'VIP' | 'MAFIA' | 'POLICE' | 'INSPECTOR' | 'GROUP';
export type HelpRequestType = 'drink' | 'cigarettes' | 'condoms' | 'drugs';
export type FinisherType =
  | 'body_cumshot'
  | 'tits_cumshot'
  | 'facial'
  | 'swallow'
  | 'creampie'
  | 'anal_creampie'
  | 'threesome_finish'
  | 'group_finish';

export interface BoothClient {
  id: string;
  name: string;
  type: ClientType;
  desiredAct: keyof GirlConsents;
  desiredActLabel: string;
  desiredFinisher: FinisherType;
  preferredHair?: HairColor;
  preferredBust?: BustType;
  prefersPregnant?: boolean;
  prefersLactating?: boolean;
  patience: number; // 0-100
  happiness: number; // 0-100
  basePayout: number;
}

export interface BoothSlot {
  boothNumber: number;
  specialty: Specialty | 'ANY';
  client: BoothClient | null;
  girlId: string | null;
  timeLeft: number; // seconds
  totalDuration: number;
  helpRequested: HelpRequestType | null;
  helpTimer: number;
  awaitingFinisher: boolean;
  finished: boolean;
}

export interface StreetEncounter {
  girl: UnifiedGirl;
  locationId: string;
  locationName: string;
  dialogueStep: number;
  rapport: number; // 0-100
}

export interface GameNotification {
  id: string;
  time: string;
  type: 'info' | 'success' | 'warning' | 'synergy';
  message: string;
}

export type GamePreset = 'balanced' | 'sandbox' | 'hardcore';

export interface NarrativeEventChoice {
  id: string;
  label: string;
  description: string;
  costMoney?: number;
  minInfluence?: number;
}

export interface NarrativeEvent {
  id: string;
  title: string;
  category: 'double_life' | 'mother_daughter' | 'vip_gala' | 'inspection' | 'rivalry' | 'recruitment';
  description: string;
  involvedGirlIds: string[];
  choices: NarrativeEventChoice[];
}

export interface DailyNightSummary {
  day: number;
  netMoney: number;
  academyIncome: number;
  sponsorIncome: number;
  investmentIncome: number;
  backOfficeBonus: number;
  expenses: number;
  healthCost: number;
  activePregnancies: number;
  activeConflicts: number;
  activeLawsuits: number;
  notices: string[];
}

export interface SupabaseCloudConfig {
  enabled: boolean;
  url: string;
  anonKey: string;
  tableName: string;
  slotName: string;
  lastSyncAt?: string;
}

export interface UnifiedGameState {
  version: string;
  academyName: string;
  clubName: string;
  day: number;
  phase: DayPhase;
  // Ressources unifiées
  money: number;
  academyPrestige: number;
  ptaSuspicion: number; // 0-100 (si trop haut, contrôle PTA !)
  legalRisk: number;    // 0-100 (plaintes & risques de poursuites)
  reputation: number;
  influence: number;
  connection: number;
  assistantPoints: number;
  // Progression
  girls: UnifiedGirl[];
  activeAcademyRuleIds: string[];
  unlockedAcademyUpgradeIds: string[];
  activeSponsorIds: string[];
  unlockedPolicyIds: string[];
  improvementLevels: Record<string, number>;
  unlockedCrimeServiceIds: string[];
  subscribedCrimeServiceIds: string[];
  ownedCostumeIds: string[];
  assistantItemLevels: Record<string, number>;
  personalImprovementLevels: Record<string, number>;
  activeInvestmentIds: string[];
  missions: Mission[];
  // Systèmes étendus (Phase 1 -> 6)
  preset: GamePreset;
  pendingBirths: PendingBirth[];
  pendingEvent: NarrativeEvent | null;
  lastNightSummary: DailyNightSummary | null;
  conflicts: GirlConflict[];
  complaints: ClientComplaint[];
  lawsuits: Lawsuit[];
  cheatsEnabled: boolean;
  alpaca: AlpacaConfig;
  supabase: SupabaseCloudConfig;
  // Configuration dossiers & vidéos locales Linux Mint
  localPaths: {
    corruptedSchoolDir: string;
    clubLiberteDir: string;
    girlpacksDir: string;
    enableLocalVideos: boolean;
  };
  // Logs / historique
  notifications: GameNotification[];
  stats: {
    totalClientsServed: number;
    totalClubEarnings: number;
    totalGraduates: number;
    totalStreetRecruits: number;
    totalExamsRun: number;
    bestMatch3Score: number;
    bestDodgingScore: number;
  };
}
