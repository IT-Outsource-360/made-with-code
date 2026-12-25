"""Ties the picture to the music. One bar lasts exactly one second."""
import numpy as np
from scipy.interpolate import PchipInterpolator

# Bar number -> moment in the story, so that the big scenes land on a downbeat.
story_time = PchipInterpolator([0, 4, 8, 12, 14, 20], [.22, 3.55, 7.55, 11.9, 13.8, 18.4])

# The four notes of the bell motif: (position in the bar, which object lights up).
TOWER_NOTES = ((0, 0), (1 / 3, 1), (1 / 2, 0), (2 / 3, 2))
DIGIT_NOTES = ((0, 0), (1 / 3, 1), (1 / 2, 2), (2 / 3, 3))


def bell(bar, item, notes, fade=7.):
    """1 when this item's bell rings, then a quick fade."""
    beat = bar % 1
    return sum(np.exp(-fade * ((beat - at) % 1)) for at, who in notes if who == item)


def downbeat(bar):
    return np.exp(-6 * (bar % 1))
