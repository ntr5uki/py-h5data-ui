from PySide6.QtCore import Qt
from PySide6.QtWidgets import QVBoxLayout
from qfluentwidgets import BodyLabel, StrongBodyLabel

from .base_page import BasePage


class HomePage(BasePage):
    def __init__(self, parent=None) -> None:
        super().__init__(
            route_key="home",
            title="Home",
            description="应用首页骨架。后续可在此放置项目概览、最近任务与快捷入口。",
            parent=parent,
        )

        layout = QVBoxLayout(self.content_container)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(8)

        headline = StrongBodyLabel("欢迎使用 PY h5-data UI", self.content_container)
        detail = BodyLabel("当前为界面骨架阶段，业务功能将在后续迭代中逐步接入。", self.content_container)
        detail.setWordWrap(True)

        layout.addWidget(headline, 0, Qt.AlignTop)
        layout.addWidget(detail, 0, Qt.AlignTop)
        layout.addStretch(1)

