using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Reflection;
using BepInEx;

[BepInPlugin("arena.venusclub.health", "Venus Club Health & Family", "1.0.0")]
public sealed class VenusClubHealthPlugin : BaseUnityPlugin
{
    private const string PluginId = "arena.venusclub.health";
    private const int PregnancyLength = 7; // jours du calendrier du jeu
    private const int PostpartumLength = 3;
    private const int LactationLength = 7;
    private const string SaveFileName = "VenusClubHealth.sav";
    private static VenusClubHealthPlugin _instance;
    private static readonly Random Rng = new Random();

    private readonly Dictionary<string, GirlHealth> _girls = new Dictionary<string, GirlHealth>(StringComparer.OrdinalIgnoreCase);
    private readonly List<BabyRecord> _babies = new List<BabyRecord>();
    private readonly List<string> _log = new List<string>();
    private string _savePath;
    private string _notice = "";
    private int _lastGameDay = -1;
    private int _nextBabyId = 1;
    private int _selectedGirl;
    private int _scrollOffset;
    private bool _clinic;
    private bool _prevention;
    private bool _nursery;
    private bool _windowOpen;
    private DateTime _nextSaveUtc = DateTime.MinValue;

    private sealed class GirlHealth
    {
        public bool Fertility;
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

    private void Awake()
    {
        _instance = this;
        _savePath = Path.Combine(Paths.ConfigPath, SaveFileName);
        LoadState();
        PatchGameHooks();
        SyncGirls();
        ProcessGameDay();
        Logger.LogInfo("Venus Club Health & Family chargé (calendrier Unity natif). Ouvre le panneau via le bouton Santé en jeu.");
    }

    private void Update()
    {
        SyncGirls();
        ProcessGameDay();
        if (DateTime.UtcNow >= _nextSaveUtc)
        {
            _nextSaveUtc = DateTime.UtcNow.AddSeconds(15);
            SaveState();
        }
    }

    private void OnDestroy() { SaveState(); }
    private void OnApplicationQuit() { SaveState(); }

    private void OnGUI()
    {
        try
        {
            if (ClubData() == null) return;
            SetGuiColor(0.88f, 0.18f, 0.49f, 1f);
            if (Button(14, 14, 168, 34, _windowOpen ? "FERMER · SANTÉ" : "SANTÉ & FAMILLES"))
                _windowOpen = !_windowOpen;
            SetGuiColor(1f, 1f, 1f, 1f);
            if (!_windowOpen) return;

            int sw = ScreenDimension("width", 1280);
            int sh = ScreenDimension("height", 720);
            float x = Math.Max(12, (sw - 900) / 2f);
            float y = Math.Max(12, (sh - 650) / 2f);
            Box(x, y, 900, 650, "VENUS'S CLUB  ·  INFIRMERIE & FAMILLES");
            Label(x + 22, y + 38, 850, 24, "Suivi facultatif · Les préférences de thèmes restent désactivées jusqu'à l'accord explicite de chaque fille.");

            DrawGlobalButtons(x, y);
            DrawGirlPanel(x, y);
            DrawBabyPanel(x, y);
            DrawLog(x, y);
            if (!String.IsNullOrEmpty(_notice))
                Label(x + 22, y + 620, 850, 22, _notice);
        }
        catch (Exception e)
        {
            Logger.LogError("Interface santé: " + e.Message);
        }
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

        string pregnancy = health.PregnancyDays > 0 ? "Grossesse : jour " + health.PregnancyDays + "/" + PregnancyLength :
            health.PostpartumDays > 0 ? "Récupération post-partum : " + health.PostpartumDays + " jour(s)" : "Aucune grossesse en cours";
        Label(x + 42, top + 88, 505, 22, pregnancy);
        Label(x + 42, top + 112, 505, 22, "Lactation suivie : " + health.LactationDays + " jour(s) restant(s)");
        string infection = health.Screened ? (String.IsNullOrEmpty(health.Infection) ? "aucune infection détectée" : health.Infection) : "dépistage non effectué";
        Label(x + 42, top + 136, 505, 22, "IST : " + infection);
        Label(x + 42, top + 160, 505, 22, "Fertilité : " + (health.Fertility ? "suivie" : "désactivée") + "  ·  Congé maternité : " + (health.PregnancyDays > 0 || health.PostpartumDays > 0 ? "oui" : "non"));

        float row = top + 195;
        if (_clinic && Button(x + 42, row, 165, 34, "DÉPISTER · $100")) TestGirl(name, health);
        if (_clinic && health.Screened && !String.IsNullOrEmpty(health.Infection) && Button(x + 218, row, 175, 34, "TRAITER · $350")) TreatGirl(name, health);
        if (_clinic && health.PregnancyDays > 0 && Button(x + 404, row, 138, 34, "SUIVI · $200")) Prenatal(name, health);

        row += 43;
        if (Button(x + 42, row, 500, 32, health.Fertility ? "DÉSACTIVER LE SUIVI DE FERTILITÉ" : "ACTIVER LE SUIVI DE FERTILITÉ"))
        {
            health.Fertility = !health.Fertility;
            _notice = "Préférence de fertilité mise à jour pour " + name + ".";
            SaveState();
        }
        row += 40;
        if (Button(x + 42, row, 500, 30, "Fétichisme grossesse : " + ConsentLabel(health.PregnancyThemeConsent))) ToggleConsent(name, health, "pregnancy");
        row += 35;
        if (Button(x + 42, row, 500, 30, "Fétichisme lactation : " + ConsentLabel(health.LactationThemeConsent))) ToggleConsent(name, health, "lactation");
        row += 35;
        if (Button(x + 42, row, 500, 30, "Fétichisme post-accouchement : " + ConsentLabel(health.PostpartumThemeConsent))) ToggleConsent(name, health, "postpartum");

        float rightX = x + 590;
        Box(rightX, top, 288, 350, "CAMPAGNES CONSENTIES");
        Label(rightX + 18, top + 43, 255, 38, "Uniquement si la fille a activé cette préférence et se trouve dans la période correspondante.");
        bool eligiblePreg = health.PregnancyDays > 0 && health.PregnancyThemeConsent;
        bool eligibleLact = health.LactationDays > 0 && health.LactationThemeConsent;
        bool eligiblePost = health.PostpartumDays > 0 && health.PostpartumThemeConsent;
        if (eligiblePreg && Button(rightX + 18, top + 105, 252, 38, "CAMPAGNE GROSSESSE · $150")) RunTheme(name, health, "grossesse");
        if (eligibleLact && Button(rightX + 18, top + 152, 252, 38, "CAMPAGNE LACTATION · $150")) RunTheme(name, health, "lactation");
        if (eligiblePost && Button(rightX + 18, top + 199, 252, 38, "CAMPAGNE POST-PARTUM · $150")) RunTheme(name, health, "postpartum");
        if (!eligiblePreg && !eligibleLact && !eligiblePost)
            Label(rightX + 18, top + 110, 255, 70, "Aucune campagne actuellement disponible. Les choix de consentement peuvent être modifiés à tout moment.");
        Label(rightX + 18, top + 264, 255, 58, "Chaque campagne coûte $150 et rapporte réputation et points Nicole.");
    }

    private void DrawBabyPanel(float x, float y)
    {
        float bx = x + 22;
        float by = y + 486;
        Box(bx, by, 856, 92, "CRÈCHE & BÉBÉS  ·  " + _babies.Count + "");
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
                if (health.PregnancyDays > 0)
                {
                    health.PregnancyDays++;
                    if (health.PregnancyDays >= PregnancyLength)
                    {
                        health.PregnancyDays = 0; health.PostpartumDays = PostpartumLength; health.LactationDays = LactationLength;
                        BabyRecord baby = new BabyRecord();
                        baby.Id = _nextBabyId++; baby.Mother = entry.Key; baby.Name = "Bébé de " + entry.Key;
                        baby.Health = health.PrenatalVisits > 0 ? 90 : 80; baby.AgeDays = 0; baby.LastCareDay = -1;
                        _babies.Add(baby); gaveBirthToday = true;
                        AddLog("Naissance : " + baby.Name + " rejoint la crèche.");
                    }
                }
                else if (health.PostpartumDays > 0)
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
            if (harmonyType == null || harmonyMethodType == null) { Logger.LogWarning("Harmony introuvable, risques de cabine désactivés."); return; }
            object harmony = Activator.CreateInstance(harmonyType, new object[] { PluginId });
            ConstructorInfo hmCtor = harmonyMethodType.GetConstructors(BindingFlags.Public | BindingFlags.Instance)
                .FirstOrDefault(c => { ParameterInfo[] p = c.GetParameters(); return p.Length == 1 && typeof(MethodInfo).IsAssignableFrom(p[0].ParameterType); });
            if (hmCtor == null) { Logger.LogWarning("HarmonyMethod ctor introuvable."); return; }
            MethodInfo[] patchMethods = harmonyType.GetMethods(BindingFlags.Public | BindingFlags.Instance);
            MethodInfo patchMethod = patchMethods.FirstOrDefault(m => m.Name == "Patch" && m.GetParameters().Length == 5);
            if (patchMethod == null) { Logger.LogWarning("Harmony Patch method introuvable."); return; }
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
            Type dragType = FindType("BoothGameDragHandler, Assembly-CSharp");
            if (dragType != null)
            {
                MethodInfo original = dragType.GetMethod("AssignGirlToBooth", BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance);
                MethodInfo prefix = GetType().GetMethod("BeforeAssignGirl", BindingFlags.NonPublic | BindingFlags.Static);
                if (original != null) ApplyPatch(harmony, patchMethod, hmCtor, original, prefix, true);
            }
        }
        catch (Exception e) { Logger.LogWarning("Hooks Unity non installés : " + e.Message); }
    }

    private static void ApplyPatch(object harmony, MethodInfo patch, ConstructorInfo hmCtor, MethodInfo method, MethodInfo hook, bool prefix)
    {
        object hm = hmCtor.Invoke(new object[] { hook });
        object[] args = prefix ? new object[] { method, hm, null, null, null } : new object[] { method, null, hm, null, null };
        patch.Invoke(harmony, args);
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
        if (insideFinish && isSexCategory && health.Fertility && health.PregnancyDays == 0 && health.PostpartumDays == 0 &&
            Rng.NextDouble() < (_instance._prevention ? 0.008 : 0.12))
        {
            health.PregnancyDays = 1;
            _instance.AddLog("Grossesse confirmée pour " + name + " : suivi de " + PregnancyLength + " jours de jeu.");
            _instance._notice = name + " est enceinte et commence son congé maternité.";
        }
        _instance.SaveState();
    }

    private static bool BeforeAssignGirl(object __instance)
    {
        if (_instance == null || __instance == null) return true;
        object dragged = GetMember(__instance, "itemDragged");
        object girl = dragged != null && dragged.GetType().Name == "GirlClass" ? dragged : GetMember(dragged, "girl");
        if (girl == null && dragged != null)
        {
            try
            {
                MethodInfo getComponent = dragged.GetType().GetMethod("GetComponent", new[] { typeof(string) });
                string[] componentNames = { "BoothGamePortraitClickHandler", "BoothGamePortraitData", "BoothGameBoothPortraitClickHandler" };
                foreach (string componentName in componentNames)
                {
                    object handler = getComponent == null ? null : getComponent.Invoke(dragged, new object[] { componentName });
                    girl = GetMember(handler, "girl");
                    if (girl != null) break;
                }
            }
            catch { }
        }
        if (girl == null) return true;
        string name = GetGirlName(girl);
        if (String.IsNullOrEmpty(name)) return true;
        GirlHealth health = _instance.GetHealth(name);
        if (health.PregnancyDays <= 0 && health.PostpartumDays <= 0) return true;
        _instance._notice = name + " est en congé maternité/récupération et ne peut pas être assignée à une cabine.";
        return false;
    }

    private bool Spend(int amount)
    {
        object data = ClubData();
        if (data == null) { _notice = "Données du club indisponibles."; return false; }
        try
        {
            MethodInfo method = data.GetType().GetMethods(BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance)
                .FirstOrDefault(m => m.Name == "SpendMoney" && m.GetParameters().Length == 1);
            if (method == null)
            {
                int cash = ReadInt(data, "money", 0);
                if (cash < amount) return false;
                WriteMember(data, "money", cash - amount); return true;
            }
            Type parameterType = method.GetParameters()[0].ParameterType;
            object arg = Convert.ChangeType(amount, parameterType, CultureInfo.InvariantCulture);
            object result = method.Invoke(data, new[] { arg });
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

    private static object ClubData() { return GetSingleton("GMClubData"); }

    private static object GetSingleton(string typeName)
    {
        Type t = FindType(typeName + ", Assembly-CSharp");
        if (t == null) return null;
        object value = GetStaticMember(t, "instance");
        if (value != null) return value;
        MethodInfo getter = t.GetMethod("get_instance", BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Static);
        return getter == null ? null : getter.Invoke(null, null);
    }

    private static object GetStaticMember(Type t, string name)
    {
        if (t == null) return null;
        FieldInfo f = t.GetField(name, BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Static);
        if (f != null) return f.GetValue(null);
        PropertyInfo p = t.GetProperty(name, BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Static);
        return p == null ? null : p.GetValue(null, null);
    }

    private static object GetMember(object target, string name)
    {
        if (target == null) return null;
        Type t = target.GetType();
        FieldInfo f = t.GetField(name, BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance);
        if (f != null) return f.GetValue(target);
        PropertyInfo p = t.GetProperty(name, BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance);
        if (p != null) return p.GetValue(target, null);
        return null;
    }

    private static void WriteMember(object target, string name, object value)
    {
        if (target == null) return;
        Type t = target.GetType();
        FieldInfo f = t.GetField(name, BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance);
        if (f != null) { f.SetValue(target, Convert.ChangeType(value, f.FieldType, CultureInfo.InvariantCulture)); return; }
        PropertyInfo p = t.GetProperty(name, BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance);
        if (p != null && p.CanWrite) p.SetValue(target, Convert.ChangeType(value, p.PropertyType, CultureInfo.InvariantCulture), null);
    }

    private static int ReadInt(object target, string name, int fallback)
    {
        object value = GetMember(target, name);
        if (value == null) return fallback;
        try { return Convert.ToInt32(value, CultureInfo.InvariantCulture); } catch { return fallback; }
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

    private void InvokeNumberMethod(object target, string name, int amount)
    {
        if (target == null) return;
        MethodInfo method = target.GetType().GetMethods(BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance)
            .FirstOrDefault(m => m.Name == name && m.GetParameters().Length == 1);
        if (method == null) return;
        object arg = Convert.ChangeType(amount, method.GetParameters()[0].ParameterType, CultureInfo.InvariantCulture);
        method.Invoke(target, new[] { arg });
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
                }
                else if (p[0] == "G" && p.Length >= 13)
                {
                    string name = Uri.UnescapeDataString(p[1]);
                    GirlHealth h = new GirlHealth();
                    h.Fertility = p[2] == "1"; Int32.TryParse(p[3], out h.PregnancyDays); Int32.TryParse(p[4], out h.PostpartumDays);
                    Int32.TryParse(p[5], out h.LactationDays); h.Infection = Uri.UnescapeDataString(p[6]); h.Screened = p[7] == "1";
                    h.PregnancyThemeConsent = p[8] == "1"; h.LactationThemeConsent = p[9] == "1"; h.PostpartumThemeConsent = p[10] == "1";
                    Int32.TryParse(p[11], out h.PrenatalVisits); Int32.TryParse(p[12], out h.LastThemeDay); _girls[name] = h;
                }
                else if (p[0] == "B" && p.Length >= 7)
                {
                    BabyRecord b = new BabyRecord(); Int32.TryParse(p[1], out b.Id); b.Mother = Uri.UnescapeDataString(p[2]);
                    b.Name = Uri.UnescapeDataString(p[3]); Int32.TryParse(p[4], out b.AgeDays); Int32.TryParse(p[5], out b.Health);
                    Int32.TryParse(p[6], out b.LastCareDay); _babies.Add(b);
                }
                else if (p[0] == "L" && p.Length >= 2) _log.Add(Uri.UnescapeDataString(p[1]));
            }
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
            lines.Add("M\t" + B(_clinic) + "\t" + B(_prevention) + "\t" + B(_nursery) + "\t" + _lastGameDay + "\t" + _nextBabyId);
            foreach (KeyValuePair<string, GirlHealth> kv in _girls)
            {
                GirlHealth h = kv.Value;
                lines.Add("G\t" + E(kv.Key) + "\t" + B(h.Fertility) + "\t" + h.PregnancyDays + "\t" + h.PostpartumDays + "\t" + h.LactationDays + "\t" + E(h.Infection) + "\t" + B(h.Screened) + "\t" + B(h.PregnancyThemeConsent) + "\t" + B(h.LactationThemeConsent) + "\t" + B(h.PostpartumThemeConsent) + "\t" + h.PrenatalVisits + "\t" + h.LastThemeDay);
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

    private bool Button(float x, float y, float width, float height, string text)
    {
        try
        {
            Type gui = FindType("UnityEngine.GUI, UnityEngine.IMGUIModule");
            Type rect = FindType("UnityEngine.Rect, UnityEngine.CoreModule");
            MethodInfo method = gui == null || rect == null ? null : gui.GetMethod("Button", new[] { rect, typeof(string) });
            SetGuiColor(0.72f, 0.12f, 0.40f, 1f);
            bool result = method != null && (bool)method.Invoke(null, new[] { MakeRect(x, y, width, height), (object)text });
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
            SetGuiColor(0.18f, 0.07f, 0.20f, 0.96f);
            SetGuiTextColor(1f, 0.78f, 0.89f, 1f);
            if (method != null) method.Invoke(null, new[] { MakeRect(x, y, width, height), (object)text });
            SetGuiColor(1f, 1f, 1f, 1f);
            SetGuiTextColor(1f, 1f, 1f, 1f);
        }
        catch { SetGuiColor(1f, 1f, 1f, 1f); SetGuiTextColor(1f, 1f, 1f, 1f); }
    }
}
