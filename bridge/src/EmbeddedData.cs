// Данные игры (названия навыков, NPC, карт) зашиты внутрь AionDpsBridge.dll —
// рядом с программой не нужна папка data. Если папка всё же есть, берётся она.
using System.Reflection;

namespace AionDps.Bridge;

public static class EmbeddedData
{
    static readonly Assembly Asm = typeof(EmbeddedData).Assembly;

    static string Key(string path) =>
        Path.GetRelativePath(AppContext.BaseDirectory, path).Replace('\\', '/');

    // MSBuild on Windows may retain backslashes inside RecursiveDir.
    static string ManifestKey(string path)
    {
        var key = Key(path);
        if (Asm.GetManifestResourceInfo(key) is not null) return key;
        var windowsKey = key.StartsWith("data/", StringComparison.Ordinal)
            ? "data/" + key[5..].Replace('/', '\\') : key;
        return Asm.GetManifestResourceInfo(windowsKey) is not null ? windowsKey : key;
    }

    public static bool Exists(string path) =>
        File.Exists(path) || Asm.GetManifestResourceInfo(ManifestKey(path)) != null;

    public static string ReadAllText(string path)
    {
        if (File.Exists(path)) return File.ReadAllText(path);
        using var s = Asm.GetManifestResourceStream(ManifestKey(path)) ?? throw new FileNotFoundException(path);
        using var r = new StreamReader(s);
        return r.ReadToEnd();
    }
}
