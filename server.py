import socket
import threading

HOST = "0.0.0.0"
PORT = 5001

jogadores = []
mao_jogadas = {}

def determinar_vencedor(jogada1, jogada2):
    if jogada1 == jogada2:
        return "Empate!"
    if (jogada1 == "pedra" and jogada2 == "tesoura") or \
       (jogada1 == "papel" and jogada2 == "pedra") or \
       (jogada1 == "tesoura" and jogada2 == "papel"):
        return "Jogador 1 venceu!"
    return "Jogador 2 venceu!"

def lidar_com_jogador(conexao, endereco, id_jogador):
    global mao_jogadas
    conexao.sendall(b"Digite sua jogada (pedra, papel ou tesoura):\n")

    while True:
        try:
            dados = conexao.recv(1024).decode().strip().lower()
            if not dados:
                break

            if dados not in ["pedra", "papel", "tesoura"]:
                conexao.sendall(b"Jogada invalida! Escolha pedra, papel ou tesoura:\n")
                continue

            mao_jogadas[conexao] = dados
            print(f"Jogador {id_jogador} escolheu {dados}")

            if len(mao_jogadas) == 2:
                jogada1 = mao_jogadas[jogadores[0]]
                jogada2 = mao_jogadas[jogadores[1]]
                resultado = determinar_vencedor(jogada1, jogada2)

                jogadores[0].sendall(
                    f"Você escolheu {jogada1}. O outro escolheu {jogada2}. Resultado: {resultado}\n".encode()
                )
                jogadores[1].sendall(
                    f"Você escolheu {jogada2}. O outro escolheu {jogada1}. Resultado: {resultado}\n".encode()
                )

                mao_jogadas = {}
                jogadores[0].sendall(b"Digite sua jogada (pedra, papel ou tesoura):\n")
                jogadores[1].sendall(b"Digite sua jogada (pedra, papel ou tesoura):\n")

        except Exception as e:
            print(f"[ERRO] {e}")
            break

    conexao.close()
    print(f"Jogador {id_jogador} desconectou.")


def main():
    servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    servidor.bind((HOST, PORT))
    servidor.listen()

    print(f"[SERVIDOR INICIADO] Aguardando conexões em {HOST}:{PORT}")

    id_jogador = 1
    while True:
        conexao, endereco = servidor.accept()
        if len(jogadores) >= 2:
            conexao.sendall(b"Servidor cheio! Tente novamente mais tarde.\n")
            conexao.close()
            continue

        jogadores.append(conexao)
        print(f"Jogador {id_jogador} conectado: {endereco}")

        thread = threading.Thread(target=lidar_com_jogador, args=(conexao, endereco, id_jogador))
        thread.start()

        id_jogador += 1

if __name__ == "__main__":
    main()