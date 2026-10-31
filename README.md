# Music Box

**A Raspberry Pi–powered platform for tangible music composition through color recognition.**

Music Box is an interactive hardware project that translates sequences of colored disks into musical notes. Integrating a color sensor, display, and speaker with a Raspberry Pi, the system allows users to construct and play melodies through physical interaction.

The project connects embedded computing, sensor integration, and audio playback in an accessible interface for exploring musical patterns.

## Overview

Music Box uses color as a bridge between physical objects and musical expression. Each recognized color corresponds to a note, allowing users to compose a sequence by arranging and scanning colored disks.

The Raspberry Pi processes sensor readings, converts detected colors into their associated notes, and coordinates playback through the connected speaker. An integrated display provides the system’s visual interface.

## Core Capabilities

- **Color recognition:** Identifies scanned disks using a dedicated color sensor.
- **Color-to-note mapping:** Converts recognized colors into corresponding musical notes.
- **Physical composition:** Allows users to construct musical sequences by arranging and scanning disks.
- **Audio playback:** Plays the resulting sequence through a connected speaker.
- **Integrated display:** Provides an onboard visual interface for interacting with the device.

## System Architecture

The Raspberry Pi serves as the central controller, connecting the sensing, interface, and audio components.

| Component | Function |
| --- | --- |
| Raspberry Pi | Processes sensor input and manages system operation |
| Color sensor | Captures color readings from physical disks |
| Colored disks | Represent musical notes within a sequence |
| Display | Provides the visual interface |
| Speaker | Outputs musical playback |

### Processing Pipeline

```text
Colored Disk
     │
     ▼
Color Detection
     │
     ▼
Color-to-Note Mapping
     │
     ▼
Musical Sequence
     │
     ▼
Audio Playback
```

## Operation

1. **Arrange:** Select colored disks and place them in the desired musical order.
2. **Scan:** Present each disk to the color sensor.
3. **Translate:** The system maps each detected color to its assigned note.
4. **Play:** Trigger playback to hear the assembled sequence.
5. **Refine:** Rearrange or replace disks to explore different melodies.

## Design Approach

Music Box emphasizes a clear relationship between user input and musical output. Physical disks make note sequences tangible, while color provides a recognizable way to distinguish musical elements.

By combining sensing, processing, visual interaction, and sound in a single device, the project demonstrates how embedded systems can support creative, hands-on experiences.

## Applications

Music Box provides a foundation for:

- Interactive demonstrations of embedded computing and sensor integration.
- Hands-on exploration of musical sequencing and composition.
- Educational activities connecting color, patterns, and sound.
- Further development of tangible musical interfaces.
