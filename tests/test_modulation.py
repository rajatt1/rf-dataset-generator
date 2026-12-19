
import numpy as np
import pytest

from rf_dataset_generator.modulation.bpsk import BPSKModulator
from rf_dataset_generator.modulation.qpsk import QPSKModulator
from rf_dataset_generator.modulation.psk8 import PSK8Modulator
from rf_dataset_generator.modulation.qam16 import QAM16Modulator


# ---------------------------------------------------------
# BPSK TESTS
# ---------------------------------------------------------

def test_bpsk_constellation_mapping():
    modulator = BPSKModulator()

    bits = np.array([0, 1])
    symbols = modulator.modulate(bits)

    expected = np.array([-1 + 0j, 1 + 0j])

    np.testing.assert_allclose(symbols, expected)


def test_bpsk_symbol_energy():
    modulator = BPSKModulator()

    symbols = modulator.modulate(np.array([0, 1, 0, 1]))

    np.testing.assert_allclose(np.abs(symbols) ** 2, 1.0)


# ---------------------------------------------------------
# QPSK TESTS
# ---------------------------------------------------------

def test_qpsk_constellation_mapping():
    modulator = QPSKModulator()

    bits = np.array([
        0, 0,
        0, 1,
        1, 1,
        1, 0
    ])

    symbols = modulator.modulate(bits)

    expected = np.array([
        (1 + 1j) / np.sqrt(2),
        (-1 + 1j) / np.sqrt(2),
        (-1 - 1j) / np.sqrt(2),
        (1 - 1j) / np.sqrt(2)
    ])

    np.testing.assert_allclose(symbols, expected)


def test_qpsk_symbol_energy():
    modulator = QPSKModulator()

    bits = np.array([0, 0, 0, 1, 1, 1, 1, 0])
    symbols = modulator.modulate(bits)

    np.testing.assert_allclose(
        np.abs(symbols) ** 2,
        1.0,
        rtol=1e-6,
        atol=1e-7
    )


# ---------------------------------------------------------
# 8PSK TESTS
# ---------------------------------------------------------

def test_8psk_constellation_mapping():
    modulator = PSK8Modulator()

    bits = np.array([
        0, 0, 0,
        0, 0, 1,
        0, 1, 1,
        0, 1, 0,
        1, 1, 0,
        1, 1, 1,
        1, 0, 1,
        1, 0, 0
    ])

    symbols = modulator.modulate(bits)

    phases = np.arange(8) * np.pi / 4
    expected = np.exp(1j * phases)

    np.testing.assert_allclose(symbols, expected, atol=1e-7)


def test_8psk_symbol_energy():
    modulator = PSK8Modulator()

    bits = np.tile(np.array([0, 0, 0, 0, 0, 1]), 4)
    symbols = modulator.modulate(bits)

    np.testing.assert_allclose(
        np.abs(symbols) ** 2,
        1.0,
        rtol=1e-6,
        atol=1e-7
    )


# ---------------------------------------------------------
# 16QAM TESTS
# ---------------------------------------------------------

def test_16qam_constellation_mapping():
    modulator = QAM16Modulator()

    # All 16 possible 4-bit combinations
    bit_groups = np.array([
        [0, 0, 0, 0],
        [0, 0, 0, 1],
        [0, 0, 1, 1],
        [0, 0, 1, 0],
        [0, 1, 0, 0],
        [0, 1, 0, 1],
        [0, 1, 1, 1],
        [0, 1, 1, 0],
        [1, 1, 0, 0],
        [1, 1, 0, 1],
        [1, 1, 1, 1],
        [1, 1, 1, 0],
        [1, 0, 0, 0],
        [1, 0, 0, 1],
        [1, 0, 1, 1],
        [1, 0, 1, 0],
    ])

    bits = bit_groups.flatten()
    symbols = modulator.modulate(bits)

    levels = {
        (0, 0): 3,
        (0, 1): 1,
        (1, 1): -1,
        (1, 0): -3,
    }

    expected = np.array([
        (levels[tuple(group[:2])] +
         1j * levels[tuple(group[2:])]) / np.sqrt(10)
        for group in bit_groups
    ])

    np.testing.assert_allclose(symbols, expected)


def test_16qam_average_symbol_energy():
    modulator = QAM16Modulator()

    all_bit_groups = np.array([
        [(i >> 3) & 1, (i >> 2) & 1,
         (i >> 1) & 1, i & 1]
        for i in range(16)
    ])

    symbols = modulator.modulate(all_bit_groups.flatten())

    average_energy = np.mean(np.abs(symbols) ** 2)

    assert average_energy == pytest.approx(1.0)


# ---------------------------------------------------------
# INPUT VALIDATION TESTS
# ---------------------------------------------------------

@pytest.mark.parametrize(
    "modulator_class, bits",
    [
        (BPSKModulator, np.array([])),
        (QPSKModulator, np.array([0, 1, 0])),
        (PSK8Modulator, np.array([0, 1])),
        (QAM16Modulator, np.array([0, 1, 0])),
        (BPSKModulator, np.array([0, 2, 1])),
        (QPSKModulator, np.array([0, 1, 0, 3])),
    ]
)
def test_invalid_modulation_inputs(modulator_class, bits):
    modulator = modulator_class()

    with pytest.raises((ValueError, TypeError)):
        modulator.modulate(bits)
