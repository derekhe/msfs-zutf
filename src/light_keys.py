"""Frame convention for the Blender master and glTF review."""
NIGHT={21,22,23,24,28,58,77,80,81,84,89,92,93,96,100,104,107,110,113,133,137,142,143,144,145,146,149}
EVENING=132

def transitions(first,last):
    # Bracket both directions so the daylight studies hold their values.
    frames={first-1,first}
    for f in range(first,last+1):
        if (f in NIGHT)!=((f-1)in NIGHT):frames.update((f-1,f))
    return sorted(frames)
