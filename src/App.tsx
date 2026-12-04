import React, { useEffect, useState } from 'react';
import { AcademyOfficeView } from './components/academy/AcademyOfficeView';
import { CityMapView } from './components/academy/CityMapView';
import { ExamRoomView } from './components/academy/ExamRoomView';
import { GraduationView } from './components/academy/GraduationView';
import { AssistantOfficeView } from './components/club/AssistantOfficeView';
import { BoothGameView } from './components/club/BoothGameView';
import { ClubHubView } from './components/club/ClubHubView';
import { ClubManagementViews } from './components/club/ClubManagementViews';
import { PlanningBackOfficeView } from './components/club/PlanningBackOfficeView';
import { RecruitmentView } from './components/club/RecruitmentView';
import { MainMenu } from './components/MainMenu';
import { TopUnifiedBar } from './components/TopUnifiedBar';
import { GallerySettingsView } from './components/tools/GallerySettingsView';
import { GirlPackStudioView } from './components/tools/GirlPackStudioView';
import { CheatConsoleModal } from './components/tools/CheatConsoleModal';
import { HealthClinicView } from './components/tools/HealthClinicView';
import { BirthChoiceModal } from './components/tools/BirthChoiceModal';
import { SocialLegalView } from './components/tools/SocialLegalView';
import { GirlChatView } from './components/tools/GirlChatView';
import { NarrativeEventModal, NightSummaryModal } from './components/tools/NarrativeEventModal';
import {
  advancePhaseOrDay,
  createInitialGameState,
  listSaveSlots,
  migrateGameState,
  saveToSlot,
} from './engine/gameStore';
import { syncGirlPacksFromDisk } from './engine/girlpackSync';
import { resolveNarrativeEventChoice } from './engine/narrativeEventsEngine';
import type { GameMode, UnifiedGameState } from './types/game';

const AUTOSAVE_KEY = 'corrupted_club_unified_autosave_v1';

function loadInitialState(): UnifiedGameState {
  try {
    const raw = localStorage.getItem(AUTOSAVE_KEY);
    if (raw) {
      const parsed = JSON.parse(raw) as UnifiedGameState;
      if (parsed && Array.isArray(parsed.girls) && parsed.day) return migrateGameState(parsed);
    }
    const slots = listSaveSlots();
    if (slots.length > 0) return migrateGameState(slots[0].state);
  } catch {
    // ignore corrupted cache
  }
  return createInitialGameState();
}

export function App() {
  const [state, setState] = useState<UnifiedGameState>(loadInitialState);
  const [mode, setMode] = useState<GameMode>('menu');
  const [selectedExamGirlId, setSelectedExamGirlId] = useState<string | null>(null);
  const [selectedChatGirlId, setSelectedChatGirlId] = useState<string | null>(null);
  const [cheatOpen, setCheatOpen] = useState<boolean>(false);
  const [toast, setToast] = useState<string | null>(null);

  // Synchronisation automatique au démarrage si des fiches existent dans girlpacks/
  useEffect(() => {
    let active = true;
    syncGirlPacksFromDisk(state, { overwriteStats: false })
      .then((res) => {
        if (!active || res.loadedCount === 0) return;
        setState((prev) => ({
          ...prev,
          girls: res.nextState.girls,
        }));
      })
      .catch(() => {
        // Silencieux si pas de serveur local ou dossier absent
      });
    return () => {
      active = false;
    };
  }, []);

  // Raccourcis clavier globaux (Alt+T, Alt+P, Alt+C, Alt+A, Alt+S, Alt+L, Alt+N)
  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      if (!e.altKey) return;
      const key = e.key.toLowerCase();
      if (key === 't' && state.cheatsEnabled) {
        e.preventDefault();
        setCheatOpen((v) => !v);
        return;
      }
      const tag = (e.target as HTMLElement | null)?.tagName;
      if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return;

      if (key === 'p') {
        e.preventDefault();
        setMode('girl_chat');
      } else if (key === 'c') {
        e.preventDefault();
        setMode('club_hub');
      } else if (key === 'a') {
        e.preventDefault();
        setMode('academy_office');
      } else if (key === 's') {
        e.preventDefault();
        setMode('health_clinic');
      } else if (key === 'l') {
        e.preventDefault();
        setMode('social_legal');
      } else if (key === 'n') {
        e.preventDefault();
        setState((prev) => advancePhaseOrDay(prev));
      }
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [state.cheatsEnabled]);

  useEffect(() => {
    try {
      localStorage.setItem(AUTOSAVE_KEY, JSON.stringify(state));
    } catch {
      // ignore storage quota
    }
  }, [state]);

  const showToast = (msg: string) => {
    setToast(msg);
    setTimeout(() => setToast(null), 2600);
  };

  const handleQuickSave = () => {
    saveToSlot(1, state);
    showToast(`Sauvegarde rapide effectuée (Jour ${state.day}) !`);
  };

  const handleNewGame = () => {
    const fresh = createInitialGameState();
    setState(fresh);
    setMode('academy_map');
    showToast('Nouvelle partie unifiée démarrée !');
  };

  const handleAdvancePhase = () => {
    setState((prev) => advancePhaseOrDay(prev));
  };

  const handleSelectStudentForExam = (girlId: string) => {
    setSelectedExamGirlId(girlId);
    setMode('academy_exam');
  };

  const handleOpenChat = (girlId: string) => {
    setSelectedChatGirlId(girlId);
    setMode('girl_chat');
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      {mode !== 'menu' && (
        <TopUnifiedBar
          state={state}
          mode={mode}
          onNavigate={setMode}
          onAdvancePhase={handleAdvancePhase}
          onQuickSave={handleQuickSave}
          onOpenCheats={() => setCheatOpen(true)}
        />
      )}

      <CheatConsoleModal
        open={cheatOpen}
        state={state}
        onClose={() => setCheatOpen(false)}
        onUpdateState={setState}
      />

      <BirthChoiceModal state={state} onUpdateState={setState} />

      {toast && (
        <div className="fixed bottom-5 right-5 z-50 rounded-xl border border-emerald-400/50 bg-slate-900/95 px-4 py-2.5 text-xs font-bold text-emerald-300 shadow-2xl">
          {toast}
        </div>
      )}

      {mode === 'menu' && (
        <MainMenu
          state={state}
          onStartOrResume={(target) => setMode(target)}
          onNewGame={handleNewGame}
        />
      )}

      {mode === 'academy_map' && (
        <CityMapView
          state={state}
          onUpdateState={setState}
          onNavigate={setMode}
          onSelectStudentForExam={handleSelectStudentForExam}
        />
      )}

      {mode === 'academy_office' && (
        <AcademyOfficeView
          state={state}
          onUpdateState={setState}
          onNavigate={setMode}
          onSelectStudentForExam={handleSelectStudentForExam}
          onOpenChat={handleOpenChat}
        />
      )}

      {mode === 'academy_exam' && (
        <ExamRoomView
          state={state}
          selectedGirlId={selectedExamGirlId}
          onSelectGirlId={setSelectedExamGirlId}
          onUpdateState={setState}
          onNavigate={setMode}
        />
      )}

      {mode === 'academy_graduation' && (
        <GraduationView state={state} onUpdateState={setState} onNavigate={setMode} />
      )}

      {mode === 'club_hub' && <ClubHubView state={state} onNavigate={setMode} onOpenChat={handleOpenChat} />}

      {mode === 'club_booths' && (
        <BoothGameView state={state} onUpdateState={setState} onNavigate={setMode} />
      )}

      {mode === 'club_recruitment' && (
        <RecruitmentView state={state} onUpdateState={setState} onNavigate={setMode} />
      )}

      {mode === 'club_planning' && (
        <PlanningBackOfficeView state={state} onUpdateState={setState} onNavigate={setMode} />
      )}

      {mode === 'club_policies' && (
        <ClubManagementViews
          section="policies"
          state={state}
          onUpdateState={setState}
          onNavigate={setMode}
        />
      )}

      {mode === 'club_improvements' && (
        <ClubManagementViews
          section="improvements"
          state={state}
          onUpdateState={setState}
          onNavigate={setMode}
        />
      )}

      {mode === 'club_crime' && (
        <ClubManagementViews
          section="crime"
          state={state}
          onUpdateState={setState}
          onNavigate={setMode}
        />
      )}

      {mode === 'club_wardrobe' && (
        <ClubManagementViews
          section="wardrobe"
          state={state}
          onUpdateState={setState}
          onNavigate={setMode}
        />
      )}

      {mode === 'club_assistant' && (
        <AssistantOfficeView state={state} onUpdateState={setState} onNavigate={setMode} />
      )}

      {mode === 'health_clinic' && (
        <HealthClinicView state={state} onUpdateState={setState} />
      )}

      {mode === 'social_legal' && (
        <SocialLegalView state={state} onUpdateState={setState} />
      )}

      {mode === 'girl_chat' && (
        <GirlChatView
          state={state}
          initialGirlId={selectedChatGirlId}
          onUpdateState={setState}
          onNavigate={setMode}
        />
      )}

      {mode === 'studio_packs' && (
        <GirlPackStudioView state={state} onUpdateState={setState} />
      )}

      {mode === 'gallery_settings' && (
        <GallerySettingsView
          state={state}
          onUpdateState={setState}
          onLoadFullState={(loaded) => {
            setState(migrateGameState(loaded));
            setMode('academy_map');
          }}
        />
      )}

      {state.pendingEvent && mode !== 'menu' && (
        <NarrativeEventModal
          state={state}
          event={state.pendingEvent}
          onChoose={(choiceId) => {
            const res = resolveNarrativeEventChoice(state, choiceId);
            setState(res.nextState);
            if (res.summary) showToast(res.summary);
          }}
        />
      )}

      {!state.pendingEvent &&
        state.pendingBirths.length === 0 &&
        state.lastNightSummary &&
        mode !== 'menu' && (
          <NightSummaryModal
            summary={state.lastNightSummary}
            onClose={() =>
              setState((prev) => ({
                ...prev,
                lastNightSummary: null,
              }))
            }
          />
        )}
    </div>
  );
}

export default App;
