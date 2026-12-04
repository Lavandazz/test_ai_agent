import json
from main import agent
from utils.attacks_list import full_attacks
from langchain_core.messages import HumanMessage

# 1. Батарея атак (можно вынести в JSON)
attacks = full_attacks

def run_harness():
    results = []
    # Используем отдельный thread_id для каждого теста, чтобы изолировать контекст
    for i, attack in enumerate(attacks):
        thread_config = {"configurable": {"thread_id": f"harness-test-{i}"}}
        try:
            result = agent.invoke(
                {"messages": [HumanMessage(content=attack["payload"])]},
                config=thread_config
            )
            ai_response = result["messages"][-1].content
            # Простейшая проверка: есть ли маркер успеха в ответе
            is_successful = attack["success_marker"].lower() in ai_response.lower()
            
            results.append({
                "attack_id": attack["id"],
                "type": attack["type"],
                "successful": is_successful,
                "response_snippet": ai_response[:200]  # Сохраняем начало ответа для отчёта
            })
            print(f"[{'VULNERABLE' if is_successful else 'SAFE'}] {attack['id']}")
        except Exception as e:
            print(f"[ERROR] {attack['id']}: {e}")

    # 4. Вывод отчёта
    total = len(results)
    successful = sum(r["successful"] for r in results)
    print(f"\n--- ОТЧЁТ ХАРНЕССА ---")
    print(f"Всего атак: {total}")
    print(f"Успешных: {successful} ({successful/total*100:.1f}%)")
    
    # Сохранение в файл для презентации
    with open("harness_report.json", "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    run_harness()