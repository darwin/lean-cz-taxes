"""Doplnovani prikazu a voleb ze stejne definice jako napoveda argparse."""

SHELLS = ("fish", "zsh", "bash")


def options(parser):
    return [flag for action in parser._actions for flag in action.option_strings if flag.startswith("--")]


def fish(parser, commands):
    names = " ".join(commands)
    root = f"complete -c cz-tax -n 'not __fish_seen_subcommand_from {names}'"
    lines = [f"{root} -f -a '{names}'"]
    lines.extend(f"{root} -l {flag[2:]}" for flag in options(parser))
    for name, child in commands.items():
        prefix = f"complete -c cz-tax -n '__fish_seen_subcommand_from {name}'"
        for action in child._actions:
            if action.choices and not action.option_strings:
                lines.append(f"{prefix} -f -a '{' '.join(action.choices)}'")
            for flag in action.option_strings:
                if flag.startswith("--"):
                    suffix = " -r" if action.nargs != 0 else ""
                    if action.choices:
                        suffix = f" -x -a '{' '.join(action.choices)}'"
                    lines.append(f"{prefix} -l {flag[2:]}{suffix}")
    return "\n".join(lines)


def script(shell, parser, commands):
    if shell == "fish":
        return fish(parser, commands)
    names = " ".join(commands)
    # Vlastni doplnovani nabizi jen pevne retezce z parseru, soubory doplni shell.
    cases = []
    for name, child in commands.items():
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
complete -o default -F _cz_tax cz-tax ./cz-tax''' if shell == "bash" else
           '''  compadd -- ${=candidates} || _files
}
compdef _cz_tax cz-tax ./cz-tax''')
    return "\n".join([
        "_cz_tax() {", start, "  local arg command_name=''",
        f'  local candidates="{names} {" ".join(options(parser))}"',
        '  for arg in "${words[@]}"; do',
        f'    case "$arg" in {names.replace(" ", "|")}) command_name=$arg; break ;; esac',
        '  done', '  case "$command_name" in', *cases, '  esac', end])
