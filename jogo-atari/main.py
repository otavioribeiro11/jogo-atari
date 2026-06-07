# -*- coding: utf-8 -*-
"""
Módulo Principal do Jogo Asteroids.
Inicializa o Pygame, gerencia o ciclo de vida do jogo (loop principal),
controla os estados de jogo (Menu, Jogando, Game Over), desenha a interface,
realiza a detecção de colisões e persistência do recorde (High Score).
"""
import pygame
import sys
import os
import random
from settings import *
from sprites import Player, Asteroid, Laser, Particle
class Game:
    """
    Classe principal que orquestra todo o funcionamento do jogo.
    Gerencia a inicialização, loop principal de eventos, atualização de lógica física
    e renderização gráfica de todos os componentes na tela.
    """
    def __init__(self):
        # Inicializa todos os módulos internos do Pygame (gráficos, fontes, temporizadores, etc.)
        pygame.init()
        
        # Configura a janela de exibição do jogo com base na largura e altura definidas nas configurações
        self.tela = pygame.display.set_mode((LARGURA_TELA, ALTURA_TELA))
        pygame.display.set_caption(TITULO_JOGO)
        
        # Objeto de controle de tempo para limitar a taxa de quadros (FPS)
        self.relogio = pygame.time.Clock()
        
        # Estado inicial do jogo. O jogo possui três estados: 'MENU', 'JOGANDO' e 'GAME_OVER'
        self.estado = 'MENU'
        
        # Inicializa a pontuação do jogador nesta rodada
        self.pontuacao = 0
        
        # Carrega o recorde histórico persistido no arquivo texto
        self.recorde = self.carregar_recorde()
        
        # Grupos de Sprites do Pygame para gerenciar facilmente atualizações e renderizações
        self.todos_sprites = pygame.sprite.Group() # Grupo geral que armazena sprites principais (ex: nave)
        self.asteroides = pygame.sprite.Group()    # Grupo contendo todos os asteroides ativos na tela
        self.lasers = pygame.sprite.Group()        # Grupo contendo todos os projéteis laser em movimento
        self.particulas = pygame.sprite.Group()     # Grupo contendo partículas ativas de explosões
        
        # O jogador (objeto Player) é iniciado como None até o jogo começar de fato
        self.jogador = None
        
        # Guarda o momento (em milissegundos) em que o último asteroide foi gerado (spawned)
        self.ultimo_spawn_asteroide = pygame.time.get_ticks()
        
        # Configuração das fontes de texto retro-futuristas
        # Tenta utilizar a fonte "Courier New". Caso não exista no sistema, o Pygame fallback para a padrão
        self.fonte_titulo = pygame.font.SysFont("Courier New", 54, bold=True)
        self.fonte_hud = pygame.font.SysFont("Courier New", 24, bold=True)
        self.fonte_subtitulo = pygame.font.SysFont("Courier New", 20, bold=False)
        
        # Inicialização do efeito de fundo dinâmico: estrelas em paralaxe
        self.estrelas = []
        self.gerar_estrelas_iniciais()
    def gerar_estrelas_iniciais(self):
        """
        Gera uma lista de estrelas virtuais para o plano de fundo.
        Cada estrela possui posição (X, Y) inicial e velocidades individuais
        para criar uma sensação de profundidade 3D em paralaxe.
        """
        self.estrelas = []
        for _ in range(80):
            self.estrelas.append({
                'x': random.randint(0, LARGURA_TELA),
                'y': random.randint(0, ALTURA_TELA),
                'velocidade': random.uniform(0.5, 2.0), # Estrelas mais rápidas parecem mais próximas
                'tamanho': random.randint(1, 3)         # Estrelas variam de 1 a 3 pixels
            })
    def atualizar_estrelas(self):
        """
        Move as estrelas verticalmente para baixo simulando o avanço
        da nave espacial. Se a estrela passar da borda inferior, reposiciona-a no topo.
        """
        for estrela in self.estrelas:
            estrela['y'] += estrela['velocidade']
            # Reposiciona no topo ao sair da tela para manter a quantidade de estrelas constante
            if estrela['y'] > ALTURA_TELA:
                estrela['y'] = 0
                estrela['x'] = random.randint(0, LARGURA_TELA)
    def desenhar_estrelas(self):
        """
        Desenha as estrelas no plano de fundo. O brilho da estrela
        é calculado proporcionalmente à sua velocidade de movimento.
        """
        for estrela in self.estrelas:
            # Simula opacidade/brilho no formato RGB com tons de cinza baseados na velocidade
            brilho = int(100 + (estrela['velocidade'] * 70))
            cor = (brilho, brilho, brilho)
            pygame.draw.circle(self.tela, cor, (int(estrela['x']), int(estrela['y'])), estrela['tamanho'])
    def carregar_recorde(self):
        """
        Carrega o recorde do arquivo TXT local.
        Retorna 0 se o arquivo não existir ou se houver um erro de formatação.
        """
        if os.path.exists(ARQUIVO_RECORDE):
            try:
                with open(ARQUIVO_RECORDE, 'r') as f:
                    return int(f.read().strip())
            except ValueError:
                return 0
        return 0
    def salvar_recorde(self):
        """
        Grava a pontuação atual como o novo recorde se ela for maior que o recorde salvo.
        """
        if self.pontuacao > self.recorde:
            self.recorde = self.pontuacao
            try:
                with open(ARQUIVO_RECORDE, 'w') as f:
                    f.write(str(self.recorde))
            except Exception as e:
                print(f"Erro ao salvar recorde no disco: {e}")
    def iniciar_novo_jogo(self):
        """
        Inicializa/reinicializa o estado das variáveis, limpando sprites antigos
        para preparar o jogo para uma nova partida.
        """
        self.pontuacao = 0
        
        # Limpa todos os grupos de sprites para remover elementos da partida anterior
        self.todos_sprites.empty()
        self.asteroides.empty()
        self.lasers.empty()
        self.particulas.empty()
        
        # Instancia a nave do jogador e a adiciona ao grupo de gerenciamento
        self.jogador = Player()
        self.todos_sprites.add(self.jogador)
        
        # Ajusta temporizadores de spawn e altera o estado do jogo para 'JOGANDO'
        self.ultimo_spawn_asteroide = pygame.time.get_ticks()
        self.estado = 'JOGANDO'
    def rodar(self):
        """
        Loop principal do jogo (Laço de Execução).
        Roda continuamente processando eventos, atualizando física lógica e renderizando.
        """
        while True:
            # Captura eventos do teclado e do sistema operacional
            self.processar_eventos()
            
            # Executa a lógica correspondente ao estado atual do jogo
            if self.estado == 'MENU':
                self.atualizar_menu()
                self.desenhar_menu()
            elif self.estado == 'JOGANDO':
                self.atualizar_jogo()
                self.desenhar_jogo()
            elif self.estado == 'GAME_OVER':
                self.atualizar_game_over()
                self.desenhar_game_over()
                
            # Limita a taxa de quadros conforme a constante FPS e atualiza a tela
            self.relogio.tick(FPS)
            pygame.display.flip()
    def processar_eventos(self):
        """
        Verifica os eventos em fila do Pygame e reage a eles
        (fechar janela, cliques de teclas únicas).
        """
        for evento in pygame.event.get():
            # Fecha o jogo se clicar no 'X' da janela
            if evento.type == pygame.QUIT:
                self.salvar_recorde()
                pygame.quit()
                sys.exit()
                
            # Verifica cliques de teclas únicas (KeyDown)
            elif evento.type == pygame.KEYDOWN:
                if self.estado == 'MENU':
                    # Pressionar ENTER inicia a partida
                    if evento.key == pygame.K_RETURN:
                        self.iniciar_novo_jogo()
                        
                elif self.estado == 'JOGANDO':
                    # Pressionar Barra de Espaço atira lasers a partir da nave
                    if evento.key == pygame.K_SPACE:
                        if self.jogador:
                            self.jogador.atirar(self.lasers)
                            
                elif self.estado == 'GAME_OVER':
                    # Pressionar 'R' reinicia e 'ESC' retorna ao menu
                    if evento.key == pygame.K_r:
                        self.iniciar_novo_jogo()
                    elif evento.key == pygame.K_ESCAPE:
                        self.estado = 'MENU'
    def atualizar_menu(self):
        """
        Lógica de atualização do menu: atualiza estrelas e partículas de fundo.
        """
        self.atualizar_stars_e_particulas()
    def atualizar_stars_e_particulas(self):
        """
        Helper para atualizar elementos visuais secundários (estrelas e partículas)
        que são comuns a múltiplos estados.
        """
        self.atualizar_estrelas()
        self.particulas.update()
    def atualizar_jogo(self):
        """
        Contém a física geral do jogo ativo:
        - Movimento de estrelas, partículas e todos os sprites.
        - Surgimento (spawn) de asteroides com velocidade/dificuldade progressiva.
        - Detecção de colisões e fim de jogo.
        """
        # Atualiza estrelas e partículas decorativas
        self.atualizar_stars_e_particulas()
        
        # Atualiza a física de todos os sprites no jogo (Player, Lasers e Asteroides)
        self.todos_sprites.update()
        self.lasers.update()
        self.asteroides.update()
        
        # 1. Spawn Progressivo de Asteroides
        # O intervalo de spawn diminui de forma mais lenta: a cada 1000 pontos, reduz em 200ms.
        # O limite mínimo do spawn_interval foi aumentado para 800ms para evitar congestionamento na tela.
        spawn_interval = max(800, INTERVALO_SPAWN_ASTEROIDE - (self.pontuacao // 1000) * 200)
        
        agora = pygame.time.get_ticks()
        if agora - self.ultimo_spawn_asteroide >= spawn_interval:
            self.ultimo_spawn_asteroide = agora
            
            # As velocidades mínima e máxima aumentam gradativamente de forma mais suave conforme a pontuação sobe.
            # A cada 1000 pontos, a velocidade aumenta em 0.3 (mínima) e 0.4 (máxima) pixels por frame.
            vel_min = min(4.5, VELOCIDADE_ASTEROIDE_MIN + (self.pontuacao / 1000.0) * 0.3)
            vel_max = min(7.5, VELOCIDADE_ASTEROIDE_MAX + (self.pontuacao / 1000.0) * 0.4)
            
            novo_asteroide = Asteroid(vel_min, vel_max)
            self.asteroides.add(novo_asteroide)
            
        # 2. Verificação de Asteroide atingindo o fundo da tela (Game Over)
        # Se qualquer asteroide ultrapassar o limite de altura da tela, ativa a condição de derrota
        for asteroide in self.asteroides:
            if asteroide.rect.top >= ALTURA_TELA:
                # Cria efeito de impacto no fundo antes do Game Over
                self.criar_explosao(asteroide.rect.centerx, ALTURA_TELA - 5, COR_ASTEROIDE, 25)
                self.acionar_game_over()
                return
        # 3. Colisão de Lasers vs Asteroides
        # Utiliza detecção de colisão por retângulos entre dois grupos de sprites
        # Configurado para deletar (True) o asteroide e deletar (True) o laser atingido
        colisoes_laser = pygame.sprite.groupcollide(self.asteroides, self.lasers, True, True)
        for asteroide_atingido in colisoes_laser:
            # Incrementa a pontuação
            self.pontuacao += 100
            
            # Gera faíscas neon na coordenada da explosão
            pos_x = asteroide_atingido.rect.centerx
            pos_y = asteroide_atingido.rect.centery
            self.criar_explosao(pos_x, pos_y, COR_ASTEROIDE, 15)
            self.criar_explosao(pos_x, pos_y, COR_LASER, 5)
        # 4. Colisão da Nave vs Asteroides (Game Over)
        if self.jogador:
            # Verifica se o jogador colidiu com algum asteroide ativo
            colisoes_jogador = pygame.sprite.spritecollide(self.jogador, self.asteroides, True)
            if colisoes_jogador:
                # Cria uma grande explosão neon de faíscas ciano e rosa na posição da nave
                self.criar_explosao(self.jogador.rect.centerx, self.jogador.rect.centery, COR_NAVE, 40)
                self.criar_explosao(self.jogador.rect.centerx, self.jogador.rect.centery, COR_ASTEROIDE, 20)
                
                # Remove o jogador e encerra a partida
                self.jogador.kill()
                self.jogador = None
                self.acionar_game_over()
    def acionar_game_over(self):
        """
        Salva o recorde local e altera o estado do jogo para GAME_OVER.
        """
        self.salvar_recorde()
        self.estado = 'GAME_OVER'
    def criar_explosao(self, x, y, cor, quantidade):
        """
        Cria e adiciona múltiplas partículas na posição (x, y) com a cor correspondente.
        """
        for _ in range(quantidade):
            particula = Particle(x, y, cor)
            self.particulas.add(particula)
    def atualizar_game_over(self):
        """
        Lógica de atualização do estado de Game Over: atualiza estrelas e partículas.
        """
        self.atualizar_stars_e_particulas()
    def desenhar_menu(self):
        """
        Desenha a tela do menu principal com visual neon retrô.
        """
        self.tela.fill(COR_FUNDO)
        self.desenhar_estrelas()
        self.particulas.draw(self.tela)
        
        # Desenha linhas neon decorativas para compor o fundo estético retro-grid
        pygame.draw.line(self.tela, COR_GRID, (0, 100), (LARGURA_TELA, 100), 2)
        pygame.draw.line(self.tela, COR_GRID, (0, 500), (LARGURA_TELA, 500), 2)
        
        # Cria as superfícies de texto para o título principal do jogo
        surf_titulo = self.fonte_titulo.render("ASTEROIDS", True, COR_NAVE)
        surf_sub = self.fonte_titulo.render("NEON", True, COR_ASTEROIDE)
        
        # Centraliza os textos na tela
        rect_titulo = surf_titulo.get_rect(center=(LARGURA_TELA // 2, ALTURA_TELA // 2 - 80))
        rect_sub = surf_sub.get_rect(center=(LARGURA_TELA // 2, ALTURA_TELA // 2 - 20))
        
        # Efeito de sombra brilhante por sobreposição (deslocando o texto levemente)
        for dx, dy in [(-2, -2), (2, 2), (-2, 2), (2, -2)]:
            sombra_t = self.fonte_titulo.render("ASTEROIDS", True, (0, 150, 150))
            sombra_s = self.fonte_titulo.render("NEON", True, (150, 10, 80))
            self.tela.blit(sombra_t, rect_titulo.move(dx, dy))
            self.tela.blit(sombra_s, rect_sub.move(dx, dy))
            
        # Renderiza o título definitivo na tela
        self.tela.blit(surf_titulo, rect_titulo)
        self.tela.blit(surf_sub, rect_sub)
        
        # Instruções de jogabilidade do menu
        txt_play = self.fonte_subtitulo.render("PRESSIONE ENTER PARA JOGAR", True, COR_TEXTO)
        txt_controles = self.fonte_subtitulo.render("SETAS: MOVER   |   ESPACO: ATIRAR", True, (150, 150, 150))
        
        self.tela.blit(txt_play, txt_play.get_rect(center=(LARGURA_TELA // 2, ALTURA_TELA // 2 + 80)))
        self.tela.blit(txt_controles, txt_controles.get_rect(center=(LARGURA_TELA // 2, ALTURA_TELA // 2 + 130)))
        
        # Exibe o recorde atual
        txt_recorde = self.fonte_hud.render(f"RECORD: {self.recorde:06d}", True, COR_LASER)
        self.tela.blit(txt_recorde, txt_recorde.get_rect(center=(LARGURA_TELA // 2, ALTURA_TELA - 40)))
    def desenhar_jogo(self):
        """
        Desenha o HUD e todos os elementos de jogabilidade ativos.
        """
        # Limpa o fundo da tela com a cor escura do espaço sideral
        self.tela.fill(COR_FUNDO)
        
        # Desenha as estrelas dinâmicas
        self.desenhar_estrelas()
        
        # Desenha todos os sprites contidos nos respectivos grupos de renderização
        self.todos_sprites.draw(self.tela)
        self.lasers.draw(self.tela)
        
        # Os asteroides desenham suas formas vetoriais individualmente
        for asteroide in self.asteroides:
            self.tela.blit(asteroide.image, asteroide.rect)
            
        # Desenha as partículas decorativas de explosões
        self.particulas.draw(self.tela)
        
        # Desenha as informações textuais do HUD (Pontuação e Recorde)
        txt_pontos = self.fonte_hud.render(f"SCORE: {self.pontuacao:06d}", True, COR_TEXTO)
        txt_rec = self.fonte_hud.render(f"HI-SCORE: {self.recorde:06d}", True, COR_LASER)
        
        # Posiciona os textos nas extremidades do HUD
        self.tela.blit(txt_pontos, (20, 20))
        self.tela.blit(txt_rec, (LARGURA_TELA - txt_rec.get_width() - 20, 20))
        
        # Desenha uma linha fina separadora entre o HUD superior e a área de jogo
        pygame.draw.line(self.tela, COR_GRID, (0, 60), (LARGURA_TELA, 60), 1)
    def desenhar_game_over(self):
        """
        Desenha a tela de fim de jogo exibindo estatísticas e opções de retorno.
        """
        self.tela.fill(COR_FUNDO)
        self.desenhar_estrelas()
        self.particulas.draw(self.tela)
        
        # Renderiza o aviso "GAME OVER"
        txt_gameover = self.fonte_titulo.render("GAME OVER", True, COR_ASTEROIDE)
        rect_go = txt_gameover.get_rect(center=(LARGURA_TELA // 2, ALTURA_TELA // 2 - 80))
        
        # Renderiza o efeito de brilho/sombra do Game Over
        for dx, dy in [(-2, -2), (2, 2), (-2, 2), (2, -2)]:
            sombra = self.fonte_titulo.render("GAME OVER", True, (120, 10, 50))
            self.tela.blit(sombra, rect_go.move(dx, dy))
        self.tela.blit(txt_gameover, rect_go)
        
        txt_score = self.fonte_hud.render(f"PONTUACAO FINAL: {self.pontuacao}", True, COR_TEXTO)
        self.tela.blit(txt_score, txt_score.get_rect(center=(LARGURA_TELA // 2, ALTURA_TELA // 2 + 10)))
        
        # Verifica se superou o recorde e parabeniza o jogador
        if self.pontuacao >= self.recorde and self.pontuacao > 0:
            txt_novo_recorde = self.fonte_hud.render("NOVO RECORDE ALCANCADO!", True, COR_LASER)
            self.tela.blit(txt_novo_recorde, txt_novo_recorde.get_rect(center=(LARGURA_TELA // 2, ALTURA_TELA // 2 + 50)))
        else:
            txt_record = self.fonte_hud.render(f"RECORDE ATUAL: {self.recorde}", True, COR_LASER)
            self.tela.blit(txt_record, txt_record.get_rect(center=(LARGURA_TELA // 2, ALTURA_TELA // 2 + 50)))
            
        # Instruções pós-jogo
        txt_restart_ask = self.fonte_hud.render("DESEJA JOGAR NOVAMENTE?", True, COR_NAVE)
        txt_retry = self.fonte_subtitulo.render("PRESSIONE R PARA RECOMENCAR", True, COR_TEXTO)
        txt_menu = self.fonte_subtitulo.render("PRESSIONE ESC PARA VOLTAR AO MENU", True, (150, 150, 150))
        
        self.tela.blit(txt_restart_ask, txt_restart_ask.get_rect(center=(LARGURA_TELA // 2, ALTURA_TELA // 2 + 100)))
        self.tela.blit(txt_retry, txt_retry.get_rect(center=(LARGURA_TELA // 2, ALTURA_TELA // 2 + 140)))
        self.tela.blit(txt_menu, txt_menu.get_rect(center=(LARGURA_TELA // 2, ALTURA_TELA // 2 + 180)))
if __name__ == '__main__':
    # Cria a instância principal do jogo
    jogo = Game()
    # Executa o loop infinito do jogo
    jogo.rodar()
# melhoria de jogabilidade
