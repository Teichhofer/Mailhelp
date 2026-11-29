"""Microsoft 365 integration facade (split into microsoft_{auth,graph,calendar,todo}.py in 9.1.27)."""
from __future__ import annotations

from .microsoft_auth import (
    _EVENT_FIELDS as _EVENT_FIELDS,
)
from .microsoft_auth import (
    DEVICE_GRANT as DEVICE_GRANT,
)
from .microsoft_auth import (
    GRAPH as GRAPH,
)
from .microsoft_auth import (
    KEY_PROPERTY as KEY_PROPERTY,
)
from .microsoft_auth import (
    LOGIN as LOGIN,
)
from .microsoft_auth import (
    SCOPES as SCOPES,
)
from .microsoft_auth import (
    DeviceCodeResponse as DeviceCodeResponse,
)
from .microsoft_auth import (
    MicrosoftTokenProvider as MicrosoftTokenProvider,
)
from .microsoft_auth import (
    MicrosoftTokenResponse as MicrosoftTokenResponse,
)
from .microsoft_auth import (
    TokenFile as TokenFile,
)
from .microsoft_calendar import (
    OutlookCalendar as OutlookCalendar,
)
from .microsoft_calendar import (
    _graph_time as _graph_time,
)
from .microsoft_calendar import (
    _neutral_time as _neutral_time,
)
from .microsoft_graph import (
    GraphEvent as GraphEvent,
)
from .microsoft_graph import (
    GraphResource as GraphResource,
)
from .microsoft_graph import (
    GraphTask as GraphTask,
)
from .microsoft_graph import (
    GraphUser as GraphUser,
)
from .microsoft_graph import (
    _error_code as _error_code,
)
from .microsoft_graph import (
    _todo_day as _todo_day,
)
from .microsoft_todo import (
    MicrosoftTodo as MicrosoftTodo,
)
