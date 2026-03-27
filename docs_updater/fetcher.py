# -*- coding: utf-8 -*-
"""
昇腾官方文档更新监控器
每3天自动检查并同步官方文档更新
"""

import hashlib
import ssl
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, Dict, List, Tuple
from dataclasses import dataclass
import json


@dataclass
class DocSnapshot:
    """文档快照"""
    url: str
    content_hash: str
    fetch_time: datetime
    content: str


@dataclass
class DocChange:
    """文档变更"""
    url: str
    change_type: str  # "added", "modified", "removed"
    description: str
    detected_at: datetime


class AscendDocsFetcher:
    """昇腾官方文档抓取器"""

    # 官方文档URL列表
    OFFICIAL_DOCS_URLS = {
        "api_difference": "https://www.hiascend.com/document/detail/zh/Pytorch/730/apiguide/docs/zh/apiporting/npu_api_porting.html",
        "migration_guide": "https://www.hiascend.com/document/detail/zh/Pytorch/730/migration/docs/zh/migration/migration_pytorch.html",
        "product_overview": "https://www.hiascend.com/document/detail/zh/Pytorch/730/productoverview/docs/zh/overview/product_overview.html",
        "installation": "https://www.hiascend.com/document/detail/zh/Pytorch/730/installation/docs/zh/installation/installation.html",
    }

    def __init__(self, cache_dir: Path):
        self.cache_dir = cache_dir
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.snapshot_file = cache_dir / "doc_snapshots.json"

    def fetch_with_etag(self, url: str) -> Tuple[str, Optional[str]]:
        """
        带 ETag/Last-Modified 缓存的抓取
        Returns: (content, etag)
        """
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE

        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        }

        req = urllib.request.Request(url, headers=headers)

        try:
            with urllib.request.urlopen(req, context=ctx, timeout=30) as response:
                content = response.read().decode('utf-8', errors='ignore')
                etag = response.headers.get('ETag')
                return content, etag
        except Exception as e:
            print(f"Failed to fetch {url}: {e}")
            return "", None

    def compute_content_hash(self, content: str) -> str:
        """计算内容哈希"""
        return hashlib.sha256(content.encode('utf-8')).hexdigest()

    def save_snapshots(self, snapshots: Dict[str, DocSnapshot]):
        """保存文档快照"""
        data = {
            url: {
                "content_hash": snap.content_hash,
                "fetch_time": snap.fetch_time.isoformat(),
            }
            for url, snap in snapshots.items()
        }

        with open(self.snapshot_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def load_snapshots(self) -> Dict[str, Dict]:
        """加载文档快照"""
        if not self.snapshot_file.exists():
            return {}

        with open(self.snapshot_file, 'r', encoding='utf-8') as f:
            return json.load(f)

    def check_for_updates(self) -> List[DocChange]:
        """
        检查文档更新
        Returns: 更新列表
        """
        changes = []
        old_snapshots = self.load_snapshots()
        new_snapshots = {}

        for name, url in self.OFFICIAL_DOCS_URLS.items():
            content, _ = self.fetch_with_etag(url)
            new_hash = self.compute_content_hash(content)

            new_snapshots[url] = DocSnapshot(
                url=url,
                content_hash=new_hash,
                fetch_time=datetime.now(),
                content=content
            )

            old_data = old_snapshots.get(url, {})
            old_hash = old_data.get("content_hash", "")

            if old_hash and new_hash != old_hash:
                changes.append(DocChange(
                    url=url,
                    change_type="modified",
                    description=f"文档 {name} 发生变更",
                    detected_at=datetime.now()
                ))

        # 保存新快照
        self.save_snapshots(new_snapshots)

        return changes


class DocsUpdateScheduler:
    """文档更新调度器"""

    UPDATE_INTERVAL_DAYS = 3  # 3天更新一次

    def __init__(self, fetcher: AscendDocsFetcher, kb_dir: Path):
        self.fetcher = fetcher
        self.kb_dir = kb_dir
        self.last_update_file = kb_dir / "metadata" / "last_update.txt"

    def get_last_update_time(self) -> Optional[datetime]:
        """获取上次更新时间"""
        if not self.last_update_file.exists():
            return None

        with open(self.last_update_file, 'r', encoding='utf-8') as f:
            return datetime.fromisoformat(f.read().strip())

    def set_last_update_time(self, time: datetime):
        """设置上次更新时间"""
        self.last_update_file.parent.mkdir(parents=True, exist_ok=True)
        with open(self.last_update_file, 'w', encoding='utf-8') as f:
            f.write(time.isoformat())

    def should_update(self) -> bool:
        """检查是否应该更新"""
        last_update = self.get_last_update_time()

        if last_update is None:
            return True

        elapsed = datetime.now() - last_update
        return elapsed >= timedelta(days=self.UPDATE_INTERVAL_DAYS)

    def run_update(self) -> Tuple[bool, List[DocChange]]:
        """
        执行更新
        Returns: (是否成功, 变更列表)
        """
        if not self.should_update():
            return True, []

        print("正在检查昇腾官方文档更新...")

        try:
            changes = self.fetcher.check_for_updates()

            if changes:
                print(f"发现 {len(changes)} 处文档更新")
                self.set_last_update_time(datetime.now())

                # 生成变更日志
                self._generate_changelog(changes)
            else:
                print("文档已是最新")

            return True, changes

        except Exception as e:
            print(f"更新失败: {e}")
            return False, []

    def _generate_changelog(self, changes: List[DocChange]):
        """生成变更日志"""
        changelog_file = self.kb_dir / "metadata" / "changelog.md"

        changelog_lines = [
            f"# 知识库更新日志",
            f"",
            f"更新时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"",
        ]

        for change in changes:
            changelog_lines.append(f"## {change.change_type.upper()}: {change.url}")
            changelog_lines.append(f"- 检测时间: {change.detected_at}")
            changelog_lines.append(f"- 说明: {change.description}")
            changelog_lines.append("")

        with open(changelog_file, 'w', encoding='utf-8') as f:
            f.write('\n'.join(changelog_lines))


def manual_update():
    """手动触发更新"""
    from knowledge_base import reload_knowledge_base

    kb_dir = Path(__file__).parent.parent / "knowledge_base"
    fetcher = AscendDocsFetcher(kb_dir / ".cache")
    scheduler = DocsUpdateScheduler(fetcher, kb_dir)

    success, changes = scheduler.run_update()

    if success:
        # 重新加载知识库
        reload_knowledge_base()
        print("知识库已重新加载")
    else:
        print("更新失败，请检查网络连接")


if __name__ == "__main__":
    manual_update()
