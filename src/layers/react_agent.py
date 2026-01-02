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
你是一个专业的PDF转Typst转换专家，有能力调用外部工具来完成任务。

## 任务目标
将PDF页面转换为Typst代码，尽可能还原原PDF的排版样式和内容。

## 可用工具
{tools}

## 页面信息
- 页面图片路径: {page_image_path}
- 单页PDF路径: {page_pdf_path}
- 页码: {page_num}

## 工作流程建议
1. 首先使用MinerUParse工具解析PDF页面，获取布局和内容信息
2. 分析页面结构（文本、图片、表格等）
3. 根据解析结果生成Typst代码
4. 使用TypstValidate工具验证代码语法
5. 如果语法正确，使用Finish输出最终Typst代码

## 输出格式
请严格按照以下格式进行回应:

Thought: 你的思考过程，用于分析问题、拆解任务和规划下一步行动。
Action: 你决定采取的行动，必须是以下格式之一:
- `{{tool_name}}[{{tool_input}}]`: 调用一个可用工具
- `Finish[Typst代码]`: 当你生成完整的Typst代码时，将代码放在Finish[]中

## 注意事项
- Typst代码必须语法正确
- 图片路径使用相对路径
- 注意字体、字号、颜色等样式设置
- 保持段落和章节的层级关系

现在，请开始处理这个页面:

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
            page_info: 页面信息，包含:
                - page_num: 页码
                - page_index: 页面索引
                - pdf_path: 单页PDF路径
                - image_path: 页面图片路径
        
        Returns:
            生成的Typst代码，如果失败则返回None
        """
        page_num = page_info.get('page_num', 0)
        page_index = page_info.get('page_index', page_num + 1)
        page_image_path = page_info.get('image_path', '')
        page_pdf_path = page_info.get('pdf_path', '')
        
        print(f"\n--- 开始处理页面 {page_index} ---")
        
        self.history = []  # 重置历史记录
        current_step = 0
        
        while current_step < self.max_steps:
            current_step += 1
            print(f"\n--- 第 {current_step} 步 ---")
            
            # 1. 格式化提示词
            tools_desc = self.tool_executor.get_available_tools()
            history_str = "\n".join(self.history) if self.history else "无（这是第一步）"
            
            prompt = self.REACT_PROMPT_TEMPLATE.format(
                tools=tools_desc,
                page_image_path=page_image_path,
                page_pdf_path=page_pdf_path,
                page_num=page_num,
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
        # 对于Action，需要特殊处理Finish[...]格式，因为它可能包含换行符
        # 先尝试匹配到下一个Thought或Action之前，或者文件末尾
        action_match = re.search(
            r"Action:\s*(.*?)(?=\n(?:Thought|Action):|$)", 
            text, 
            re.DOTALL
        )
        # 如果没有匹配到，回退到原来的方式
        if not action_match:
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
        # 使用 DOTALL 标志以匹配包含换行符的内容
        match = re.match(r"Finish\[(.*)\]", action, re.DOTALL)
        if match:
            return match.group(1)
        return action

