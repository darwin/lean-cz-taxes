"""Prubeh dlouhych prikazu na jedinem radku chyboveho vystupu."""

import sys
import threading

from terminal import columns


def silent(label, done=0, total=0):
    """Samostatne nastroje a strojove vystupy prubeh nevypisuji."""


def track(items, label, notify=silent):
    """Pocitame dokoncene polozky. Pri chybe uprostred kroku se pocet nezvysi."""
    notify(label, 0, len(items))
    for done, item in enumerate(items, 1):
        yield item
        notify(label, done, len(items))


class Progress:
    delay = 0.4
    interval = 0.1
    frames = "⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"

    def __init__(self, term):
        self.term = term
        self.stream = sys.stderr
        self.state = ("Čtu podklady", 0, 0)

    def update(self, label, done=0, total=0):
        self.state = label, done, total

    def frame(self, tick, limit):
        label, done, total = self.state
        if not total:
            return (self.frames[tick % len(self.frames)] + "  " + label + "…")[:limit]
        count = f"{done}/{total}"
        size = min(24, limit - len(label) - len(count) - 4)
        if size < 4:
            room = max(0, limit - len(count) - 2)
            return (label[:room] + "  " + count if room else count)[:limit]
        filled = done * size // total
        return label + "  " + "█" * filled + "░" * (size - filled) + "  " + count

    def draw(self):
        previous = ""
        tick = 0
        try:
            while not self.stop.wait(self.interval if tick else self.delay):
                # Posledni sloupec nepouzijeme, aby kurzor nezacal dalsi radek.
                limit = max(0, columns(self.stream) - 1)
                text = self.frame(tick, limit)
                tick += 1
                if text == previous:
                    continue
                padding = " " * max(0, min(len(previous), limit) - len(text))
                self.stream.write("\r" + self.term.paint(text, "accent") + padding)
                self.stream.flush()
                previous = text
            if previous:
                self.stream.write("\r" + " " * min(len(previous), max(0, columns(self.stream) - 1)) + "\r")
                self.stream.flush()
        except (OSError, UnicodeError):
            # Zavreni terminalu nesmi zrusit vypocet ani zapis zpravy.
            return

    def __enter__(self):
        if not self.term:
            return silent
        self.stop = threading.Event()
        self.thread = threading.Thread(target=self.draw, daemon=True)
        self.thread.start()
        return self.update

    def __exit__(self, *exc):
        if self.term:
            self.stop.set()
            self.thread.join()
