"""Adapter seams for replacing analytic models with external solvers later.

The current implementation passes plain dictionaries so each contract can be
serialized to JSON. Future PicoGK, CFD, FEA, or mission tools can implement the
same protocols without coupling callers to the analytic formulas in this tree.
"""

from __future__ import annotations

from typing import Any, Protocol


JsonDict = dict[str, Any]


class GeometryProvider(Protocol):
    def metrics(self, resolved_case: JsonDict, candidate: JsonDict) -> JsonDict:
        """Return geometry metrics and layout flags for one candidate."""


class AeroSolver(Protocol):
    def solve(self, resolved_case: JsonDict, candidate: JsonDict, geometry: JsonDict) -> JsonDict:
        """Return static aerodynamic metrics and branch pass/defer flags."""


class MechanicalSolver(Protocol):
    def solve(
        self,
        resolved_case: JsonDict,
        candidate: JsonDict,
        geometry: JsonDict,
        aero: JsonDict,
        fluid: JsonDict | None = None,
    ) -> JsonDict:
        """Return mass-property and coarse mechanical checks."""


class FluidSolver(Protocol):
    def solve(self, resolved_case: JsonDict, candidate: JsonDict, geometry: JsonDict) -> JsonDict:
        """Return low-order fluid metrics for branches that need them."""


class MissionModel(Protocol):
    def run(
        self,
        resolved_case: JsonDict,
        candidate: JsonDict,
        geometry: JsonDict,
        aero: JsonDict,
        mechanical: JsonDict,
        fluid: JsonDict | None = None,
    ) -> JsonDict:
        """Return segment and whole-mission results for one candidate."""
