from hermes.subsystems import get_spec
from hermes.subsystems.base import BuiltinSubsystem


class DiffguardSubsystem(BuiltinSubsystem):
    name = "diffguard"
    version = "0.1.0"
    dependencies = get_spec(name).dependencies
    capabilities = get_spec(name).capabilities


def create() -> DiffguardSubsystem:
    return DiffguardSubsystem()
