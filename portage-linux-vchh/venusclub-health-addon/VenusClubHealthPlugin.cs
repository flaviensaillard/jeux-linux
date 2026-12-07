using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Runtime.CompilerServices;
using BepInEx;

[BepInPlugin("arena.venusclub.health", "Santé & Familles · Venus Club", "1.7.16")]
public sealed class VenusClubHealthPlugin : BaseUnityPlugin
{
    private const string PluginId = "arena.venusclub.health";
    private const int PregnancyLength = 10; // journées du calendrier du jeu
    private const int PostpartumLength = 3;
    private const int LactationLength = 7;
    private const string SaveFileName = "VenusClubHealth.sav";
    private static VenusClubHealthPlugin _instance;
    private static bool _loggedElsaPortraitUrlFix;
    private static object _panelBackdropTexture;
    private static readonly Dictionary<string, object> LocalPortraitSprites = new Dictionary<string, object>(StringComparer.OrdinalIgnoreCase);
    private static readonly HashSet<string> LoggedGalleryMediaPaths = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
    private static readonly HashSet<string> LoggedLocalPortraits = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
    private static readonly Random Rng = new Random();
    private static DateTime _nextPlanningCardRefreshUtc = DateTime.MinValue;

    private readonly Dictionary<string, GirlHealth> _girls = new Dictionary<string, GirlHealth>(StringComparer.OrdinalIgnoreCase);
    private readonly List<BabyRecord> _babies = new List<BabyRecord>();
    private readonly List<string> _log = new List<string>();
    private string _savePath;
    private string _notice = "";
    private int _lastGameDay = -1;
    private int _nextBabyId = 1;
    private int _totalBabiesBorn;
    private int _orphanageCount;
    private int _abortionCount;
    private int _milkStock;
    private int _milkCocktailsSold;
    private int _milkRevenue;
    private readonly ConditionalWeakTable<object, ClientDemand> _clientDemands = new ConditionalWeakTable<object, ClientDemand>();
    private bool _abortConfirm;
    private int _selectedGirl;
    private int _scrollOffset;
    private bool _clinic;
    private bool _prevention;
    private bool _nursery;
    private bool _windowOpen;
    private bool _cheatMenuOpen;
    private object _nativeHealthEntryButton;
    private object _nativeHealthEntryOwner;
    private bool _nativeHealthEntryWarningLogged;
    private DateTime _nextNativeHealthEntryAttemptUtc = DateTime.MinValue;
    private bool _nativeUiLoaded;
    private bool _nativeDialogAvailable;
    private bool _nativeDialogQueued;
    private string _nativeDialogGirl = "";
    private string _nativeDialogMode = "";
    private int _nativeDialogSequence;
    private readonly Dictionary<string, object> _icons = new Dictionary<string, object>(StringComparer.OrdinalIgnoreCase);
    private readonly Dictionary<string, object> _nativeButtonTextures = new Dictionary<string, object>(StringComparer.OrdinalIgnoreCase);
    private readonly Dictionary<string, object> _nativeButtonStyles = new Dictionary<string, object>(StringComparer.OrdinalIgnoreCase);
    private DateTime _nextSaveUtc = DateTime.MinValue;

    private sealed class GirlHealth
    {
        public bool Fertility = true;
        public bool ContraceptivePill;
        public bool PregnancyDecisionPending;
        public string PregnancyChoice = "";
        public int BabiesBorn;
        public bool MilkCollectionConsent;
        public int LastMilkCollectionDay = -1;
        public int PregnancyDays;
        public int PostpartumDays;
        public int LactationDays;
        public string Infection = "";
        public bool Screened;
        public bool PregnancyThemeConsent;
        public bool LactationThemeConsent;
        public bool PostpartumThemeConsent;
        public int PrenatalVisits;
        public int LastThemeDay = -1;
    }

    private sealed class BabyRecord
    {
        public int Id;
        public string Mother = "";
        public string Name = "";
        public int AgeDays;
        public int Health = 80;
        public int LastCareDay = -1;
    }

    private sealed class ClientDemand
    {
        public string Kind = "";
    }

    private void Awake()
    {
        _instance = this;
        _savePath = Path.Combine(Paths.ConfigPath, SaveFileName);
        LoadState();
        PatchGameHooks();
        // Do not touch game singletons here: their lazy getters AddComponent()
        // during the BepInEx chainloader, before Unity has initialized their scene.
        LoadEmbeddedIcons();
        Logger.LogInfo("Extension Santé & Familles chargée avec les ressources graphiques Venus Club.");
    }

    private void Update()
    {
        SyncGirls();
        ProcessGameDay();
        if (HasPendingPregnancyDecision() && !_nativeDialogQueued)
            _nativeDialogAvailable = QueueNativePregnancyDialog();
        if (DateTime.UtcNow >= _nextSaveUtc)
        {
            _nextSaveUtc = DateTime.UtcNow.AddSeconds(15);
            SaveState();
        }
    }

    private void OnDestroy()
    {
        SaveState();
        DestroyUnityObject(_nativeHealthEntryButton);
        _nativeHealthEntryButton = null;
        _nativeHealthEntryOwner = null;
    }
    private void OnApplicationQuit() { SaveState(); }

    private bool ClubSceneIsActive()
    {
        try
        {
            Type unityObjectType = FindType("UnityEngine.Object, UnityEngine.CoreModule");
            Type clubType = FindType("ClubBehaviors, Assembly-CSharp");
            MethodInfo find = unityObjectType == null ? null : unityObjectType.GetMethods(BindingFlags.Public | BindingFlags.Static)
                .FirstOrDefault(m => m.Name == "FindObjectOfType" && m.GetParameters().Length == 1 && m.GetParameters()[0].ParameterType == typeof(Type));
            return find != null && UnityObjectAlive(find.Invoke(null, new object[] { clubType }));
        }
        catch { return false; }
    }

    private void OnGUI()
    {
        try
        {
            if (ClubData() == null && !ClubSceneIsActive()) return;
            if (!_nativeUiLoaded) LoadNativeUiTextures();
            bool pregnancyDecision = HasPendingPregnancyDecision();
            if (pregnancyDecision && !_nativeDialogAvailable) _windowOpen = true;
            int sw = ScreenDimension("width", 1280);
            int sh = ScreenDimension("height", 720);
            float healthEntryX = Math.Max(14f, sw * 0.42f);
            if (!NativeHealthEntryButtonAttached())
            {
                SetGuiColor(0.88f, 0.18f, 0.49f, 1f);
                if (Button(healthEntryX, 14, 176, 34, _windowOpen ? "FERMER · SANTÉ" : "SANTÉ & FAMILLES"))
                    _windowOpen = !_windowOpen;
                SetGuiColor(1f, 1f, 1f, 1f);
            }
            if (!_windowOpen && !pregnancyDecision) return;
            float x = Math.Max(12, (sw - 900) / 2f);
            float y = Math.Max(12, (sh - 650) / 2f);
            DrawPanelBackdrop(x, y, 900, 650);
            Box(x, y, 900, 650, _cheatMenuOpen ? "VENUS'S CLUB  ·  MENU DE TRICHE" : "VENUS'S CLUB  ·  INFIRMERIE & FAMILLES");
            if (Button(x + 716, y + 5, 164, 28, "FERMER · SANTÉ")) _windowOpen = false;
            if (Button(x + 22, y + 38, 180, 28, "SANTÉ & FAMILLES")) _cheatMenuOpen = false;
            if (Button(x + 212, y + 38, 170, 28, "MENU DE TRICHE")) _cheatMenuOpen = true;

            if (_cheatMenuOpen)
            {
                DrawCheatPanel(x, y);
            }
            else
            {
                Label(x + 392, y + 41, 490, 22, "Les choix médicaux et de collecte restent sous contrôle du joueur.");
                DrawGlobalButtons(x, y);
                DrawGirlPanel(x, y);
                DrawBabyPanel(x, y);
            }
            DrawLog(x, y);
            if (!String.IsNullOrEmpty(_notice))
                Label(x + 22, y + 620, 850, 22, _notice);
            if (pregnancyDecision && !_nativeDialogAvailable)
                DrawPregnancyDecision(sw, sh);
        }
        catch (Exception e)
        {
            Logger.LogError("Interface santé: " + e.Message);
        }
    }

    private void DrawCheatPanel(float x, float y)
    {
        float top = y + 72;
        Box(x + 22, top, 856, 516, "TRICHES DE CLUB · MODIFICATION IMMÉDIATE DES RESSOURCES");
        Label(x + 44, top + 38, 800, 24, "Les valeurs ciblées sont élevées volontairement; sauvegarde normalement depuis le jeu après tes changements.");
        object data = ClubData();
        int row = (int)top + 74;
        DrawCheatResourceRow(x, row, "ARGENT DU CLUB · $" + FormatGameNumber(data, "money"),
            new[] { "+ $1 000", "+ $10 000", "+ $100 000", "MAX · $999 999 999" });
        row += 78;
        DrawCheatResourceRow(x, row, "RÉPUTATION · " + FormatGameNumber(data, "reputation"),
            new[] { "+ 100", "+ 1 000", "MAX · 10 000" });
        row += 78;
        DrawCheatResourceRow(x, row, "INFLUENCE · " + FormatGameNumber(data, "influence"),
            new[] { "+ 100", "+ 1 000", "MAX · 10 000" });
        row += 78;
        DrawCheatResourceRow(x, row, "CONNEXIONS · " + FormatGameNumber(data, "connection"),
            new[] { "+ 100", "+ 1 000", "MAX · 10 000" });
        row += 78;
        object assistantData = GetStaticMember(FindType("StaticAssistantData, Assembly-CSharp"), "data");
        DrawCheatResourceRow(x, row, "POINTS DE NICOLE · " + FormatGameNumber(assistantData, "assistantPoints"),
            new[] { "+ 100", "+ 1 000", "MAX · 100 000" });
        Label(x + 44, top + 474, 800, 24, "Les achats normaux ne sont pas modifiés; ces boutons ajoutent uniquement les ressources choisies.");
    }

    private void DrawCheatResourceRow(float x, int y, string label, string[] actions)
    {
        Label(x + 44, y + 5, 255, 28, label);
        string[] buttons = actions;
        float[] widths = buttons.Length == 4 ? new[] { 112f, 112f, 112f, 170f } : new[] { 145f, 145f, 190f };
        float bx = x + 310;
        for (int i = 0; i < buttons.Length; i++)
        {
            float width = widths[i];
            if (Button(bx, y, width, 36, buttons[i])) ApplyCheatAction(label, i);
            bx += width + 10;
        }
    }

    private void ApplyCheatAction(string rowLabel, int actionIndex)
    {
        Logger.LogInfo("Clic reçu dans le menu de triche : " + rowLabel + " (bouton " + (actionIndex + 1) + ").");
        try
        {
            if (rowLabel.StartsWith("ARGENT", StringComparison.Ordinal))
            {
                if (actionIndex == 0) CheatAddMoney(1000);
                else if (actionIndex == 1) CheatAddMoney(10000);
                else if (actionIndex == 2) CheatAddMoney(100000);
                else CheatSetMaxMoney();
            }
            else if (rowLabel.StartsWith("RÉPUTATION", StringComparison.Ordinal))
                CheatGameStat("reputation", actionIndex < 2 ? "AddToReputation" : "SetReputation", actionIndex == 0 ? 100 : actionIndex == 1 ? 1000 : 10000);
            else if (rowLabel.StartsWith("INFLUENCE", StringComparison.Ordinal))
                CheatGameStat("influence", actionIndex < 2 ? "AddToInfluence" : "SetInfluence", actionIndex == 0 ? 100 : actionIndex == 1 ? 1000 : 10000);
            else if (rowLabel.StartsWith("CONNEXIONS", StringComparison.Ordinal))
                CheatGameStat("connection", actionIndex < 2 ? "AddToConnection" : "SetConnection", actionIndex == 0 ? 100 : actionIndex == 1 ? 1000 : 10000);
            else if (rowLabel.StartsWith("POINTS DE NICOLE", StringComparison.Ordinal))
                CheatAssistantPoints(actionIndex == 0 ? 100 : actionIndex == 1 ? 1000 : 100000, actionIndex == 2);
        }
        catch (Exception e)
        {
            Logger.LogWarning("Triche non appliquée : " + e.Message);
            _notice = "Le jeu n'a pas accepté cette modification; vérifie le journal BepInEx.";
        }
    }

    private void CheatAddMoney(int amount)
    {
        object data = ClubData();
        if (data == null) { _notice = "Données du club indisponibles."; return; }
        int current = ReadInt(data, "money", 0);
        if (amount <= 0 || current >= Int32.MaxValue) { _notice = "La caisse est déjà au plafond numérique."; return; }
        int target = (int)Math.Min(Int32.MaxValue, (long)current + amount);
        try { InvokeNumberMethod(data, "EarnMoney", target - current); }
        catch (Exception e) { Logger.LogWarning("EarnMoney a échoué; application directe : " + e.GetType().Name); }
        if (ReadInt(data, "money", current) < target)
        {
            try { WriteMember(data, "money", target); }
            catch (Exception e) { Logger.LogWarning("Écriture directe de la caisse impossible : " + e.Message); }
        }
        int after = ReadInt(data, "money", current);
        if (after < target)
        {
            Logger.LogWarning("Triche argent sans effet : valeur avant=" + current + ", cible=" + target + ", valeur après=" + after + ".");
            _notice = "La caisse n'a pas pu être modifiée; consulte le journal BepInEx.";
            return;
        }
        _notice = "Triche : caisse augmentée à $" + after.ToString("N0", CultureInfo.GetCultureInfo("fr-FR")) + ".";
        AddLog(_notice);
        Logger.LogInfo(_notice);
    }

    private void CheatSetMaxMoney()
    {
        const int target = 999999999;
        int current = ReadInt(ClubData(), "money", 0);
        if (current >= target) { _notice = "La caisse est déjà au plafond de triche."; return; }
        CheatAddMoney(target - current);
        if (ReadInt(ClubData(), "money", current) < target) return;
        _notice = "Triche : caisse réglée à $999 999 999.";
        AddLog(_notice);
        Logger.LogInfo(_notice);
    }

    private void CheatGameStat(string member, string method, int amount)
    {
        object data = ClubData();
        if (data == null) { _notice = "Données du club indisponibles."; return; }
        double before = ReadNumber(data, member, 0d);
        double target = method.StartsWith("Set", StringComparison.Ordinal)
            ? amount
            : Math.Min(Double.MaxValue, before + amount);
        try { InvokeNumberMethod(data, method, amount); }
        catch (Exception e) { Logger.LogWarning(method + " a échoué; application directe : " + e.GetType().Name); }
        if (!NumbersEqual(ReadNumber(data, member, before), target))
        {
            try { WriteMember(data, member, target); }
            catch (Exception e) { Logger.LogWarning("Écriture directe de " + member + " impossible : " + e.Message); }
        }
        double after = ReadNumber(data, member, before);
        if (!NumbersEqual(after, target))
        {
            Logger.LogWarning("Triche " + member + " sans effet : valeur avant=" + before + ", cible=" + target + ", valeur après=" + after + ".");
            _notice = "La ressource « " + member + " » n'a pas pu être modifiée.";
            return;
        }
        _notice = "Triche : " + member + " réglé à " + FormatGameNumber(data, member) + ".";
        AddLog(_notice);
        Logger.LogInfo(_notice);
    }

    private void CheatAssistantPoints(int amount, bool setMaximum)
    {
        object data = GetStaticMember(FindType("StaticAssistantData, Assembly-CSharp"), "data");
        if (data == null) { _notice = "Données de Nicole indisponibles."; return; }
        int current = ReadInt(data, "assistantPoints", 0);
        int target = setMaximum ? 100000 : (int)Math.Min(Int32.MaxValue, (long)current + amount);
        if (setMaximum) WriteMember(data, "assistantPoints", target);
        else AddAssistantPoints(amount);
        if (ReadInt(data, "assistantPoints", current) != target)
            WriteMember(data, "assistantPoints", target);
        int after = ReadInt(data, "assistantPoints", current);
        if (after != target) { _notice = "Les points de Nicole n'ont pas pu être modifiés."; return; }
        _notice = "Triche : points de Nicole réglés à " + FormatGameNumber(data, "assistantPoints") + ".";
        AddLog(_notice);
        Logger.LogInfo(_notice);
    }

    private static string FormatGameNumber(object target, string member)
    {
        object value = GetMember(target, member);
        if (value == null) return "—";
        try { return Convert.ToDouble(value, CultureInfo.InvariantCulture).ToString("N0", CultureInfo.GetCultureInfo("fr-FR")); }
        catch { return Convert.ToString(value, CultureInfo.InvariantCulture); }
    }

    private void DrawGlobalButtons(float x, float y)
    {
        float top = y + 72;
        if (Button(x + 22, top, 205, 38, _clinic ? "CLINIQUE OUVERTE" : "OUVRIR CLINIQUE · $1 500"))
            BuyClinic();
        if (_clinic && Button(x + 238, top, 230, 38, _prevention ? "PRÉVENTION : ACTIVE" : "ACTIVER LA PRÉVENTION"))
            TogglePrevention();
        if (Button(x + 480, top, 245, 38, _nursery ? "CRÈCHE OUVERTE" : "OUVRIR LA CRÈCHE · $2 500"))
            BuyNursery();
        Label(x + 740, top + 4, 145, 30, "Jour du jeu : " + Math.Max(0, ReadInt(ClubData(), "day", 0)));
    }

    private void DrawGirlPanel(float x, float y)
    {
        object[] roster = GetRecruitedGirls();
        float top = y + 122;
        Box(x + 22, top, 550, 370, "DOSSIER DE SANTÉ");
        if (roster.Length == 0)
        {
            Label(x + 42, top + 44, 510, 24, "Aucune fille recrutée n'est chargée pour l'instant.");
            return;
        }
        _selectedGirl = Math.Max(0, Math.Min(_selectedGirl, roster.Length - 1));
        object girl = roster[_selectedGirl];
        string name = GetGirlName(girl);
        GirlHealth health = GetHealth(name);
        if (Button(x + 42, top + 42, 40, 32, "‹")) _selectedGirl = (_selectedGirl + roster.Length - 1) % roster.Length;
        Label(x + 92, top + 45, 380, 28, name + "  ·  " + (_selectedGirl + 1) + "/" + roster.Length);
        if (Button(x + 500, top + 42, 40, 32, "›")) _selectedGirl = (_selectedGirl + 1) % roster.Length;

        string pregnancy = health.PregnancyDecisionPending ? "Annonce de grossesse : choix à discuter" :
            health.PregnancyDays > 0 ? "Grossesse : jour " + health.PregnancyDays + "/" + PregnancyLength :
            health.PostpartumDays > 0 ? "Récupération post-partum : " + health.PostpartumDays + " jour(s)" : "Aucune grossesse en cours";
        DrawIcon("grossesse", x + 42, top + 85, 28, 28);
        Label(x + 76, top + 88, 471, 22, pregnancy);
        DrawIcon("cocktail", x + 42, top + 110, 28, 28);
        Label(x + 76, top + 112, 471, 22, "Lactation : " + health.LactationDays + " jour(s) restant(s)");
        string infection = health.Screened ? (String.IsNullOrEmpty(health.Infection) ? "aucune infection détectée" : health.Infection) : "dépistage non effectué";
        Label(x + 42, top + 136, 505, 22, "IST : " + infection);
        string workStatus = health.PregnancyDays > 0 ? "grossesse · poste accessible" :
            health.PostpartumDays > 0 ? "post-partum · poste accessible" :
            health.LactationDays > 0 ? "lactation · poste accessible" : "poste accessible";
        Label(x + 42, top + 160, 505, 22, "Activité : " + workStatus + "  ·  Enfants nés : " + health.BabiesBorn);

        float row = top + 195;
        if (_clinic && Button(x + 42, row, 165, 34, "DÉPISTER · $100")) TestGirl(name, health);
        if (_clinic && health.Screened && !String.IsNullOrEmpty(health.Infection) && Button(x + 218, row, 175, 34, "TRAITER · $350")) TreatGirl(name, health);
        if (_clinic && health.PregnancyDays > 0 && Button(x + 404, row, 138, 34, "SUIVI · $200")) Prenatal(name, health);

        row += 42;
        if (Button(x + 42, row, 242, 32, health.Fertility ? "FERTILITÉ : ACTIVÉE" : "ACTIVER LA FERTILITÉ"))
        {
            health.Fertility = !health.Fertility;
            _notice = "Suivi de fertilité mis à jour pour " + name + ".";
            SaveState();
        }
        DrawIcon("pilule", x + 298, row + 2, 28, 28);
        string pillLabel = health.ContraceptivePill ? "PILULE : ACTIVE ($5/j)" : "PRESCRIRE LA PILULE ($100)";
        if (Button(x + 328, row, 214, 32, pillLabel)) ToggleContraceptivePill(name, health);
        Label(x + 42, top + 278, 500, 20, "Consentements fétichistes facultatifs et révocables :");
        row = top + 302;
        if (Button(x + 42, row, 160, 32, "Grossesse · " + ConsentLabel(health.PregnancyThemeConsent))) ToggleConsent(name, health, "pregnancy");
        if (Button(x + 212, row, 160, 32, "Lactation · " + ConsentLabel(health.LactationThemeConsent))) ToggleConsent(name, health, "lactation");
        if (Button(x + 382, row, 160, 32, "Post-partum · " + ConsentLabel(health.PostpartumThemeConsent))) ToggleConsent(name, health, "postpartum");
        if (Button(x + 42, top + 338, 500, 28, "ACCORD DE COLLECTE DE LAIT · " + ConsentLabel(health.MilkCollectionConsent)))
            ToggleMilkCollectionConsent(name, health);

        float rightX = x + 590;
        Box(rightX, top, 288, 370, "COMPTEURS & CAMPAGNES");
        Label(rightX + 18, top + 43, 255, 22, "Bébés nés dans le club : " + _totalBabiesBorn);
        Label(rightX + 18, top + 66, 255, 22, "Enfants confiés à l'orphelinat : " + _orphanageCount);
        Label(rightX + 18, top + 89, 255, 22, "Interruptions de grossesse : " + _abortionCount);
        Label(rightX + 18, top + 116, 255, 35, "Campagnes uniquement avec opt-in et pendant la période concernée.");
        bool eligiblePreg = health.PregnancyDays > 0 && health.PregnancyThemeConsent;
        bool eligibleLact = health.LactationDays > 0 && health.LactationThemeConsent;
        bool eligiblePost = health.PostpartumDays > 0 && health.PostpartumThemeConsent;
        if (eligiblePreg && Button(rightX + 18, top + 160, 252, 34, "CAMPAGNE GROSSESSE · $150")) RunTheme(name, health, "grossesse");
        if (eligibleLact && Button(rightX + 18, top + 202, 252, 34, "CAMPAGNE LACTATION · $150")) RunTheme(name, health, "lactation");
        if (eligiblePost && Button(rightX + 18, top + 244, 252, 34, "CAMPAGNE POST-PARTUM · $150")) RunTheme(name, health, "postpartum");
        if (!eligiblePreg && !eligibleLact && !eligiblePost)
            Label(rightX + 18, top + 162, 255, 64, "Aucune campagne ouverte pour cette fille actuellement.");
        DrawIcon("collecte", rightX + 18, top + 300, 34, 34);
        Label(rightX + 58, top + 298, 210, 20, "Bar " + _milkStock + " · Ventes " + _milkCocktailsSold + " · $" + _milkRevenue);
        if (Button(rightX + 18, top + 321, 120, 34, "RÉCOLTER")) CollectMilk(name, health);
        if (Button(rightX + 145, top + 321, 123, 34, "SERVIR · $180")) SellMilkCocktail();
    }

    private void DrawBabyPanel(float x, float y)
    {
        float bx = x + 22;
        float by = y + 486;
        Box(bx, by, 856, 92, "CRÈCHE · ENFANTS GARDÉS : " + _babies.Count + " / NAISSANCES DANS LE CLUB : " + _totalBabiesBorn);
        if (_babies.Count == 0)
        {
            Label(bx + 18, by + 40, 800, 24, "Aucun bébé enregistré. Les naissances et les soins suivent le calendrier des journées du jeu.");
            return;
        }
        int visible = Math.Min(2, _babies.Count);
        for (int i = 0; i < visible; i++)
        {
            BabyRecord baby = _babies[(_scrollOffset + i) % _babies.Count];
            float rowY = by + 34 + i * 28;
            Label(bx + 18, rowY, 580, 24, baby.Name + " · " + baby.AgeDays + " j · santé " + baby.Health + "/100");
            if (Button(bx + 640, rowY - 2, 190, 25, "SOINS DU JOUR · $" + (_nursery ? "50" : "100"))) CareForBaby(baby);
        }
        if (_babies.Count > 2 && Button(bx + 832, by + 5, 22, 24, "›")) _scrollOffset = (_scrollOffset + 1) % _babies.Count;
    }

    private void DrawLog(float x, float y)
    {
        if (_log.Count > 0)
            Label(x + 22, y + 590, 856, 24, "ACTUALITÉ : " + _log[0]);
    }

    private bool HasPendingPregnancyDecision()
    {
        return _girls.Values.Any(g => g.PregnancyDecisionPending);
    }

    private bool QueueNativePregnancyDialog()
    {
        KeyValuePair<string, GirlHealth> pending = _girls.FirstOrDefault(kv => kv.Value.PregnancyDecisionPending);
        return pending.Value != null && QueueNativePregnancyDialogFor(pending.Key);
    }

    private bool QueueNativePregnancyDialogFor(string name)
    {
        GirlHealth health = GetHealth(name);
        if (!health.PregnancyDecisionPending) return false;
        string message = name + " vient de t'annoncer qu'elle est enceinte. Comment veux-tu la soutenir ?";
        return QueueNativeChoiceDialog(name, "grossesse", message, new[]
        {
            "La soutenir et garder l'enfant",
            "Confier l'enfant à l'orphelinat",
            "Lui conseiller une interruption"
        });
    }

    private bool QueueNativeChoiceDialog(string name, string mode, string message, string[] choices)
    {
        if (_nativeDialogQueued || !NativeDialogSystemReady()) return false;
        try
        {
            Type dialogMessageType = FindType("MessageEndWithResponses, Assembly-CSharp");
            Type dialogType = FindType("Dialog, Assembly-CSharp");
            Type npcCodeType = FindType("NPCCode, Assembly-CSharp");
            Type registerDialogsType = FindType("RegisterDialogs, Assembly-CSharp");
            IList dialogs = GetStaticMember(registerDialogsType, "dialogs") as IList;
            if (dialogMessageType == null || dialogType == null || npcCodeType == null || dialogs == null) return false;

            ConstructorInfo messageConstructor = dialogMessageType.GetConstructors(BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance)
                .FirstOrDefault(c =>
                {
                    ParameterInfo[] p = c.GetParameters();
                    return p.Length == 4 && p[0].ParameterType == typeof(string) && p[1].ParameterType == npcCodeType &&
                        p[2].ParameterType.IsAssignableFrom(typeof(List<string>)) && typeof(Delegate).IsAssignableFrom(p[3].ParameterType);
                });
            ConstructorInfo dialogConstructor = dialogType.GetConstructors(BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance)
                .FirstOrDefault(c =>
                {
                    ParameterInfo[] p = c.GetParameters();
                    return p.Length == 4 && p[0].ParameterType == typeof(int) && p[1].ParameterType.IsAssignableFrom(dialogMessageType) &&
                        typeof(Delegate).IsAssignableFrom(p[2].ParameterType) && typeof(Delegate).IsAssignableFrom(p[3].ParameterType);
                });
            if (messageConstructor == null || dialogConstructor == null) return false;

            ParameterInfo[] mp = messageConstructor.GetParameters();
            object npc = Enum.Parse(npcCodeType, "ASSISTANT", true);
            IList responseList = new List<string>(choices);
            Delegate responseHandler = CreateNativeDelegate(mp[3].ParameterType, "HandleNativeDialogResponse");
            if (responseHandler == null) return false;
            object messageObject = messageConstructor.Invoke(new object[] { message, npc, responseList, responseHandler });

            ParameterInfo[] dp = dialogConstructor.GetParameters();
            Delegate trigger = CreateNativeDelegate(dp[2].ParameterType, "NativeDialogTrigger");
            Delegate ended = CreateNativeDelegate(dp[3].ParameterType, "NativeDialogEnded");
            if (trigger == null || ended == null) return false;
            int id = -700000000 + _nativeDialogSequence++;
            object dialogObject = dialogConstructor.Invoke(new object[] { id, messageObject, trigger, ended });

            _nativeDialogGirl = name;
            _nativeDialogMode = mode;
            _nativeDialogQueued = true;
            dialogs.Add(dialogObject);
            _nativeDialogAvailable = true;
            return true;
        }
        catch (Exception e)
        {
            _nativeDialogQueued = false;
            Logger.LogWarning("Dialogue natif indisponible, fenêtre de secours utilisée : " + e.Message);
            return false;
        }
    }

    private bool NativeDialogSystemReady()
    {
        try
        {
            Type dialogSystemType = FindType("DialogSystemBehavior, Assembly-CSharp");
            Type unityObjectType = FindType("UnityEngine.Object, UnityEngine.CoreModule");
            if (dialogSystemType == null || unityObjectType == null) return false;
            MethodInfo find = unityObjectType.GetMethods(BindingFlags.Public | BindingFlags.Static)
                .FirstOrDefault(m => m.Name == "FindObjectOfType" && m.GetParameters().Length == 1 && m.GetParameters()[0].ParameterType == typeof(Type));
            return find != null && find.Invoke(null, new object[] { dialogSystemType }) != null;
        }
        catch { return false; }
    }

    private Delegate CreateNativeDelegate(Type delegateType, string methodName)
    {
        MethodInfo method = GetType().GetMethod(methodName, BindingFlags.NonPublic | BindingFlags.Instance);
        return method == null ? null : Delegate.CreateDelegate(delegateType, this, method, false);
    }

    private bool NativeDialogTrigger() { return _nativeDialogQueued; }
    private void NativeDialogEnded() { _nativeDialogQueued = false; }

    private void HandleNativeDialogResponse(int responseIndex)
    {
        string name = _nativeDialogGirl;
        string mode = _nativeDialogMode;
        GirlHealth health = GetHealth(name);
        _nativeDialogQueued = false;
        if (mode == "grossesse")
        {
            if (!health.PregnancyDecisionPending) return;
            if (responseIndex == 0) ChoosePregnancyPlan(name, health, "keep");
            else if (responseIndex == 1) ChoosePregnancyPlan(name, health, "orphanage");
            else if (responseIndex == 2)
            {
                QueueNativeChoiceDialog(name, "interruption", "Confirmer l'interruption de grossesse pour " + name + " ? Les soins coûtent $400.", new[]
                {
                    "Confirmer l'interruption · $400",
                    "Annuler et revenir aux choix"
                });
            }
            else QueueNativePregnancyDialogFor(name);
        }
        else if (mode == "interruption")
        {
            if (responseIndex == 0)
            {
                ConfirmAbortion(name, health);
                if (health.PregnancyDecisionPending) QueueNativePregnancyDialogFor(name);
            }
            else QueueNativePregnancyDialogFor(name);
        }
    }

    private void DrawPregnancyDecision(int screenWidth, int screenHeight)
    {
        KeyValuePair<string, GirlHealth> pending = _girls.FirstOrDefault(kv => kv.Value.PregnancyDecisionPending);
        if (pending.Value == null) return;
        float width = 760;
        float height = 285;
        float x = Math.Max(12, (screenWidth - width) / 2f);
        float y = Math.Max(12, (screenHeight - height) / 2f);
        Box(x, y, width, height, "NOUVELLE IMPORTANTE · CONFIDENTIEL");
        Label(x + 24, y + 48, 710, 55, pending.Key + " vous annonce : « Je suis enceinte. Je ne sais pas encore quoi faire… Qu'est-ce que tu me conseilles ? »");
        Label(x + 24, y + 108, 710, 38, "La grossesse est suspendue à sa demande pendant que vous en discutez. Tu peux la soutenir, choisir avec elle de confier le bébé, ou lui conseiller une interruption.");

        if (_abortConfirm)
        {
            Label(x + 24, y + 154, 710, 30, "Confirmer l'interruption de grossesse ? Cette décision ne pourra pas être annulée.");
            if (Button(x + 45, y + 205, 310, 42, "CONFIRMER · SOINS $400")) ConfirmAbortion(pending.Key, pending.Value);
            if (Button(x + 405, y + 205, 310, 42, "REVENIR AUX CHOIX")) _abortConfirm = false;
        }
        else
        {
            if (Button(x + 24, y + 188, 225, 50, "LA SOUTENIR POUR GARDER")) ChoosePregnancyPlan(pending.Key, pending.Value, "keep");
            if (Button(x + 267, y + 188, 225, 50, "CONFIER À L'ORPHELINAT")) ChoosePregnancyPlan(pending.Key, pending.Value, "orphanage");
            if (Button(x + 510, y + 188, 225, 50, "LUI CONSEILLER D'AVORTER")) _abortConfirm = true;
        }
    }

    private void ChoosePregnancyPlan(string name, GirlHealth health, string plan)
    {
        health.PregnancyChoice = plan;
        health.PregnancyDecisionPending = false;
        _abortConfirm = false;
        _notice = plan == "keep" ? name + " a choisi de poursuivre la grossesse; elle gardera le bébé." :
            name + " a choisi de poursuivre la grossesse et confiera le bébé à l'orphelinat après la naissance.";
        AddLog(_notice);
        SaveState();
    }

    private void ConfirmAbortion(string name, GirlHealth health)
    {
        if (!Spend(400)) { _notice = "Il faut $400 pour les soins d'interruption."; return; }
        health.PregnancyDays = 0;
        health.PregnancyDecisionPending = false;
        health.PregnancyChoice = "";
        health.PrenatalVisits = 0;
        _abortionCount++;
        _abortConfirm = false;
        _notice = "L'interruption a été réalisée pour " + name + ".";
        AddLog(_notice);
        SaveState();
    }

    private static string ConsentLabel(bool value) { return value ? "OUI (révocable)" : "NON"; }

    private void BuyClinic()
    {
        if (_clinic) { _notice = "La clinique est déjà ouverte."; return; }
        if (!Spend(1500)) { _notice = "Il faut $1 500 pour ouvrir la clinique."; return; }
        _clinic = true; _notice = "Clinique ouverte : dépistage, traitement et suivi prénatal disponibles."; SaveState();
    }

    private void TogglePrevention()
    {
        if (!_clinic) { _notice = "Ouvrez d'abord la clinique."; return; }
        _prevention = !_prevention;
        _notice = "Prévention " + (_prevention ? "activée." : "désactivée."); SaveState();
    }

    private void BuyNursery()
    {
        if (_nursery) { _notice = "La crèche est déjà ouverte."; return; }
        if (!Spend(2500)) { _notice = "Il faut $2 500 pour ouvrir la crèche."; return; }
        _nursery = true; _notice = "Crèche ouverte : les soins quotidiens sont pris en charge."; SaveState();
    }

    private void TestGirl(string name, GirlHealth health)
    {
        if (!_clinic) { _notice = "Clinique requise."; return; }
        if (!Spend(100)) { _notice = "Il faut $100 pour le dépistage."; return; }
        health.Screened = true;
        _notice = "Dépistage de " + name + " : " + (String.IsNullOrEmpty(health.Infection) ? "aucune infection détectée." : health.Infection + " détectée."); SaveState();
    }

    private void TreatGirl(string name, GirlHealth health)
    {
        if (!health.Screened || String.IsNullOrEmpty(health.Infection)) { _notice = "Aucun traitement requis."; return; }
        if (!Spend(350)) { _notice = "Il faut $350 pour le traitement."; return; }
        health.Infection = ""; _notice = "Traitement terminé pour " + name + "."; SaveState();
    }

    private void Prenatal(string name, GirlHealth health)
    {
        if (health.PregnancyDays <= 0) { _notice = "Aucune grossesse en cours."; return; }
        if (!Spend(200)) { _notice = "Il faut $200 pour le suivi prénatal."; return; }
        health.PrenatalVisits++; _notice = "Suivi prénatal enregistré pour " + name + "."; SaveState();
    }

    private void ToggleContraceptivePill(string name, GirlHealth health)
    {
        if (health.ContraceptivePill)
        {
            health.ContraceptivePill = false;
            _notice = "Pilule contraceptive arrêtée pour " + name + ".";
        }
        else if (!Spend(100))
        {
            _notice = "Il faut $100 pour prescrire la pilule à " + name + ".";
            return;
        }
        else
        {
            health.ContraceptivePill = true;
            _notice = "Pilule prescrite à " + name + " : $5 par journée de jeu, sauf pendant grossesse et congé post-partum.";
        }
        SaveState();
    }

    private void ToggleMilkCollectionConsent(string name, GirlHealth health)
    {
        health.MilkCollectionConsent = !health.MilkCollectionConsent;
        _notice = health.MilkCollectionConsent
            ? "Accord de collecte enregistré pour " + name + ". Elle peut le retirer à tout moment."
            : "Accord de collecte retiré pour " + name + ".";
        SaveState();
    }

    private void CollectMilk(string name, GirlHealth health)
    {
        if (health.LactationDays <= 0) { _notice = name + " ne produit pas actuellement de lait."; return; }
        if (!health.MilkCollectionConsent) { _notice = "La collecte attend l'accord explicite de " + name + "."; return; }
        int day = ReadInt(ClubData(), "day", -1);
        if (day < 0) { _notice = "Calendrier du club indisponible."; return; }
        if (health.LastMilkCollectionDay == day) { _notice = "La collecte du jour est déjà enregistrée pour " + name + "."; return; }
        health.LastMilkCollectionDay = day;
        _milkStock++;
        _notice = "Une dose de lait de " + name + " est ajoutée au stock du bar. Total : " + _milkStock + ".";
        AddLog(_notice);
        SaveState();
    }

    private void SellMilkCocktail()
    {
        if (_milkStock <= 0) { _notice = "Le stock est vide : collectez d'abord une dose avec l'accord de la fille."; return; }
        object data = ClubData();
        if (data == null) { _notice = "Données du club indisponibles, vente annulée."; return; }
        try
        {
            Type dataType = data as Type ?? data.GetType();
            bool dataIsType = data is Type;
            MethodInfo earn = dataType.GetMethods(BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance | BindingFlags.Static)
                .FirstOrDefault(m => m.Name == "EarnMoney" && m.GetParameters().Length == 1 && (!dataIsType || m.IsStatic));
            if (earn == null) { _notice = "Le système de caisse du jeu est indisponible, stock conservé."; return; }
            object amount = Convert.ChangeType(180, earn.GetParameters()[0].ParameterType, CultureInfo.InvariantCulture);
            earn.Invoke(earn.IsStatic ? null : data, new[] { amount });
            _milkStock--;
            _milkCocktailsSold++;
            _milkRevenue += 180;
            _notice = "Cocktail lacté premium vendu : +$180 au club. Stock restant : " + _milkStock + ".";
            AddLog(_notice);
            SaveState();
        }
        catch (Exception e)
        {
            Logger.LogWarning("Vente de cocktail impossible : " + e.Message);
            _notice = "La caisse a refusé la vente : la dose reste en stock.";
        }
    }

    private void ToggleConsent(string name, GirlHealth health, string theme)
    {
        if (theme == "pregnancy") health.PregnancyThemeConsent = !health.PregnancyThemeConsent;
        else if (theme == "lactation") health.LactationThemeConsent = !health.LactationThemeConsent;
        else health.PostpartumThemeConsent = !health.PostpartumThemeConsent;
        _notice = "Préférence facultative mise à jour pour " + name + "."; SaveState();
    }

    private void RunTheme(string name, GirlHealth health, string theme)
    {
        int day = Math.Max(0, ReadInt(ClubData(), "day", 0));
        if (health.LastThemeDay == day) { _notice = "Une campagne par fille et par journée de jeu."; return; }
        bool allowed = theme == "grossesse" ? health.PregnancyDays > 0 && health.PregnancyThemeConsent :
            theme == "lactation" ? health.LactationDays > 0 && health.LactationThemeConsent : health.PostpartumDays > 0 && health.PostpartumThemeConsent;
        if (!allowed) { _notice = "Période ou accord indisponible."; return; }
        if (!Spend(150)) { _notice = "Il faut $150 pour la campagne."; return; }
        health.LastThemeDay = day;
        AddReputation(3); AddAssistantPoints(4);
        AddLog("Campagne " + theme + " réalisée avec l'accord de " + name + ".");
        _notice = "Campagne consentie : +3 Réputation, +4 points Nicole."; SaveState();
    }

    private void CareForBaby(BabyRecord baby)
    {
        int day = Math.Max(0, ReadInt(ClubData(), "day", 0));
        if (baby.LastCareDay == day) { _notice = "Les soins du jour sont déjà enregistrés."; return; }
        int cost = _nursery ? 50 : 100;
        if (!Spend(cost)) { _notice = "Fonds insuffisants pour les soins."; return; }
        baby.Health = Math.Min(100, baby.Health + 25); baby.LastCareDay = day;
        _notice = "Soins effectués pour " + baby.Name + "."; SaveState();
    }

    private void ProcessGameDay()
    {
        int day = ReadInt(ClubData(), "day", -1);
        if (day < 0) return;
        if (_lastGameDay < 0) { _lastGameDay = day; SaveState(); return; }
        if (day < _lastGameDay) { _lastGameDay = day; SaveState(); return; }
        while (_lastGameDay < day)
        {
            _lastGameDay++;
            foreach (KeyValuePair<string, GirlHealth> entry in _girls)
            {
                GirlHealth health = entry.Value;
                bool gaveBirthToday = false;
                if (health.ContraceptivePill && health.PregnancyDays == 0 && health.PostpartumDays == 0 && !Spend(5))
                {
                    health.ContraceptivePill = false;
                    _notice = "La pilule de " + entry.Key + " a été suspendue : fonds insuffisants pour le renouvellement.";
                    AddLog(_notice);
                }
                if (health.PregnancyDays > 0 && !health.PregnancyDecisionPending)
                {
                    health.PregnancyDays++;
                    if (health.PregnancyDays >= PregnancyLength)
                    {
                        health.PregnancyDays = 0; health.PostpartumDays = PostpartumLength; health.LactationDays = LactationLength;
                        int litterSize = Rng.NextDouble() < 0.05 ? 2 : 1;
                        _totalBabiesBorn += litterSize;
                        health.BabiesBorn += litterSize;
                        string plan = health.PregnancyChoice;
                        if (plan == "orphanage")
                        {
                            _orphanageCount += litterSize;
                            AddLog("Naissance de " + litterSize + " bébé(s) de " + entry.Key + " : ils sont confiés à l'orphelinat selon le choix convenu.");
                        }
                        else
                        {
                            for (int i = 0; i < litterSize; i++)
                            {
                                BabyRecord baby = new BabyRecord();
                                baby.Id = _nextBabyId++; baby.Mother = entry.Key;
                                baby.Name = "Bébé de " + entry.Key + (litterSize > 1 ? " · naissance multiple " + (i + 1) : "");
                                baby.Health = health.PrenatalVisits > 0 ? 90 : 80; baby.AgeDays = -1; baby.LastCareDay = -1;
                                _babies.Add(baby);
                            }
                            AddLog(_nursery
                                ? "Naissance de " + litterSize + " bébé(s) de " + entry.Key + " : ils rejoignent la crèche du club."
                                : "Naissance de " + litterSize + " bébé(s) de " + entry.Key + " : ils restent au club et demandent des soins réguliers.");
                        }
                        health.PrenatalVisits = 0;
                        health.PregnancyChoice = "";
                        gaveBirthToday = true;
                    }
                }
                else if (health.PregnancyDays == 0 && health.PostpartumDays > 0)
                {
                    health.PostpartumDays--;
                }
                if (!gaveBirthToday && health.LactationDays > 0)
                    health.LactationDays--;
            }
            foreach (BabyRecord baby in _babies)
            {
                baby.AgeDays++;
                if (_nursery) baby.Health = Math.Min(100, baby.Health + 3);
                else if (baby.LastCareDay != _lastGameDay) baby.Health = Math.Max(10, baby.Health - 5);
            }
        }
        SaveState();
    }

    private void EnsureNativeHealthEntryButton()
    {
        if (DateTime.UtcNow < _nextNativeHealthEntryAttemptUtc) return;
        _nextNativeHealthEntryAttemptUtc = DateTime.UtcNow.AddSeconds(2);
        object clone = null;
        try
        {
            Type unityObjectType = FindType("UnityEngine.Object, UnityEngine.CoreModule");
            Type clubType = FindType("ClubBehaviors, Assembly-CSharp");
            if (unityObjectType == null || clubType == null) return;
            MethodInfo find = unityObjectType.GetMethods(BindingFlags.Public | BindingFlags.Static)
                .FirstOrDefault(m => m.Name == "FindObjectOfType" && m.GetParameters().Length == 1 && m.GetParameters()[0].ParameterType == typeof(Type));
            if (find == null) return;
            object club = find.Invoke(null, new object[] { clubType });
            if (!UnityObjectAlive(club))
            {
                _nativeHealthEntryButton = null;
                _nativeHealthEntryOwner = null;
                return;
            }
            if (_nativeHealthEntryOwner != null && _nativeHealthEntryOwner.Equals(club) && NativeHealthEntryButtonAttached()) return;

            object source = GetMember(club, "staffDisplayButton");
            object sourceTransform = GetMember(source, "transform");
            object parent = GetMember(sourceTransform, "parent");
            Type transformType = FindType("UnityEngine.Transform, UnityEngine.CoreModule");
            if (!UnityObjectAlive(source) || parent == null || transformType == null) return;
            MethodInfo instantiate = unityObjectType.GetMethods(BindingFlags.Public | BindingFlags.Static)
                .FirstOrDefault(m => m.Name == "Instantiate" && !m.ContainsGenericParameters && m.GetParameters().Length == 2 &&
                    m.GetParameters()[0].ParameterType.IsAssignableFrom(source.GetType()) &&
                    m.GetParameters()[1].ParameterType.IsAssignableFrom(parent.GetType()));
            if (instantiate == null) return;
            clone = instantiate.Invoke(null, new[] { source, parent });
            if (!UnityObjectAlive(clone)) return;
            WriteMember(clone, "name", "VenusClubHealthEntry");
            object rect = GetMember(clone, "transform");
            object oldPosition = GetMember(rect, "anchoredPosition");
            Type vector2Type = FindType("UnityEngine.Vector2, UnityEngine.CoreModule");
            if (oldPosition != null && vector2Type != null)
            {
                float oldX = Convert.ToSingle(GetMember(oldPosition, "x"), CultureInfo.InvariantCulture);
                float targetX = Math.Max(14f, ScreenDimension("width", 1280) * 0.47f);
                // Le clone était ancré à x≈14, au-dessus du compteur d'argent.
                // Le déplacer avant le libellé Nobody dans la barre supérieure.
                float px = oldX - 235f + targetX - 14f;
                float py = Convert.ToSingle(GetMember(oldPosition, "y"), CultureInfo.InvariantCulture) - 125f;
                object newPosition = Activator.CreateInstance(vector2Type, new object[] { px, py });
                PropertyInfo anchoredPosition = rect.GetType().GetProperty("anchoredPosition", BindingFlags.Public | BindingFlags.Instance);
                if (anchoredPosition != null && anchoredPosition.CanWrite) anchoredPosition.SetValue(rect, newPosition, null);
            }

            Type buttonType = FindType("UnityEngine.UI.Button, UnityEngine.UI");
            MethodInfo getComponent = clone.GetType().GetMethods(BindingFlags.Public | BindingFlags.Instance)
                .FirstOrDefault(m => m.Name == "GetComponent" && m.GetParameters().Length == 1 && m.GetParameters()[0].ParameterType == typeof(Type));
            object button = buttonType == null || getComponent == null ? null : getComponent.Invoke(clone, new object[] { buttonType });
            FieldInfo clickField = buttonType == null ? null : buttonType.GetField("m_OnClick", BindingFlags.NonPublic | BindingFlags.Instance);
            if (button == null || clickField == null) throw new MissingMemberException("Bouton Unity UI ou événement onClick absent.");
            object clickEvent = Activator.CreateInstance(clickField.FieldType, true);
            clickField.SetValue(button, clickEvent); // retire le callback du bouton dupliqué avant d'ajouter le nôtre
            Type unityActionType = FindType("UnityEngine.Events.UnityAction, UnityEngine.CoreModule");
            MethodInfo handler = GetType().GetMethod("OpenHealthPanelFromNativeButton", BindingFlags.NonPublic | BindingFlags.Instance);
            MethodInfo addListener = clickEvent.GetType().GetMethods(BindingFlags.Public | BindingFlags.Instance)
                .FirstOrDefault(m => m.Name == "AddListener" && m.GetParameters().Length == 1 && m.GetParameters()[0].ParameterType == unityActionType);
            Delegate callback = unityActionType == null || handler == null ? null : Delegate.CreateDelegate(unityActionType, this, handler, false);
            if (callback == null || addListener == null) throw new MissingMethodException("UnityAction.AddListener indisponible.");
            addListener.Invoke(clickEvent, new object[] { callback });

            if (!SetNativeEntryButtonText(clone, "SANTÉ & FAMILLES"))
                throw new MissingMemberException("Composant texte Unity du bouton introuvable.");
            HideRecentRecruitIndicator(clone);
            _nativeHealthEntryOwner = club;
            _nativeHealthEntryButton = clone;
            _nativeHealthEntryWarningLogged = false;
        }
        catch (Exception e)
        {
            if (UnityObjectAlive(clone)) DestroyUnityObject(clone);
            _nativeHealthEntryButton = null;
            if (!_nativeHealthEntryWarningLogged)
            {
                Logger.LogWarning("Bouton natif Santé & Familles indisponible; accès IMGUI de secours conservé : " + e.Message);
                _nativeHealthEntryWarningLogged = true;
            }
        }
    }

    private bool NativeHealthEntryButtonAttached()
    {
        if (!UnityObjectAlive(_nativeHealthEntryButton)) return false;
        try
        {
            object active = GetMember(_nativeHealthEntryButton, "activeInHierarchy");
            return active == null || Convert.ToBoolean(active, CultureInfo.InvariantCulture);
        }
        catch { return false; }
    }

    private bool UnityObjectAlive(object target)
    {
        if (target == null) return false;
        try
        {
            Type unityObjectType = FindType("UnityEngine.Object, UnityEngine.CoreModule");
            MethodInfo equality = unityObjectType == null ? null : unityObjectType.GetMethods(BindingFlags.Public | BindingFlags.Static)
                .FirstOrDefault(m => m.Name == "op_Equality" && m.GetParameters().Length == 2);
            return equality == null || !(bool)equality.Invoke(null, new object[] { target, null });
        }
        catch { return false; }
    }

    private void DestroyUnityObject(object target)
    {
        try
        {
            Type unityObjectType = FindType("UnityEngine.Object, UnityEngine.CoreModule");
            MethodInfo destroy = unityObjectType == null ? null : unityObjectType.GetMethods(BindingFlags.Public | BindingFlags.Static)
                .FirstOrDefault(m => m.Name == "Destroy" && m.GetParameters().Length == 1 &&
                    m.GetParameters()[0].ParameterType.IsAssignableFrom(target.GetType()));
            if (destroy != null) destroy.Invoke(null, new[] { target });
        }
        catch { }
    }

    private bool SetNativeEntryButtonText(object gameObject, string text)
    {
        try
        {
            MethodInfo getComponents = gameObject.GetType().GetMethods(BindingFlags.Public | BindingFlags.Instance)
                .FirstOrDefault(m => m.Name == "GetComponentsInChildren" && m.GetParameters().Length == 2 &&
                    m.GetParameters()[0].ParameterType == typeof(Type) && m.GetParameters()[1].ParameterType == typeof(bool));
            Type componentType = FindType("UnityEngine.Component, UnityEngine.CoreModule");
            Array components = getComponents == null || componentType == null ? null :
                getComponents.Invoke(gameObject, new object[] { componentType, true }) as Array;
            if (components == null) return false;
            foreach (object component in components)
            {
                PropertyInfo textProperty = component.GetType().GetProperty("text", BindingFlags.Public | BindingFlags.Instance);
                if (textProperty == null || !textProperty.CanWrite || textProperty.PropertyType != typeof(string)) continue;
                textProperty.SetValue(component, text, null);
                return true;
            }
        }
        catch (Exception e) { Logger.LogDebug("Texte natif du bouton non modifié : " + e.Message); }
        return false;
    }

    private void HideRecentRecruitIndicator(object gameObject)
    {
        try
        {
            MethodInfo getComponents = gameObject.GetType().GetMethods(BindingFlags.Public | BindingFlags.Instance)
                .FirstOrDefault(m => m.Name == "GetComponentsInChildren" && m.GetParameters().Length == 2 &&
                    m.GetParameters()[0].ParameterType == typeof(Type) && m.GetParameters()[1].ParameterType == typeof(bool));
            Type transformType = FindType("UnityEngine.Transform, UnityEngine.CoreModule");
            Array transforms = getComponents == null || transformType == null ? null :
                getComponents.Invoke(gameObject, new object[] { transformType, true }) as Array;
            if (transforms == null) return;
            foreach (object transform in transforms)
            {
                if (!String.Equals(Convert.ToString(GetMember(transform, "name"), CultureInfo.InvariantCulture), "RecentRecruitPane", StringComparison.Ordinal)) continue;
                object child = GetMember(transform, "gameObject");
                MethodInfo setActive = child == null ? null : child.GetType().GetMethod("SetActive", new[] { typeof(bool) });
                if (setActive != null) setActive.Invoke(child, new object[] { false });
            }
        }
        catch (Exception e) { Logger.LogDebug("Indicateur du raccourci dupliqué non masqué : " + e.Message); }
    }

    private void OpenHealthPanelFromNativeButton() { _windowOpen = true; }

    private void SyncGirls()
    {
        foreach (object girl in GetRecruitedGirls())
        {
            string name = GetGirlName(girl);
            if (String.IsNullOrEmpty(name)) continue;
            if (!_girls.ContainsKey(name)) _girls[name] = new GirlHealth();
        }
    }

    private static object[] GetRecruitedGirls()
    {
        object manager = GetSingleton("GMRecruitmentData");
        object list = GetMember(manager, "recruitedGirlsList");
        if (list == null) return new object[0];
        List<object> result = new List<object>();
        IEnumerable enumerable = list as IEnumerable;
        if (enumerable != null)
            foreach (object item in enumerable) if (item != null) result.Add(item);
        return result.ToArray();
    }

    private GirlHealth GetHealth(string name)
    {
        if (!_girls.ContainsKey(name)) _girls[name] = new GirlHealth();
        return _girls[name];
    }

    private void PatchGameHooks()
    {
        try
        {
            Type harmonyType = FindType("HarmonyLib.Harmony, 0Harmony");
            Type harmonyMethodType = FindType("HarmonyLib.HarmonyMethod, 0Harmony");
            if (harmonyType == null || harmonyMethodType == null) { Logger.LogWarning("Harmony introuvable, hooks de santé désactivés."); return; }
            object harmony = Activator.CreateInstance(harmonyType, new object[] { PluginId });
            ConstructorInfo hmCtor = harmonyMethodType.GetConstructors(BindingFlags.Public | BindingFlags.Instance)
                .FirstOrDefault(c => { ParameterInfo[] p = c.GetParameters(); return p.Length == 1 && typeof(MethodInfo).IsAssignableFrom(p[0].ParameterType); });
            if (hmCtor == null) { Logger.LogWarning("HarmonyMethod ctor introuvable."); return; }
            MethodInfo[] patchMethods = harmonyType.GetMethods(BindingFlags.Public | BindingFlags.Instance);
            MethodInfo patchMethod = patchMethods.FirstOrDefault(m => m.Name == "Patch" && m.GetParameters().Length == 5);
            if (patchMethod == null) { Logger.LogWarning("Harmony Patch method introuvable."); return; }

            int blockedInputModules = 0;
            foreach (string inputTypeName in new[]
            {
                "UnityEngine.EventSystems.StandaloneInputModule, UnityEngine.UI",
                "UnityEngine.EventSystems.TouchInputModule, UnityEngine.UI",
                "UnityEngine.InputSystem.UI.InputSystemUIInputModule, Unity.InputSystem"
            })
            {
                try
                {
                    Type inputType = FindType(inputTypeName);
                    MethodInfo process = inputType == null ? null : inputType.GetMethods(BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance)
                        .FirstOrDefault(m => m.Name == "Process" && m.GetParameters().Length == 0 && !m.IsAbstract);
                    MethodInfo inputGuard = GetType().GetMethod("ShouldProcessUnderlyingUi", BindingFlags.NonPublic | BindingFlags.Static);
                    if (process == null || inputGuard == null) continue;
                    ApplyPatch(harmony, patchMethod, hmCtor, process, inputGuard, true);
                    blockedInputModules++;
                }
                catch (Exception e) { Logger.LogWarning("Blocage d'un module de clic Unity indisponible : " + e.GetType().Name); }
            }
            if (blockedInputModules > 0)
                Logger.LogInfo("Entrées UI du jeu suspendues pendant l'ouverture du panneau Santé afin d'éviter les clics traversants (" + blockedInputModules + " modules). ");
            else
                Logger.LogWarning("Aucun module EventSystem intercepté : les clics traversants peuvent subsister.");

            Type textureRequestType = FindType("UnityEngine.Networking.UnityWebRequestTexture");
            MethodInfo imageUrlPrefix = GetType().GetMethod("NormalizeLocalImageUrl", BindingFlags.NonPublic | BindingFlags.Static);
            int imageUrlHooks = 0;
            if (textureRequestType != null && imageUrlPrefix != null)
            {
                foreach (MethodInfo request in textureRequestType.GetMethods(BindingFlags.Public | BindingFlags.Static)
                    .Where(m => m.Name == "GetTexture" && m.GetParameters().Length > 0 && m.GetParameters()[0].ParameterType == typeof(string)))
                {
                    ApplyPatch(harmony, patchMethod, hmCtor, request, imageUrlPrefix, true);
                    imageUrlHooks++;
                }
            }
            if (imageUrlHooks > 0)
                Logger.LogInfo("Correctif des URL file:// des images de filles Linux activé (" + imageUrlHooks + " overloads). ");
            else
                Logger.LogWarning("Correctif URL portraits indisponible : UnityWebRequestTexture.GetTexture introuvable.");

            Type functionsType = FindType("StaticFunctions, Assembly-CSharp");
            MethodInfo localImageLoader = functionsType == null ? null : functionsType.GetMethods(BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Static)
                .FirstOrDefault(m => m.Name == "LoadImageFromURL" && m.GetParameters().Length == 5);
            MethodInfo localImagePrefix = GetType().GetMethod("LoadLocalFileImage", BindingFlags.NonPublic | BindingFlags.Static);
            if (localImageLoader != null && localImagePrefix != null)
            {
                ApplyPatch(harmony, patchMethod, hmCtor, localImageLoader, localImagePrefix, true);
                Logger.LogInfo("Chargement direct des portraits locaux activé pour Linux.");
            }
            else
                Logger.LogWarning("Chargeur local des portraits indisponible : StaticFunctions.LoadImageFromURL introuvable.");

            Type girlType = FindType("GirlClass, Assembly-CSharp");
            MethodInfo portraitPostfix = GetType().GetMethod("AfterGirlPortraitSet", BindingFlags.NonPublic | BindingFlags.Static);
            int portraitSetHooks = 0;
            if (girlType != null && portraitPostfix != null)
            {
                foreach (string methodName in new[] { "SetPortrait", "SetPortrait25", "SetPortrait50", "SetPortrait75" })
                {
                    MethodInfo setter = girlType.GetMethods(BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance)
                        .FirstOrDefault(m => m.Name == methodName && m.GetParameters().Length == 1);
                    if (setter == null) continue;
                    ApplyPatch(harmony, patchMethod, hmCtor, setter, portraitPostfix, false);
                    portraitSetHooks++;
                }
            }
            Logger.LogInfo("Correction du lien portrait/fille activée (" + portraitSetHooks + " setters). ");

            Type galleryType = FindType("GalleryBehavior, Assembly-CSharp");
            MethodInfo galleryPathPrefix = GetType().GetMethod("NormalizeGalleryDirectoryPath", BindingFlags.NonPublic | BindingFlags.Static);
            MethodInfo fillVideoList = galleryType == null ? null : galleryType.GetMethods(BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance)
                .FirstOrDefault(m => m.Name == "FillViewPortList" && m.GetParameters().Length == 4 && m.GetParameters()[1].ParameterType == typeof(string));
            if (fillVideoList != null && galleryPathPrefix != null)
            {
                ApplyPatch(harmony, patchMethod, hmCtor, fillVideoList, galleryPathPrefix, true);
                Logger.LogInfo("Normalisation des chemins des médias de galerie Linux activée.");
            }

            Type videoPlayerType = FindType("UnityEngine.Video.VideoPlayer, UnityEngine.VideoModule");
            MethodInfo videoUrlSetter = videoPlayerType == null ? null : videoPlayerType.GetProperty("url", BindingFlags.Public | BindingFlags.Instance)?.GetSetMethod();
            MethodInfo videoUrlPrefix = GetType().GetMethod("NormalizeLocalVideoUrl", BindingFlags.NonPublic | BindingFlags.Static);
            if (videoUrlSetter != null && videoUrlPrefix != null)
            {
                ApplyPatch(harmony, patchMethod, hmCtor, videoUrlSetter, videoUrlPrefix, true);
                Logger.LogInfo("Normalisation des URL vidéo locales Linux activée.");
            }
            MethodInfo videoErrorCallback = videoPlayerType == null ? null : videoPlayerType.GetMethods(BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Static)
                .FirstOrDefault(m => m.Name == "InvokeErrorReceivedCallback_Internal" && m.GetParameters().Length == 2);
            MethodInfo videoErrorPostfix = GetType().GetMethod("LogVideoPlaybackError", BindingFlags.NonPublic | BindingFlags.Static);
            try
            {
                if (videoErrorCallback != null && videoErrorPostfix != null)
                {
                    ApplyPatch(harmony, patchMethod, hmCtor, videoErrorCallback, videoErrorPostfix, false);
                    Logger.LogInfo("Journalisation des erreurs du décodeur vidéo activée.");
                }
            }
            catch (Exception e) { Logger.LogWarning("Diagnostic du décodeur vidéo indisponible : " + e.GetType().Name); }

            try
            {
                Type directoryInfoType = typeof(DirectoryInfo);
                MethodInfo getFiles = directoryInfoType.GetMethod("GetFiles", BindingFlags.Public | BindingFlags.Instance, null, Type.EmptyTypes, null);
                MethodInfo videoFilesPostfix = GetType().GetMethod("SortAndFilterGirlpackVideos", BindingFlags.NonPublic | BindingFlags.Static);
                if (getFiles != null && videoFilesPostfix != null)
                {
                    ApplyPatch(harmony, patchMethod, hmCtor, getFiles, videoFilesPostfix, false);
                    Logger.LogInfo("Nettoyage et tri déterministe des fichiers vidéo de girlpacks activés.");
                }
            }
            catch (Exception e) { Logger.LogWarning("Tri des vidéos de galerie indisponible : " + e.GetType().Name); }

            MethodInfo listGuard = GetType().GetMethod("GuardGirlListIndexException", BindingFlags.NonPublic | BindingFlags.Static);
            int guardedGirlLists = 0;
            foreach (string typeName in new[] { "RecruitmentDisplay", "StaffDisplayBehaviors" })
            {
                Type displayType = FindType(typeName + ", Assembly-CSharp");
                MethodInfo updateList = displayType == null ? null : displayType.GetMethod("UpdateGirlList", BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance);
                if (updateList == null || listGuard == null) continue;
                ApplyFinalizerPatch(harmony, patchMethod, hmCtor, updateList, listGuard);
                guardedGirlLists++;
            }
            Logger.LogInfo("Protection contre les index de liste hors limites active (" + guardedGirlLists + " listes). ");

            Type staffDisplayType = FindType("StaffDisplayBehaviors, Assembly-CSharp");
            MethodInfo staffPortraitLoader = staffDisplayType == null ? null : staffDisplayType.GetMethod("LoadNewSprite", BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance);
            MethodInfo staffPortraitPostfix = GetType().GetMethod("AfterStaffPortraitLoaded", BindingFlags.NonPublic | BindingFlags.Static);
            if (staffPortraitLoader != null && staffPortraitPostfix != null)
            {
                ApplyPatch(harmony, patchMethod, hmCtor, staffPortraitLoader, staffPortraitPostfix, false);
                Logger.LogInfo("Portrait local appliqué à la fiche du personnel après chargement natif.");
            }

            Type planningType = FindType("NewPlanningBehaviors, Assembly-CSharp");
            if (planningType != null)
            {
                MethodInfo fillPlanningLists = planningType.GetMethods(BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance)
                    .FirstOrDefault(m => m.Name == "FillLists" && m.GetParameters().Length == 0);
                MethodInfo planningListPostfix = GetType().GetMethod("AfterPlanningListsFilled", BindingFlags.NonPublic | BindingFlags.Static);
                if (fillPlanningLists != null && planningListPostfix != null)
                {
                    ApplyPatch(harmony, patchMethod, hmCtor, fillPlanningLists, planningListPostfix, false);
                    Logger.LogInfo("Portraits girlpack appliqués aux vignettes Travail/Repos.");
                }
                MethodInfo planningUpdate = planningType.GetMethods(BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance)
                    .FirstOrDefault(m => m.Name == "Update" && m.GetParameters().Length == 0);
                MethodInfo planningUpdatePostfix = GetType().GetMethod("AfterPlanningUiUpdated", BindingFlags.NonPublic | BindingFlags.Static);
                if (planningUpdate != null && planningUpdatePostfix != null)
                    ApplyPatch(harmony, patchMethod, hmCtor, planningUpdate, planningUpdatePostfix, false);
            }

            Type clientType = FindType("Client, Assembly-CSharp");
            MethodInfo clientWants = clientType == null ? null : clientType.GetMethods(BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance)
                .FirstOrDefault(m => m.Name == "get_wants" && m.GetParameters().Length == 0 && m.ReturnType == typeof(string));
            MethodInfo wantsPostfix = GetType().GetMethod("AfterClientWants", BindingFlags.NonPublic | BindingFlags.Static);
            if (clientWants != null && wantsPostfix != null) ApplyPatch(harmony, patchMethod, hmCtor, clientWants, wantsPostfix, false);

            Type endType = FindType("BoothGameClientEnd, Assembly-CSharp");
            if (endType != null)
            {
                string[] finishers = { "OnEndInsideButtonPress", "OnEndInsideAnalButtonPress", "OnEndFacialButtonPress", "OnEndSwallowButtonPress", "OnEndBodyButtonPress", "OnEndTitsButtonPress", "OnDoubleFinishButtonPress", "OnTripleFinishButtonPress" };
                MethodInfo prefix = GetType().GetMethod("BeforeFinisher", BindingFlags.NonPublic | BindingFlags.Static);
                foreach (string name in finishers)
                {
                    MethodInfo original = endType.GetMethod(name, BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance);
                    if (original != null) ApplyPatch(harmony, patchMethod, hmCtor, original, prefix, true);
                }
            }
        }
        catch (Exception e) { Logger.LogWarning("Hooks Unity non installés : " + e.Message); }
    }

    private static void NormalizeGalleryDirectoryPath(ref string __1)
    {
        if (Path.DirectorySeparatorChar != '/' || String.IsNullOrEmpty(__1)) return;
        string path = __1.Replace('\\', '/');
        string resolved = ResolvePathCaseInsensitive(path);
        if (!String.IsNullOrEmpty(resolved)) path = resolved;
        __1 = path;
        if (_instance != null && LoggedGalleryMediaPaths.Add(path))
            _instance.Logger.LogInfo("Dossier média galerie : " + path + " (présent=" + Directory.Exists(path) + ").");
    }

    private static void NormalizeLocalVideoUrl(ref string __0)
    {
        if (Path.DirectorySeparatorChar != '/' || String.IsNullOrWhiteSpace(__0)) return;
        try
        {
            string raw = __0.Trim();
            string path = raw.StartsWith("file://", StringComparison.OrdinalIgnoreCase)
                ? LocalPathFromFileUrl(raw)
                : raw;
            if (String.IsNullOrEmpty(path) || path.IndexOf("Girlpacks", StringComparison.OrdinalIgnoreCase) < 0) return;
            path = ResolvePathCaseInsensitive(path.Replace('\\', '/')) ?? path.Replace('\\', '/');
            if (!String.Equals(Path.GetExtension(path), ".mp4", StringComparison.OrdinalIgnoreCase))
            {
                string mp4Sibling = ResolvePathCaseInsensitive(Path.ChangeExtension(path, ".mp4"));
                if (!String.IsNullOrEmpty(mp4Sibling) && File.Exists(mp4Sibling)) path = mp4Sibling;
            }
            if (!File.Exists(path))
            {
                if (_instance != null && LoggedGalleryMediaPaths.Add("missing:" + path))
                    _instance.Logger.LogWarning("Fichier vidéo galerie introuvable : " + path);
                return;
            }
            // Unity's VideoPlayer in this game expects the absolute filesystem
            // path on Linux; file:// URLs stopped playback in the 1.7.9 test.
            __0 = Path.GetFullPath(path);
            if (_instance != null && LoggedGalleryMediaPaths.Add("video:" + path))
                _instance.Logger.LogInfo("Vidéo galerie locale : " + path);
        }
        catch (Exception e)
        {
            if (_instance != null) _instance.Logger.LogWarning("Normalisation URL vidéo impossible : " + e.GetType().Name);
        }
    }

    private static void LogVideoPlaybackError(object __0, string __1)
    {
        if (_instance == null) return;
        string url = Convert.ToString(GetMember(__0, "url"), CultureInfo.InvariantCulture);
        _instance.Logger.LogWarning("Échec du décodeur vidéo Unity : " + (String.IsNullOrEmpty(url) ? "URL inconnue" : url) +
            " — " + (__1 ?? "erreur sans détail"));
    }

    private static void SortAndFilterGirlpackVideos(ref FileInfo[] __result, DirectoryInfo __instance)
    {
        if (Path.DirectorySeparatorChar != '/' || __result == null || __instance == null) return;
        string directory = __instance.FullName.Replace('\\', '/');
        if (directory.IndexOf("/Girlpacks/", StringComparison.OrdinalIgnoreCase) < 0 ||
            directory.IndexOf("/videos/", StringComparison.OrdinalIgnoreCase) < 0) return;
        string[] supportedExtensions = { ".mp4", ".m4v", ".mov", ".webm", ".ogv", ".ogg", ".avi", ".mpg", ".mpeg", ".wmv", ".mkv", ".flv", ".3gp" };
        __result = __result
            .Where(f => f != null && supportedExtensions.Contains(f.Extension, StringComparer.OrdinalIgnoreCase))
            .Where(f => String.Equals(f.Extension, ".mp4", StringComparison.OrdinalIgnoreCase) ||
                String.IsNullOrEmpty(ResolvePathCaseInsensitive(Path.ChangeExtension(f.FullName, ".mp4"))))
            .OrderBy(f => f.Name, StringComparer.OrdinalIgnoreCase)
            .ThenBy(f => f.Name, StringComparer.Ordinal)
            .ToArray();
    }

    private static string ResolvePathCaseInsensitive(string path)
    {
        if (String.IsNullOrWhiteSpace(path)) return null;
        string normalized = path.Replace('\\', '/');
        if (!Path.IsPathRooted(normalized)) return null;
        string root = Path.GetPathRoot(normalized);
        if (String.IsNullOrEmpty(root)) return null;
        string current = root;
        string remainder = normalized.Substring(root.Length).TrimStart('/');
        foreach (string part in remainder.Split(new[] { '/' }, StringSplitOptions.RemoveEmptyEntries))
        {
            if (part == ".") continue;
            if (part == "..") { current = Path.GetFullPath(Path.Combine(current, part)); continue; }
            string exact = Path.Combine(current, part);
            if (File.Exists(exact) || Directory.Exists(exact)) { current = exact; continue; }
            if (!Directory.Exists(current)) return null;
            string match;
            try
            {
                match = Directory.EnumerateFileSystemEntries(current)
                    .FirstOrDefault(entry => String.Equals(Path.GetFileName(entry), part, StringComparison.OrdinalIgnoreCase));
            }
            catch { return null; }
            if (match == null) return null;
            current = match;
        }
        return File.Exists(current) || Directory.Exists(current) ? Path.GetFullPath(current) : null;
    }

    private static bool ShouldProcessUnderlyingUi()
    {
        // The add-on's IMGUI controls are drawn above Unity uGUI. Stop the
        // underlying EventSystem while the modal overlay is open so a click
        // cannot activate the game button visually behind it.
        return _instance == null || !_instance._windowOpen;
    }

    private static void ApplyPatch(object harmony, MethodInfo patch, ConstructorInfo hmCtor, MethodInfo method, MethodInfo hook, bool prefix)
    {
        object hm = hmCtor.Invoke(new object[] { hook });
        object[] args = prefix ? new object[] { method, hm, null, null, null } : new object[] { method, null, hm, null, null };
        patch.Invoke(harmony, args);
    }

    private static void ApplyFinalizerPatch(object harmony, MethodInfo patch, ConstructorInfo hmCtor, MethodInfo method, MethodInfo finalizer)
    {
        object hm = hmCtor.Invoke(new object[] { finalizer });
        patch.Invoke(harmony, new object[] { method, null, null, null, hm });
    }

    private static Exception GuardGirlListIndexException(Exception __exception)
    {
        if (__exception is ArgumentOutOfRangeException || __exception is IndexOutOfRangeException)
        {
            if (_instance != null)
                _instance.Logger.LogWarning("Index de liste filles invalide ignoré; affichage de la liste possiblement incomplet.");
            return null;
        }
        return __exception;
    }

    private static bool LoadLocalFileImage(object[] __args, ref IEnumerator __result)
    {
        if (Path.DirectorySeparatorChar != '/' || __args == null || __args.Length < 3 || __args[2] == null)
            return true;

        string firstUrl = __args[0] as string;
        string secondUrl = __args[1] as string;
        string firstPath = LocalPathFromFileUrl(firstUrl);
        string secondPath = LocalPathFromFileUrl(secondUrl);
        if (!IsLocalGirlPortraitPath(firstPath) && !IsLocalGirlPortraitPath(secondPath)) return true;
        string imagePath = new[] { firstPath, secondPath }
            .Where(IsLocalGirlPortraitPath)
            .Select(ResolvePathCaseInsensitive)
            .FirstOrDefault(p => !String.IsNullOrEmpty(p) && File.Exists(p));
        if (imagePath == null) return true;

        try
        {
            object sprite = CreateLocalSprite(imagePath);
            if (sprite == null) return true;
            PropertyInfo imageSprite = __args[2].GetType().GetProperty("sprite", BindingFlags.Public | BindingFlags.Instance);
            if (sprite == null || imageSprite == null || !imageSprite.CanWrite) return true;

            // RegisterGirl can start many portrait coroutines that share the same
            // temporary Image. Assign only when Unity advances this yielded
            // enumerator, so each outer coroutine stores its own sprite first.
            __result = new ApplyLocalSpriteEnumerator(__args[2], imageSprite, sprite, imagePath);
            return false;
        }
        catch (Exception e)
        {
            if (_instance != null) _instance.Logger.LogWarning("Chargement local du portrait impossible : " + e.GetType().Name);
            return true;
        }
    }

    private static bool IsLocalGirlPortraitPath(string path)
    {
        if (String.IsNullOrEmpty(path)) return false;
        string normalized = path.Replace('\\', '/');
        string lower = normalized.ToLowerInvariant();
        if (!lower.Contains("/girlpacks/") || !lower.Contains("/images/")) return false;
        string imageFolder = lower.Substring(lower.LastIndexOf("/images/", StringComparison.Ordinal) + 8);
        return imageFolder.IndexOf('/') < 0 && Path.GetFileNameWithoutExtension(imageFolder).StartsWith("portrait", StringComparison.Ordinal);
    }

    private static object CreateLocalSprite(string imagePath)
    {
        object cached;
        if (LocalPortraitSprites.TryGetValue(imagePath, out cached)) return cached;

        byte[] bytes = File.ReadAllBytes(imagePath);
        Type textureType = FindType("UnityEngine.Texture2D, UnityEngine.CoreModule");
        Type imageConversionType = FindType("UnityEngine.ImageConversion, UnityEngine.ImageConversionModule");
        Type rectType = FindType("UnityEngine.Rect, UnityEngine.CoreModule");
        Type vector2Type = FindType("UnityEngine.Vector2, UnityEngine.CoreModule");
        Type spriteType = FindType("UnityEngine.Sprite, UnityEngine.CoreModule");
        if (textureType == null || imageConversionType == null || rectType == null || vector2Type == null || spriteType == null) return null;

        object texture = Activator.CreateInstance(textureType, new object[] { 2, 2 });
        MethodInfo loadImage = imageConversionType.GetMethods(BindingFlags.Public | BindingFlags.Static)
            .FirstOrDefault(m => m.Name == "LoadImage" && m.GetParameters().Length >= 2 &&
                m.GetParameters()[0].ParameterType.IsAssignableFrom(textureType) &&
                m.GetParameters()[1].ParameterType == typeof(byte[]));
        if (loadImage == null) return null;
        ParameterInfo[] loadParameters = loadImage.GetParameters();
        object[] loadArguments = loadParameters.Length == 2 ? new object[] { texture, bytes } : new object[] { texture, bytes, false };
        object loaded = loadImage.Invoke(null, loadArguments);
        if (loaded is bool && !(bool)loaded) return null;

        float width = Convert.ToSingle(GetMember(texture, "width"), CultureInfo.InvariantCulture);
        float height = Convert.ToSingle(GetMember(texture, "height"), CultureInfo.InvariantCulture);
        object rect = Activator.CreateInstance(rectType, new object[] { 0f, 0f, width, height });
        object pivot = Activator.CreateInstance(vector2Type, new object[] { 0.5f, 0.5f });
        MethodInfo createSprite = spriteType.GetMethods(BindingFlags.Public | BindingFlags.Static)
            .FirstOrDefault(m => m.Name == "Create" && m.GetParameters().Length == 4 &&
                m.GetParameters()[0].ParameterType.IsAssignableFrom(textureType) &&
                m.GetParameters()[1].ParameterType == rectType &&
                m.GetParameters()[2].ParameterType == vector2Type &&
                m.GetParameters()[3].ParameterType == typeof(float));
        if (createSprite == null) return null;
        object sprite = createSprite.Invoke(null, new object[] { texture, rect, pivot, 100f });
        if (sprite != null) LocalPortraitSprites[imagePath] = sprite;
        return sprite;
    }

    private static void AfterGirlPortraitSet(object __instance, MethodBase __originalMethod)
    {
        if (__instance == null || __originalMethod == null || Path.DirectorySeparatorChar != '/') return;
        try
        {
            string folderName = Convert.ToString(GetMember(__instance, "folderName"), CultureInfo.InvariantCulture);
            if (String.IsNullOrEmpty(folderName)) return;
            string methodName = __originalMethod.Name;
            string fieldName;
            string imageStem;
            switch (methodName)
            {
                case "SetPortrait": fieldName = "portrait"; imageStem = "portrait"; break;
                case "SetPortrait25": fieldName = "portrait25To50"; imageStem = "portrait25"; break;
                case "SetPortrait50": fieldName = "portrait50To75"; imageStem = "portrait50"; break;
                case "SetPortrait75": fieldName = "portrait75To100"; imageStem = "portrait75"; break;
                default: return;
            }

            Type applicationType = FindType("UnityEngine.Application, UnityEngine.CoreModule");
            string dataPath = Convert.ToString(GetStaticMember(applicationType, "dataPath"), CultureInfo.InvariantCulture);
            if (String.IsNullOrEmpty(dataPath)) return;
            string girlName = Convert.ToString(GetMember(__instance, "name"), CultureInfo.InvariantCulture);
            string[] packFolders = new[] { folderName, girlName }
                .Where(name => !String.IsNullOrWhiteSpace(name))
                .Distinct(StringComparer.OrdinalIgnoreCase)
                .ToArray();
            string imagePath = null;
            foreach (string packFolder in packFolders)
            {
                string imagesPath = Path.GetFullPath(Path.Combine(dataPath, "..", "Girlpacks", packFolder, "images"));
                imagePath = new[] { imageStem + ".jpg", imageStem + ".png" }
                    .Select(name => ResolvePathCaseInsensitive(Path.Combine(imagesPath, name)))
                    .FirstOrDefault(path => !String.IsNullOrEmpty(path) && File.Exists(path));
                if (imagePath != null) break;
            }
            if (imagePath == null) return;

            object sprite = CreateLocalSprite(imagePath);
            if (sprite == null) return;
            FieldInfo portraitField = __instance.GetType().GetField(fieldName, BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance);
            if (portraitField != null && portraitField.FieldType.IsInstanceOfType(sprite))
                portraitField.SetValue(__instance, sprite);
            if (methodName == "SetPortrait")
            {
                string closeupPath = null;
                foreach (string packFolder in packFolders)
                {
                    string imagesPath = Path.GetFullPath(Path.Combine(dataPath, "..", "Girlpacks", packFolder, "images"));
                    closeupPath = new[] { "portrait_small.jpg", "portrait_small.png" }
                        .Select(name => ResolvePathCaseInsensitive(Path.Combine(imagesPath, name)))
                        .FirstOrDefault(path => !String.IsNullOrEmpty(path) && File.Exists(path));
                    if (closeupPath != null) break;
                }
                object closeupSprite = closeupPath == null ? sprite : CreateLocalSprite(closeupPath);
                FieldInfo closeupField = __instance.GetType().GetField("closeupPortrait", BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance);
                if (closeupSprite != null && closeupField != null && closeupField.FieldType.IsInstanceOfType(closeupSprite))
                    closeupField.SetValue(__instance, closeupSprite);
            }
            if (imageStem == "portrait" && _instance != null && LoggedLocalPortraits.Add(folderName))
                _instance.Logger.LogInfo("Portrait local associé à " + (String.IsNullOrEmpty(girlName) ? folderName : girlName) +
                    " depuis : " + imagePath);
        }
        catch (Exception e)
        {
            if (_instance != null) _instance.Logger.LogWarning("Association du portrait girlpack impossible : " + e.GetType().Name);
        }
    }

    private static object PlanningPortraitSprite(object girl, out string sourcePath)
    {
        sourcePath = "";
        if (girl == null) return null;
        string folderName = Convert.ToString(GetMember(girl, "folderName"), CultureInfo.InvariantCulture);
        string girlName = Convert.ToString(GetMember(girl, "name"), CultureInfo.InvariantCulture);
        Type applicationType = FindType("UnityEngine.Application, UnityEngine.CoreModule");
        string dataPath = Convert.ToString(GetStaticMember(applicationType, "dataPath"), CultureInfo.InvariantCulture);
        if (!String.IsNullOrEmpty(dataPath))
        {
            foreach (string packFolder in new[] { folderName, girlName }
                .Where(value => !String.IsNullOrWhiteSpace(value))
                .Distinct(StringComparer.OrdinalIgnoreCase))
            {
                string imagesPath = Path.GetFullPath(Path.Combine(dataPath, "..", "Girlpacks", packFolder, "images"));
                string portraitPath = new[]
                    {
                        "portrait_small.jpg", "portrait_small.png", "portrait_small.jpeg",
                        "portrait.jpg", "portrait.png", "portrait.jpeg"
                    }
                    .Select(file => ResolvePathCaseInsensitive(Path.Combine(imagesPath, file)))
                    .FirstOrDefault(path => !String.IsNullOrEmpty(path) && File.Exists(path));
                if (portraitPath == null) continue;
                object localSprite = CreateLocalSprite(portraitPath);
                if (localSprite == null) continue;
                sourcePath = portraitPath;
                string logKey = "planning-source:" + (String.IsNullOrEmpty(girlName) ? packFolder : girlName) + ":" + portraitPath;
                if (_instance != null && LoggedLocalPortraits.Add(logKey))
                    _instance.Logger.LogInfo("Source vignette fille « " + girlName + " » : " + portraitPath);
                return localSprite;
            }
        }
        sourcePath = "GirlClass sprite fallback (folder=" + folderName + ")";
        return GetMember(girl, "closeupPortrait") ?? GetMember(girl, "portrait");
    }

    private static void AfterPlanningListsFilled(object __instance)
    {
        if (__instance == null) return;
        try
        {
            Type handlerType = FindType("NewPlanningDragHandler, Assembly-CSharp");
            Type girlComponentType = FindType("NewPlanningGirl, Assembly-CSharp");
            if (handlerType == null || girlComponentType == null) return;
            foreach (string listName in new[] { "workListContent", "restListContent" })
            {
                object content = GetMember(__instance, listName);
                Array handlers = GetComponentsInChildren(content, handlerType);
                if (handlers == null) continue;
                int slot = 0;
                foreach (object handler in handlers)
                {
                    object gameObject = GetMember(handler, "gameObject");
                    object girlComponent = GetComponent(gameObject, girlComponentType);
                    object girl = GetMember(girlComponent, "girl");
                    string name = Convert.ToString(GetMember(girl, "name"), CultureInfo.InvariantCulture);
                    string folderName = Convert.ToString(GetMember(girl, "folderName"), CultureInfo.InvariantCulture);
                    string sourcePath;
                    object sprite = PlanningPortraitSprite(girl, out sourcePath);
                    object image = GetMember(handler, "girlImage");
                    bool assigned = SetImageSprite(image, sprite);
                    string cardName = Convert.ToString(GetMember(gameObject, "name"), CultureInfo.InvariantCulture);
                    string logKey = "planning-map:" + listName + ":" + slot + ":" + name + ":" + folderName + ":" + sourcePath;
                    if (_instance != null && LoggedLocalPortraits.Add(logKey))
                        _instance.Logger.LogInfo("VIGNETTE_MAP list=" + listName + " slot=" + slot +
                            " card=" + cardName + " girl=" + name + " folder=" + folderName +
                            " source=" + sourcePath + " assigned=" + assigned + ".");
                    if (!assigned && _instance != null)
                        _instance.Logger.LogWarning("Vignette non appliquée : liste=" + listName + ", slot=" + slot +
                            ", fille=" + name + ", sprite=" + (sprite != null) + ", image=" + (image != null) + ".");
                    slot++;
                }
            }
        }
        catch (Exception e)
        {
            if (_instance != null) _instance.Logger.LogWarning("Vignettes Travail/Repos non corrigées : " + e.GetType().Name);
        }
    }

    private static void AfterPlanningUiUpdated(object __instance)
    {
        if (__instance == null) return;
        try
        {
            object girl = GetMember(__instance, "currentPlanningGirl");
            object image = GetMember(__instance, "girlImage");
            string sourcePath;
            object sprite = PlanningPortraitSprite(girl, out sourcePath);
            SetImageSprite(image, sprite);
            if (DateTime.UtcNow >= _nextPlanningCardRefreshUtc)
            {
                _nextPlanningCardRefreshUtc = DateTime.UtcNow.AddSeconds(0.5);
                AfterPlanningListsFilled(__instance);
            }
        }
        catch (Exception e)
        {
            if (_instance != null) _instance.Logger.LogDebug("Portrait de la fiche planning non mis à jour : " + e.GetType().Name);
        }
    }

    private static Array GetComponentsInChildren(object gameObject, Type componentType)
    {
        if (gameObject == null || componentType == null) return null;
        MethodInfo method = gameObject.GetType().GetMethods(BindingFlags.Public | BindingFlags.Instance)
            .FirstOrDefault(m => m.Name == "GetComponentsInChildren" && m.GetParameters().Length == 2 &&
                m.GetParameters()[0].ParameterType == typeof(Type) && m.GetParameters()[1].ParameterType == typeof(bool));
        return method == null ? null : method.Invoke(gameObject, new object[] { componentType, true }) as Array;
    }

    private static object GetComponent(object gameObject, Type componentType)
    {
        if (gameObject == null || componentType == null) return null;
        MethodInfo method = gameObject.GetType().GetMethods(BindingFlags.Public | BindingFlags.Instance)
            .FirstOrDefault(m => m.Name == "GetComponent" && m.GetParameters().Length == 1 &&
                m.GetParameters()[0].ParameterType == typeof(Type));
        return method == null ? null : method.Invoke(gameObject, new object[] { componentType });
    }

    private static bool SetImageSprite(object image, object sprite)
    {
        if (image == null || sprite == null) return false;
        PropertyInfo property = image.GetType().GetProperty("sprite", BindingFlags.Public | BindingFlags.Instance);
        if (property == null || !property.CanWrite || !property.PropertyType.IsInstanceOfType(sprite)) return false;
        object current = property.CanRead ? property.GetValue(image, null) : null;
        if (ReferenceEquals(current, sprite) || (current != null && current.Equals(sprite))) return true;
        property.SetValue(image, sprite, null);
        return true;
    }

    private static void AfterStaffPortraitLoaded(object __instance)
    {
        if (__instance == null) return;
        try
        {
            Type staffDataType = FindType("StaffDisplayData, Assembly-CSharp");
            IList staffList = GetStaticMember(staffDataType, "staffList") as IList;
            object indexValue = GetStaticMember(staffDataType, "currentStaffGirlIndex");
            if (staffList == null || indexValue == null) return;
            int index = Convert.ToInt32(indexValue, CultureInfo.InvariantCulture);
            if (index < 0 || index >= staffList.Count) return;
            object girl = staffList[index];
            object sprite = GetMember(girl, "portrait");
            object image = GetMember(__instance, "girlPortrait");
            PropertyInfo spriteProperty = image == null ? null : image.GetType().GetProperty("sprite", BindingFlags.Public | BindingFlags.Instance);
            if (sprite == null || spriteProperty == null || !spriteProperty.CanWrite || !spriteProperty.PropertyType.IsInstanceOfType(sprite)) return;
            spriteProperty.SetValue(image, sprite, null);
            string name = Convert.ToString(GetMember(girl, "name"), CultureInfo.InvariantCulture);
            if (_instance != null && !String.IsNullOrEmpty(name) && LoggedLocalPortraits.Add("staff:" + name))
                _instance.Logger.LogInfo("Portrait de la fiche personnel forcé depuis GirlClass.portrait : " + name);
        }
        catch (Exception e)
        {
            if (_instance != null) _instance.Logger.LogWarning("Portrait de la fiche personnel impossible : " + e.GetType().Name);
        }
    }

    private static string LocalPathFromFileUrl(string url)
    {
        if (String.IsNullOrEmpty(url) || !url.StartsWith("file:///", StringComparison.OrdinalIgnoreCase)) return null;
        string path = url.Substring("file:///".Length);
        while (path.StartsWith("/", StringComparison.Ordinal)) path = path.Substring(1);
        path = "/" + Uri.UnescapeDataString(path).Replace('\\', '/');
        return ResolvePathCaseInsensitive(path) ?? path;
    }

    private sealed class ApplyLocalSpriteEnumerator : IEnumerator
    {
        private readonly object _image;
        private readonly PropertyInfo _spriteProperty;
        private readonly object _sprite;
        private readonly string _imagePath;
        private bool _applied;

        public ApplyLocalSpriteEnumerator(object image, PropertyInfo spriteProperty, object sprite, string imagePath)
        {
            _image = image;
            _spriteProperty = spriteProperty;
            _sprite = sprite;
            _imagePath = imagePath;
        }

        public object Current { get { return null; } }

        public bool MoveNext()
        {
            if (_applied) return false;
            _applied = true;
            try
            {
                _spriteProperty.SetValue(_image, _sprite, null);
                if (_imagePath.IndexOf("/Elsa Jean/", StringComparison.OrdinalIgnoreCase) >= 0 && _instance != null)
                    _instance.Logger.LogInfo("Portrait Elsa Jean chargé depuis le fichier local : " + Path.GetFileName(_imagePath));
            }
            catch (Exception e)
            {
                if (_instance != null) _instance.Logger.LogWarning("Application du portrait local impossible : " + e.GetType().Name);
            }
            return false;
        }

        public void Reset() { }
    }

    private static void NormalizeLocalImageUrl(ref string __0)
    {
        if (Path.DirectorySeparatorChar != '/' || String.IsNullOrEmpty(__0) ||
            !__0.StartsWith("file:///", StringComparison.OrdinalIgnoreCase)) return;

        try
        {
            // The original Windows-oriented path builder prepends file:/// to
            // Application.dataPath. On Linux this yields four slashes and raw
            // spaces/non-ASCII characters, which libcurl may reject.
            string path = __0.Substring("file:///".Length);
            while (path.StartsWith("/", StringComparison.Ordinal)) path = path.Substring(1);
            path = "/" + Uri.UnescapeDataString(path).Replace('\\', '/');
            path = ResolvePathCaseInsensitive(path) ?? path;
            bool isElsaPortrait = path.IndexOf("Elsa Jean", StringComparison.OrdinalIgnoreCase) >= 0 &&
                                  path.IndexOf("portrait", StringComparison.OrdinalIgnoreCase) >= 0;
            __0 = new Uri(Path.GetFullPath(path)).AbsoluteUri;
            if (isElsaPortrait && !_loggedElsaPortraitUrlFix)
            {
                _loggedElsaPortraitUrlFix = true;
                if (_instance != null) _instance.Logger.LogInfo("URL locale du portrait d'Elsa Jean normalisée pour Linux.");
            }
        }
        catch { }
    }

    private static void AfterClientWants(object __instance, ref string __result)
    {
        if (_instance == null || __instance == null) return;
        ClientDemand demand = _instance._clientDemands.GetValue(__instance, delegate(object ignored)
        {
            ClientDemand created = new ClientDemand();
            bool pregnantAvailable = _instance._girls.Values.Any(g => g.PregnancyDays > 0 && !g.PregnancyDecisionPending);
            bool lactatingAvailable = _instance._girls.Values.Any(g => g.LactationDays > 0);
            if (!pregnantAvailable && !lactatingAvailable) return created;
            // Demandes rares, stables par client et seulement si une fille correspondante
            // est disponible dans le roster. La sélection du poste reste celle du jeu.
            int roll = Rng.Next(100);
            if (pregnantAvailable && lactatingAvailable)
            {
                if (roll < 6) created.Kind = "pregnancy";
                else if (roll < 12) created.Kind = "lactation";
            }
            else if (roll < 12) created.Kind = pregnantAvailable ? "pregnancy" : "lactation";
            return created;
        });
        if (String.IsNullOrEmpty(demand.Kind)) return;
        string request = demand.Kind == "pregnancy" ? "Demande spéciale : une fille enceinte" : "Demande spéciale : une fille allaitante";
        if (String.IsNullOrEmpty(__result)) __result = request;
        else if (__result.IndexOf(request, StringComparison.OrdinalIgnoreCase) < 0) __result += " · " + request;
    }

    private static void BeforeFinisher(object __instance, MethodBase __originalMethod)
    {
        if (_instance == null || __instance == null) return;
        object booth = GetMember(__instance, "booth");
        object girl = GetMember(booth, "girl");
        if (girl == null) return;
        string name = GetGirlName(girl);
        if (String.IsNullOrEmpty(name)) return;
        GirlHealth health = _instance.GetHealth(name);
        object actObject = GetMember(booth, "currentSexAct");
        string act = actObject == null ? "" : actObject.ToString();
        bool isSexCategory = act.Equals("SEX", StringComparison.OrdinalIgnoreCase) || act.Equals("GROUP", StringComparison.OrdinalIgnoreCase);
        bool sexual = !String.IsNullOrEmpty(act) && !act.Equals("NONE", StringComparison.OrdinalIgnoreCase) &&
                      !act.Equals("DANCE", StringComparison.OrdinalIgnoreCase) && !act.Equals("POSE", StringComparison.OrdinalIgnoreCase);
        if (sexual && String.IsNullOrEmpty(health.Infection) && Rng.NextDouble() < (_instance._prevention ? 0.004 : 0.025))
        {
            string[] infections = { "Chlamydia", "Gonorrhée", "Syphilis" };
            health.Infection = infections[Rng.Next(infections.Length)];
            health.Screened = false;
            _instance.AddLog("Dépistage recommandé pour " + name + " après une exposition potentielle.");
            _instance._notice = "Une exposition potentielle nécessite un dépistage.";
        }
        string methodName = __originalMethod == null ? "" : __originalMethod.Name;
        bool insideFinish = methodName.IndexOf("InsideButtonPress", StringComparison.OrdinalIgnoreCase) >= 0 &&
                            methodName.IndexOf("Anal", StringComparison.OrdinalIgnoreCase) < 0;
        double pregnancyChance = _instance._prevention ? 0.008 : 0.12;
        if (health.ContraceptivePill) pregnancyChance = _instance._prevention ? 0.001 : 0.01;
        if (insideFinish && isSexCategory && health.Fertility && health.PregnancyDays == 0 && health.PostpartumDays == 0 &&
            !health.PregnancyDecisionPending && Rng.NextDouble() < pregnancyChance)
        {
            health.PregnancyDays = 1;
            health.PregnancyDecisionPending = true;
            health.PregnancyChoice = "";
            _instance._windowOpen = true;
            _instance.AddLog(name + " vous annonce qu'elle est enceinte et vous demande conseil.");
            _instance._notice = name + " souhaite parler avec vous de sa grossesse.";
        }
        _instance.SaveState();
    }

    private bool Spend(int amount)
    {
        object data = ClubData();
        if (data == null) { _notice = "Données du club indisponibles."; return false; }
        int available = ReadInt(data, "money", -1);
        if (available >= 0 && available < amount) return false;
        try
        {
            Type dataType = data as Type ?? data.GetType();
            bool dataIsType = data is Type;
            MethodInfo method = dataType.GetMethods(BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance | BindingFlags.Static)
                .FirstOrDefault(m => m.Name == "SpendMoney" && m.GetParameters().Length == 1 && (!dataIsType || m.IsStatic));
            if (method == null)
            {
                int cash = ReadInt(data, "money", 0);
                if (cash < amount) return false;
                WriteMember(data, "money", cash - amount); return true;
            }
            Type parameterType = method.GetParameters()[0].ParameterType;
            object arg = Convert.ChangeType(amount, parameterType, CultureInfo.InvariantCulture);
            object result = method.Invoke(method.IsStatic ? null : data, new[] { arg });
            return !(result is bool) || (bool)result;
        }
        catch (Exception e) { Logger.LogWarning("Paiement impossible : " + e.Message); return false; }
    }

    private void AddReputation(int amount)
    {
        object data = ClubData();
        InvokeNumberMethod(data, "AddToReputation", amount);
    }

    private void AddAssistantPoints(int amount)
    {
        try
        {
            Type t = FindType("StaticAssistantData, Assembly-CSharp");
            object data = GetStaticMember(t, "data");
            int current = ReadInt(data, "assistantPoints", 0);
            WriteMember(data, "assistantPoints", current + amount);
        }
        catch (Exception e) { Logger.LogWarning("Points Nicole non modifiés : " + e.Message); }
    }

    private static object ClubData()
    {
        // GMClubData is a static data container in this game build: money,
        // reputation, influence, connection and day are static fields and its
        // economy methods are static too. Its s_Instance backing field can be
        // null, so treating it as a MonoBehaviour singleton hides every value.
        return FindType("GMClubData, Assembly-CSharp");
    }

    private static object GetSingleton(string typeName)
    {
        Type t = FindType(typeName + ", Assembly-CSharp");
        if (t == null) return null;
        // Several game singleton properties lazily call AddComponent from their
        // getter. Read the existing backing field only; never create a manager
        // while BepInEx is still starting or while a scene is unloading.
        FieldInfo backing = t.GetField("s_Instance", BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Static);
        if (backing != null) return backing.GetValue(null);
        object value = GetStaticMember(t, "instance");
        if (value != null) return value;
        MethodInfo getter = t.GetMethod("get_instance", BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Static);
        try { return getter == null ? null : getter.Invoke(null, null); }
        catch { return null; }
    }

    private static object GetStaticMember(Type t, string name)
    {
        if (t == null) return null;
        FieldInfo f = t.GetField(name, BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Static);
        if (f != null) return f.GetValue(null);
        PropertyInfo p = t.GetProperty(name, BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Static);
        if (p == null) return null;
        try { return p.GetValue(null, null); }
        catch { return null; }
    }

    private static object GetMember(object target, string name)
    {
        if (target == null) return null;
        Type t = target as Type ?? target.GetType();
        bool staticOnly = target is Type;
        BindingFlags flags = BindingFlags.Public | BindingFlags.NonPublic | (staticOnly ? BindingFlags.Static : BindingFlags.Instance);
        FieldInfo f = t.GetField(name, flags);
        if (f == null && !staticOnly) f = t.GetField(name, BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Static);
        if (f != null) return f.GetValue(f.IsStatic ? null : target);
        PropertyInfo p = t.GetProperty(name, flags);
        if (p == null && !staticOnly) p = t.GetProperty(name, BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Static);
        if (p == null) return null;
        MethodInfo accessor = p.GetGetMethod(true);
        if (accessor == null) return null;
        return p.GetValue(accessor.IsStatic ? null : target, null);
    }

    private static void WriteMember(object target, string name, object value)
    {
        if (target == null) return;
        Type t = target as Type ?? target.GetType();
        bool staticOnly = target is Type;
        BindingFlags flags = BindingFlags.Public | BindingFlags.NonPublic | (staticOnly ? BindingFlags.Static : BindingFlags.Instance);
        FieldInfo f = t.GetField(name, flags);
        if (f == null && !staticOnly) f = t.GetField(name, BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Static);
        if (f != null) { f.SetValue(f.IsStatic ? null : target, Convert.ChangeType(value, f.FieldType, CultureInfo.InvariantCulture)); return; }
        PropertyInfo p = t.GetProperty(name, flags);
        if (p == null && !staticOnly) p = t.GetProperty(name, BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Static);
        MethodInfo setter = p == null ? null : p.GetSetMethod(true);
        if (setter != null) p.SetValue(setter.IsStatic ? null : target, Convert.ChangeType(value, p.PropertyType, CultureInfo.InvariantCulture), null);
    }

    private static int ReadInt(object target, string name, int fallback)
    {
        object value = GetMember(target, name);
        if (value == null) return fallback;
        try { return Convert.ToInt32(value, CultureInfo.InvariantCulture); } catch { return fallback; }
    }

    private static double ReadNumber(object target, string name, double fallback)
    {
        object value = GetMember(target, name);
        if (value == null) return fallback;
        try { return Convert.ToDouble(value, CultureInfo.InvariantCulture); } catch { return fallback; }
    }

    private static bool NumbersEqual(double left, double right)
    {
        return !Double.IsNaN(left) && !Double.IsNaN(right) &&
            Math.Abs(left - right) <= Math.Max(0.001d, Math.Abs(right) * 0.000001d);
    }

    private static string GetGirlName(object girl)
    {
        object name = GetMember(girl, "name");
        return name == null ? "" : Convert.ToString(name, CultureInfo.InvariantCulture);
    }

    private static Type FindType(string name)
    {
        Type t = Type.GetType(name, false);
        if (t != null) return t;
        foreach (Assembly assembly in AppDomain.CurrentDomain.GetAssemblies())
        {
            t = assembly.GetType(name.Split(',')[0].Trim(), false);
            if (t != null) return t;
        }
        return null;
    }

    private bool InvokeNumberMethod(object target, string name, int amount)
    {
        if (target == null) return false;
        Type targetType = target as Type ?? target.GetType();
        bool staticType = target is Type;
        MethodInfo method = targetType.GetMethods(BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance | BindingFlags.Static)
            .FirstOrDefault(m => m.Name == name && m.GetParameters().Length == 1 && (!staticType || m.IsStatic));
        if (method == null) return false;
        object arg = Convert.ChangeType(amount, method.GetParameters()[0].ParameterType, CultureInfo.InvariantCulture);
        method.Invoke(method.IsStatic ? null : target, new[] { arg });
        return true;
    }

    private void AddLog(string message)
    {
        _log.Insert(0, message);
        while (_log.Count > 8) _log.RemoveAt(_log.Count - 1);
    }

    private void LoadState()
    {
        try
        {
            if (!File.Exists(_savePath)) return;
            foreach (string line in File.ReadAllLines(_savePath))
            {
                string[] p = line.Split('\t');
                if (p.Length == 0) continue;
                if (p[0] == "M" && p.Length >= 6)
                {
                    _clinic = p[1] == "1"; _prevention = p[2] == "1"; _nursery = p[3] == "1";
                    Int32.TryParse(p[4], out _lastGameDay); Int32.TryParse(p[5], out _nextBabyId);
                    if (p.Length > 6) Int32.TryParse(p[6], out _totalBabiesBorn);
                    if (p.Length > 7) Int32.TryParse(p[7], out _orphanageCount);
                    if (p.Length > 8) Int32.TryParse(p[8], out _abortionCount);
                    if (p.Length > 9) Int32.TryParse(p[9], out _milkStock);
                    if (p.Length > 10) Int32.TryParse(p[10], out _milkCocktailsSold);
                    if (p.Length > 11) Int32.TryParse(p[11], out _milkRevenue);
                }
                else if (p[0] == "G" && p.Length >= 13)
                {
                    string name = Uri.UnescapeDataString(p[1]);
                    GirlHealth h = new GirlHealth();
                    h.Fertility = p[2] == "1";
                    if (p.Length < 17) h.Fertility = true; // Migration: l'ancien défaut empêchait toute grossesse.
                    Int32.TryParse(p[3], out h.PregnancyDays); Int32.TryParse(p[4], out h.PostpartumDays);
                    Int32.TryParse(p[5], out h.LactationDays); h.Infection = Uri.UnescapeDataString(p[6]); h.Screened = p[7] == "1";
                    h.PregnancyThemeConsent = p[8] == "1"; h.LactationThemeConsent = p[9] == "1"; h.PostpartumThemeConsent = p[10] == "1";
                    Int32.TryParse(p[11], out h.PrenatalVisits); Int32.TryParse(p[12], out h.LastThemeDay);
                    if (p.Length > 13) h.ContraceptivePill = p[13] == "1";
                    if (p.Length > 14) h.PregnancyDecisionPending = p[14] == "1";
                    if (p.Length > 15) h.PregnancyChoice = Uri.UnescapeDataString(p[15]);
                    if (p.Length > 16) Int32.TryParse(p[16], out h.BabiesBorn);
                    if (p.Length > 17) h.MilkCollectionConsent = p[17] == "1";
                    if (p.Length > 18) Int32.TryParse(p[18], out h.LastMilkCollectionDay);
                    _girls[name] = h;
                }
                else if (p[0] == "B" && p.Length >= 7)
                {
                    BabyRecord b = new BabyRecord(); Int32.TryParse(p[1], out b.Id); b.Mother = Uri.UnescapeDataString(p[2]);
                    b.Name = Uri.UnescapeDataString(p[3]); Int32.TryParse(p[4], out b.AgeDays); Int32.TryParse(p[5], out b.Health);
                    Int32.TryParse(p[6], out b.LastCareDay); _babies.Add(b);
                }
                else if (p[0] == "L" && p.Length >= 2) _log.Add(Uri.UnescapeDataString(p[1]));
            }
            foreach (IGrouping<string, BabyRecord> motherGroup in _babies.GroupBy(b => b.Mother, StringComparer.OrdinalIgnoreCase))
            {
                GirlHealth motherHealth = GetHealth(motherGroup.Key);
                motherHealth.BabiesBorn = Math.Max(motherHealth.BabiesBorn, motherGroup.Count());
            }
            _totalBabiesBorn = Math.Max(_totalBabiesBorn, Math.Max(_girls.Values.Sum(g => g.BabiesBorn), _babies.Count));
            if (_nextBabyId <= 0) _nextBabyId = 1;
            if (_babies.Count > 0) _nextBabyId = Math.Max(_nextBabyId, _babies.Max(b => b.Id) + 1);
        }
        catch (Exception e) { Logger.LogWarning("Sauvegarde santé ignorée : " + e.Message); }
    }

    private void SaveState()
    {
        try
        {
            if (String.IsNullOrEmpty(_savePath)) return;
            Directory.CreateDirectory(Path.GetDirectoryName(_savePath));
            List<string> lines = new List<string>();
            lines.Add("M\t" + B(_clinic) + "\t" + B(_prevention) + "\t" + B(_nursery) + "\t" + _lastGameDay + "\t" + _nextBabyId + "\t" + _totalBabiesBorn + "\t" + _orphanageCount + "\t" + _abortionCount + "\t" + _milkStock + "\t" + _milkCocktailsSold + "\t" + _milkRevenue);
            foreach (KeyValuePair<string, GirlHealth> kv in _girls)
            {
                GirlHealth h = kv.Value;
                lines.Add("G\t" + E(kv.Key) + "\t" + B(h.Fertility) + "\t" + h.PregnancyDays + "\t" + h.PostpartumDays + "\t" + h.LactationDays + "\t" + E(h.Infection) + "\t" + B(h.Screened) + "\t" + B(h.PregnancyThemeConsent) + "\t" + B(h.LactationThemeConsent) + "\t" + B(h.PostpartumThemeConsent) + "\t" + h.PrenatalVisits + "\t" + h.LastThemeDay + "\t" + B(h.ContraceptivePill) + "\t" + B(h.PregnancyDecisionPending) + "\t" + E(h.PregnancyChoice) + "\t" + h.BabiesBorn + "\t" + B(h.MilkCollectionConsent) + "\t" + h.LastMilkCollectionDay);
            }
            foreach (BabyRecord b in _babies)
                lines.Add("B\t" + b.Id + "\t" + E(b.Mother) + "\t" + E(b.Name) + "\t" + b.AgeDays + "\t" + b.Health + "\t" + b.LastCareDay);
            foreach (string log in _log.Take(8)) lines.Add("L\t" + E(log));
            string temp = _savePath + ".tmp";
            File.WriteAllLines(temp, lines.ToArray());
            if (File.Exists(_savePath)) File.Delete(_savePath);
            File.Move(temp, _savePath);
        }
        catch (Exception e) { Logger.LogWarning("Sauvegarde santé impossible : " + e.Message); }
    }

    private static string B(bool value) { return value ? "1" : "0"; }
    private static string E(string value) { return Uri.EscapeDataString(value ?? ""); }

    private void SetGuiColor(float r, float g, float b, float a)
    {
        SetGuiPropertyColor("backgroundColor", r, g, b, a);
    }

    private void SetGuiTextColor(float r, float g, float b, float a)
    {
        SetGuiPropertyColor("contentColor", r, g, b, a);
    }

    private void SetGuiPropertyColor(string propertyName, float r, float g, float b, float a)
    {
        try
        {
            Type gui = FindType("UnityEngine.GUI, UnityEngine.IMGUIModule");
            Type color = FindType("UnityEngine.Color, UnityEngine.CoreModule");
            if (gui == null || color == null) return;
            object c = Activator.CreateInstance(color, new object[] { r, g, b, a });
            PropertyInfo property = gui.GetProperty(propertyName, BindingFlags.Public | BindingFlags.Static);
            if (property != null) property.SetValue(null, c, null);
        }
        catch { }
    }

    private int ScreenDimension(string name, int fallback)
    {
        try
        {
            Type screen = FindType("UnityEngine.Screen, UnityEngine.CoreModule");
            PropertyInfo p = screen == null ? null : screen.GetProperty(name, BindingFlags.Public | BindingFlags.Static);
            return p == null ? fallback : Convert.ToInt32(p.GetValue(null, null), CultureInfo.InvariantCulture);
        }
        catch { return fallback; }
    }

    private object MakeRect(float x, float y, float width, float height)
    {
        Type rect = FindType("UnityEngine.Rect, UnityEngine.CoreModule");
        return rect == null ? null : Activator.CreateInstance(rect, new object[] { x, y, width, height });
    }

    private void LoadEmbeddedIcons()
    {
        string[] files = { "grossesse.png", "cocktail-lactation.png", "pilule-contraceptive.png", "collecte-lait.png" };
        string[] keys = { "grossesse", "cocktail", "pilule", "collecte" };
        try
        {
            Type textureType = FindType("UnityEngine.Texture2D, UnityEngine.CoreModule");
            Type conversionType = FindType("UnityEngine.ImageConversion, UnityEngine.ImageConversionModule");
            if (textureType == null || conversionType == null) return;
            ConstructorInfo constructor = textureType.GetConstructor(new[] { typeof(int), typeof(int) });
            MethodInfo loadImage = conversionType.GetMethods(BindingFlags.Public | BindingFlags.Static)
                .FirstOrDefault(m => m.Name == "LoadImage" && m.GetParameters().Length >= 2 &&
                    m.GetParameters()[0].ParameterType.IsAssignableFrom(textureType) && m.GetParameters()[1].ParameterType == typeof(byte[]));
            if (constructor == null || loadImage == null) return;
            string[] resources = Assembly.GetExecutingAssembly().GetManifestResourceNames();
            for (int i = 0; i < files.Length; i++)
            {
                string resourceName = resources.FirstOrDefault(r => r.EndsWith(files[i], StringComparison.OrdinalIgnoreCase));
                if (resourceName == null) continue;
                byte[] data;
                using (Stream stream = Assembly.GetExecutingAssembly().GetManifestResourceStream(resourceName))
                using (MemoryStream memory = new MemoryStream())
                {
                    if (stream == null) continue;
                    stream.CopyTo(memory);
                    data = memory.ToArray();
                }
                object texture = constructor.Invoke(new object[] { 2, 2 });
                ParameterInfo[] parameters = loadImage.GetParameters();
                object[] args = parameters.Length == 2 ? new object[] { texture, data } : new object[] { texture, data, true };
                if (Convert.ToBoolean(loadImage.Invoke(null, args), CultureInfo.InvariantCulture)) _icons[keys[i]] = texture;
            }
        }
        catch (Exception e) { Logger.LogWarning("Icônes graphiques indisponibles : " + e.Message); }
    }

    private void LoadNativeUiTextures()
    {
        _nativeUiLoaded = true;
        try
        {
            Type resourcesType = FindType("UnityEngine.Resources, UnityEngine.CoreModule");
            Type textureType = FindType("UnityEngine.Texture2D, UnityEngine.CoreModule");
            if (resourcesType == null || textureType == null) return;
            MethodInfo findAll = resourcesType.GetMethods(BindingFlags.Public | BindingFlags.Static)
                .FirstOrDefault(m => m.Name == "FindObjectsOfTypeAll" && m.GetParameters().Length == 1 && m.GetParameters()[0].ParameterType == typeof(Type));
            if (findAll == null) return;
            Array textures = findAll.Invoke(null, new object[] { textureType }) as Array;
            if (textures == null) return;
            Dictionary<string, string> wanted = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase)
            {
                { "Venuss_Club__Button_cut_no_shadow", "rose" },
                { "Venuss_Club_Green_Button", "vert" },
                { "Venuss_Club__silver_button", "argent" }
            };
            foreach (object texture in textures)
            {
                string name = Convert.ToString(GetMember(texture, "name"), CultureInfo.InvariantCulture);
                if (wanted.ContainsKey(name)) _nativeButtonTextures[wanted[name]] = texture;
            }
        }
        catch (Exception e) { Logger.LogWarning("Styles Venus Club non détectés, style de secours utilisé : " + e.Message); }
    }

    private object NativeButtonStyle(string theme)
    {
        if (_nativeButtonStyles.ContainsKey(theme)) return _nativeButtonStyles[theme];
        object texture;
        if (!_nativeButtonTextures.TryGetValue(theme, out texture)) return null;
        try
        {
            Type gui = FindType("UnityEngine.GUI, UnityEngine.IMGUIModule");
            Type styleType = FindType("UnityEngine.GUIStyle, UnityEngine.IMGUIModule");
            PropertyInfo skinProperty = gui == null ? null : gui.GetProperty("skin", BindingFlags.Public | BindingFlags.Static);
            object skin = skinProperty == null ? null : skinProperty.GetValue(null, null);
            PropertyInfo buttonProperty = skin == null ? null : skin.GetType().GetProperty("button");
            object original = buttonProperty == null ? null : buttonProperty.GetValue(skin, null);
            ConstructorInfo copy = styleType == null ? null : styleType.GetConstructor(new[] { styleType });
            if (original == null || copy == null) return null;
            object style = copy.Invoke(new[] { original });
            foreach (string stateName in new[] { "normal", "hover", "active", "focused", "onNormal", "onHover", "onActive", "onFocused" })
            {
                PropertyInfo stateProperty = styleType.GetProperty(stateName);
                object state = stateProperty == null ? null : stateProperty.GetValue(style, null);
                if (state == null) continue;
                PropertyInfo background = state.GetType().GetProperty("background");
                if (background != null && background.CanWrite) background.SetValue(state, texture, null);
                PropertyInfo textColor = state.GetType().GetProperty("textColor");
                Type colorType = FindType("UnityEngine.Color, UnityEngine.CoreModule");
                if (textColor != null && textColor.CanWrite && colorType != null)
                    textColor.SetValue(state, Activator.CreateInstance(colorType, new object[] { 1f, 1f, 1f, 1f }), null);
            }
            _nativeButtonStyles[theme] = style;
            return style;
        }
        catch { return null; }
    }

    private bool DrawUnityTexture(object texture, float x, float y, float width, float height)
    {
        if (texture == null) return false;
        try
        {
            Type gui = FindType("UnityEngine.GUI, UnityEngine.IMGUIModule");
            Type rect = FindType("UnityEngine.Rect, UnityEngine.CoreModule");
            MethodInfo draw = gui == null || rect == null ? null : gui.GetMethods(BindingFlags.Public | BindingFlags.Static)
                .FirstOrDefault(m => m.Name == "DrawTexture" && m.GetParameters().Length == 2 &&
                    m.GetParameters()[0].ParameterType == rect && m.GetParameters()[1].ParameterType.IsAssignableFrom(texture.GetType()));
            if (draw == null) return false;
            draw.Invoke(null, new[] { MakeRect(x, y, width, height), texture });
            return true;
        }
        catch { return false; }
    }

    private void DrawPanelBackdrop(float x, float y, float width, float height)
    {
        try
        {
            if (_panelBackdropTexture == null)
            {
                Type textureType = FindType("UnityEngine.Texture2D, UnityEngine.CoreModule");
                Type colorType = FindType("UnityEngine.Color, UnityEngine.CoreModule");
                if (textureType == null || colorType == null) return;
                object texture = Activator.CreateInstance(textureType, new object[] { 2, 2 });
                MethodInfo setPixel = textureType.GetMethod("SetPixel", new[] { typeof(int), typeof(int), colorType });
                MethodInfo apply = textureType.GetMethod("Apply", Type.EmptyTypes);
                if (setPixel == null || apply == null) return;
                object color = Activator.CreateInstance(colorType, new object[] { 0.025f, 0.012f, 0.035f, 1f });
                for (int px = 0; px < 2; px++)
                    for (int py = 0; py < 2; py++)
                        setPixel.Invoke(texture, new[] { (object)px, py, color });
                apply.Invoke(texture, null);
                _panelBackdropTexture = texture;
            }
            SetGuiPropertyColor("color", 1f, 1f, 1f, 1f);
            DrawUnityTexture(_panelBackdropTexture, x, y, width, height);
            SetGuiPropertyColor("color", 1f, 1f, 1f, 1f);
        }
        catch (Exception e)
        {
            Logger.LogWarning("Fond opaque du panneau indisponible : " + e.GetType().Name);
            SetGuiPropertyColor("color", 1f, 1f, 1f, 1f);
        }
    }

    private void DrawIcon(string name, float x, float y, float width, float height)
    {
        object texture;
        if (!_icons.TryGetValue(name, out texture)) return;
        SetGuiColor(1f, 1f, 1f, 1f);
        DrawUnityTexture(texture, x, y, width, height);
    }

    private bool Button(float x, float y, float width, float height, string text)
    {
        try
        {
            Type gui = FindType("UnityEngine.GUI, UnityEngine.IMGUIModule");
            Type rect = FindType("UnityEngine.Rect, UnityEngine.CoreModule");
            if (gui == null || rect == null) return false;
            string theme = text.IndexOf("CONFIRMER", StringComparison.OrdinalIgnoreCase) >= 0 ||
                text.IndexOf("GARDER", StringComparison.OrdinalIgnoreCase) >= 0 ? "vert" :
                text.IndexOf("FERMER", StringComparison.OrdinalIgnoreCase) >= 0 ||
                text.IndexOf("REVENIR", StringComparison.OrdinalIgnoreCase) >= 0 ? "argent" : "rose";
            object style = NativeButtonStyle(theme);
            MethodInfo method = style == null
                ? gui.GetMethod("Button", new[] { rect, typeof(string) })
                : gui.GetMethod("Button", new[] { rect, typeof(string), style.GetType() });
            SetGuiColor(1f, 1f, 1f, 1f);
            bool result = method != null && (bool)method.Invoke(null, style == null
                ? new object[] { MakeRect(x, y, width, height), text }
                : new object[] { MakeRect(x, y, width, height), text, style });
            SetGuiColor(1f, 1f, 1f, 1f);
            return result;
        }
        catch { SetGuiColor(1f, 1f, 1f, 1f); return false; }
    }

    private void Label(float x, float y, float width, float height, string text)
    {
        try
        {
            Type gui = FindType("UnityEngine.GUI, UnityEngine.IMGUIModule");
            Type rect = FindType("UnityEngine.Rect, UnityEngine.CoreModule");
            MethodInfo method = gui == null || rect == null ? null : gui.GetMethod("Label", new[] { rect, typeof(string) });
            SetGuiTextColor(0.96f, 0.91f, 0.97f, 1f);
            if (method != null) method.Invoke(null, new[] { MakeRect(x, y, width, height), (object)text });
            SetGuiTextColor(1f, 1f, 1f, 1f);
        }
        catch { SetGuiTextColor(1f, 1f, 1f, 1f); }
    }

    private void Box(float x, float y, float width, float height, string text)
    {
        try
        {
            Type gui = FindType("UnityEngine.GUI, UnityEngine.IMGUIModule");
            Type rect = FindType("UnityEngine.Rect, UnityEngine.CoreModule");
            MethodInfo method = gui == null || rect == null ? null : gui.GetMethod("Box", new[] { rect, typeof(string) });
            SetGuiColor(0.18f, 0.07f, 0.20f, 1f);
            SetGuiTextColor(1f, 0.78f, 0.89f, 1f);
            if (method != null) method.Invoke(null, new[] { MakeRect(x, y, width, height), (object)text });
            SetGuiColor(1f, 1f, 1f, 1f);
            SetGuiTextColor(1f, 1f, 1f, 1f);
        }
        catch { SetGuiColor(1f, 1f, 1f, 1f); SetGuiTextColor(1f, 1f, 1f, 1f); }
    }
}
