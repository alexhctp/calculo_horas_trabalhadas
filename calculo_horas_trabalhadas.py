import pandas as pd
from datetime import timedelta
import tkinter as tk
from tkinter import filedialog
import os

# Parte 1: Solicitar que o usuário escolha um arquivo Excel local
root = tk.Tk()
root.withdraw()  # Oculta a janela principal do tkinter

print("Por favor, selecione o arquivo Excel.")
file_path = filedialog.askopenfilename(
    title="Selecione o arquivo Excel",
    filetypes=[("Arquivos Excel", "*.xlsx *.xls"), ("Todos os arquivos", "*.*")]
)

if not file_path:
    print("Nenhum arquivo foi selecionado.")
else:
    fn = os.path.basename(file_path)
    print(f'Usuário selecionou o arquivo "{fn}"')
    df = pd.read_excel(file_path, header=None)

    # Parte 2: Ler o arquivo e calcular a quantidade de horas trabalhadas em um dia.
    # Informações importantes: a coluna B a partir da linha 4 temos as datas e horas.
    # Coluna B é o índice 1 (0-indexed) e linha 4 é o índice 3 (0-indexed)
    time_data = df.iloc[3:, 1].copy() # Seleciona da linha 4 em diante (índice 3) da coluna B (índice 1)

    # Converte para o formato datetime, lidando com possíveis erros de formato
    # O formato esperado é DD/MM/AAAA HH:mm:ss
    time_data = pd.to_datetime(time_data, format='%d/%m/%Y %H:%M:%S', errors='coerce')

    # Remove valores NaT (Not a Time) que podem surgir de conversões com erro
    time_data = time_data.dropna()

    if time_data.empty:
        print("Não foi possível extrair dados de data/hora válidos da coluna B a partir da linha 4.")
    else:
        # Agrupar por dia
        daily_records = time_data.groupby(time_data.dt.date)

        # Lista para armazenar os dados de horas trabalhadas por dia, incluindo início e fim
        daily_hours_worked_list = []

        for day, records in daily_records:
            if len(records) >= 2:
                # Encontra o primeiro e o último registro do dia
                start_time = records.min()
                end_time = records.max()

                # Calcula a diferença total
                total_duration = end_time - start_time

                # Subtrai 1 hora de almoço
                lunch_break = timedelta(hours=1)
                working_duration = total_duration - lunch_break

                # Garante que as horas trabalhadas não sejam negativas
                if working_duration < timedelta(hours=0):
                    working_duration = timedelta(hours=0)

                # Converte para horas decimais
                hours_decimal = working_duration.total_seconds() / 3600

                daily_hours_worked_list.append({
                    'Dias Trabalhados': day,
                    'Hora Início': start_time,
                    'Hora Fim': end_time,
                    'Horas trabalhadas no dia decimal': hours_decimal # Temporariamente armazena o valor decimal
                })
            else:
                print(f"Dia {day}: Não há registros suficientes (pelo menos 2) para calcular as horas trabalhadas.")

        # Parte 3: Consolidar os dados resultantes dos cálculos em uma tabela
        if daily_hours_worked_list:
            result_df = pd.DataFrame(daily_hours_worked_list)

            # Função para formatar horas decimais para 'HHh MMm' - definida aqui para ser usada na semana também
            def format_hours_minutes(decimal_hours):
                if pd.isna(decimal_hours) or decimal_hours < 0:
                    return "0h 0m"
                hours = int(decimal_hours)
                minutes = round((decimal_hours - hours) * 60)
                return f"{hours}h {minutes}m"

            # Formatando o DataFrame de resultados diários
            # Formata a coluna 'Dias Trabalhados' para exibir apenas a data
            result_df['Dias Trabalhados'] = result_df['Dias Trabalhados'].apply(lambda x: x.strftime('%d/%m/%Y'))

            # Formata as colunas 'Hora Início' e 'Hora Fim'
            result_df['Hora Início'] = result_df['Hora Início'].dt.strftime('%H:%M:%S')
            result_df['Hora Fim'] = result_df['Hora Fim'].dt.strftime('%H:%M:%S')

            # Aplica a formatação à coluna de duração
            result_df['Horas trabalhadas no dia formatadas'] = result_df['Horas trabalhadas no dia decimal'].apply(format_hours_minutes)

            # Reordena as colunas para uma melhor apresentação para o resultado diário
            daily_result_df = result_df[['Dias Trabalhados', 'Hora Início', 'Hora Fim', 'Horas trabalhadas no dia formatadas']].copy()
            daily_result_df.rename(columns={'Horas trabalhadas no dia formatadas': 'Horas trabalhadas no dia'}, inplace=True)

            print("\n--- Horas Trabalhadas por Dia ---")
            print(daily_result_df)

            # Segmentação dos intervalos de datas e totalizador de horas trabalhadas por semana
            # Converter 'Dias Trabalhados' de volta para datetime para agrupar por semana
            result_df['Dias Trabalhados'] = pd.to_datetime(result_df['Dias Trabalhados'], format='%d/%m/%Y')

            # Agrupar por semana e somar as horas decimais
            weekly_hours = result_df.groupby(pd.Grouper(key='Dias Trabalhados', freq='W'))['Horas trabalhadas no dia decimal'].sum().reset_index()
            weekly_hours.rename(columns={'Dias Trabalhados': 'Semana Fim'}, inplace=True)

            # Formatar a data de fim da semana e as horas totais da semana
            weekly_hours['Semana Fim'] = weekly_hours['Semana Fim'].dt.strftime('%d/%m/%Y')
            weekly_hours['Total de Horas Semanais'] = weekly_hours['Horas trabalhadas no dia decimal'].apply(format_hours_minutes)

            # Selecionar e reordenar colunas para o resultado semanal
            weekly_result_df = weekly_hours[['Semana Fim', 'Total de Horas Semanais']]

            print("\n--- Total de Horas Trabalhadas por Semana ---")
            print(weekly_result_df)

        else:
            print("Não foi possível calcular as horas trabalhadas para nenhum dia com os dados fornecidos.")