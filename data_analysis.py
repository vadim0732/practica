import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

# Настройка русского шрифта
plt.rcParams['font.sans-serif'] = ['Arial', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
sns.set_style("whitegrid")

def load_data():
    """Загрузка данных из CSV"""
    try:
        df = pd.read_csv('tasks_data.csv', encoding='utf-8-sig')
        print(f"✅ Загружено {len(df)} задач")
        
        # Преобразуем даты
        for col in ['created_at', 'updated_at', 'due_date', 'completed_at']:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors='coerce')
        
        return df
    except FileNotFoundError:
        print("❌ Файл tasks_data.csv не найден!")
        print("Сначала запусти: python export_data.py")
        return None

def analyze_data(df):
    """Анализ данных"""
    print("\n" + "=" * 60)
    print("📊 АНАЛИЗ ДАННЫХ ПО ЗАДАЧАМ")
    print("=" * 60)
    
    print(f"\n📌 Всего задач: {len(df)}")
    print(f"📌 Пользователей: {df['user_name'].nunique()}")
    
    print("\n📌 СТАТУСЫ:")
    status_map = {'todo': 'Нужно сделать', 'in_progress': 'В процессе', 
                  'done': 'Готово', 'cancelled': 'Отменено'}
    for status, count in df['status'].value_counts().items():
        print(f"   {status_map.get(status, status)}: {count}")
    
    print("\n📌 ПРИОРИТЕТЫ:")
    priority_map = {'low': 'Низкий', 'medium': 'Средний', 
                    'high': 'Высокий', 'critical': 'Критический'}
    for priority, count in df['priority'].value_counts().items():
        print(f"   {priority_map.get(priority, priority)}: {count}")
    
    # Время выполнения
    done = df[df['status'] == 'done']
    if len(done) > 0:
        done['hours'] = (done['completed_at'] - done['created_at']).dt.total_seconds() / 3600
        print(f"\n📌 ВРЕМЯ ВЫПОЛНЕНИЯ (часы):")
        print(f"   Среднее: {done['hours'].mean():.1f}")
        print(f"   Мин: {done['hours'].min():.1f}")
        print(f"   Макс: {done['hours'].max():.1f}")
    
    return done if len(done) > 0 else None

def create_charts(df, done):
    """Создание графиков"""
    print("\n📈 СОЗДАНИЕ ГРАФИКОВ...")
    
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    # 1. Статусы (круговая)
    status_counts = df['status'].value_counts()
    status_labels = {'todo': 'Нужно сделать', 'in_progress': 'В процессе', 
                     'done': 'Готово', 'cancelled': 'Отменено'}
    axes[0, 0].pie(status_counts.values, labels=[status_labels.get(s, s) for s in status_counts.index], 
                   autopct='%1.1f%%', startangle=90)
    axes[0, 0].set_title('Статусы задач', fontsize=14, fontweight='bold')
    
    # 2. Приоритеты (круговая)
    priority_counts = df['priority'].value_counts()
    priority_labels = {'low': 'Низкий', 'medium': 'Средний', 
                       'high': 'Высокий', 'critical': 'Критический'}
    colors = ['#28a745', '#ffc107', '#fd7e14', '#dc3545']
    axes[0, 1].pie(priority_counts.values, labels=[priority_labels.get(p, p) for p in priority_counts.index],
                   colors=colors[:len(priority_counts)], autopct='%1.1f%%', startangle=90)
    axes[0, 1].set_title('Приоритеты задач', fontsize=14, fontweight='bold')
    
    # 3. Динамика по дням
    df['date'] = df['created_at'].dt.date
    daily = df.groupby('date').size()
    axes[1, 0].bar(range(len(daily)), daily.values, color='#007bff')
    axes[1, 0].set_xlabel('Дата')
    axes[1, 0].set_ylabel('Количество задач')
    axes[1, 0].set_title('Динамика создания задач', fontsize=14, fontweight='bold')
    if len(daily) <= 15:
        axes[1, 0].set_xticks(range(len(daily)))
        axes[1, 0].set_xticklabels([str(d) for d in daily.index], rotation=45, ha='right')
    
    # 4. Статус vs Приоритет
    cross = pd.crosstab(df['status'], df['priority'])
    sns.heatmap(cross, annot=True, fmt='d', cmap='YlOrRd', ax=axes[1, 1])
    axes[1, 1].set_title('Статус vs Приоритет', fontsize=14, fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('analysis_report.png', dpi=200, bbox_inches='tight')
    print("✅ График сохранен: analysis_report.png")
    plt.show()

def generate_report(df):
    """Генерация отчета"""
    print("\n" + "=" * 60)
    print("📄 АНАЛИТИЧЕСКИЙ ОТЧЕТ")
    print("=" * 60)
    
    total = len(df)
    done = len(df[df['status'] == 'done'])
    critical = len(df[df['priority'] == 'critical'])
    high = len(df[df['priority'] == 'high'])
    
    print(f"\n✅ ВСЕГО ЗАДАЧ: {total}")
    print(f"✅ ВЫПОЛНЕНО: {done} ({done/total*100:.1f}%)")
    print(f"✅ КРИТИЧЕСКИХ: {critical} ({critical/total*100:.1f}%)")
    print(f"✅ ВЫСОКИЙ ПРИОРИТЕТ: {high} ({high/total*100:.1f}%)")
    
    # Выводы
    print("\n📌 ВЫВОДЫ:")
    if critical > total * 0.2:
        print("   ⚠️ Много критических задач (>20%) - система перегружена!")
    else:
        print("   ✅ Распределение приоритетов сбалансировано")
    
    if done < total * 0.5:
        print("   ⚠️ Меньше 50% задач выполнено - есть зависшие задачи")
    else:
        print("   ✅ Хороший уровень завершенности задач")

def main():
    print("=" * 60)
    print("🚀 АНАЛИЗ ДАННЫХ ПО ЗАДАЧАМ")
    print("=" * 60)
    
    df = load_data()
    if df is None or len(df) == 0:
        print("❌ Нет данных для анализа")
        return
    
    done = analyze_data(df)
    create_charts(df, done)
    generate_report(df)
    
    print("\n" + "=" * 60)
    print("✅ АНАЛИЗ ЗАВЕРШЕН!")
    print("📁 Результаты: analysis_report.png")
    print("=" * 60)

if __name__ == '__main__':
    main()