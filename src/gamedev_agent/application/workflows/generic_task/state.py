from typing import NotRequired, TypedDict

class GenericTaskState(TypedDict):
    task: str
    working_directory: str
    result: NotRequired[str]
