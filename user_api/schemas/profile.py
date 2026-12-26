from typing import Annotated

from pydantic import BaseModel, StringConstraints


# Used for both what React sends and what we send back. The limits match the
# form, but they must be checked here too: anyone can call the API without it.
# strip_whitespace runs first, so a name of only spaces is rejected as empty.
class Profile(BaseModel):
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=60)]
    about: Annotated[str, StringConstraints(max_length=2000)]
