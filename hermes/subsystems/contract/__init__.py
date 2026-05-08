from hermes.subsystems import get_spec
from hermes.subsystems.base import BuiltinSubsystem


class ContractSubsystem(BuiltinSubsystem):
    name = "contract"
    version = "0.1.0"
    dependencies = get_spec(name).dependencies
    capabilities = get_spec(name).capabilities


def create() -> ContractSubsystem:
    return ContractSubsystem()
