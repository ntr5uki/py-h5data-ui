from PySide6.QtCore import Qt
from PySide6.QtWidgets import QVBoxLayout
from qfluentwidgets import BodyLabel, StrongBodyLabel

from .base_page import BasePage


class ViewerPage(BasePage):
    def __init__(self, parent=None) -> None:
        super().__init__(
            route_key="viewer",
            title="Viewer",
            description="数据查看页骨架。后续可接入表格、图表和筛选工具。",
            parent=parent,
        )

        layout = QVBoxLayout(self.content_container)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(8)

        headline = StrongBodyLabel("Viewer 页面占位", self.content_container)
        detail = BodyLabel("建议下一步先接入 TableView，再补分页和过滤交互。", self.content_container)
        detail.setWordWrap(True)

        layout.addWidget(headline, 0, Qt.AlignTop)
        layout.addWidget(detail, 0, Qt.AlignTop)
        layout.addStretch(1)

