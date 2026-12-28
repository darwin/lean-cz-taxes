"""Stejny oddil matice v JSON pro rocni vypocet a propojeny plan."""


def combination(outcome, row, column, cell):
    entry = dict(nazev=outcome.name(cell), kdyby=outcome.matrix.option_texts(outcome.situation_labels.axes, row),
                 volba=outcome.matrix.option_texts(outcome.choice_labels.axes, column))
    if cell.issues:
        entry["chyba"] = outcome.reasons(cell)
    else:
        # Pri shode jsou v JSON nejlepsi vsechny volby, v tabulce nezvyraznujeme zadnou.
        entry.update(hodnota=outcome.value(cell), nejlepsi=len(outcome.choices) > 1 and column in outcome.best.get(row, ()))
        if outcome.fresh([cell]):
            entry["hlavicka"] = outcome.matrix.header(cell)
    return entry


def contribution(item):
    entry = {"zmena": item.name}
    if item.against:
        entry["proti"] = item.against
    entry["sama"] = item.alone
    if item.least:
        entry["nejmene"] = dict(hodnota=item.least.value, spolu=item.least.together)
        entry["nejvice"] = dict(hodnota=item.most.value, spolu=item.most.together)
    return entry


def survey_data(outcome):
    """Kazda kombinace zvlast, aby sla tabulka sestavit i jinak."""
    matrix = outcome.matrix
    result = dict(nazev=matrix.name, zaklad=matrix.base.name, ucel=outcome.purpose)
    if outcome.subject:
        result["subjekt"] = outcome.subject
    result["kombinace"] = [combination(outcome, row, column, cell) for (row, column), cell in outcome.grid.items()]
    choices = outcome.choice_labels.axes
    if len(outcome.choices) > 1:
        result["nejvyssiZtrata"] = [dict(volba=matrix.option_texts(choices, column), hodnota=outcome.loss.get(column))
                                    for column in outcome.choices]
    if decision := outcome.decision():
        situations = outcome.situation_labels.axes
        axes = [situations[i] for i in decision.axes]
        result["rozhoduje"] = [[matrix.option_text(axis, i) for i in range(len(axis.options))] for axis in axes]
        result["rozhodnuti"] = [dict(kdyby=matrix.option_texts(axes, key), volba=[matrix.option_texts(choices, c) for c in columns])
                                for key, columns in decision.groups.items()]
    if changes := [contribution(item) for item in outcome.contributions()]:
        result["prispevky"] = changes
    return result
