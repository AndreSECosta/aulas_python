import subprocess

def somar(valor1, valor2):
    return valor1 + valor2

def subtrair(valor1, valor2):
    return valor1 - valor2

def multiplicar(valor1, valor2):
    return valor1 * valor2

def dividir(valor1, valor2):
    if valor2 != 0:
        return valor1 / valor2  # retorna inteiro
    else:
        print('Impossível divisão por zero')

continuar = 'S'

while (continuar == 'S'):
    subprocess.run('cls', shell=True)
    print(f'Programa calculadora em Python')
    print(f'Informe os dois valores a serem calculados')

    valorA = float(input("Valor 1: "))
    valorB = float(input("Valor 2: "))

    print('Escolha a operação')
    print(f'1 - Somar')
    print(f'2 - Subtrair')
    print(f'3 - Multiplicar')
    print(f'4 - Dividir')

    operacao = input("Digite a operação: ")
    resultado = None

    if operacao == '1' or operacao == 'Somar':
        resultado = somar(valorA, valorB)
    elif operacao == '2' or operacao == 'Subtrair':
        resultado = subtrair(valorA, valorB)
    elif operacao == '3' or operacao == 'Multiplicar':
        resultado = multiplicar(valorA, valorB)
    elif operacao == '4' or operacao == 'Dividir':
        resultado = dividir(valorA, valorB)

    print(f'O resultado é {resultado:.2f}')

    continuar = input('Deseja continuar? [S/N]')