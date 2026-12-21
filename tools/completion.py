"""Doplnovani prikazu a voleb ze stejne definice jako napoveda argparse."""

import argparse

SHELLS = ("fish", "zsh", "bash")


def options(parser):
    return [flag for action in parser._actions for flag in action.option_strings if flag.startswith("--")]


def branches(commands):
    for name, child in commands.items():
        yield name, child
        for action in child._actions:
            if isinstance(action, argparse._SubParsersAction):
                for sub, parser in action.choices.items():
                    yield name + ":" + sub, parser


def fish(parser, commands):
    names = " ".join(commands)
    root = f"complete -c berne -n 'not __fish_seen_subcommand_from {names}'"
    lines = [f"{root} -f -a '{names}'"]
    lines.extend(f"{root} -l {flag[2:]}" for flag in options(parser))
    nested = [name.split(":")[0] for name, _ in branches(commands) if ":" in name]
    for name, child in branches(commands):
        path = name.split(":")
        condition = " && ".join(f"__fish_seen_subcommand_from {part}" for part in path)
        if len(path) == 1 and path[0] not in nested and nested:
            condition += " && not __fish_seen_subcommand_from " + " ".join(dict.fromkeys(nested))
        prefix = f"complete -c berne -n '{condition}'"
        for action in child._actions:
            if action.choices and not action.option_strings:
                lines.append(f"{prefix} -f -a '{' '.join(action.choices)}'")
            for flag in action.option_strings:
                if flag.startswith("--"):
                    suffix = " -r" if action.nargs != 0 else ""
                    if action.choices:
                        suffix = f" -x -a '{' '.join(action.choices)}'"
                    lines.append(f"{prefix} -l {flag[2:]}{suffix}")
    lines.append("complete -c cz-tax -w berne")
    return "\n".join(lines)


def script(shell, parser, commands):
    if shell == "fish":
        return fish(parser, commands)
    names = " ".join(commands)
    # Vlastni doplnovani nabizi jen pevne retezce z parseru, soubory doplni shell.
    cases = []
    nested = []
    for name, child in branches(commands):
        if ":" in name:
            nested.append(f'      {name}) command_name={name}; break ;;')
        cases.append(f'    {name}) candidates="{" ".join(options(child))}"')
        for action in child._actions:
            if not action.choices:
                continue
            choices = " ".join(action.choices)
            if action.option_strings:
                for flag in action.option_strings:
                    cases.append(f'      if [[ $previous == {flag} ]]; then candidates="{choices}"; fi')
            else:
                cases.append(f'      candidates="$candidates {choices}"')
        cases.append("      ;;")
    start = ('  local current="${COMP_WORDS[COMP_CWORD]}" previous="${COMP_WORDS[COMP_CWORD-1]}"\n'
             '  local -a words=("${COMP_WORDS[@]}")' if shell == "bash" else
             '  local current=$words[CURRENT] previous=$words[CURRENT-1]')
    end = ('''  COMPREPLY=( $(compgen -W "$candidates" -- "$current") )
}
complete -o default -F _berne berne ./berne cz-tax ./cz-tax''' if shell == "bash" else
           '''  compadd -- ${=candidates} || _files
}
compdef _berne berne ./berne cz-tax ./cz-tax''')
    return "\n".join([
        "_berne() {", start, "  local arg command_name=''",
        f'  local candidates="{names} {" ".join(options(parser))}"',
        '  for arg in "${words[@]}"; do',
        '    case "$command_name:$arg" in', *nested,
        f'      :{names.replace(" ", "|:")}) command_name=$arg ;;',
        '    esac',
        '  done', '  case "$command_name" in', *cases, '  esac', end])
