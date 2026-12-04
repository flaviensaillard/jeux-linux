import React, { useState } from 'react';
import {
  Building2,
  Camera,
  GraduationCap,
  MapPin,
  MessageCircleHeart,
  Search,
  Sparkles,
  UserPlus,
} from 'lucide-react';
import { CITY_LOCATIONS } from '../../data/academyCatalog';
import {
  computeClubRecruitmentCost,
  computeClubStatsFromAcademy,
  generateStreetRecruit,
  getPortraitForOpenness,
} from '../../engine/statBridge';
import type { GameMode, StreetEncounter, UnifiedGameState, UnifiedGirl } from '../../types/game';

interface Props {
  state: UnifiedGameState;
  onUpdateState: (updater: (prev: UnifiedGameState) => UnifiedGameState) => void;
  onNavigate: (mode: GameMode) => void;
  onSelectStudentForExam: (girlId: string) => void;
}

export const CityMapView: React.FC<Props> = ({
  state,
  onUpdateState,
  onNavigate,
  onSelectStudentForExam,
}) => {
  const [selectedLocId, setSelectedLocId] = useState<string>('park');
  const [encounter, setEncounter] = useState<StreetEncounter | null>(null);
  const [statusLog, setStatusLog] = useState<string>(
    'Clique sur un lieu de la carte pour patrouiller dans la rue, repérer des recrues ou accéder aux installations.',
  );

  const selectedLoc = CITY_LOCATIONS.find((l) => l.id === selectedLocId) ?? CITY_LOCATIONS[0];

  const handleExploreLocation = (locId: string) => {
    setSelectedLocId(locId);
    const loc = CITY_LOCATIONS.find((l) => l.id === locId) ?? CITY_LOCATIONS[0];
    setEncounter(null);

    if (locId === 'academy') {
      setStatusLog("Tu es devant Corrupted Academy. Tu peux entrer dans ton bureau ou chercher une élève dans la cour.");
      return;
    }

    // Cherche d'abord s'il existe déjà une fille 'street' ou génère une rencontre de rue
    const existingStreet = state.girls.filter((g) => g.stage === 'street');
    if (existingStreet.length > 0 && Math.random() < 0.35) {
      const pick = existingStreet[Math.floor(Math.random() * existingStreet.length)];
      setEncounter({
        girl: pick,
        locationId: loc.id,
        locationName: loc.name,
        dialogueStep: 0,
        rapport: 25,
      });
      setStatusLog(`Tu croises ${pick.fullName} près de ${loc.name} !`);
      return;
    }

    if (Math.random() <= loc.streetChance) {
      const generated = generateStreetRecruit(loc.id, loc.name, state.day);
      setEncounter({
        girl: generated,
        locationId: loc.id,
        locationName: loc.name,
        dialogueStep: 0,
        rapport: 20,
      });
      setStatusLog(`Nouvelle rencontre dans la rue à ${loc.name} : ${generated.fullName} !`);
    } else {
      setStatusLog(`Rien de particulier à ${loc.name} pour le moment. Essaie un autre quartier ou recommence.`);
    }
  };

  const handleTalkEncounter = (tone: 'friendly' | 'bold' | 'opportunity') => {
    if (!encounter) return;
    const gain = tone === 'friendly' ? 22 : tone === 'bold' ? 28 : 25;
    const g = encounter.girl;
    const nextAcademy = {
      ...g.academy,
      affection: Math.min(100, g.academy.affection + (tone === 'friendly' ? 10 : 4)),
      corruption: Math.min(100, g.academy.corruption + (tone === 'bold' ? 10 : 3)),
      motivation: Math.min(100, g.academy.motivation + (tone === 'opportunity' ? 12 : 4)),
    };
    const synced = computeClubStatsFromAcademy(nextAcademy, g.physical, g.club);
    const updatedGirl: UnifiedGirl = {
      ...g,
      academy: nextAcademy,
      club: synced.club,
      consents: synced.consents,
    };
    setEncounter({
      ...encounter,
      girl: updatedGirl,
      dialogueStep: encounter.dialogueStep + 1,
      rapport: Math.min(100, encounter.rapport + gain),
    });
    setStatusLog(
      tone === 'friendly'
        ? `${g.firstName} apprécie ton approche bienveillante (+Affection, +Rapport).`
        : tone === 'bold'
          ? `${g.firstName} réagit à ton assurance (+Corruption, +Ouverture future).`
          : `${g.firstName} est très intéressée par l'académie et tes contacts (+Motivation).`,
    );
  };

  const handleEnrollAcademy = () => {
    if (!encounter) return;
    const g = encounter.girl;
    const enrollCost = 150;
    if (state.money < enrollCost) {
      setStatusLog(`Il faut ${enrollCost}$ pour traiter son inscription à Corrupted Academy.`);
      return;
    }
    const enrolled: UnifiedGirl = {
      ...g,
      stage: 'academy',
      academy: { ...g.academy, daysEnrolled: 1 },
    };
    onUpdateState((prev) => {
      const exists = prev.girls.some((x) => x.id === enrolled.id);
      const nextGirls = exists
        ? prev.girls.map((x) => (x.id === enrolled.id ? enrolled : x))
        : [...prev.girls, enrolled];
      return {
        ...prev,
        money: prev.money - enrollCost,
        girls: nextGirls,
        stats: { ...prev.stats, totalStreetRecruits: prev.stats.totalStreetRecruits + 1 },
        notifications: [
          {
            id: `enroll-${Date.now()}`,
            time: `J${prev.day}`,
            type: 'success' as const,
            message: `${enrolled.fullName} (rencontrée à ${encounter.locationName}) a rejoint Corrupted Academy !`,
          },
          ...prev.notifications,
        ].slice(0, 40),
      };
    });
    setStatusLog(`${enrolled.fullName} est maintenant élève à Corrupted Academy !`);
    setEncounter(null);
  };

  const handleRecruitClubDirect = () => {
    if (!encounter) return;
    const g = encounter.girl;
    const cost = computeClubRecruitmentCost(g);
    if (state.money < cost.money || state.reputation < cost.reputation) {
      setStatusLog(
        `Pas assez de ressources pour un recrutement direct (${cost.money}$ et Rep ${cost.reputation} requis). Passe par l'Académie pour obtenir un rabais Alumni !`,
      );
      return;
    }
    const recruited: UnifiedGirl = {
      ...g,
      stage: 'club',
      revealedInScrambled: true,
    };
    onUpdateState((prev) => {
      const exists = prev.girls.some((x) => x.id === recruited.id);
      const nextGirls = exists
        ? prev.girls.map((x) => (x.id === recruited.id ? recruited : x))
        : [...prev.girls, recruited];
      return {
        ...prev,
        money: prev.money - cost.money,
        reputation: prev.reputation - cost.reputation,
        girls: nextGirls,
        stats: { ...prev.stats, totalStreetRecruits: prev.stats.totalStreetRecruits + 1 },
        notifications: [
          {
            id: `club-dir-${Date.now()}`,
            time: `J${prev.day}`,
            type: 'synergy' as const,
            message: `${recruited.fullName} a été recrutée directement depuis la rue vers le Venus's Club !`,
          },
          ...prev.notifications,
        ].slice(0, 40),
      };
    });
    setStatusLog(`${recruited.fullName} travaille désormais au Venus's Club !`);
    setEncounter(null);
  };

  const handlePhotoSession = (girlId: string) => {
    const cost = 120;
    if (state.money < cost) {
      setStatusLog(`Il faut ${cost}$ pour louer le studio photo.`);
      return;
    }
    onUpdateState((prev) => {
      const girls = prev.girls.map((g) => {
        if (g.id !== girlId) return g;
        const nextAcademy = {
          ...g.academy,
          shootProficiency: Math.min(100, g.academy.shootProficiency + 12),
          naturism: Math.min(100, g.academy.naturism + 8),
          fame: Math.min(100, g.academy.fame + 10),
        };
        const synced = computeClubStatsFromAcademy(nextAcademy, g.physical, g.club);
        return { ...g, academy: nextAcademy, club: synced.club, consents: synced.consents };
      });
      return {
        ...prev,
        money: prev.money - cost,
        reputation: prev.reputation + 2,
        academyPrestige: prev.academyPrestige + 2,
        girls,
        notifications: [
          {
            id: `shoot-${Date.now()}`,
            time: `J${prev.day}`,
            type: 'info' as const,
            message: `Séance photo réalisée au Studio : +Notoriété, +Naturisme & +Pose Club !`,
          },
          ...prev.notifications,
        ].slice(0, 40),
      };
    });
    setStatusLog('Séance photo terminée ! Notoriété, Naturisme et compétence Pose Club augmentés.');
  };

  const academyGirls = state.girls.filter((g) => g.stage === 'academy');

  return (
    <div className="mx-auto grid max-w-[1600px] grid-cols-1 gap-5 p-4 lg:grid-cols-12">
      {/* Carte de la ville */}
      <div className="lg:col-span-7 space-y-4">
        <div className="rounded-2xl border border-white/10 bg-slate-900/90 p-4">
          <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
            <div>
              <h2 className="text-lg font-bold text-white flex items-center gap-2">
                <MapPin className="h-5 w-5 text-sky-400" />
                Carte de la Ville & Recrutement de Rue
              </h2>
              <p className="text-xs text-slate-400">
                Clique sur un quartier pour explorer, aborder de nouvelles filles ou lancer un shooting.
              </p>
            </div>
            <button
              onClick={() => handleExploreLocation(selectedLocId)}
              className="flex items-center gap-1.5 rounded-lg bg-sky-500 px-3 py-2 text-xs font-bold text-slate-950 hover:bg-sky-400"
            >
              <Search className="h-3.5 w-3.5" />
              Patrouiller ({selectedLoc.name})
            </button>
          </div>

          <div className="relative aspect-[16/9] w-full overflow-hidden rounded-xl border border-white/10 bg-slate-950">
            <img
              src="/assets/academy/bg/city_map.webp"
              alt="Carte de la ville"
              className="h-full w-full object-cover opacity-90"
            />
            <div className="absolute inset-0 bg-gradient-to-t from-slate-950/60 via-transparent to-slate-950/20" />

            {CITY_LOCATIONS.map((loc) => {
              const active = loc.id === selectedLocId;
              return (
                <button
                  key={loc.id}
                  onClick={() => handleExploreLocation(loc.id)}
                  style={{ left: `${loc.x}%`, top: `${loc.y}%` }}
                  className={`group absolute -translate-x-1/2 -translate-y-1/2 flex flex-col items-center transition ${
                    active ? 'z-20 scale-110' : 'z-10 hover:scale-110'
                  }`}
                >
                  <div
                    className={`rounded-xl border p-1.5 backdrop-blur-md transition ${
                      active
                        ? 'border-sky-400 bg-sky-500/40 shadow-lg shadow-sky-500/40'
                        : 'border-white/25 bg-slate-950/80 group-hover:border-rose-400'
                    }`}
                  >
                    <img src={loc.icon} alt={loc.name} className="h-9 w-9 object-contain" />
                  </div>
                  <span className="mt-1 rounded bg-slate-950/85 px-2 py-0.5 text-[10px] font-bold text-white shadow">
                    {loc.name}
                  </span>
                </button>
              );
            })}
          </div>

          <div className="mt-3 rounded-xl border border-sky-500/20 bg-sky-500/10 px-3 py-2 text-xs text-sky-100">
            {statusLog}
          </div>
        </div>

        {/* Raccourcis rapides vers les salles de l'Académie */}
        <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
          <button
            onClick={() => onNavigate('academy_office')}
            className="flex items-center gap-3 rounded-xl border border-white/10 bg-slate-900/90 p-3 text-left hover:border-sky-400/50"
          >
            <img src="/assets/academy/icons/pc_management_menu.webp" alt="" className="h-9 w-9" />
            <div>
              <div className="text-xs font-bold text-white">Bureau & PC</div>
              <div className="text-[11px] text-slate-400">Règles, PTA & Élèves</div>
            </div>
          </button>

          <button
            onClick={() => onNavigate('academy_exam')}
            className="flex items-center gap-3 rounded-xl border border-white/10 bg-slate-900/90 p-3 text-left hover:border-rose-400/50"
          >
            <img src="/assets/academy/icons/pc_class_assignment.webp" alt="" className="h-9 w-9" />
            <div>
              <div className="text-xs font-bold text-white">Salle d’Examen</div>
              <div className="text-[11px] text-slate-400">Former & Corrompre</div>
            </div>
          </button>

          <button
            onClick={() => onNavigate('academy_graduation')}
            className="flex items-center gap-3 rounded-xl border border-white/10 bg-slate-900/90 p-3 text-left hover:border-amber-400/50"
          >
            <img src="/assets/academy/icons/pc_student.webp" alt="" className="h-9 w-9" />
            <div>
              <div className="text-xs font-bold text-white">Remise des Diplômes</div>
              <div className="text-[11px] text-slate-400">Envoyer vers le Club</div>
            </div>
          </button>
        </div>
      </div>

      {/* Panneau Lieu / Rencontre dans la rue */}
      <div className="lg:col-span-5 space-y-4">
        <div className="overflow-hidden rounded-2xl border border-white/10 bg-slate-900/90">
          <div className="relative h-44 w-full">
            <img src={selectedLoc.bg} alt={selectedLoc.name} className="h-full w-full object-cover" />
            <div className="absolute inset-0 bg-gradient-to-t from-slate-950 via-slate-950/35 to-transparent" />
            <div className="absolute bottom-3 left-4 right-4">
              <div className="text-xs font-semibold uppercase tracking-wider text-sky-300">
                Quartier sélectionné
              </div>
              <h3 className="text-xl font-bold text-white">{selectedLoc.name}</h3>
              <p className="text-xs text-slate-300">{selectedLoc.description}</p>
            </div>
          </div>

          <div className="p-4">
            {encounter ? (
              <div className="space-y-4">
                <div className="flex gap-4">
                  <img
                    src={getPortraitForOpenness(encounter.girl, 'academy')}
                    alt={encounter.girl.fullName}
                    className="h-44 w-32 shrink-0 rounded-xl border border-white/15 object-cover object-top bg-slate-950"
                  />
                  <div className="flex-1 space-y-2">
                    <div className="flex items-start justify-between gap-2">
                      <div>
                        <h4 className="text-lg font-bold text-white">{encounter.girl.fullName}</h4>
                        <div className="text-xs text-slate-400">
                          {encounter.girl.physical.age} ans · {encounter.girl.physical.height} cm ·{' '}
                          {encounter.girl.physical.hairColor} / {encounter.girl.physical.bustType}
                        </div>
                      </div>
                      <span className="rounded-full bg-rose-500/20 px-2.5 py-0.5 text-xs font-bold text-rose-300">
                        Rapport {encounter.rapport}%
                      </span>
                    </div>

                    <p className="text-xs text-slate-300 leading-relaxed">{encounter.girl.bio}</p>

                    <div className="grid grid-cols-2 gap-1.5 pt-1 text-[11px]">
                      <div className="rounded bg-white/5 px-2 py-1">
                        Corruption: <strong className="text-rose-300">{encounter.girl.academy.corruption}</strong>
                      </div>
                      <div className="rounded bg-white/5 px-2 py-1">
                        Naturisme: <strong className="text-amber-300">{encounter.girl.academy.naturism}</strong>
                      </div>
                      <div className="rounded bg-white/5 px-2 py-1">
                        Ouverture Club: <strong className="text-fuchsia-300">{encounter.girl.club.openness}</strong>
                      </div>
                      <div className="rounded bg-white/5 px-2 py-1">
                        Spécialité: <strong className="text-sky-300">{encounter.girl.club.specialty}</strong>
                      </div>
                    </div>
                  </div>
                </div>

                {/* Interactions de rue */}
                <div className="grid grid-cols-3 gap-2">
                  <button
                    onClick={() => handleTalkEncounter('friendly')}
                    className="flex items-center justify-center gap-1 rounded-lg border border-sky-500/30 bg-sky-500/15 px-2 py-2 text-xs font-semibold text-sky-200 hover:bg-sky-500/25"
                  >
                    <MessageCircleHeart className="h-3.5 w-3.5" />
                    Discuter
                  </button>
                  <button
                    onClick={() => handleTalkEncounter('bold')}
                    className="flex items-center justify-center gap-1 rounded-lg border border-rose-500/30 bg-rose-500/15 px-2 py-2 text-xs font-semibold text-rose-200 hover:bg-rose-500/25"
                  >
                    <Sparkles className="h-3.5 w-3.5" />
                    Séduire
                  </button>
                  <button
                    onClick={() => handleTalkEncounter('opportunity')}
                    className="flex items-center justify-center gap-1 rounded-lg border border-amber-500/30 bg-amber-500/15 px-2 py-2 text-xs font-semibold text-amber-200 hover:bg-amber-500/25"
                  >
                    <UserPlus className="h-3.5 w-3.5" />
                    Proposer
                  </button>
                </div>

                {/* Décision de recrutement : École OU Club direct */}
                <div className="grid grid-cols-1 gap-2 sm:grid-cols-2 pt-1 border-t border-white/10">
                  <button
                    onClick={handleEnrollAcademy}
                    className="flex items-center justify-center gap-2 rounded-xl bg-sky-500 px-3 py-2.5 text-xs font-bold text-slate-950 hover:bg-sky-400"
                  >
                    <GraduationCap className="h-4 w-4" />
                    Inscrire à l’Académie (150 $)
                  </button>
                  <button
                    onClick={handleRecruitClubDirect}
                    className="flex items-center justify-center gap-2 rounded-xl bg-rose-500 px-3 py-2.5 text-xs font-bold text-white hover:bg-rose-400"
                  >
                    <Building2 className="h-4 w-4" />
                    Recruter au Club ({encounter.girl.moneyCost} $)
                  </button>
                </div>
              </div>
            ) : selectedLocId === 'shoot_studio' ? (
              <div className="space-y-3">
                <div className="text-xs font-semibold text-slate-300 flex items-center gap-2">
                  <Camera className="h-4 w-4 text-amber-300" />
                  Séance Photo au Studio (120 $ · +Pose & +Notoriété pour le Club)
                </div>
                <div className="grid max-h-64 grid-cols-1 gap-2 overflow-y-auto pr-1">
                  {academyGirls.map((g) => (
                    <div
                      key={g.id}
                      className="flex items-center justify-between rounded-xl border border-white/10 bg-white/5 p-2"
                    >
                      <div className="flex items-center gap-2.5">
                        <img
                          src={getPortraitForOpenness(g, 'academy')}
                          alt={g.fullName}
                          className="h-10 w-10 rounded-lg object-cover object-top"
                        />
                        <div>
                          <div className="text-xs font-bold text-white">{g.fullName}</div>
                          <div className="text-[11px] text-slate-400">
                            Pose {g.club.posing} · Notoriété {g.academy.fame}
                          </div>
                        </div>
                      </div>
                      <button
                        onClick={() => handlePhotoSession(g.id)}
                        className="rounded-lg bg-amber-500 px-2.5 py-1.5 text-xs font-bold text-slate-950 hover:bg-amber-400"
                      >
                        Shooter (120 $)
                      </button>
                    </div>
                  ))}
                </div>
              </div>
            ) : (
              <div className="space-y-3">
                <p className="text-xs text-slate-400">
                  Patrouille dans ce lieu pour croiser des recrues potentielles. Chaque quartier
                  influence les traits de départ des filles rencontrées (ex. Plage = Naturisme,
                  Bar = Ouverture Club).
                </p>
                <div className="flex flex-wrap gap-2">
                  <button
                    onClick={() => handleExploreLocation(selectedLocId)}
                    className="rounded-xl bg-sky-500 px-4 py-2 text-xs font-bold text-slate-950 hover:bg-sky-400"
                  >
                    Chercher quelqu’un ici
                  </button>
                  {selectedLocId === 'academy' && academyGirls[0] && (
                    <button
                      onClick={() => onSelectStudentForExam(academyGirls[0].id)}
                      className="rounded-xl border border-rose-400/40 bg-rose-500/15 px-4 py-2 text-xs font-bold text-rose-200 hover:bg-rose-500/25"
                    >
                      Aller directement en cours / examen
                    </button>
                  )}
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
