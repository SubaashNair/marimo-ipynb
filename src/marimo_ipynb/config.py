"""Opt-in rich output settings for development."""
from dataclasses import dataclass, field
from .limits import ResourceLimits
from .presentation import PresentationOptions


@dataclass(frozen=True)
class RenderOptions:
    rich_tables: bool = False
    table_page_size: int = 20
    interactive_plotly: bool = False
    limits: ResourceLimits = field(default_factory=ResourceLimits)
    presentation: PresentationOptions = field(default_factory=PresentationOptions)
    cache_images: bool = True

    def __post_init__(self):
        if type(self.cache_images) is not bool:
            raise ValueError("cache_images must be boolean")
        if not isinstance(self.presentation, PresentationOptions):
            raise ValueError("presentation must be PresentationOptions")
        if not isinstance(self.limits, ResourceLimits):
            raise ValueError("limits must be ResourceLimits")
        if type(self.interactive_plotly) is not bool:
            raise ValueError("interactive_plotly must be a boolean")
        if type(self.rich_tables) is not bool:
            raise ValueError("rich_tables must be a boolean")
        if type(self.table_page_size) is not int or not 1 <= self.table_page_size <= 100:
            raise ValueError("table_page_size must be an integer from 1 to 100")
