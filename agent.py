from typing import Annotated
from typing_extensions import TypedDict

from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition

from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage

from tools import search_flights, search_hotels, calculate_budget
from dotenv import load_dotenv

load_dotenv()

# ============================================================
# 1. Đọc System Prompt từ file
# ============================================================
with open("system_prompt.txt", "r", encoding="utf-8") as f:
    SYSTEM_PROMPT = f.read()


# ============================================================
# 2. Khai báo State
#    - messages: danh sách tin nhắn, dùng add_messages để tự động
#      nối (append) thay vì ghi đè mỗi lần cập nhật state.
# ============================================================
class AgentState(TypedDict):
    messages: Annotated[list, add_messages]


# ============================================================
# 3. Khởi tạo LLM và bind Tools
#    - bind_tools(): LLM biết mô tả của từng tool và tự quyết định
#      khi nào cần gọi tool nào, với tham số gì.
# ============================================================
tools_list = [search_flights, search_hotels, calculate_budget]

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.3)
llm_with_tools = llm.bind_tools(tools_list)


# ============================================================
# 4. Agent Node — "Não bộ" của agent
#    - Nhận toàn bộ lịch sử messages từ state.
#    - Tự động gắn SystemMessage ở đầu nếu chưa có.
#    - Trả về response: có thể là tool_call (tiếp tục) hoặc
#      câu trả lời cuối cùng (kết thúc).
# ============================================================
def agent_node(state: AgentState) -> dict:
    messages = state["messages"]

    # Đảm bảo SystemMessage luôn ở đầu conversation
    if not messages or not isinstance(messages[0], SystemMessage):
        messages = [SystemMessage(content=SYSTEM_PROMPT)] + messages

    response = llm_with_tools.invoke(messages)

    # --- LOGGING: Hiển thị hành động của agent ---
    if response.tool_calls:
        print("\n🔧 Agent quyết định gọi tool:")
        for tc in response.tool_calls:
            args_str = ", ".join(f"{k}={repr(v)}" for k, v in tc["args"].items())
            print(f"   → {tc['name']}({args_str})")
    else:
        print("\n💬 Agent trả lời trực tiếp (không gọi tool)")

    return {"messages": [response]}


# ============================================================
# 5. Xây dựng Graph (Vòng lặp Agent)
#
#    Luồng hoạt động:
#
#    START
#      │
#      ▼
#    [agent] ──── tools_condition ──── có tool_call? ──► [tools]
#      ▲                                                      │
#      │                                                      │
#      └──────────────────────────────────────────────────────┘
#      │
#      └── không có tool_call? ──► END
#
#    Giải thích:
#    - tools_condition: hàm có sẵn của LangGraph, kiểm tra
#      xem response cuối có chứa tool_calls không.
#    - Nếu có → đi sang node "tools" để thực thi tool.
#    - Nếu không → đi thẳng đến END (câu trả lời cuối cùng).
#    - Sau khi "tools" chạy xong → quay lại "agent" để
#      agent đọc kết quả tool và tiếp tục suy nghĩ.
# ============================================================
builder = StateGraph(AgentState)

# Đăng ký các node
builder.add_node("agent", agent_node)
builder.add_node("tools", ToolNode(tools_list))

# Khai báo edges
builder.add_edge(START, "agent")                           # Bắt đầu → agent
builder.add_conditional_edges("agent", tools_condition)    # agent → tools hoặc END
builder.add_edge("tools", "agent")                         # tools → quay lại agent

# Compile graph thành đối tượng có thể invoke
graph = builder.compile()


# ============================================================
# 6. Chat Loop — Giao diện dòng lệnh
# ============================================================
if __name__ == "__main__":
    print("=" * 60)
    print("  ✈️  TravelBuddy — Trợ lý Du lịch Thông minh")
    print("  Gõ 'quit' / 'exit' / 'q' để thoát")
    print("=" * 60)

    while True:
        try:
            user_input = input("\nBạn: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n👋 Tạm biệt! Chúc bạn có chuyến đi vui vẻ!")
            break

        if not user_input:
            continue

        if user_input.lower() in ("quit", "exit", "q"):
            print("👋 Tạm biệt! Chúc bạn có chuyến đi vui vẻ!")
            break

        print("\nTravelBuddy đang suy nghĩ...")
        print("-" * 40)

        try:
            result = graph.invoke({"messages": [("human", user_input)]})
            final_message = result["messages"][-1]
            print(f"\nTravelBuddy: {final_message.content}")
        except Exception as e:
            print(f"\n❌ Đã xảy ra lỗi: {str(e)}")
            print("Vui lòng thử lại hoặc kiểm tra kết nối API.")

        print("\n" + "=" * 60)
