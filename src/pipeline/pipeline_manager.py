from pathlib import Path
from datetime import datetime


class PipelineManager:

    def create_run_directory(
        self,
        file_path,
    ):

        file_name = Path(file_path).stem

        timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S"
        )

        run_name = f"{file_name}_{timestamp}"

        run_dir = (
            Path("output") / run_name
        )

        pages_dir = run_dir / "pages"

        semantic_dir = (
            run_dir / "semantic_pages"
        )

        knowledge_dir = (
            run_dir / "knowledge"
        )

        pages_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

        semantic_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

        knowledge_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

        return {
            "run_dir": run_dir,
            "pages_dir": pages_dir,
            "semantic_dir": semantic_dir,
            "knowledge_dir": knowledge_dir,
        }