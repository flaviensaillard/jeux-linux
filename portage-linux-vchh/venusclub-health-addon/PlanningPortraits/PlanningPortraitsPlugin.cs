using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Reflection;
using BepInEx;

[BepInPlugin("arena.venusclub.planningportraits", "Venus Club · Planning Portraits", "1.0.0")]
public sealed class PlanningPortraitsPlugin : BaseUnityPlugin
{
    private const string PluginId = "arena.venusclub.planningportraits";
    private static PlanningPortraitsPlugin _instance;
    private static readonly Dictionary<string, object> SpriteCache = new Dictionary<string, object>(StringComparer.OrdinalIgnoreCase);
    private static readonly HashSet<string> LoggedMappings = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
    private static DateTime _nextRefreshUtc = DateTime.MinValue;

    private void Awake()
    {
        _instance = this;
        try
        {
            Type harmonyType = FindType("HarmonyLib.Harmony");
            Type harmonyMethodType = FindType("HarmonyLib.HarmonyMethod");
            Type planningType = FindType("NewPlanningBehaviors");
            if (harmonyType == null || harmonyMethodType == null || planningType == null)
            {
                Logger.LogError("Hook planning impossible : Harmony ou NewPlanningBehaviors introuvable.");
                return;
            }

            object harmony = Activator.CreateInstance(harmonyType, new object[] { PluginId });
            ConstructorInfo hmCtor = harmonyMethodType.GetConstructors(BindingFlags.Public | BindingFlags.Instance)
                .FirstOrDefault(c =>
                {
                    ParameterInfo[] p = c.GetParameters();
                    return p.Length == 1 && typeof(MethodInfo).IsAssignableFrom(p[0].ParameterType);
                });
            MethodInfo patch = harmonyType.GetMethods(BindingFlags.Public | BindingFlags.Instance)
                .FirstOrDefault(m => m.Name == "Patch" && m.GetParameters().Length == 5);
            if (hmCtor == null || patch == null)
            {
                Logger.LogError("API Harmony Patch introuvable; module planning inactif.");
                return;
            }

            MethodInfo postfix = GetType().GetMethod("AfterPlanningUpdate", BindingFlags.NonPublic | BindingFlags.Static);
            int patched = 0;
            foreach (MethodInfo original in planningType.GetMethods(BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance)
                .Where(m => (m.Name == "FillLists" && m.GetParameters().Length == 0) || (m.Name == "Update" && m.GetParameters().Length == 0)))
            {
                object hm = hmCtor.Invoke(new object[] { postfix });
                patch.Invoke(harmony, new object[] { original, null, hm, null, null });
                patched++;
                Logger.LogInfo("Hook installé sur NewPlanningBehaviors." + original.Name + "().");
            }
            if (patched == 0)
                Logger.LogError("Aucune méthode FillLists/Update compatible trouvée; module planning inactif.");
            else
                Logger.LogInfo("Correcteur autonome des miniatures Travail/Repos actif.");
        }
        catch (Exception e)
        {
            Logger.LogError("Échec initialisation correcteur miniatures : " + e);
        }
    }

    private static void AfterPlanningUpdate(object __instance)
    {
        if (__instance == null || DateTime.UtcNow < _nextRefreshUtc) return;
        _nextRefreshUtc = DateTime.UtcNow.AddMilliseconds(500);
        try { RepairLists(__instance); }
        catch (Exception e)
        {
            if (_instance != null) _instance.Logger.LogWarning("Réparation du planning interrompue : " + e.GetType().Name + ": " + e.Message);
        }
    }

    private static void RepairLists(object planning)
    {
        Type handlerType = FindType("NewPlanningDragHandler");
        if (handlerType == null)
        {
            LogOnce("missing-handler", "NewPlanningDragHandler introuvable dans Assembly-CSharp.", true);
            return;
        }

        foreach (string listMember in new[] { "workListContent", "restListContent" })
        {
            object content = GetMember(planning, listMember);
            object root = GetMember(content, "gameObject") ?? content;
            Array handlers = GetComponentsInChildren(root, handlerType);
            if (handlers == null)
            {
                LogOnce("missing-list:" + listMember, "Contenu de liste inaccessible : " + listMember, true);
                continue;
            }

            int slot = 0;
            foreach (object handler in handlers)
            {
                object handlerGo = GetMember(handler, "gameObject");
                object girl = ResolveGirl(handler, handlerGo);
                string girlName = StringValue(GetMember(girl, "name"));
                string folder = StringValue(GetMember(girl, "folderName"));
                string path = FindPortrait(folder, girlName);
                object sprite = String.IsNullOrEmpty(path) ? null : LoadSprite(path);
                object image = ResolveImage(handler, handlerGo);
                bool applied = SetSprite(image, sprite);
                string card = StringValue(GetMember(handlerGo, "name"));
                string mappingKey = listMember + "|" + slot + "|" + girlName + "|" + folder + "|" + path + "|" + applied;
                if (LoggedMappings.Add(mappingKey) && _instance != null)
                    _instance.Logger.LogInfo("VIGNETTE_MAP list=" + listMember + " slot=" + slot + " card=" + card +
                        " girl=" + girlName + " folder=" + folder + " source=" + (String.IsNullOrEmpty(path) ? "NOT_FOUND" : path) +
                        " assigned=" + applied + ".");
                if (!applied && (String.IsNullOrEmpty(path) || image == null || sprite == null))
                    LogOnce("failed:" + listMember + ":" + slot + ":" + girlName + ":" + folder,
                        "Vignette non appliquée : liste=" + listMember + ", slot=" + slot + ", fille=" + girlName +
                        ", folder=" + folder + ", image=" + (image != null) + ", fichier=" + (path ?? "introuvable") + ".", true);
                slot++;
            }
        }
    }

    private static object ResolveGirl(object handler, object handlerGo)
    {
        object direct = GetMember(handler, "girl") ?? GetMember(handler, "currentGirl");
        if (LooksLikeGirl(direct)) return direct;

        Type planningGirlType = FindType("NewPlanningGirl");
        foreach (object component in Components(handlerGo, true))
        {
            object found = GirlFromComponent(component, planningGirlType);
            if (found != null) return found;
        }

        // Some game builds attach the data component to the card parent instead
        // of the drag-handler child. Inspect each ancestor's own components,
        // never the whole parent subtree (which could mix girls from other cards).
        object transform = GetMember(handlerGo, "transform");
        for (int depth = 0; depth < 4 && transform != null; depth++)
        {
            transform = GetMember(transform, "parent");
            object parentGo = GetMember(transform, "gameObject");
            foreach (object component in ComponentsOnObject(parentGo))
            {
                object found = GirlFromComponent(component, planningGirlType);
                if (found != null) return found;
            }
        }
        return null;
    }

    private static object GirlFromComponent(object component, Type planningGirlType)
    {
        if (component == null) return null;
        if (planningGirlType != null && planningGirlType.IsInstanceOfType(component))
        {
            object girl = GetMember(component, "girl") ?? GetMember(component, "girlClass");
            if (LooksLikeGirl(girl)) return girl;
            if (LooksLikeGirl(component)) return component;
        }
        object candidate = GetMember(component, "girl") ?? GetMember(component, "currentGirl") ?? GetMember(component, "girlClass");
        return LooksLikeGirl(candidate) ? candidate : null;
    }

    private static bool LooksLikeGirl(object value)
    {
        return value != null &&
            (!String.IsNullOrEmpty(StringValue(GetMember(value, "folderName"))) ||
             !String.IsNullOrEmpty(StringValue(GetMember(value, "name"))));
    }

    private static object ResolveImage(object handler, object handlerGo)
    {
        foreach (string member in new[] { "girlImage", "portraitImage", "image", "girlPortrait" })
        {
            object candidate = GetMember(handler, member);
            if (HasSpriteProperty(candidate)) return candidate;
        }
        Type imageType = FindType("UnityEngine.UI.Image");
        if (imageType != null)
        {
            foreach (object component in Components(handlerGo, true))
                if (component != null && imageType.IsInstanceOfType(component)) return component;
        }
        return null;
    }

    private static bool HasSpriteProperty(object image)
    {
        return image != null && image.GetType().GetProperty("sprite", BindingFlags.Public | BindingFlags.Instance) != null;
    }

    private static string FindPortrait(string folder, string girlName)
    {
        string dataPath = StringValue(GetStaticMember(FindType("UnityEngine.Application"), "dataPath"));
        if (String.IsNullOrEmpty(dataPath)) return null;
        string gameRoot = Path.GetFullPath(Path.Combine(dataPath, ".."));
        foreach (string pack in new[] { folder, girlName }.Where(s => !String.IsNullOrWhiteSpace(s)).Distinct(StringComparer.OrdinalIgnoreCase))
        {
            string images = Path.Combine(gameRoot, "Girlpacks", pack, "images");
            foreach (string filename in new[] { "portrait_small.jpg", "portrait_small.png", "portrait_small.jpeg", "portrait.jpg", "portrait.png", "portrait.jpeg" })
            {
                string candidate = ResolveCaseInsensitive(Path.Combine(images, filename));
                if (!String.IsNullOrEmpty(candidate) && File.Exists(candidate)) return candidate;
            }
        }
        return null;
    }

    private static string ResolveCaseInsensitive(string path)
    {
        try
        {
            string full = Path.GetFullPath(path);
            string root = Path.GetPathRoot(full);
            string current = root;
            foreach (string part in full.Substring(root.Length).Split(Path.DirectorySeparatorChar))
            {
                if (String.IsNullOrEmpty(part)) continue;
                if (!Directory.Exists(current)) return null;
                string match = Directory.EnumerateFileSystemEntries(current)
                    .FirstOrDefault(entry => String.Equals(Path.GetFileName(entry), part, StringComparison.OrdinalIgnoreCase));
                if (match == null) return null;
                current = match;
            }
            return File.Exists(current) ? current : null;
        }
        catch { return null; }
    }

    private static object LoadSprite(string path)
    {
        object cached;
        if (SpriteCache.TryGetValue(path, out cached)) return cached;
        try
        {
            Type textureType = FindType("UnityEngine.Texture2D");
            Type imageConversion = FindType("UnityEngine.ImageConversion");
            Type spriteType = FindType("UnityEngine.Sprite");
            Type rectType = FindType("UnityEngine.Rect");
            Type vectorType = FindType("UnityEngine.Vector2");
            if (textureType == null || imageConversion == null || spriteType == null || rectType == null || vectorType == null)
                return null;

            object texture = Activator.CreateInstance(textureType, new object[] { 2, 2 });
            MethodInfo load = imageConversion.GetMethods(BindingFlags.Public | BindingFlags.Static)
                .FirstOrDefault(m => m.Name == "LoadImage" && m.GetParameters().Length >= 2 &&
                    m.GetParameters()[0].ParameterType.IsAssignableFrom(textureType) && m.GetParameters()[1].ParameterType == typeof(byte[]));
            if (load == null) return null;
            ParameterInfo[] loadParameters = load.GetParameters();
            object[] loadArgs = loadParameters.Length == 2 ? new object[] { texture, File.ReadAllBytes(path) } :
                new object[] { texture, File.ReadAllBytes(path), false };
            object loaded = load.Invoke(null, loadArgs);
            if (loaded is bool && !(bool)loaded) return null;

            int width = Convert.ToInt32(GetMember(texture, "width"), CultureInfo.InvariantCulture);
            int height = Convert.ToInt32(GetMember(texture, "height"), CultureInfo.InvariantCulture);
            object rect = Activator.CreateInstance(rectType, new object[] { 0f, 0f, (float)width, (float)height });
            object pivot = Activator.CreateInstance(vectorType, new object[] { 0.5f, 0.5f });
            MethodInfo create = spriteType.GetMethods(BindingFlags.Public | BindingFlags.Static)
                .FirstOrDefault(m => m.Name == "Create" && m.GetParameters().Length == 4 &&
                    m.GetParameters()[0].ParameterType.IsAssignableFrom(textureType) &&
                    m.GetParameters()[1].ParameterType == rectType && m.GetParameters()[2].ParameterType == vectorType &&
                    m.GetParameters()[3].ParameterType == typeof(float));
            if (create == null) return null;
            object sprite = create.Invoke(null, new object[] { texture, rect, pivot, 100f });
            if (sprite != null) SpriteCache[path] = sprite;
            return sprite;
        }
        catch (Exception e)
        {
            LogOnce("sprite:" + path, "Lecture d'image impossible (" + Path.GetFileName(path) + ") : " + e.GetType().Name, true);
            return null;
        }
    }

    private static bool SetSprite(object image, object sprite)
    {
        if (image == null || sprite == null) return false;
        PropertyInfo property = image.GetType().GetProperty("sprite", BindingFlags.Public | BindingFlags.Instance);
        if (property == null || !property.CanWrite || !property.PropertyType.IsInstanceOfType(sprite)) return false;
        object current = property.CanRead ? property.GetValue(image, null) : null;
        if (ReferenceEquals(current, sprite) || (current != null && current.Equals(sprite))) return true;
        property.SetValue(image, sprite, null);
        return true;
    }

    private static Array GetComponentsInChildren(object value, Type componentType)
    {
        if (value == null || componentType == null) return null;
        object go = GetMember(value, "gameObject") ?? value;
        MethodInfo method = go.GetType().GetMethods(BindingFlags.Public | BindingFlags.Instance)
            .FirstOrDefault(m => m.Name == "GetComponentsInChildren" && m.GetParameters().Length == 2 &&
                m.GetParameters()[0].ParameterType == typeof(Type) && m.GetParameters()[1].ParameterType == typeof(bool));
        if (method == null) return null;
        try { return method.Invoke(go, new object[] { componentType, true }) as Array; }
        catch { return null; }
    }

    private static IEnumerable Components(object gameObject, bool children)
    {
        if (gameObject == null) yield break;
        Type componentType = FindType("UnityEngine.Component");
        Array components = children ? GetComponentsInChildren(gameObject, componentType) : ComponentsArray(gameObject, componentType);
        if (components == null) yield break;
        foreach (object component in components) if (component != null) yield return component;
    }

    private static IEnumerable ComponentsOnObject(object gameObject)
    {
        return Components(gameObject, false);
    }

    private static Array ComponentsArray(object gameObject, Type componentType)
    {
        if (gameObject == null || componentType == null) return null;
        MethodInfo method = gameObject.GetType().GetMethods(BindingFlags.Public | BindingFlags.Instance)
            .FirstOrDefault(m => m.Name == "GetComponents" && m.GetParameters().Length == 1 &&
                m.GetParameters()[0].ParameterType == typeof(Type));
        if (method == null) return null;
        try { return method.Invoke(gameObject, new object[] { componentType }) as Array; }
        catch { return null; }
    }

    private static Type FindType(string fullName)
    {
        foreach (Assembly assembly in AppDomain.CurrentDomain.GetAssemblies())
        {
            Type type = assembly.GetType(fullName, false);
            if (type != null) return type;
        }
        return null;
    }

    private static object GetMember(object target, string name)
    {
        if (target == null) return null;
        Type type = target as Type ?? target.GetType();
        bool isStatic = target is Type;
        BindingFlags flags = BindingFlags.Public | BindingFlags.NonPublic | (isStatic ? BindingFlags.Static : BindingFlags.Instance);
        for (Type current = type; current != null; current = current.BaseType)
        {
            FieldInfo field = current.GetField(name, flags | BindingFlags.DeclaredOnly);
            if (field != null)
            {
                try { return field.GetValue(field.IsStatic ? null : target); } catch { return null; }
            }
            PropertyInfo property = current.GetProperty(name, flags | BindingFlags.DeclaredOnly);
            MethodInfo getter = property == null ? null : property.GetGetMethod(true);
            if (getter != null)
            {
                try { return property.GetValue(getter.IsStatic ? null : target, null); } catch { return null; }
            }
        }
        return null;
    }

    private static object GetStaticMember(Type type, string name)
    {
        return type == null ? null : GetMember(type, name);
    }

    private static string StringValue(object value)
    {
        return value == null ? "" : Convert.ToString(value, CultureInfo.InvariantCulture);
    }

    private static void LogOnce(string key, string message, bool warning)
    {
        if (_instance == null || !LoggedMappings.Add("log:" + key)) return;
        if (warning) _instance.Logger.LogWarning(message);
        else _instance.Logger.LogInfo(message);
    }
}
