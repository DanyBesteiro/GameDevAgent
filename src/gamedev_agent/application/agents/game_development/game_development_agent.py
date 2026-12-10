@dataclass
class TaskResult:
    status: str
    summary: str
    files_analyzed: list[str]
    files_modified: list[str]
    findings: list[str]
    recommendations: list[str]
    errors: list[str]
    
class GameDevelopmentAgent:

    def execute(
        self,
        task: str,
        working_directory: Path,
    ) -> TaskResult:
        ...