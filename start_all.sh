#!/bin/bash
# Скрипт для запуска всех компонентов Lea MCP Server

echo "🚀 Запуск Lea MCP Server - Полная демонстрация"
echo "=============================================="

# Проверяем, что основной сервер работает
echo "1. Проверяем основной сервер (0.0.0.0:8000)..."
if curl -s http://0.0.0.0:8000/health > /dev/null; then
    echo "✅ Основной сервер работает"
else
    echo "❌ Основной сервер недоступен на 0.0.0.0:8000"
    echo "   Убедитесь, что ваш MCP сервер запущен"
    exit 1
fi

# Проверяем MCP Gateway
echo -e "\n2. Проверяем MCP Gateway (127.0.0.1:8080)..."
if curl -s http://127.0.0.1:8080/health > /dev/null; then
    echo "✅ MCP Gateway уже работает"
else
    echo "🔧 Запускаем MCP Gateway..."
    nohup python mcp_gateway.py > mcp_gateway.log 2>&1 &
    MCP_PID=$!
    echo "   PID: $MCP_PID"
    sleep 3
    
    if curl -s http://127.0.0.1:8080/health > /dev/null; then
        echo "✅ MCP Gateway запущен успешно"
    else
        echo "❌ Не удалось запустить MCP Gateway"
        exit 1
    fi
fi

# Проверяем Next.js приложение
echo -e "\n3. Проверяем Next.js приложение (localhost:3000)..."
if curl -s http://localhost:3000 > /dev/null; then
    echo "✅ Next.js приложение уже работает"
else
    echo "🔧 Запускаем Next.js приложение..."
    cd lea-e2e
    nohup pnpm dev > ../nextjs.log 2>&1 &
    NEXTJS_PID=$!
    echo "   PID: $NEXTJS_PID"
    cd ..
    
    echo "   Ожидание запуска Next.js..."
    for i in {1..10}; do
        sleep 2
        if curl -s http://localhost:3000 > /dev/null; then
            echo "✅ Next.js приложение запущено успешно"
            break
        fi
        echo "   Попытка $i/10..."
    done
fi

echo -e "\n=============================================="
echo "🎉 Все сервисы запущены!"
echo "=============================================="
echo ""
echo "📊 Статус сервисов:"
echo "   • Основной сервер:  http://0.0.0.0:8000"
echo "   • MCP Gateway:      http://127.0.0.1:8080"  
echo "   • Next.js E2E:      http://localhost:3000"
echo ""
echo "🧪 Запуск тестов:"
echo "   python full_smoke_test.py"
echo ""
echo "🌐 Откройте в браузере:"
echo "   http://localhost:3000 - тестовое приложение"
echo ""
echo "🔧 MCP для IDE/Claude:"
echo "   Endpoint: http://127.0.0.1:8080/mcp"
echo ""
echo "=============================================="