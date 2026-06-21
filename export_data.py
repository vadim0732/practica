import sqlite3
import pandas as pd
import json
from datetime import datetime

def export_to_csv():
    """Экспорт данных из SQLite в CSV"""
    try:
        # Подключаемся к БД
        conn = sqlite3.connect('db.sqlite3')
        
        # Читаем данные из таблицы задач
        df = pd.read_sql_query("""
            SELECT 
                t.id,
                t.title,
                t.description,
                t.status,
                t.priority,
                t.created_at,
                t.updated_at,
                t.due_date,
                t.completed_at,
                u.username as user_name
            FROM tasks_task t
            LEFT JOIN auth_user u ON t.user_id = u.id
        """, conn)
        
        # Закрываем соединение
        conn.close()
        
        # Преобразуем даты
        date_columns = ['created_at', 'updated_at', 'due_date', 'completed_at']
        for col in date_columns:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors='coerce')
        
        # Сохраняем в CSV
        df.to_csv('tasks_data.csv', index=False, encoding='utf-8-sig')
        print(f"✅ Экспортировано {len(df)} задач в tasks_data.csv")
        
        # Показываем статистику
        print("\n📊 СТАТИСТИКА ДАННЫХ:")
        print(f"Всего задач: {len(df)}")
        print(f"\nСтатусы:")
        print(df['status'].value_counts())
        print(f"\nПриоритеты:")
        print(df['priority'].value_counts())
        print(f"\nПользователи:")
        print(df['user_name'].value_counts())
        
        return df
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return None

def export_to_json():
    """Экспорт данных в JSON"""
    try:
        conn = sqlite3.connect('db.sqlite3')
        conn.row_factory = sqlite3.Row
        
        cursor = conn.cursor()
        cursor.execute("""
            SELECT 
                t.id,
                t.title,
                t.description,
                t.status,
                t.priority,
                t.created_at,
                t.updated_at,
                t.due_date,
                t.completed_at,
                u.username as user_name
            FROM tasks_task t
            LEFT JOIN auth_user u ON t.user_id = u.id
        """)
        
        rows = cursor.fetchall()
        data = []
        for row in rows:
            data.append({
                'id': row['id'],
                'title': row['title'],
                'description': row['description'],
                'status': row['status'],
                'priority': row['priority'],
                'created_at': row['created_at'],
                'updated_at': row['updated_at'],
                'due_date': row['due_date'],
                'completed_at': row['completed_at'],
                'user_name': row['user_name']
            })
        
        conn.close()
        
        with open('tasks_data.json', 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        print(f"✅ Экспортировано {len(data)} задач в tasks_data.json")
        return data
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return None

if __name__ == '__main__':
    print("=" * 60)
    print("🚀 ЭКСПОРТ ДАННЫХ ИЗ DJANGO")
    print("=" * 60)
    
    # Экспортируем в CSV
    df = export_to_csv()
    
    # Экспортируем в JSON
    export_to_json()
    
    print("\n" + "=" * 60)
    print("✅ Готово! Данные сохранены в:")
    print("   📄 tasks_data.csv")
    print("   📄 tasks_data.json")
    print("=" * 60)