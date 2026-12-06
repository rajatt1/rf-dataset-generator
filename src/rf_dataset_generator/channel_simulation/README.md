
# M5 – RF Channel Simulation

## 1. Overview

M5 simulates channel impairments that affect transmitted complex I/Q signals.

It supports noise, phase offset, frequency offset, and multipath fading.

The module follows a modular architecture so that channel models can be
independently configured, combined, analyzed, and visualized.

## 2. Architecture

```text
Channel Simulation
│
├── BaseChannel
│
├── Channel Models
│   ├── AWGNChannel
│   ├── PhaseOffsetChannel
│   ├── FrequencyOffsetChannel
│   └── MultipathFadingChannel
│
├── ChannelManager
│   └── Sequential channel execution
│
├── ChannelAnalyzer
│   ├── Signal statistics
│   ├── SNR estimation
│   └── Signal comparison
│
└── ChannelVisualizer
    ├── Time-domain comparison
    ├── Constellation comparison
    ├── Power comparison
    └── Frequency spectrum
