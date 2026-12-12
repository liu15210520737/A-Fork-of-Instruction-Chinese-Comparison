package local.zhcommandhints;

import java.util.Locale;
import java.util.Map;

public final class CommandLabels {
    private static final Map<String, String> LABELS = Map.ofEntries(
            Map.entry("/pos1", "设置选区第一点"), Map.entry("/pos2", "设置选区第二点"),
            Map.entry("advancement", "管理进度"), Map.entry("almanac", "年鉴"),
            Map.entry("attribute", "管理属性"), Map.entry("axiomconfig", "Axiom 设置"),
            Map.entry("axiomdocs", "Axiom 文档"), Map.entry("axiomenablecheats", "启用 Axiom 作弊"),
            Map.entry("axiomhandshake", "Axiom 握手"), Map.entry("axiomintro", "Axiom 介绍"),
            Map.entry("tp", "传送"), Map.entry("teleport", "传送"), Map.entry("give", "给予物品"),
            Map.entry("gamemode", "切换游戏模式"), Map.entry("gamerule", "游戏规则"),
            Map.entry("effect", "状态效果"), Map.entry("enchant", "附魔"), Map.entry("time", "时间"),
            Map.entry("weather", "天气"), Map.entry("summon", "召唤实体"),
            Map.entry("fill", "填充方块"), Map.entry("setblock", "放置方块"),
            Map.entry("clone", "复制方块区域"), Map.entry("execute", "执行指令"),
            Map.entry("locate", "查找位置"), Map.entry("kill", "清除实体"),
            Map.entry("clear", "清空物品栏"), Map.entry("scoreboard", "计分板"),
            Map.entry("help", "帮助"), Map.entry("say", "广播消息"), Map.entry("title", "屏幕标题"),
            Map.entry("data", "管理数据"), Map.entry("difficulty", "游戏难度"),
            Map.entry("spawnpoint", "设置重生点"), Map.entry("setworldspawn", "设置世界出生点"),
            // Fabric Carpet and Carpet Extra
            Map.entry("carpet", "地毯规则"), Map.entry("player", "控制假人"),
            Map.entry("spawn", "刷怪统计"), Map.entry("log", "地毯记录器"),
            Map.entry("counter", "漏斗计数器"), Map.entry("distance", "测量距离"),
            Map.entry("info", "查看详细信息"), Map.entry("perimeterinfo", "扫描刷怪空间"),
            Map.entry("profile", "性能分析"), Map.entry("mobai", "生物行为调试"),
            Map.entry("draw", "绘制图形"), Map.entry("script", "地毯脚本"),
            Map.entry("tick", "游戏刻控制"), Map.entry("ping", "查看延迟"),
            // Carpet TIS Addition, Carpet Org Addition and Carpet AMS Addition
            Map.entry("raid", "袭击统计"), Map.entry("lifetime", "实体存活时间"),
            Map.entry("refresh", "刷新同步"), Map.entry("manipulate", "操控世界"),
            Map.entry("removeentity", "移除实体"), Map.entry("scounter", "供给计数器"),
            Map.entry("xcounter", "经验计数器"), Map.entry("speedtest", "网络测速"),
            Map.entry("raycast", "射线追踪"), Map.entry("sleep", "暂停服务端线程"),
            Map.entry("playermanager", "假人管理"), Map.entry("playeraction", "假人自动化"),
            Map.entry("here", "显示我的坐标"), Map.entry("where", "查询玩家坐标"),
            // WorldEdit commands used with schematic workflows
            Map.entry("/schem", "管理蓝图"), Map.entry("/schematic", "管理蓝图"),
            Map.entry("/paste", "粘贴剪贴板"), Map.entry("/copy", "复制选区"),
            Map.entry("/cut", "剪切选区"), Map.entry("/rotate", "旋转剪贴板"),
            Map.entry("/flip", "翻转剪贴板"), Map.entry("/wand", "获取选区工具"),
            Map.entry("/hpos1", "瞄准选区第一点"), Map.entry("/hpos2", "瞄准选区第二点"));

    private static final Map<String, Map<String, String>> SUBCOMMANDS = Map.ofEntries(
            Map.entry("carpet", Map.ofEntries(
                    Map.entry("list", "列出地毯规则"), Map.entry("setdefault", "保存规则默认值"),
                    Map.entry("removedefault", "移除规则默认值"), Map.entry("language", "地毯语言"),
                    Map.entry("hoppercounters", "漏斗计数开关"), Map.entry("commandplayer", "假人指令权限"),
                    Map.entry("commandplayermanager", "假人管理权限"), Map.entry("commandplayeraction", "假人动作权限"),
                    Map.entry("accurateblockplacement", "精确放置方块"), Map.entry("creativeflydrag", "创造飞行阻力"),
                    Map.entry("movableblockentities", "活塞推动方块实体"), Map.entry("dispenserplacesblocks", "发射器放置方块"),
                    Map.entry("renewablesand", "可再生沙子"), Map.entry("hoppernoitemcost", "漏斗不消耗物品"))),
            Map.entry("player *", Map.ofEntries(
                    Map.entry("spawn", "生成假人"), Map.entry("kill", "让假人下线"),
                    Map.entry("shadow", "由假人接管"), Map.entry("stop", "停止动作"),
                    Map.entry("attack", "攻击"), Map.entry("use", "右键交互"), Map.entry("jump", "跳跃"),
                    Map.entry("look", "设置视角"), Map.entry("turn", "转向"), Map.entry("move", "移动"),
                    Map.entry("sneak", "潜行"), Map.entry("unsneak", "取消潜行"), Map.entry("sprint", "疾跑"),
                    Map.entry("unsprint", "取消疾跑"), Map.entry("drop", "丢弃物品"), Map.entry("dropstack", "丢弃整组物品"),
                    Map.entry("swaphands", "交换主副手"), Map.entry("hotbar", "切换快捷栏"), Map.entry("mount", "骑乘"),
                    Map.entry("dismount", "离开载具"), Map.entry("inventory", "打开假人物品栏"),
                    Map.entry("enderchest", "打开假人末影箱"), Map.entry("teleport", "传送假人"))),
            Map.entry("player * look", Map.of("at", "看向坐标", "north", "北", "south", "南", "east", "东", "west", "西", "up", "向上", "down", "向下")),
            Map.entry("player * move", Map.of("forward", "前进", "backward", "后退", "left", "向左移动", "right", "向右移动")),
            Map.entry("player * turn", Map.of("left", "左转", "right", "右转", "back", "向后转")),
            Map.entry("playermanager", Map.of("save", "保存假人", "spawn", "召唤已保存的假人", "kill", "让假人下线",
                    "modify", "修改假人配置", "list", "列出假人", "group", "假人分组", "respawn", "恢复假人", "batch", "批量操作")),
            Map.entry("playeraction *", Map.of("craft", "自动合成", "trade", "自动交易", "void_trade", "虚空交易",
                    "fishing", "自动钓鱼", "stonecutting", "自动切石", "rename", "自动重命名", "plant", "自动种植", "stop", "停止自动化")),
            Map.entry("spawn", Map.of("mobcaps", "怪物容量", "mobcapslocal", "局部怪物容量", "tracking", "追踪刷怪")),
            Map.entry("raid", Map.of("list", "列出袭击", "tracking", "追踪袭击")),
            Map.entry("refresh", Map.of("inventory", "刷新物品栏", "chunk", "刷新区块")),
            Map.entry("lifetime", Map.of("tracking", "追踪存活时间", "filter", "设置实体筛选器", "recorder", "数据记录器")),
            Map.entry("/schem", Map.of("load", "加载蓝图", "save", "保存蓝图", "list", "列出蓝图", "formats", "蓝图格式")));
    private static final Map<String, String> ACTION_MODES = Map.of(
            "once", "执行一次", "continuous", "持续执行", "interval", "间隔执行");

    private static final class Custom {
        static final CustomLabels INSTANCE = new CustomLabels(net.fabricmc.loader.api.FabricLoader.getInstance()
                .getConfigDir().resolve("zhcommandhints-custom.tsv"));
    }

    static CustomLabels custom() { return Custom.INSTANCE; }

    private CommandLabels() {}

    public static String display(String original, int start, String input) {
        return format(original, translation(original, start, input), HintSettings.order());
    }

    public static String translation(String original, int start, String input) {
        if (!input.startsWith("/") || start < 1 || start > input.length()) return null;
        String customLabel = custom().lookup(original, start, input);
        if (customLabel != null) return customLabel;
        String key = original.toLowerCase(Locale.ROOT);
        String label;
        if (start == 1) {
            String root = commandKey(key);
            label = LABELS.get(root);
            if (label == null) label = ProfileLabels.get("@", root);
        } else {
            label = subcommandLabel(key, input.substring(1, start));
        }
        return label != null || start == 1 ? label : ArgumentLabels.translate(original, input, start);
    }

    static String format(String original, String label, HintSettings.Order order) {
        if (label == null) return original;
        switch (order) {
            case CHINESE_FIRST: return label + ":" + original;
            case CHINESE_ONLY: return label;
            case ENGLISH_ONLY: return original;
            default: return original + ":" + label;
        }
    }

    private static String subcommandLabel(String key, String prefix) {
        if (prefix.isEmpty() || !Character.isWhitespace(prefix.charAt(prefix.length() - 1))) return null;
        String[] words = prefix.strip().toLowerCase(Locale.ROOT).split("\\s+");
        words[0] = commandKey(words[0]);
        words[0] = switch (words[0]) {
            case "/schematic", "schem", "schematic" -> "/schem";
            case "brush", "br", "/br" -> "/brush";
            case "snap" -> "snapshot";
            case "pickaxe", "sp" -> "superpickaxe";
            case "sparkc" -> "spark";
            case "we" -> "worldedit";
            default -> words[0];
        };
        if (words.length > 1 && (words[0].equals("player") || words[0].equals("playeraction"))) words[1] = "*";
        if (words.length == 3 && words[0].equals("player")
                && (words[2].equals("attack") || words[2].equals("use") || words[2].equals("jump"))) {
            String mode = ACTION_MODES.get(key);
            if (mode != null) return mode;
        }
        String path = String.join(" ", words);
        Map<String, String> labels = SUBCOMMANDS.get(path);
        String label = labels == null ? null : labels.get(key);
        if (label != null) return label;
        label = ProfileLabels.get(String.join("/", words), key);
        if (label != null) return label;
        // ClientCommands places a few literals after dynamic arguments. Only fall back
        // for those known branches so arbitrary argument values are never wildcards.
        if (words.length == 3 && words[0].equals("ccreativetab") && words[1].equals("modify")) {
            label = ProfileLabels.get("ccreativetab/modify", key);
            if (label != null) return label;
        }
        if (words.length == 3 && words[0].equals("ckit") && words[1].equals("load")) {
            label = ProfileLabels.get("ckit/load", key);
            if (label != null) return label;
        }
        if (words[0].equals("cparticle")) {
            label = ProfileLabels.get("cparticle", key);
            if (label != null) return label;
        }
        if (words.length == 7 && words[0].equals("cchorus") && words[1].equals("setgoal")
                && words[3].equals("block")) {
            label = ProfileLabels.get("cchorus/" + words[2] + "/block", key);
            if (label != null) return label;
        }
        // Piston accepts flags after positional arguments, and brush paint/apply
        // put their literal type after region, radius and density arguments.
        if (words.length >= 3 && words[0].equals("/schem") && words[1].equals("save")) {
            label = ProfileLabels.get("/schem/save", key);
            if (label != null) return label;
        }
        if (words.length >= 3 && words[0].equals("/brush")
                && (words[1].equals("paint") || words[1].equals("apply"))) {
            label = ProfileLabels.get("/brush/" + words[1], key);
            if (label != null) return label;
        }
        if (path.equals("carpet") || path.equals("carpet setdefault") || path.equals("carpet removedefault")) {
            return ProfileLabels.carpetRule(key);
        }
        if (words.length == 2 && words[0].equals("track")) return ProfileLabels.get("track/entity", key);
        if (words.length == 8 && words[0].equals("fill")) return ProfileLabels.get("fill/mode", key);
        if (words.length >= 7 && words[0].equals("player") && words[2].equals("spawn") && words[3].equals("at")) {
            if (words.length == 7) return ProfileLabels.get("player/*/spawn/at/position", key);
            if (words.length == 10 && words[7].equals("facing")) {
                return ProfileLabels.get("player/*/spawn/at/position/facing/rotation", key);
            }
        }
        return null;
    }

    private static String commandKey(String key) {
        if (key.startsWith("minecraft:")) return key.substring("minecraft:".length());
        return key.startsWith("worldedit:") ? key.substring("worldedit:".length()) : key;
    }
}
