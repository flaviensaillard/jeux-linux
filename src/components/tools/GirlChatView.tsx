import React, { useEffect, useRef, useState } from 'react';
import {
  Bot,
  Brain,
  CheckCircle2,
  ClipboardList,
  Handshake,
  MessageCircle,
  Send,
  Sparkles,
  Swords,
  Wifi,
  WifiOff,
} from 'lucide-react';
import {
  fulfillPromiseNow,
  generateNicoleBriefing,
  runMediationTurn,
  sendGirlChatMessage,
} from '../../engine/aiDialogueEngine';
import { getActiveConflictsForGirl } from '../../engine/socialLegalSystem';
import { getPortraitForOpenness } from '../../engine/statBridge';
import type { GameMode, LifeStage, UnifiedGameState } from '../../types/game';

interface Props {
  state: UnifiedGameState;
  initialGirlId?: string | null;
  onUpdateState: (updater: (prev: UnifiedGameState) => UnifiedGameState) => void;
  onNavigate: (mode: GameMode) => void;
}

export const GirlChatView: React.FC<Props> = ({
  state,
  initialGirlId,
  onUpdateState,
  onNavigate,
}) => {
  const [selectedGirlId, setSelectedGirlId] = useState<string>(
    initialGirlId || state.girls[0]?.id || 'elsa_jean',
  );
  const [stageFilter, setStageFilter] = useState<'all' | LifeStage>('all');
  const [inputText, setInputText] = useState('');
  const [sending, setSending] = useState(false);
  const [alpacaOnline, setAlpacaOnline] = useState<boolean | null>(null);
  const [availableModels, setAvailableModels] = useState<string[]>([]);
  const [lastEngineNote, setLastEngineNote] = useState<string>('');
  const [briefingText, setBriefingText] = useState<string>('');
  const [mediationMode, setMediationMode] = useState<boolean>(false);
  const [mediationLog, setMediationLog] = useState<Array<{ speaker: string; text: string }>>([]);

  const chatEndRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    if (initialGirlId) setSelectedGirlId(initialGirlId);
  }, [initialGirlId]);

  const activeGirl = state.girls.find((g) => g.id === selectedGirlId) ?? state.girls[0];
  const filteredGirls =
    stageFilter === 'all' ? state.girls : state.girls.filter((g) => g.stage === stageFilter);

  const activeConflicts = activeGirl ? getActiveConflictsForGirl(state, activeGirl.id) : [];
  const primaryConflict = activeConflicts[0] ?? null;

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [activeGirl?.memory?.chatHistory?.length, selectedGirlId]);

  const checkAlpaca = async () => {
    try {
      const res = await fetch(
        `/api/ai-status?baseUrl=${encodeURIComponent(state.alpaca.baseUrl)}`,
      );
      const data = (await res.json()) as { online?: boolean; models?: string[]; error?: string };
      setAlpacaOnline(Boolean(data.online));
      const models = data.models ?? [];
      setAvailableModels(models);
      if (data.online && models.length > 0 && !models.includes(state.alpaca.model)) {
        const preferred =
          models.find((m) => /abliterated|uncensored|dolphin/i.test(m)) ?? models[0];
        onUpdateState((prev) => ({
          ...prev,
          alpaca: { ...prev.alpaca, enabled: true, model: preferred },
        }));
      }
      setLastEngineNote(
        data.online
          ? `Alpaca détecté ! Modèles : ${models.join(', ') || state.alpaca.model}`
          : `Alpaca non détecté (${data.error || 'éteint'}) — mode hybride hors-ligne actif.`,
      );
    } catch {
      setAlpacaOnline(false);
      setLastEngineNote('Alpaca non détecté — mode hybride hors-ligne actif.');
    }
  };

  useEffect(() => {
    if (state.alpaca.enabled) {
      checkAlpaca();
    }
  }, [state.alpaca.enabled, state.alpaca.baseUrl]);

  const handleSend = async (customText?: string) => {
    const text = (customText ?? inputText).trim();
    if (!text || !activeGirl || sending) return;
    if (!customText) setInputText('');
    setSending(true);

    try {
      if (mediationMode && primaryConflict) {
        const gA = state.girls.find((g) => g.id === primaryConflict.girlAId);
        const gB = state.girls.find((g) => g.id === primaryConflict.girlBId);
        const res = await runMediationTurn(state, primaryConflict, text);
        setMediationLog((prev) => [
          ...prev,
          { speaker: 'Toi (Patron)', text },
          { speaker: gA?.firstName ?? 'Fille A', text: res.replyA },
          { speaker: gB?.firstName ?? 'Fille B', text: res.replyB },
        ]);
        onUpdateState((prev) => ({
          ...prev,
          conflicts: prev.conflicts.map((c) => {
            if (c.id !== primaryConflict.id) return c;
            const nextSev = Math.max(0, c.severity + res.severityDelta);
            return { ...c, severity: nextSev, resolved: nextSev <= 10 };
          }),
        }));
        setLastEngineNote(res.usedAlpaca ? 'Médiation générée par Alpaca' : 'Médiation (mode hybride)');
      } else {
        const res = await sendGirlChatMessage(state, activeGirl.id, text);
        onUpdateState(() => res.nextState);
        if (res.usedAlpaca) {
          setAlpacaOnline(true);
          setLastEngineNote(`Réponse générée en direct par Alpaca (${state.alpaca.model})`);
        } else {
          setLastEngineNote(
            res.errorHint
              ? `Mode hybride (${res.errorHint})`
              : 'Mode hybride hors-ligne (active Alpaca dans Paramètres pour l’IA locale)',
          );
        }
      }
    } finally {
      setSending(false);
    }
  };

  const handleBriefing = async () => {
    setSending(true);
    try {
      const res = await generateNicoleBriefing(state);
      setBriefingText(res.text);
      setLastEngineNote(res.usedAlpaca ? 'Briefing Nicole via Alpaca' : 'Briefing Nicole (mode local)');
    } finally {
      setSending(false);
    }
  };

  return (
    <div className="relative min-h-[calc(100vh-49px)] w-full overflow-hidden bg-black">
      {/* Décor immersif Salon Privé / Bureau */}
      <div
        className="fixed inset-0 top-12 bg-cover bg-center"
        style={{
          backgroundImage: `url('${
            activeGirl?.stage === 'club' ? '/assets/club/bg/office.webp' : '/assets/academy/bg/bedroom.webp'
          }')`,
        }}
      />
      <div className="fixed inset-0 top-12 bg-black/65" />

      <div className="relative z-10 mx-auto max-w-[1650px] space-y-4 p-4">
      {/* Header Alpaca & Nicole */}
      <div className="game-glass rounded-2xl p-4 space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-lg font-extrabold text-white flex items-center gap-2">
              <MessageCircle className="h-5 w-5 text-purple-400" />
              Discussions Libres, Mémoire Persistante & IA Alpaca
            </h2>
            <p className="text-xs text-slate-300">
              Parle librement avec n’importe quelle fille en tapant ton propre texte. Elle se souvient
              de son vécu, de ses promesses et de ta façon de lui parler.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2 text-xs">
            <span
              className={`flex items-center gap-1.5 rounded-lg px-3 py-1.5 font-bold ${
                state.alpaca.enabled && alpacaOnline
                  ? 'bg-emerald-500/20 text-emerald-300 border border-emerald-400/40'
                  : 'bg-white/5 text-slate-300 border border-white/15'
              }`}
            >
              {state.alpaca.enabled && alpacaOnline ? (
                <Wifi className="h-3.5 w-3.5" />
              ) : (
                <WifiOff className="h-3.5 w-3.5" />
              )}
              {state.alpaca.enabled
                ? alpacaOnline
                  ? `Alpaca en ligne (${state.alpaca.model})`
                  : 'Alpaca hors-ligne (Fallback actif)'
                : 'Mode Hybride (Alpaca désactivé)'}
            </span>

            <button
              onClick={checkAlpaca}
              className="rounded-lg border border-purple-400/40 bg-purple-500/15 px-3 py-1.5 font-bold text-purple-200 hover:bg-purple-500/25"
            >
              Tester Alpaca
            </button>
            <button
              onClick={handleBriefing}
              disabled={sending}
              className="flex items-center gap-1 rounded-lg bg-fuchsia-500 px-3 py-1.5 font-bold text-white hover:bg-fuchsia-400"
            >
              <ClipboardList className="h-3.5 w-3.5" /> Briefing de Nicole
            </button>
            <button
              onClick={() => onNavigate('gallery_settings')}
              className="rounded-lg border border-white/15 bg-white/5 px-3 py-1.5 text-slate-200 hover:bg-white/10"
            >
              Configurer Alpaca
            </button>
          </div>
        </div>

        {availableModels.length > 0 && (
          <div className="flex flex-wrap items-center gap-2 text-xs text-slate-300">
            <span>Modèle Alpaca actif :</span>
            <select
              value={state.alpaca.model}
              onChange={(e) =>
                onUpdateState((prev) => ({
                  ...prev,
                  alpaca: { ...prev.alpaca, enabled: true, model: e.target.value },
                }))
              }
              className="rounded-lg border border-white/15 bg-slate-950 px-2.5 py-1 text-white font-mono"
            >
              {availableModels.map((m) => (
                <option key={m} value={m}>
                  {m}
                </option>
              ))}
            </select>
          </div>
        )}

        {briefingText && (
          <div className="rounded-xl border border-fuchsia-400/40 bg-fuchsia-500/10 p-3 text-xs text-fuchsia-100 flex items-start justify-between gap-3">
            <div>
              <strong className="text-fuchsia-300">Nicole Aniston (Briefing du jour) :</strong>{' '}
              {briefingText}
            </div>
            <button
              onClick={() => setBriefingText('')}
              className="shrink-0 rounded bg-white/10 px-2 py-0.5 text-[10px]"
            >
              Fermer
            </button>
          </div>
        )}
      </div>

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-12">
        {/* Liste de toutes les filles */}
        <div className="game-glass lg:col-span-3 rounded-2xl p-3 space-y-3">
          <div className="flex flex-wrap gap-1 text-[10px]">
            {(
              [
                ['all', 'Toutes'],
                ['academy', 'Académie'],
                ['club', 'Club'],
                ['alumni', 'Diplômées'],
                ['street', 'Rue'],
                ['mother', 'Mères'],
              ] as const
            ).map(([k, lbl]) => (
              <button
                key={k}
                onClick={() => setStageFilter(k)}
                className={`rounded-md px-2 py-1 font-bold ${
                  stageFilter === k ? 'bg-purple-500 text-white' : 'bg-white/5 text-slate-300'
                }`}
              >
                {lbl}
              </button>
            ))}
          </div>

          <div className="space-y-1.5 max-h-[560px] overflow-y-auto pr-1">
            {filteredGirls.map((g) => {
              const isSelected = g.id === activeGirl?.id;
              const msgCount = g.memory?.chatHistory?.length ?? 0;
              return (
                <button
                  key={g.id}
                  onClick={() => {
                    setSelectedGirlId(g.id);
                    setMediationMode(false);
                    setMediationLog([]);
                  }}
                  className={`flex w-full items-center gap-2.5 rounded-xl border p-2 text-left text-xs transition ${
                    isSelected
                      ? 'border-purple-400 bg-purple-500/20'
                      : 'border-white/5 bg-white/5 hover:border-white/20'
                  }`}
                >
                  <img
                    src={getPortraitForOpenness(g, g.stage === 'club' ? 'club' : 'academy')}
                    alt={g.fullName}
                    className="h-12 w-10 shrink-0 rounded-lg object-cover object-top"
                  />
                  <div className="min-w-0 flex-1">
                    <div className="truncate font-bold text-white">{g.fullName}</div>
                    <div className="text-[10px] text-slate-400 flex items-center justify-between">
                      <span>{g.stage} · Aff {g.academy.affection}%</span>
                      {msgCount > 0 && <span className="text-purple-300">{msgCount} msg</span>}
                    </div>
                  </div>
                </button>
              );
            })}
          </div>
        </div>

        {/* Zone de chat libre */}
        {activeGirl && (
          <div className="vn-textbox lg:col-span-6 flex h-[640px] flex-col rounded-2xl overflow-hidden">
            {/* Barre du chat */}
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-white/10 bg-slate-950/70 px-4 py-3">
              <div className="flex items-center gap-2.5">
                <Bot className="h-4 w-4 text-purple-400" />
                <div>
                  <div className="text-sm font-bold text-white">
                    {mediationMode && primaryConflict
                      ? 'Médiation à 3 dans ton bureau'
                      : `Discussion avec ${activeGirl.fullName}`}
                  </div>
                  <div className="text-[10px] text-slate-400">
                    {lastEngineNote || 'Historique & mémoire sauvegardés automatiquement avec ta partie'}
                  </div>
                </div>
              </div>

              {primaryConflict && (
                <button
                  onClick={() => {
                    setMediationMode((v) => !v);
                    setMediationLog([]);
                  }}
                  className={`flex items-center gap-1 rounded-lg px-2.5 py-1 text-xs font-bold ${
                    mediationMode
                      ? 'bg-orange-400 text-slate-950'
                      : 'border border-orange-400/40 bg-orange-500/15 text-orange-200'
                  }`}
                >
                  <Swords className="h-3.5 w-3.5" />
                  {mediationMode ? 'Retour Chat 1-to-1' : 'Médiation Conflit'}
                </button>
              )}
            </div>

            {/* Messages */}
            <div className="flex-1 space-y-3 overflow-y-auto p-4 text-xs">
              {mediationMode && primaryConflict ? (
                mediationLog.length === 0 ? (
                  <div className="rounded-xl border border-dashed border-orange-400/30 p-5 text-center text-slate-300">
                    Tu as convoqué les deux rivales ({primaryConflict.reason}, gravité{' '}
                    {primaryConflict.severity}%). Écris-leur directement ci-dessous pour apaiser la situation !
                  </div>
                ) : (
                  mediationLog.map((m, idx) => (
                    <div
                      key={idx}
                      className={`rounded-xl p-3 ${
                        m.speaker.startsWith('Toi')
                          ? 'ml-10 bg-purple-600/30 border border-purple-400/30 text-white'
                          : 'mr-10 bg-slate-950/90 border border-white/10 text-slate-200'
                      }`}
                    >
                      <div className="mb-0.5 text-[10px] font-bold text-amber-300">{m.speaker}</div>
                      <div>{m.text}</div>
                    </div>
                  ))
                )
              ) : (activeGirl.memory?.chatHistory?.length ?? 0) === 0 ? (
                <div className="rounded-xl border border-dashed border-white/15 p-6 text-center text-slate-400 space-y-2">
                  <p>
                    Aucune conversation enregistrée avec <strong>{activeGirl.fullName}</strong> pour le moment.
                  </p>
                  <p className="text-[11px]">
                    Tape librement ce que tu veux lui dire ci-dessous (félicitations, discussion sur ses
                    examens, son travail au Club, une promesse de congé ou de prime, etc.).
                  </p>
                </div>
              ) : (
                activeGirl.memory.chatHistory.map((msg) => (
                  <div
                    key={msg.id}
                    className={`flex flex-col ${
                      msg.sender === 'player' ? 'items-end' : 'items-start'
                    }`}
                  >
                    <div
                      className={`max-w-[85%] rounded-2xl px-3.5 py-2.5 leading-relaxed ${
                        msg.sender === 'player'
                          ? 'bg-gradient-to-r from-purple-600 to-rose-600 text-white'
                          : 'border border-white/10 bg-slate-950/90 text-slate-100'
                      }`}
                    >
                      {msg.text}
                    </div>
                    <span className="mt-0.5 px-1 text-[10px] text-slate-500">
                      {msg.sender === 'player' ? 'Toi' : activeGirl.firstName} · J{msg.day} · {msg.timestamp}
                    </span>
                  </div>
                ))
              )}
              {sending && (
                <div className="text-xs italic text-purple-300 animate-pulse">
                  {activeGirl.firstName} réfléchit…
                </div>
              )}
              <div ref={chatEndRef} />
            </div>

            {/* Raccourcis optionnels + Saisie libre */}
            <div className="border-t border-white/10 bg-slate-950/80 p-3 space-y-2">
              {!mediationMode && (
                <div className="flex flex-wrap gap-1.5 text-[10px]">
                  {[
                    ['Féliciter', `Bravo ${activeGirl.firstName}, je suis vraiment fier de tes progrès !`],
                    ['Prendre des nouvelles', `Comment tu te sens aujourd'hui ? Tout se passe bien ?`],
                    ['Promettre un congé', `Tu as bien bossé, je te promets un jour de repos très vite.`],
                    ['Promettre une prime', `Continue comme ça et je te promets une belle prime de 200$.`],
                  ].map(([lbl, phrase]) => (
                    <button
                      key={lbl}
                      onClick={() => handleSend(phrase)}
                      disabled={sending}
                      className="rounded-md border border-white/10 bg-white/5 px-2 py-1 text-slate-300 hover:bg-white/15"
                    >
                      {lbl}
                    </button>
                  ))}
                </div>
              )}

              <form
                onSubmit={(e) => {
                  e.preventDefault();
                  handleSend();
                }}
                className="flex gap-2"
              >
                <input
                  value={inputText}
                  onChange={(e) => setInputText(e.target.value)}
                  placeholder={`Écris librement à ${activeGirl.firstName}…`}
                  className="flex-1 rounded-xl border border-white/15 bg-slate-900 px-3.5 py-2 text-xs text-white placeholder-slate-500 focus:border-purple-400 focus:outline-none"
                />
                <button
                  type="submit"
                  disabled={!inputText.trim() || sending}
                  className="flex items-center gap-1.5 rounded-xl bg-purple-500 px-4 py-2 text-xs font-bold text-white hover:bg-purple-400 disabled:opacity-40"
                >
                  <Send className="h-3.5 w-3.5" />
                  Envoyer
                </button>
              </form>
            </div>
          </div>
        )}

        {/* Panneau Portrait grand format + Mémoire Persistante */}
        {activeGirl && (
          <div className="lg:col-span-3 space-y-3">
            <div className="game-glass overflow-hidden rounded-2xl text-xs">
              <div className="relative h-64 w-full bg-gradient-to-b from-purple-950/30 to-black">
                <img
                  src={getPortraitForOpenness(activeGirl, activeGirl.stage === 'club' ? 'club' : 'academy')}
                  alt={activeGirl.fullName}
                  className="h-full w-full object-contain object-bottom pt-2 drop-shadow-[0_8px_20px_rgba(0,0,0,0.9)]"
                />
                <div className="absolute inset-x-0 bottom-0 bg-gradient-to-t from-black via-black/70 to-transparent p-3">
                  <div className="text-sm font-black text-white game-text-shadow">{activeGirl.fullName}</div>
                  <div className="text-[11px] text-slate-300">
                    {activeGirl.physical.age} ans · Aff {activeGirl.academy.affection}% · Obé {activeGirl.academy.obedience}% · Ouv {activeGirl.club.openness}%
                  </div>
                </div>
              </div>
              <div className="p-3.5 space-y-3">

              {/* Promesses */}
              <div className="space-y-1.5 border-t border-white/10 pt-2.5">
                <div className="font-bold text-amber-300 flex items-center gap-1">
                  <Handshake className="h-3.5 w-3.5" />
                  Promesses ({activeGirl.memory?.promises?.length ?? 0})
                </div>
                {(activeGirl.memory?.promises ?? []).length === 0 ? (
                  <p className="text-[11px] text-slate-400">
                    Si tu lui fais une promesse dans le chat (congé, prime…), elle sera suivie ici !
                  </p>
                ) : (
                  <div className="space-y-1.5 max-h-36 overflow-y-auto">
                    {activeGirl.memory.promises.map((p) => (
                      <div
                        key={p.id}
                        className="rounded-lg border border-white/10 bg-slate-950/75 p-2 text-[11px]"
                      >
                        <div className="flex items-center justify-between gap-1">
                          <span className="font-semibold text-white">{p.description}</span>
                          <span
                            className={`rounded px-1.5 py-0.5 text-[9px] font-bold ${
                              p.status === 'kept'
                                ? 'bg-emerald-500/20 text-emerald-300'
                                : p.status === 'broken'
                                  ? 'bg-red-500/20 text-red-300'
                                  : 'bg-amber-500/20 text-amber-300'
                            }`}
                          >
                            {p.status === 'kept'
                              ? 'Tenue'
                              : p.status === 'broken'
                                ? 'Brisée'
                                : `Avant J${p.dueDay}`}
                          </span>
                        </div>
                        {p.status === 'pending' && (p.type === 'day_off' || p.type === 'bonus_money') && (
                          <button
                            disabled={p.type === 'bonus_money' && state.money < 200}
                            onClick={() =>
                              onUpdateState((prev) => fulfillPromiseNow(prev, activeGirl.id, p.id))
                            }
                            className="mt-1.5 flex items-center gap-1 rounded bg-emerald-500 px-2 py-0.5 text-[10px] font-bold text-slate-950 disabled:opacity-40"
                          >
                            <CheckCircle2 className="h-3 w-3" />
                            {p.type === 'bonus_money' ? 'Verser 200$ maintenant' : 'Donner 1j de repos'}
                          </button>
                        )}
                      </div>
                    ))}
                  </div>
                )}
              </div>

              {/* Mémoire persistante */}
              <div className="space-y-1.5 border-t border-white/10 pt-2.5">
                <div className="font-bold text-purple-300 flex items-center gap-1">
                  <Brain className="h-3.5 w-3.5" />
                  Mémoire Persistante
                </div>
                {activeGirl.memory?.memorySummary && (
                  <div className="rounded-lg bg-slate-950/80 p-2 text-[10px] text-slate-300">
                    <strong className="text-purple-200">Résumé :</strong>{' '}
                    {activeGirl.memory.memorySummary}
                  </div>
                )}
                <div className="max-h-40 overflow-y-auto space-y-1 text-[11px] text-slate-300">
                  {(activeGirl.memory?.lifeEvents ?? []).length === 0 ? (
                    <span className="text-slate-500">
                      Ses futurs examens, grossesses, conflits et discussions seront mémorisés ici.
                    </span>
                  ) : (
                    activeGirl.memory.lifeEvents.map((ev, idx) => (
                      <div key={idx} className="rounded bg-slate-950/60 px-2 py-1">
                        <Sparkles className="mr-1 inline h-3 w-3 text-purple-400" />
                        {ev}
                      </div>
                    ))
                  )}
                </div>
              </div>
              </div>
            </div>
          </div>
        )}
      </div>
      </div>
    </div>
  );
};
