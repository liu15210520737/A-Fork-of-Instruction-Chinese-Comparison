"""Build the release JAR for a Minecraft version range."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import shutil
from uuid import uuid4
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parent
VERSION = '1.9.1'


def adapt_list_input(text, kind):
    drop = 'EVENT_INPUT' if kind == 'legacy' else 'LEGACY_INPUT'
    result = re.sub(rf'    // {drop}\n.*?    // {drop}_END\n', '', text, flags=re.S)
    row_type = 'LegacyRows' if kind == 'legacy' else 'EventRows'
    result = re.sub(r'        // INPUT_FACTORY\n.*?        // INPUT_FACTORY_END\n',
                    f'        return new {row_type}();\n', result, flags=re.S)
    if kind == 'legacy':
        result = re.sub(r'^import net\.minecraft\.class_1190[89];\n', '', result, flags=re.M)
    return result
VARIANTS = {
    'legacy': ('1.21-1.21.5', '>=1.21 <=1.21.5', '0.16.10'),
    'modern': ('1.21.6-1.21.11', '>=1.21.6 <=1.21.11', '0.17.3'),
    'named': ('26.1-26.1.2', ['=26.1', '=26.1.1', '=26.1.2'], '0.19.5'),
    'named-gui': ('26.2-26.3', ['=26.2', '=26.3'], '0.19.5'),
    'named-26-4': ('26.4', '=26.4', '0.20.1'),
}

NAMED_SYMBOLS = {
    'class_2561': 'Component', 'class_2583': 'Style', 'class_5250': 'MutableComponent',
    'class_332': 'GuiGraphicsExtractor', 'class_327': 'Font', 'class_342': 'EditBox',
    'class_4185': 'Button', 'class_4241': 'OnPress', 'class_437': 'Screen',
    'class_339': 'AbstractWidget', 'class_6382': 'NarrationElementOutput',
    'class_1074': 'I18n', 'method_4662': 'get', 'method_4663': 'exists',
    'class_11908': 'KeyEvent', 'class_11909': 'MouseButtonEvent',
    'method_48579': 'extractWidgetRenderState', 'method_47399': 'updateWidgetNarration',
    'method_37021': 'defaultButtonNarrationText', 'method_25348': 'onClick',
    'method_25404': 'keyPressed', 'method_25370': 'isFocused',
    'comp_4799': 'y', 'method_74234': 'isUp', 'method_74235': 'isDown',
    'method_74229': 'isSelection', 'method_25294': 'fill',
    'method_74232': 'isLeft', 'method_74233': 'isRight',
    'method_43470': 'literal', 'method_10852': 'append', 'method_10862': 'setStyle',
    'field_24360': 'EMPTY', 'method_36139': 'withColor', 'method_10982': 'withItalic',
    'method_25426': 'init', 'method_25394': 'extractRenderState', 'method_25419': 'onClose',
    'method_46430': 'builder', 'method_46434': 'bounds', 'method_46431': 'build',
    'method_37063': 'addRenderableWidget', 'method_25355': 'setMessage',
    'method_25300': 'centeredText', 'method_27534': 'centeredText', 'method_27535': 'text',
    'field_22787': 'minecraft', 'field_22789': 'this.width', 'field_22790': 'this.height',
    'field_22793': 'font', 'method_1507': 'setScreen', 'method_27523': 'plainSubstrByWidth',
    'method_1852': 'setValue', 'method_1863': 'setResponder', 'method_1880': 'setMaxLength',
    'method_1562': 'getConnection', 'method_2886': 'getCommands', 'method_25401': 'mouseScrolled',
    'field_22763': 'active', 'field_22764': 'visible',
    'field_21610': 'currentParse', 'field_2768': 'originalContents', 'field_21615': 'this$0',
    'field_21611': 'pendingSuggestions', 'field_21598': 'screen', 'field_21599': 'input',
    'field_21600': 'font', 'field_21604': 'suggestionLineLimit', 'field_21605': 'anchorToBottom',
    'method_1882': 'getValue', 'method_1859': 'getInnerWidth', 'method_1727': 'width', 'comp_4798': 'x',
    'method_23920': 'showSuggestions', 'method_2373': 'extractRenderState', 'method_25303': 'text',
    'class_4717$class_464': 'net.minecraft.client.gui.components.CommandSuggestions$SuggestionsList',
    'class_4717': 'net.minecraft.client.gui.components.CommandSuggestions',
}
NAMED_CLASSES = {
    'class_1074': 'net.minecraft.client.resources.language.I18n',
    'class_2561': 'net.minecraft.network.chat.Component',
    'class_2583': 'net.minecraft.network.chat.Style',
    'class_5250': 'net.minecraft.network.chat.MutableComponent',
    'class_332': 'net.minecraft.client.gui.GuiGraphicsExtractor',
    'class_327': 'net.minecraft.client.gui.Font',
    'class_342': 'net.minecraft.client.gui.components.EditBox',
    'class_4185': 'net.minecraft.client.gui.components.Button',
    'class_437': 'net.minecraft.client.gui.screens.Screen',
    'class_339': 'net.minecraft.client.gui.components.AbstractWidget',
    'class_6382': 'net.minecraft.client.gui.narration.NarrationElementOutput',
    'class_11908': 'net.minecraft.client.input.KeyEvent',
    'class_11909': 'net.minecraft.client.input.MouseButtonEvent',
}


def adapt_named(source, text):
    if source == 'ChatUsageMixin.java':
        text = text.replace('method_23929(Lnet/minecraft/class_124;)Z',
            'fillNodeUsage(Lcom/mojang/brigadier/context/SuggestionContext;Lnet/minecraft/network/chat/Style;)Ljava/util/List;')
        text = text.replace('    // Both calls read the same usage string: once to draw it and once to measure it.\n', '')
        text = text.replace('require = 2, allow = 2', 'require = 1, allow = 1')
    text = text.replace('import net.minecraft.class_4717;',
                        'import net.minecraft.client.gui.components.CommandSuggestions;')
    text = text.replace('private class_4717 field_21615;', 'private CommandSuggestions field_21615;')
    text = text.replace('net.minecraft.class_4717', 'class_4717')
    text = text.replace('field_21598.field_22789', 'screen.width').replace('field_21598.field_22790', 'screen.height')
    for old, named in NAMED_CLASSES.items():
        text = text.replace(f'import net.minecraft.{old};', f'import {named};')
        text = text.replace(f'net/minecraft/{old};', f'{named.replace(".", "/")};')
    pattern = r'\b(' + '|'.join(re.escape(key) for key in sorted(NAMED_SYMBOLS, key=len, reverse=True)) + r')\b'
    return re.sub(pattern, lambda match: NAMED_SYMBOLS[match[0]], text)


def adapt_26_4(source, text):
    """Adapt the 26.4 extraction-only GUI and command parser APIs."""
    if source == 'CommandListMixin.java':
        text = text.replace('private ParseResults<?> field_21610;',
                            'private net.minecraft.commands.SuggestionBox.Result field_21610;')
        text = text.replace('field_21610.getReader()', 'field_21610.parseResults().getReader()')
        text = text.replace('method_2373(Lnet/minecraft/class_332;II)V',
                            'extractRenderState(Lnet/minecraft/client/gui/GuiGraphicsExtractor;)V')
    if source == 'CustomLabelsScreen.java':
        text = text.replace('connection.method_2886().getRoot()',
                            'connection.commandSuggestions().parse("", connection.getSuggestionsProvider())\n'
                            '                .parseResults().getContext().getRootNode()')
        text = text.replace('method_48579(class_332 graphics, int mouseX, int mouseY, float delta)',
                            'method_48579(class_332 graphics)')
        text = text.replace('            int hovered = mouseX >= leftX',
                            '            int mouseX = graphics.mouseX();\n'
                            '            int mouseY = graphics.mouseY();\n'
                            '            int hovered = mouseX >= leftX')
        for widget in ('command', 'chinese', 'saveButton', 'deleteButton'):
            text = text.replace(f'{widget}.field_22764 = editing;', f'{widget}.setVisible(editing);')
    if source in ('CustomLabelsScreen.java', 'MenuIntegration.java'):
        text = re.sub(r'(method_25394\(class_332 (?:graphics|context)), int mouseX, int mouseY, float delta\)',
                      r'\1)', text)
        text = re.sub(r'(super\.method_25394\((?:graphics|context)), mouseX, mouseY, delta\)',
                      r'\1)', text)
    return text


def build(variant, classpath, javac):
    label, versions, loader = VARIANTS[variant]
    named = variant.startswith('named')
    java_version = '25' if named else '21'
    output = ROOT / 'dist' / f'zh-command-hints-{VERSION}-mc{label}.jar'
    output.parent.mkdir(exist_ok=True)
    staging = ROOT / '.build'
    staging.mkdir(exist_ok=True)
    work = staging / f'compile-{variant}-{uuid4().hex}'
    work.mkdir()
    try:
        classes = work / 'classes'
        sources = []
        for source in sorted(ROOT.glob('*.java')):
            original = source.read_text(encoding='utf-8')
            adapted = original
            if variant == 'legacy' and source.name == 'CommandListMixin.java':
                adapted = original.replace('Ljava/lang/String;III)V', 'Ljava/lang/String;III)I')
                adapted = adapted.replace('private void zhcommandhints$draw', 'private int zhcommandhints$draw')
                adapted = adapted.replace('        context.method_27535', '        return context.method_27535')
                adapted = adapted.replace('x, y, original);\n            return;', 'x, y, original);\n            return x;')
            if source.name == 'CustomLabelsScreen.java' and (named or variant == 'legacy'):
                adapted = adapt_list_input(adapted, 'legacy' if variant == 'legacy' else 'named')
            if variant == 'named-26-4':
                adapted = adapt_26_4(source.name, adapted)
            if named:
                adapted = adapt_named(source.name, adapted)
            if variant in ('named-gui', 'named-26-4'):
                adapted = adapted.replace('minecraft.setScreen(', 'minecraft.gui.setScreen(')
            if adapted != original:
                temporary_source = work / source.name
                temporary_source.write_text(adapted, encoding='utf-8')
                source = temporary_source
            sources.append(str(source))
        subprocess.run([javac, '--release', java_version, '-encoding', 'UTF-8', '-proc:none',
                        '-cp', classpath, '-d', str(classes), *sources], check=True)
        metadata = json.loads((ROOT / 'fabric.mod.json').read_text(encoding='utf-8'))
        metadata['version'] = VERSION
        metadata['depends'].update(minecraft=versions, fabricloader=f'>={loader}', java=f'>={java_version}')
        with ZipFile(output, 'w', ZIP_DEFLATED) as package:
            package.writestr('fabric.mod.json', json.dumps(metadata, ensure_ascii=False, indent=2))
            for resource in [ROOT / 'zhcommandhints.mixins.json', ROOT / 'zhcommandhints-profile.properties',
                             *(ROOT / 'assets').rglob('*')]:
                if resource.is_file():
                    package.write(resource, resource.relative_to(ROOT).as_posix())
            for compiled in sorted(classes.rglob('*.class')):
                package.write(compiled, compiled.relative_to(classes).as_posix())
    finally:
        shutil.rmtree(work)
    print(output)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('variant', choices=VARIANTS)
    parser.add_argument('--classpath', required=True, help='Minecraft, Mod Menu, Fabric Loader, Mixin and game libraries')
    parser.add_argument('--javac', default='javac')
    args = parser.parse_args()
    build(args.variant, args.classpath, args.javac)
