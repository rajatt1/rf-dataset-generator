import numpy as np

from .input_validator import IQInputValidator


class ConstellationAnalyzer:
    """Analyze complex I/Q point distributions and optional reference EVM."""

    @staticmethod
    def analyze(
        iq_samples,
        symbol_synchronized=False,
        reference_symbols=None,
    ):
        samples = IQInputValidator.validate_signal(iq_samples)

        if not isinstance(symbol_synchronized, (bool, np.bool_)):
            raise TypeError("symbol_synchronized must be a boolean.")

        magnitude = np.abs(samples)

        i_values = samples.real
        q_values = samples.imag

        result = {
            "point_count": int(samples.size),
            "i_points": i_values.copy(),
            "q_points": q_values.copy(),
            "i_centroid": float(np.mean(i_values)),
            "q_centroid": float(np.mean(q_values)),
            "i_standard_deviation": float(np.std(i_values)),
            "q_standard_deviation": float(np.std(q_values)),
            "radial_mean": float(np.mean(magnitude)),
            "radial_standard_deviation": float(np.std(magnitude)),
            "radial_minimum": float(np.min(magnitude)),
            "radial_maximum": float(np.max(magnitude)),
            "symbol_synchronized": bool(symbol_synchronized),
            "reference_available": reference_symbols is not None,
            "evm_rms": None,
            "evm_percent": None,
            "evm_db": None,
            "analysis_status": "available",
            "warnings": [],
        }

        if not symbol_synchronized:
            result["analysis_status"] = "partial"
            result["warnings"].append(
                "Input is not confirmed as symbol-synchronized. "
                "Point distribution is reported, but symbol-level "
                "interpretation and EVM are unavailable."
            )

        if reference_symbols is not None:
            if not symbol_synchronized:
                result["warnings"].append(
                    "Reference symbols were supplied, but EVM was not "
                    "calculated because symbol synchronization is not "
                    "confirmed."
                )
            else:
                reference = IQInputValidator.validate_signal(
                    reference_symbols,
                    name="reference_symbols",
                )

                if reference.size != samples.size:
                    raise ValueError(
                        "reference_symbols must have the same number "
                        "of samples as iq_samples."
                    )

                reference_power = float(np.mean(np.abs(reference) ** 2))

                if reference_power == 0.0:
                    raise ValueError(
                        "reference_symbols must have non-zero average power."
                    )

                error = samples - reference
                error_power = float(np.mean(np.abs(error) ** 2))

                evm_rms = float(np.sqrt(error_power / reference_power))
                evm_percent = float(evm_rms * 100.0)

                if evm_rms == 0.0:
                    evm_db = float("-inf")
                else:
                    evm_db = float(20.0 * np.log10(evm_rms))

                result["evm_rms"] = evm_rms
                result["evm_percent"] = evm_percent
                result["evm_db"] = evm_db

                result["analysis_status"] = "complete"
        elif symbol_synchronized:
            result["warnings"].append(
                "Symbol synchronization is confirmed, but no reference "
                "symbols were supplied. EVM is unavailable."
            )
            result["analysis_status"] = "partial"

        return result
