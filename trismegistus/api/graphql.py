"""GraphQL placeholder surface.

The REST API is complete for the first release. This module keeps a stable
import path for teams that want to mount a GraphQL adapter later.
"""

from trismegistus.api.rest import create_app

__all__ = ["create_app"]
