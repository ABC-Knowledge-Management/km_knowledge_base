"""Problems found in the sheets, written in plain Greek for the KM team."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field


@dataclass
class Problem:
    file: str            # the file's title in the index
    message: str
    tab: str | None = None
    row: int | None = None
    serious: bool = False  # True: the file (or a tab) could not be published

    def where(self) -> str:
        parts = [self.file]
        if self.tab:
            parts.append(f"καρτέλα «{self.tab}»")
        if self.row:
            parts.append(f"γραμμή {self.row}")
        return " → ".join(parts)


@dataclass
class Problems:
    items: list[Problem] = field(default_factory=list)

    def add(self, file: str, message: str, tab: str | None = None,
            row: int | None = None, serious: bool = False) -> None:
        self.items.append(Problem(file=file, message=message, tab=tab, row=row, serious=serious))

    def for_file(self, file: str) -> list[Problem]:
        return [p for p in self.items if p.file == file]

    def to_json(self) -> list[dict]:
        return [asdict(p) for p in self.items]

    def __len__(self) -> int:
        return len(self.items)
