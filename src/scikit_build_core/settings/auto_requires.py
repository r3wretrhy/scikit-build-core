from __future__ import annotations

__lazy_modules__ = {"packaging.requirements", "packaging.utils", "packaging.version"}

from packaging.requirements import Requirement
from packaging.utils import canonicalize_name
from packaging.version import Version

TYPE_CHECKING = False
if TYPE_CHECKING:
    from collections.abc import Iterable

    from packaging.specifiers import Specifier

__all__ = ["get_min_requires"]


def __dir__() -> list[str]:
    return __all__


def get_min_requires(package: str, reqlist: Iterable[str]) -> Version | None:
    """
    Read the build requirements from a pyproject.toml file
    and return the minimum version required for the given package.

    A project can name the package more than once (a base pin and an extra)
    or put several lower bounds in one requirement. Every bound has to be
    met, so the compatibility version is the strictest floor, not the lowest.
    Returns None if no minimum version is discovered.
    """

    norm_package = canonicalize_name(package)

    requires = [Requirement(req) for req in reqlist]

    versions = (
        min_from_spec(v)
        for req in requires
        if canonicalize_name(req.name) == norm_package
        and (req.marker is None or req.marker.evaluate())
        for v in req.specifier
    )
    return max((v for v in versions if v is not None), default=None)


def min_from_spec(spec: Specifier) -> Version | None:
    """
    Return the minimum version from a specifier.

    Returns None if no minimum version is discovered.
    ">" technically doesn't include the minimum, but any
    larger version is acceptable, so it is treated as the
    minimum. A prefix match such as ``==1.4.*`` starts at ``1.4``.
    """

    version = spec.version
    if spec.operator == "==" and version.endswith(".*"):
        # packaging.version.Version rejects the trailing ".*".
        version = version[:-2].rstrip(".")
        if not version:
            return None
    elif spec.operator not in {">=", ">", "==", "~="}:
        return None
    return Version(version)
