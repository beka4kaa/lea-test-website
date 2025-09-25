#!/bin/bash
# Smoke тесты для MCP интерфейса как в ТЗ

echo "🔍 Smoke тесты MCP интерфейса"
echo "============================"

# Проверяем, что основной сервер работает
echo "1. Проверяем основной сервер..."
curl -s http://0.0.0.0:8000/health | jq .

echo -e "\n2. Initialize MCP"
curl -s http://127.0.0.1:8080/mcp -H 'Content-Type: application/json' -d \
'{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"clientInfo":{"name":"smoke","version":"0.1.0"},"capabilities":{}}}' | jq

echo -e "\n3. Tools list"
curl -s http://127.0.0.1:8080/mcp -H 'Content-Type: application/json' -d \
'{"jsonrpc":"2.0","id":2,"method":"tools/list"}' | jq

echo -e "\n4. Search -> Get code (как в ТЗ)"
SEARCH=$(curl -s http://127.0.0.1:8080/mcp -H 'Content-Type: application/json' -d \
'{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"search_component","arguments":{"q":"button"}}}')

echo "Search result:"
echo "$SEARCH" | jq

ID=$(echo "$SEARCH" | jq -r '.result.content[0].text' | grep -o 'ID: [0-9]*' | head -1 | cut -d' ' -f2)
if [ ! -z "$ID" ] && [ "$ID" != "null" ]; then
    echo -e "\n5. Getting code for component ID: $ID"
    curl -s http://127.0.0.1:8080/mcp -H 'Content-Type: application/json' -d \
    '{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"get_component_code","arguments":{"id":'$ID',"framework":"nextjs"}}}' | jq
else
    echo -e "\n5. Getting code for component ID: 1 (fallback)"
    curl -s http://127.0.0.1:8080/mcp -H 'Content-Type: application/json' -d \
    '{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"get_component_code","arguments":{"id":1,"framework":"nextjs"}}}' | jq
fi

echo -e "\n🏁 Smoke тесты завершены!"