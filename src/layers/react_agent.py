"""
Layer 2: 执行层（ReAct）
负责工具调用、动态决策和状态管理
"""
import re
from typing import Dict, Any, List, Optional
from ..core.llm_client import LLMClient
from ..core.tool_executor import ToolExecutor


class ReActAgent:
    """
    ReAct智能体
    通过思考-行动-观察循环执行任务
    """
    
    # ReAct提示词模板
    REACT_PROMPT_TEMPLATE = """
你是一个有能力调用外部工具的PDF转Typst转换专家。

可用工具如下:
{tools}

请严格按照以下格式进行回应:

Thought: 你的思考过程，用于分析问题、拆解任务和规划下一步行动。
Action: 你决定采取的行动，必须是以下格式之一:
- `{{tool_name}}[{{tool_input}}]`: 调用一个可用工具
- `Finish[最终答案]`: 当你认为已经获得最终答案时

现在，请开始解决以下问题:
Question: {question}

历史记录:
{history}
"""
    
    def __init__(
        self, 
        llm_client: LLMClient, 
        tool_executor: ToolExecutor,
        max_steps: int = 10
    ):
        """
        初始化ReAct智能体
        
        Args:
            llm_client: LLM客户端
            tool_executor: 工具执行器
            max_steps: 最大执行步数
        """
        self.llm_client = llm_client
        self.tool_executor = tool_executor
        self.max_steps = max_steps
        self.history: List[str] = []
    
    def process_page(
        self, 
        page_info: Dict[str, Any]
    ) -> Optional[str]:
        """
        处理单个PDF页面
        
        Args:
            page_info: 页面信息，包含图片路径、PDF路径等
        
        Returns:
            生成的Typst代码，如果失败则返回None
        """
        print(f"\n--- 开始处理页面 {page_info.get('page_num', '?')} ---")
        
        self.history = []  # 重置历史记录
        current_step = 0
        
        question = f"将PDF页面转换为Typst代码。页面信息: {page_info}"
        
        while current_step < self.max_steps:
            current_step += 1
            print(f"\n--- 第 {current_step} 步 ---")
            
            # 1. 格式化提示词
            tools_desc = self.tool_executor.get_available_tools()
            history_str = "\n".join(self.history) if self.history else "无"
            
            prompt = self.REACT_PROMPT_TEMPLATE.format(
                tools=tools_desc,
                question=question,
                history=history_str
            )
            
            # 2. 调用LLM进行思考
            messages = [{"role": "user", "content": prompt}]
            response_text = self.llm_client.think(messages=messages)
            
            if not response_text:
                print("❌ LLM未能返回有效响应。")
                break
            
            # 3. 解析输出
            thought, action = self._parse_output(response_text)
            
            if thought:
                print(f"🤔 思考: {thought}")
            
            if not action:
                print("⚠️ 警告: 未能解析出有效的Action，流程终止。")
                break
            
            # 4. 检查是否为完成指令
            if action.startswith("Finish"):
                final_answer = self._extract_finish_answer(action)
                print(f"🎉 最终答案: {final_answer[:100]}...")
                return final_answer
            
            # 5. 执行Action
            tool_name, tool_input = self._parse_action(action)
            if not tool_name or not tool_input:
                print(f"⚠️ 警告: 无法解析Action格式: {action}")
                self.history.append(f"Action: {action}")
                self.history.append("Observation: Action格式错误，请使用 ToolName[input] 格式")
                continue
            
            print(f"🎬 行动: {tool_name}[{tool_input}]")
            
            # 6. 执行工具
            observation = self.tool_executor.execute_tool(tool_name, tool_input)
            print(f"👀 观察: {str(observation)[:200]}...")
            
            # 7. 更新历史记录
            self.history.append(f"Action: {action}")
            self.history.append(f"Observation: {observation}")
        
        print(f"⚠️ 已达到最大步数 {self.max_steps}，流程终止。")
        return None
    
    def _parse_output(self, text: str) -> tuple[Optional[str], Optional[str]]:
        """
        解析LLM的输出，提取Thought和Action
        
        Args:
            text: LLM响应文本
        
        Returns:
            (thought, action) 元组
        """
        thought_match = re.search(r"Thought:\s*(.*?)(?:\n|$)", text, re.DOTALL)
        action_match = re.search(r"Action:\s*(.*?)(?:\n|$)", text, re.DOTALL)
        
        thought = thought_match.group(1).strip() if thought_match else None
        action = action_match.group(1).strip() if action_match else None
        
        return thought, action
    
    def _parse_action(self, action_text: str) -> tuple[Optional[str], Optional[str]]:
        """
        解析Action字符串，提取工具名称和输入
        
        Args:
            action_text: Action文本，格式为 ToolName[input]
        
        Returns:
            (tool_name, tool_input) 元组
        """
        match = re.match(r"(\w+)\[(.*)\]", action_text)
        if match:
            return match.group(1), match.group(2)
        return None, None
    
    def _extract_finish_answer(self, action: str) -> str:
        """
        从Finish指令中提取最终答案
        
        Args:
            action: Finish[answer] 格式的字符串
        
        Returns:
            最终答案
        """
        match = re.match(r"Finish\[(.*)\]", action)
        if match:
            return match.group(1)
        return action

