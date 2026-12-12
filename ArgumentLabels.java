package local.zhcommandhints;

import java.util.regex.Pattern;
import net.minecraft.class_1074;

final class ArgumentLabels {
    private static final Pattern RESOURCE = Pattern.compile("([a-z0-9_.-]+):([a-z0-9_./-]+)");

    private ArgumentLabels() {}

    private static final Pattern SELECTOR_OPTION = Pattern.compile("(?:^|\\s)@[aenprs]\\[(?:[^\\]]*,)?\\s*$");

    static String translate(String value, String input, int start) {
        if (value.endsWith("=") && SELECTOR_OPTION.matcher(input.substring(1, start)).find()) {
            return switch (value) {
                case "advancements=" -> "进度条件";
                case "distance=" -> "距离范围";
                case "dx=" -> "X 方向范围";
                case "dy=" -> "Y 方向范围";
                case "dz=" -> "Z 方向范围";
                case "gamemode=" -> "游戏模式";
                case "level=" -> "经验等级";
                case "limit=" -> "结果数量上限";
                case "name=" -> "实体名称";
                case "nbt=" -> "NBT 数据条件";
                case "predicate=" -> "谓词条件";
                case "scores=" -> "计分板分数";
                case "sort=" -> "排序方式";
                case "tag=" -> "实体标签";
                case "team=" -> "队伍";
                case "type=" -> "实体类型";
                case "x=" -> "起点 X 坐标";
                case "y=" -> "起点 Y 坐标";
                case "z=" -> "起点 Z 坐标";
                case "x_rotation=" -> "俯仰角范围";
                case "y_rotation=" -> "水平旋转角范围";
                default -> null;
            };
        }
        String selector = switch (value) {
            case "@a" -> "所有玩家";
            case "@e" -> "所有实体";
            case "@n" -> "距离最近的实体";
            case "@p" -> "距离最近的玩家";
            case "@r" -> "随机玩家";
            case "@s" -> "命令执行者";
            default -> null;
        };
        if (selector != null) return selector;

        String prefix = input.substring(1, start);
        String[] words = prefix.stripLeading().split("\\s+", 2);
        String command = words[0].replaceFirst("^(?:minecraft|worldedit):", "");
        String unsigned = value.startsWith("!") ? value.substring(1) : value;
        String mode = switch (unsigned) {
            case "survival" -> "生存模式";
            case "creative" -> "创造模式";
            case "adventure" -> "冒险模式";
            case "spectator" -> "旁观模式";
            default -> null;
        };
        if (mode != null && (command.equals("gamemode") || command.equals("defaultgamemode")
                || command.equals("cgamemode")
                || prefix.matches("(?s).*@[aenprs]\\[[^\\]]*\\bgamemode=\\s*!?$"))) {
            return value.startsWith("!") ? "排除" + mode : mode;
        }
        if (prefix.matches("(?s).*@[aenprs]\\[[^\\]]*\\bsort=\\s*$")) {
            return switch (value) {
                case "nearest" -> "由近到远";
                case "furthest" -> "由远到近";
                case "random" -> "随机排序";
                case "arbitrary" -> "任意顺序";
                default -> null;
            };
        }

        String literal = switch (command + " " + value) {
            case "weather clear" -> "晴天";
            case "weather rain" -> "下雨";
            case "weather thunder" -> "雷暴";
            case "time day" -> "白天";
            case "time noon" -> "正午";
            case "time night" -> "夜晚";
            case "time midnight" -> "午夜";
            case "difficulty peaceful" -> "和平难度";
            case "difficulty easy" -> "简单难度";
            case "difficulty normal" -> "普通难度";
            case "difficulty hard" -> "困难难度";
            case "fill replace", "setblock replace", "clone replace" -> "替换";
            case "fill destroy", "setblock destroy" -> "破坏原方块";
            case "fill keep", "setblock keep" -> "保留原方块";
            case "fill hollow" -> "中空填充";
            case "fill outline" -> "仅填充外壳";
            default -> null;
        };
        if (literal != null) return literal;

        var match = RESOURCE.matcher(unsigned);
        if (!match.matches()) return null;
        String suffix = match.group(1) + "." + match.group(2).replace('/', '.');
        String category = switch (command) {
            case "summon" -> "entity";
            case "effect" -> "effect";
            case "enchant" -> "enchantment";
            case "attribute" -> "attribute";
            case "particle", "cparticle" -> "particle";
            case "playsound", "stopsound", "cplaysound", "cstopsound" -> "subtitles";
            case "cfindbiome", "/setbiome", "/replacebiome" -> "biome";
            case "cenchant" -> "enchantment";
            case "remove", "rem", "rement" -> "entity";
            default -> {
                if (prefix.matches("(?s).*@[aenprs]\\[[^\\]]*\\btype=\\s*!?$")) yield "entity";
                if (prefix.matches("(?s)^(?:brush|br|/brush|/br) biome\\s+$")) yield "biome";
                yield null;
            }
        };
        if (category != null) {
            String name = localized(category + "." + suffix);
            return name != null && value.startsWith("!") ? "排除" + name : name;
        }
        String itemName = localized("item." + suffix);
        return itemName != null ? itemName : localized("block." + suffix);
    }

    private static String localized(String key) {
        String value = class_1074.method_4662(key);
        return value.equals(key) ? null : value;
    }
}
