# main.py

import httpx
from astrbot.api import logger
from astrbot.api.event import AstrMessageEvent, filter
from astrbot.api.star import Context, Star, register


@register(
    name="today_in_history",
    author="kuank",
    desc="一个在用户输入'/历史上的今天'时，提供历史上的今天信息的插件",
    version="1.0.0"
)
class HistoryPlugin(Star):
    """
    历史上的今天插件，响应'/历史上的今天'指令。
    """

    def __init__(self, context: Context):
        super().__init__(context)
        # 遵循文档建议，使用异步库进行网络请求
        self.http_client = httpx.AsyncClient()

    @filter.command("历史上的今天")
    async def get_today_in_history(self, event: AstrMessageEvent):
        """这是一个获取历史上的今天的指令"""
        history_url = "https://60s.viki.moe/v2/today-in-history?encoding=text"
        try:
            # 发起异步GET请求
            response = await self.http_client.get(history_url, timeout=15.0)
            # 如果请求失败（如404, 500等），则抛出异常
            response.raise_for_status()
            history_content = response.text
            # 使用yield发送纯文本消息
            yield event.plain_result(history_content)
        except httpx.RequestError as e:
            logger.error(f"请求历史上的今天URL失败: {e}")
            yield event.plain_result("抱歉，获取历史上的今天失败了，请稍后再试。")
        except Exception as e:
            logger.error(f"处理历史上的今天时发生未知错误: {e}")
            yield event.plain_result("抱歉，插件出了一点问题，请联系管理员。")

    async def terminate(self):
        """当插件被卸载或停用时调用，用于资源清理。"""
        if not self.http_client.is_closed:
            await self.http_client.aclose()
        logger.info("历史上的今天插件已停用，网络客户端已关闭。")