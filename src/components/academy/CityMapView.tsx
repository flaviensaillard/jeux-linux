import React, { useState } from 'react';
import {
  Anchor,
  Building2,
  Camera,
  GraduationCap,
  MapPin,
  MessageCircleHeart,
  ShoppingBag,
  Sparkles,
  Trees,
  Umbrella,
  UserPlus,
  Wine,
  X,
} from 'lucide-react';
import { CITY_LOCATIONS } from '../../data/academyCatalog';
import { advancePhaseOrDay } from '../../engine/gameStore';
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

// Vraies icônes illustrées de Corrupted Academy sur city_map.webp
const MAP_PINS: Record<
  string,
  { left: string; top: string; img: string; color: string; Icon: React.FC<{ className?: string }> }
> = {
  home: { left: '75%', top: '31%', img: '/assets/academy/icons/map_home.webp', color: 'bg-indigo-500 border-indigo-200', Icon: Building2 },
  beach: { left: '12%', top: '23%', img: '/assets/academy/icons/map_beach.webp', color: 'bg-amber-500 border-amber-200', Icon: Umbrella },
  pier: { left: '10%', top: '45%', img: '/assets/academy/icons/map_pier.webp', color: 'bg-cyan-500 border-cyan-200', Icon: Anchor },
  park: { left: '26%', top: '69%', img: '/assets/academy/icons/map_park.webp', color: 'bg-emerald-500 border-emerald-200', Icon: Trees },
  mall: { left: '44%', top: '35%', img: '/assets/academy/icons/map_mall.webp', color: 'bg-fuchsia-500 border-fuchsia-200', Icon: ShoppingBag },
  bar: { left: '54%', top: '54%', img: '/assets/academy/icons/map_sponsor_bar.webp', color: 'bg-purple-600 border-purple-200', Icon: Wine },
  shoot_studio: { left: '68%', top: '14%', img: '/assets/academy/icons/map_shoot_studio.webp', color: 'bg-pink-500 border-pink-200', Icon: Camera },
  academy: { left: '84%', top: '46%', img: '/assets/academy/icons/map_academy.webp', color: 'bg-sky-500 border-sky-200', Icon: GraduationCap },
};

export const CityMapView: React.FC<Props> = ({
  state,
  onUpdateState,
  onNavigate,
  onSelectStudentForExam,
}) => {
  const [selectedLocId, setSelectedLocId] = useState<string | null>(null);
  const [encounter, setEncounter] = useState<StreetEncounter | null>(null);
  const [hoveredName, setHoveredName] = useState<string>('');
  const [statusLog, setStatusLog] = useState<string>(
    'Clique directement sur un bâtiment de la ville pour explorer, recruter ou entrer au Club.',
  );

  const selectedLoc = CITY_LOCATIONS.find((l) => l.id === selectedLocId) ?? CITY_LOCATIONS[0];
  const academyGirls = state.girls.filter((g) => g.stage === 'academy');

  const handleExploreLocation = (locId: string) => {
    setSelectedLocId(locId);
    const loc = CITY_LOCATIONS.find((l) => l.id === locId) ?? CITY_LOCATIONS[0];
    setEncounter(null);

    if (locId === 'academy' || locId === 'shoot_studio' || locId === 'home') {
      return;
    }

    const existingStreet = state.girls.filter((g) => g.stage === 'street');
    if (existingStreet.length > 0 && Math.random() < 0.38) {
      const pick = existingStreet[Math.floor(Math.random() * existingStreet.length)];
      setEncounter({
        girl: pick,
        locationId: loc.id,
        locationName: loc.name,
        dialogueStep: 0,
        rapport: 28,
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
        rapport: 22,
      });
      setStatusLog(`Nouvelle rencontre dans la rue à ${loc.name} : ${generated.fullName} !`);
    } else {
      setSelectedLocId(null);
      setStatusLog(`Personne de nouveau à ${loc.name} pour l’instant. Essaie un autre quartier !`);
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
        ? `« Tu as l'air vraiment sympa… Raconte-moi comment ça se passe à ton école ! »`
        : tone === 'bold'
          ? `« Tu ne perds pas de temps dis donc… Ça me plaît bien, continue. »`
          : `« Une bourse d'études et des soirées VIP ? Montre-moi ça de plus près ! »`,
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
    setSelectedLocId(null);
  };

  const handleRecruitClubDirect = () => {
    if (!encounter) return;
    const g = encounter.girl;
    const cost = computeClubRecruitmentCost(g);
    if (state.money < cost.money || state.reputation < cost.reputation) {
      setStatusLog(
        `Fonds insuffisants (${cost.money}$ et Rep ${cost.reputation} requis). Inscris-la d’abord à l’Académie pour payer 150$ et profiter du rabais Alumni !`,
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
    setSelectedLocId(null);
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
    setStatusLog(`Séance photo terminée ! Pose, Naturisme et Prestige augmentés.`);
  };

  return (
    <div className="relative h-[calc(100vh-49px)] w-full overflow-hidden bg-[#070912]">
      {/* Carte interactive plein écran */}
      <div className="relative flex h-full w-full items-center justify-center overflow-auto bg-[#0b101d]">
        <div className="relative w-full max-w-[1680px] aspect-[16/9] shadow-2xl">
          <img
            src="/assets/academy/bg/city_map.webp"
            alt="Carte de la ville"
            className="h-full w-full object-cover select-none"
          />

          {/* Vraies icônes illustrées de Corrupted Academy cliquables sur la carte */}
          {[
            { id: 'home', name: 'Maison (Chambre)', description: 'Dormir jusqu’au lendemain matin et récupérer votre énergie.' },
            ...CITY_LOCATIONS,
          ].map((loc) => {
            const pin = MAP_PINS[loc.id];
            return (
              <button
                key={loc.id}
                type="button"
                onMouseEnter={() => setHoveredName(`${loc.name} — ${loc.description}`)}
                onMouseLeave={() => setHoveredName('')}
                onClick={() => handleExploreLocation(loc.id)}
                style={{ left: pin?.left ?? '50%', top: pin?.top ?? '50%' }}
                className="group absolute z-10 -translate-x-1/2 -translate-y-1/2 flex flex-col items-center cursor-pointer transition-transform duration-150 hover:z-30 hover:scale-110 focus:outline-none"
              >
                <img
                  src={pin?.img ?? '/assets/academy/icons/map_academy.webp'}
                  alt={loc.name}
                  className="h-16 w-16 object-contain drop-shadow-[0_6px_16px_rgba(0,0,0,0.95)] transition group-hover:brightness-115 md:h-20 md:w-20"
                />
                <span className="mt-1 whitespace-nowrap rounded-full border border-white/30 bg-black/90 px-3 py-0.5 text-xs font-black text-white shadow-xl group-hover:border-sky-300 group-hover:text-sky-200">
                  {loc.name}
                </span>
              </button>
            );
          })}

          {/* Entrée directe vers Venus's Club sur la carte */}
          <button
            type="button"
            onMouseEnter={() =>
              setHoveredName("Venus's Club — Entrer dans le club de nuit et gérer les cabines")
            }
            onMouseLeave={() => setHoveredName('')}
            onClick={() => onNavigate('club_hub')}
            style={{ left: '70%', top: '69%' }}
            className="group absolute z-10 -translate-x-1/2 -translate-y-1/2 flex flex-col items-center cursor-pointer transition-transform hover:z-30 hover:scale-110"
          >
            <div className="rounded-2xl border-2 border-rose-400 bg-black/85 px-3 py-1.5 shadow-[0_0_28px_rgba(244,63,94,0.75)] backdrop-blur-sm group-hover:border-rose-200">
              <img src="/assets/club/ui/logo.webp" alt="Venus's Club" className="h-10 object-contain" />
            </div>
            <span className="mt-1 rounded-full border border-rose-300/60 bg-rose-600 px-3 py-0.5 text-xs font-black text-white shadow-lg">
              Entrer au Venus’s Club
            </span>
          </button>
        </div>

        {/* Barre rapide des lieux en haut de la carte */}
        <div className="fixed left-1/2 top-14 z-20 flex max-w-[95vw] -translate-x-1/2 flex-wrap items-center justify-center gap-1.5 rounded-full border border-white/15 bg-black/80 px-3 py-1.5 backdrop-blur-md shadow-xl">
          {[
            { id: 'home', name: 'Maison' },
            ...CITY_LOCATIONS,
          ].map((loc) => {
            const pin = MAP_PINS[loc.id];
            const PinIcon = pin?.Icon ?? MapPin;
            return (
              <button
                key={`bar-${loc.id}`}
                type="button"
                onClick={() => handleExploreLocation(loc.id)}
                className="flex items-center gap-1.5 rounded-full border border-white/15 bg-white/10 px-2.5 py-1 text-[11px] font-bold text-white hover:border-sky-400 hover:bg-sky-500/25"
              >
                <PinIcon className="h-3.5 w-3.5 text-sky-300" />
                {loc.name}
              </button>
            );
          })}
          <button
            type="button"
            onClick={() => onNavigate('club_hub')}
            className="flex items-center gap-1.5 rounded-full bg-rose-600 px-3 py-1 text-[11px] font-black text-white hover:bg-rose-500"
          >
            <Building2 className="h-3.5 w-3.5" />
            Venus’s Club
          </button>
        </div>

        {/* Bandeau flottant en bas de carte */}
        <div className="pointer-events-none fixed bottom-4 left-1/2 z-20 w-[92%] max-w-3xl -translate-x-1/2">
          <div className="game-glass rounded-2xl px-4 py-2.5 text-center text-xs font-medium text-slate-100 shadow-2xl">
            {hoveredName || statusLog}
          </div>
        </div>
      </div>

      {/* SCÈNE VISUAL NOVEL PLEIN ÉCRAN : Rencontre de rue */}
      {encounter && (
        <div className="fixed inset-0 top-12 z-30 flex flex-col justify-end overflow-hidden bg-black">
          <img
            src={selectedLoc.bg}
            alt={selectedLoc.name}
            className="absolute inset-0 h-full w-full object-cover"
          />
          <div className="absolute inset-0 bg-gradient-to-t from-black/90 via-black/20 to-black/40" />

          {/* Bouton fermer en haut à droite */}
          <button
            onClick={() => {
              setEncounter(null);
              setSelectedLocId(null);
            }}
            className="absolute right-5 top-4 z-20 flex items-center gap-1 rounded-full border border-white/20 bg-black/70 px-3.5 py-1.5 text-xs font-bold text-white hover:bg-black"
          >
            <X className="h-4 w-4" /> Quitter le lieu
          </button>

          {/* Grand personnage debout devant le décor */}
          <div className="pointer-events-none relative z-10 flex flex-1 items-end justify-center overflow-hidden">
            <img
              src={getPortraitForOpenness(encounter.girl, 'academy')}
              alt={encounter.girl.fullName}
              className="h-[78vh] max-h-[820px] object-contain object-bottom drop-shadow-[0_10px_35px_rgba(0,0,0,0.9)]"
            />
          </div>

          {/* Boîte de dialogue style Ren'Py en bas */}
          <div className="relative z-20 mx-auto mb-5 w-[95%] max-w-5xl">
            <div className="mb-1.5 flex items-center justify-between px-2">
              <div className="vn-namebox rounded-t-xl rounded-br-xl px-5 py-1.5 text-sm font-black text-white">
                {encounter.girl.fullName} · {encounter.girl.physical.age} ans
              </div>
              <div className="flex items-center gap-2 rounded-full border border-white/20 bg-black/80 px-3 py-1 text-xs font-bold text-rose-300">
                <span>{selectedLoc.name}</span>
                <span>·</span>
                <span>Rapport {encounter.rapport}%</span>
                <span>·</span>
                <span className="text-fuchsia-300">Ouv. {encounter.girl.club.openness}%</span>
              </div>
            </div>

            <div className="vn-textbox rounded-2xl p-5 space-y-4">
              <p className="text-sm leading-relaxed text-slate-100">
                {encounter.dialogueStep === 0 ? encounter.girl.bio : statusLog}
              </p>

              <div className="flex flex-wrap items-center justify-between gap-2 pt-1">
                <div className="flex flex-wrap gap-2">
                  <button
                    onClick={() => handleTalkEncounter('friendly')}
                    className="flex items-center gap-1.5 rounded-xl border border-sky-400/40 bg-sky-500/20 px-3.5 py-2 text-xs font-bold text-sky-100 hover:bg-sky-500/35"
                  >
                    <MessageCircleHeart className="h-3.5 w-3.5" /> Discuter
                  </button>
                  <button
                    onClick={() => handleTalkEncounter('bold')}
                    className="flex items-center gap-1.5 rounded-xl border border-rose-400/40 bg-rose-500/20 px-3.5 py-2 text-xs font-bold text-rose-100 hover:bg-rose-500/35"
                  >
                    <Sparkles className="h-3.5 w-3.5" /> Séduire
                  </button>
                  <button
                    onClick={() => handleTalkEncounter('opportunity')}
                    className="flex items-center gap-1.5 rounded-xl border border-amber-400/40 bg-amber-500/20 px-3.5 py-2 text-xs font-bold text-amber-100 hover:bg-amber-500/35"
                  >
                    <UserPlus className="h-3.5 w-3.5" /> Parler du Club
                  </button>
                </div>

                <div className="flex flex-wrap gap-2">
                  <button
                    onClick={handleEnrollAcademy}
                    className="flex items-center gap-1.5 rounded-xl bg-sky-500 px-4 py-2 text-xs font-black text-slate-950 hover:bg-sky-400"
                  >
                    <GraduationCap className="h-4 w-4" /> Inscrire à l’Académie (150$)
                  </button>
                  <button
                    onClick={handleRecruitClubDirect}
                    className="flex items-center gap-1.5 rounded-xl bg-rose-500 px-4 py-2 text-xs font-black text-white hover:bg-rose-400"
                  >
                    <Building2 className="h-4 w-4" /> Recruter au Club ({encounter.girl.moneyCost}$)
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* SCÈNE MAISON / CHAMBRE */}
      {!encounter && selectedLocId === 'home' && (
        <div className="fixed inset-0 top-12 z-30 flex items-end justify-center bg-black/80 p-6">
          <img
            src="/assets/academy/bg/bedroom.webp"
            alt="Chambre"
            className="absolute inset-0 h-full w-full object-cover"
          />
          <div className="relative z-10 vn-textbox w-full max-w-3xl rounded-2xl p-6 space-y-4">
            <div className="flex items-center justify-between">
              <div className="vn-namebox rounded-xl px-4 py-1 text-sm font-black text-white">
                Maison — Chambre
              </div>
              <button
                onClick={() => setSelectedLocId(null)}
                className="rounded-lg bg-white/10 p-1.5 text-white hover:bg-white/20"
              >
                <X className="h-4 w-4" />
              </button>
            </div>
            <p className="text-sm text-slate-200">
              Tu es dans ta chambre (Jour {state.day}). Tu peux dormir pour passer au lendemain matin, reposer les filles et encaisser tes revenus.
            </p>
            <div className="flex flex-wrap gap-3">
              <button
                onClick={() => {
                  onUpdateState((prev) => {
                    let s = prev;
                    const guard = s.phase === 'morning' ? 4 : s.phase === 'afternoon' ? 3 : s.phase === 'evening' ? 2 : 1;
                    for (let i = 0; i < guard; i++) s = advancePhaseOrDay(s);
                    return s;
                  });
                  setStatusLog('Une bonne nuit de sommeil ! Nouveau jour commencé.');
                  setSelectedLocId(null);
                }}
                className="rounded-xl bg-indigo-500 px-5 py-2.5 text-xs font-black text-white hover:bg-indigo-400"
              >
                Dormir jusqu’au lendemain matin
              </button>
              <button
                onClick={() => onNavigate('academy_office')}
                className="rounded-xl bg-sky-500/20 border border-sky-400/40 px-4 py-2.5 text-xs font-bold text-sky-200 hover:bg-sky-500/35"
              >
                Aller au Bureau / PTA
              </button>
            </div>
          </div>
        </div>
      )}

      {/* SCÈNE ACADÉMIE (accès rapide Bureau / Examen / Cour) */}
      {!encounter && selectedLocId === 'academy' && (
        <div className="fixed inset-0 top-12 z-30 flex items-end justify-center bg-black/80 p-6">
          <img
            src="/assets/academy/bg/school_outside.webp"
            alt="Corrupted Academy"
            className="absolute inset-0 h-full w-full object-cover opacity-80"
          />
          <div className="relative z-10 vn-textbox w-full max-w-3xl rounded-2xl p-6 space-y-4">
            <div className="flex items-center justify-between">
              <div className="vn-namebox rounded-xl px-4 py-1 text-sm font-black text-white">
                {state.academyName}
              </div>
              <button
                onClick={() => setSelectedLocId(null)}
                className="rounded-lg bg-white/10 p-1.5 text-white hover:bg-white/20"
              >
                <X className="h-4 w-4" />
              </button>
            </div>
            <p className="text-sm text-slate-200">
              Tu te tiens devant le portail de l’Académie. {academyGirls.length} élève(s) sont
              actuellement inscrites. Où veux-tu aller ?
            </p>
            <div className="flex flex-wrap gap-3">
              <button
                onClick={() => onNavigate('academy_office')}
                className="rounded-xl bg-sky-500 px-5 py-2.5 text-xs font-black text-slate-950 hover:bg-sky-400"
              >
                Entrer dans mon Bureau (PC)
              </button>
              {academyGirls[0] && (
                <button
                  onClick={() => onSelectStudentForExam(academyGirls[0].id)}
                  className="rounded-xl bg-rose-500 px-5 py-2.5 text-xs font-black text-white hover:bg-rose-400"
                >
                  Aller en Salle d’Examen
                </button>
              )}
              <button
                onClick={() => onNavigate('academy_graduation')}
                className="rounded-xl border border-amber-400/50 bg-amber-500/20 px-4 py-2.5 text-xs font-bold text-amber-200 hover:bg-amber-500/30"
              >
                Cérémonie de Diplôme
              </button>
            </div>
          </div>
        </div>
      )}

      {/* SCÈNE STUDIO PHOTO */}
      {!encounter && selectedLocId === 'shoot_studio' && (
        <div className="fixed inset-0 top-12 z-30 flex items-center justify-center bg-black/85 p-6">
          <img
            src="/assets/academy/bg/shoot_studio.webp"
            alt="Studio Photo"
            className="absolute inset-0 h-full w-full object-cover opacity-55"
          />
          <div className="relative z-10 vn-textbox w-full max-w-3xl rounded-2xl p-6 space-y-4">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2 text-base font-black text-amber-300">
                <Camera className="h-5 w-5" />
                Studio Photo & Vidéo (120$ · +Pose & +Notoriété)
              </div>
              <button
                onClick={() => setSelectedLocId(null)}
                className="rounded-lg bg-white/10 p-1.5 text-white hover:bg-white/20"
              >
                <X className="h-4 w-4" />
              </button>
            </div>
            <div className="grid max-h-80 grid-cols-1 gap-2.5 overflow-y-auto sm:grid-cols-2">
              {academyGirls.map((g) => (
                <div
                  key={g.id}
                  className="flex items-center justify-between rounded-xl border border-white/15 bg-black/55 p-2.5"
                >
                  <div className="flex items-center gap-3">
                    <img
                      src={getPortraitForOpenness(g, 'academy')}
                      alt={g.fullName}
                      className="h-14 w-12 rounded-lg object-cover object-top"
                    />
                    <div className="text-xs">
                      <div className="font-bold text-white">{g.fullName}</div>
                      <div className="text-slate-300">
                        Pose {g.club.posing} · Notoriété {g.academy.fame}
                      </div>
                    </div>
                  </div>
                  <button
                    onClick={() => handlePhotoSession(g.id)}
                    className="rounded-lg bg-amber-400 px-3 py-1.5 text-xs font-black text-slate-950 hover:bg-amber-300"
                  >
                    Shooter
                  </button>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
