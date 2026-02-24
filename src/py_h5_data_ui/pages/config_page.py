from PySide6.QtCore import Qt
from PySide6.QtWidgets import QVBoxLayout
from qfluentwidgets import BodyLabel, StrongBodyLabel

from .base_page import BasePage


class ConfigPage(BasePage):
    def __init__(self, parent=None) -> None:
        super().__init__(
            route_key="config",
            title="Config",
            description="配置页骨架。后续可接入主题、数据路径与运行参数设置。",
            parent=parent,
        )

        layout = QVBoxLayout(self.content_container)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(8)

        headline = StrongBodyLabel("Config 页面占位", self.content_container)
        detail = BodyLabel("建议后续统一设置项模型，并提供导入导出配置能力。", self.content_container)
        detail.setWordWrap(True)

        layout.addWidget(headline, 0, Qt.AlignTop)
        layout.addWidget(detail, 0, Qt.AlignTop)
        layout.addStretch(1)

