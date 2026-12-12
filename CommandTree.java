package local.zhcommandhints;

import java.util.*;
import java.util.function.Predicate;

final class CommandTree {
    private static final Set<String> VANILLA = words("advancement attribute ban ban-ip banlist bossbar clear clone damage data datapack debug defaultgamemode deop dialog difficulty effect enchant execute experience fetchprofile fill fillbiome forceload function gamemode gamerule give help item jfr kick kill list locate loot me msg op pardon pardon-ip particle perf place playsound publish random recipe reload return ride rotate save-all save-off save-on say schedule scoreboard seed setblock setidletimeout setworldspawn spawnpoint spectate spreadplayers stop stopsound summon tag team teammsg teleport tell tellraw test tick time title tm tp transfer trigger version w waypoint weather whitelist worldborder xp");
    private static final Map<String, Set<String>> MOD_COMMANDS = Map.ofEntries(
            Map.entry("Carpet", words("carpet player spawn log counter distance info perimeterinfo profile mobai track draw script testcarpet")),
            Map.entry("Carpet TIS Addition", words("raid lifetime refresh manipulate scounter xcounter speedtest raycast sleep removeentity")),
            Map.entry("Carpet Org Addition", words("playermanager playeraction")),
            Map.entry("Carpet AMS Addition", words("here where amsp pings leader playerpose playerchunkloading goto")),
            Map.entry("Axiom", words("axiomconfig axiomdocs axiomenablecheats axiomhandshake axiomintro axiomtogglecapability whynoaxiom")),
            Map.entry("JourneyMap", words("jm jmc")), Map.entry("Jade", words("jade jadec")),
            Map.entry("Syncmatica", words("syncmatica")), Map.entry("Chunky", words("chunky")),
            Map.entry("spark", words("spark sparkc")), Map.entry("FTB Essentials", words("back home sethome delhome homes rtp tpa tpaccept tpdeny warp warps setwarp delwarp")),
            Map.entry("ClientCommands", words("calias careastats cauditmixins cbook cbuildinfo ccalc ccalcstack ccallback cchess cdebug cenchant cfunction cgamemode cgive cchorus cconnectfour cparticle cplaysound ccrackrng ccreativetab cstopsound ctp ctellraw ctime ctitle cfindbiome cfindblock cfind cfinditem cfish cfov cfps cgamma cgetdata cghostblock cglow chotbar ckit clisten clook cmap cminesweeper cmote cnote cpermissionlevel cping cplayerinfo cplugins cpos cposteffect cpredictbrushables cpredictloot crelog crender creply cr cshrug csignsearch csnake csnap cstartup ctask ctictactoe ctooltip ctranslate cusagetree cuuid cvar cweather cwe cwiki cwindowsize cwaypoint chat")),
            Map.entry("WorldEdit", words("worldedit we schematic schem /schematic /schem snapshot snap superpickaxe pickaxe sp brush br /brush /br tool biomelist biomels biomeinfo /setbiome /replacebiome chunkinfo listchunks delchunks /copy /cut /paste /rotate /flip /mirror clearclipboard /revolve /limit /timeout /fast /perf /reorder /drawsel /world /watchdog gmask /gmask toggleplace /toggleplace placement /placement searchitem /searchitem /l /search /registry /hcyl /cyl /cone /hsphere /sphere forestgen pumpkins /feature /structure /hpyramid /pyramid /generate /gen /g /generatebiome /genbiome /gb undo /undo redo /redo clearhistory /clearhistory unstuck ! ascend asc descend desc ceil thru jumpto j up /set /line /curve /replace /re /rep /overlay /center /middle /naturalize /walls /faces /outline /smooth /snowsmooth /move /stack /regen /deform /hollow /forest /flora /update cs .s /pos /pos1 /pos2 /hpos1 /hpos2 /chunk /wand toggleeditwand /contract /shift /outset /inset /trim /size /count /distr /sel ; /desel /deselect restore /restore none selwand /selwand navwand /navwand info tree repl cycler floodfill flood deltree farwand lrbuild /lrbuild / , mask material /material range size tracemask /fill /fillr /drain fixlava /fixlava fixwater /fixwater removeabove /removeabove removebelow /removebelow removenear /removenear replacenear /replacenear snow /snow thaw /thaw green /green extinguish /ex /ext /extinguish ex ext butcher remove rem rement /calculate /calc /eval /evaluate /solve /help")));
    private static final Map<String, String> NAMESPACES = Map.ofEntries(
            Map.entry("carpet", "Carpet"), Map.entry("carpet-tis-addition", "Carpet TIS Addition"),
            Map.entry("carpettisaddition", "Carpet TIS Addition"), Map.entry("axiom", "Axiom"),
            Map.entry("journeymap", "JourneyMap"), Map.entry("jade", "Jade"),
            Map.entry("syncmatica", "Syncmatica"), Map.entry("chunky", "Chunky"), Map.entry("spark", "spark"),
            Map.entry("ftbessentials", "FTB Essentials"), Map.entry("worldedit", "WorldEdit"),
            Map.entry("clientcommands", "ClientCommands"));
    private static final Group VANILLA_GROUP = new Group(0, "原版");
    private static final Group UNKNOWN_GROUP = new Group(2, "来源未识别");
    private static final Comparator<Group> GROUP_ORDER = Comparator.comparingInt(Group::rank)
            .thenComparing(Group::label, String.CASE_INSENSITIVE_ORDER).thenComparing(Group::label);

    record Group(int rank, String label) {}
    record Row(String id, String text, String path, int depth, boolean group, boolean branch,
               boolean expanded, int descendants) {}
    record View(List<Row> rows, int total, int matches) {}

    private static Set<String> words(String words) { return Set.of(words.split(" ")); }

    static Group source(String path) {
        String root = path.split(" ", 2)[0].toLowerCase(Locale.ROOT);
        int colon = root.indexOf(':');
        if (colon > 0) {
            String namespace = root.substring(0, colon);
            if (namespace.equals("minecraft")) return VANILLA_GROUP;
            return new Group(1, NAMESPACES.getOrDefault(namespace, namespace));
        }
        if (VANILLA.contains(root)) return VANILLA_GROUP;
        for (var entry : MOD_COMMANDS.entrySet()) {
            if (entry.getValue().contains(root)) return new Group(1, entry.getKey());
        }
        return UNKNOWN_GROUP;
    }

    static View view(Set<String> paths, Predicate<String> accepts, boolean filtering, Set<String> toggled) {
        Map<Group, Node> groups = new TreeMap<>(GROUP_ORDER);
        int matches = 0;
        for (String path : paths) {
            if (!accepts.test(path)) continue;
            matches++;
            Group group = source(path);
            Node parent = groups.computeIfAbsent(group, g -> new Node("g:" + g.rank + ":" + g.label, g.label));
            parent.entries++;
            String prefix = "";
            for (String part : path.split(" ")) {
                prefix = prefix.isEmpty() ? part : prefix + " " + part;
                String id = "p:" + prefix;
                parent = parent.children.computeIfAbsent(part, token -> new Node(id, token));
                parent.entries++;
            }
            parent.path = path;
        }
        List<Row> rows = new ArrayList<>();
        groups.values().forEach(group -> group.flatten(rows, 0, filtering, toggled));
        return new View(List.copyOf(rows), paths.size(), matches);
    }

    private static final class Node {
        final String id;
        final String text;
        final Map<String, Node> children = new TreeMap<>();
        String path;
        int entries;

        Node(String id, String text) { this.id = id; this.text = text; }

        void flatten(List<Row> rows, int depth, boolean filtering, Set<String> toggled) {
            boolean group = depth == 0;
            boolean branch = !children.isEmpty();
            boolean expanded = branch && (filtering || (group != toggled.contains(id)));
            rows.add(new Row(id, depth == 1 ? "/" + text : text, path, depth, group, branch,
                    expanded, entries - (path == null ? 0 : 1)));
            if (expanded) children.values().forEach(child -> child.flatten(rows, depth + 1, filtering, toggled));
        }
    }
}
