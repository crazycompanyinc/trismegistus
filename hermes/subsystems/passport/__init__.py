from hermes.subsystems import get_spec
from hermes.subsystems.base import BuiltinSubsystem


class PassportSubsystem(BuiltinSubsystem):
    name = "passport"
    version = "0.1.0"
    dependencies = get_spec(name).dependencies
    capabilities = get_spec(name).capabilities


def create() -> PassportSubsystem:
    return PassportSubsystem()
