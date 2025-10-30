
import random
import argparse
import time

class SnakeLadderGame:
    """
    텍스트 기반 뱀 사다리 게임을 관리하는 클래스.
    """
    def __init__(self, num_players=2, num_snakes=5, num_ladders=5, seed=None):
        """
        게임 초기화.

        :param num_players: 플레이어 수
        :param num_snakes: 뱀의 수
        :param num_ladders: 사다리의 수
        :param seed: 랜덤 시드
        """
        # --- 게임 설정 초기화 ---
        self.board_size = 100  # 보드 크기 (1~100)
        self.num_players = num_players  # 플레이어 수
        self.num_snakes = num_snakes  # 뱀의 수
        self.num_ladders = num_ladders  # 사다리의 수
        
        # --- 플레이어 위치 초기화 ---
        # 각 플레이어의 시작 위치를 1로 설정
        self.player_positions = {i: 1 for i in range(1, self.num_players + 1)}
        
        # --- 뱀과 사다리 위치 초기화 ---
        self.snakes = {}  # 뱀의 시작점(입)과 끝점(꼬리)
        self.ladders = {} # 사다리의 시작점과 끝점
        
        # --- 랜덤 시드 설정 ---
        # 게임의 랜덤성을 제어하기 위해 시드를 설정 (테스트나 재현에 유용)
        if seed is not None:
            random.seed(seed)
            
        # --- 뱀과 사다리 배치 ---
        self._place_snakes_and_ladders()

    def _place_snakes_and_ladders(self):
        """
        보드에 뱀과 사다리를 랜덤하게 배치하는 내부 함수.
        - 뱀은 높은 숫자에서 낮은 숫자로 이동 (머리 > 꼬리)
        - 사다리는 낮은 숫자에서 높은 숫자로 이동 (시작 < 끝)
        - 뱀과 사다리는 서로 겹치거나, 시작/도착 지점에 위치할 수 없음.
        """
        occupied_positions = {1, self.board_size}  # 시작(1)과 끝(100) 지점은 사용하지 않음

        # --- 뱀 배치 ---
        for _ in range(self.num_snakes):
            while True:
                # 뱀의 머리 위치는 11~99 사이에서 랜덤하게 선택
                head = random.randint(11, self.board_size - 1)
                # 뱀의 꼬리 위치는 2부터 머리 위치 -1 사이에서 랜덤하게 선택
                tail = random.randint(2, head - 1)
                # 머리와 꼬리가 이미 차지된 위치가 아니면 뱀을 배치하고 루프 탈출
                if head not in occupied_positions and tail not in occupied_positions:
                    self.snakes[head] = tail
                    occupied_positions.add(head)
                    occupied_positions.add(tail)
                    break
        
        # --- 사다리 배치 ---
        for _ in range(self.num_ladders):
            while True:
                # 사다리 시작 위치는 2~90 사이에서 랜덤하게 선택
                start = random.randint(2, self.board_size - 10)
                # 사다리 끝 위치는 시작 위치 +1 부터 99 사이에서 랜덤하게 선택
                end = random.randint(start + 1, self.board_size - 1)
                # 시작과 끝이 이미 차지된 위치가 아니면 사다리를 배치하고 루프 탈출
                if start not in occupied_positions and end not in occupied_positions:
                    self.ladders[start] = end
                    occupied_positions.add(start)
                    occupied_positions.add(end)
                    break

    def _roll_die(self):
        """주사위를 굴려 1에서 6 사이의 숫자를 반환."""
        return random.randint(1, 6)

    def _print_board(self):
        """
        현재 게임 보드 상태를 10x10 그리드로 출력.
        - Pn: n번 플레이어의 위치
        - S->n: 뱀의 머리, n으로 이동
        - L->n: 사다리 시작, n으로 이동
        """
        print("-" * 60)
        # 100부터 1까지 역순으로 보드를 그리기 위해 reversed 사용
        for row in reversed(range(10)):
            line = []
            # 짝수 줄은 왼쪽에서 오른쪽으로, 홀수 줄은 오른쪽에서 왼쪽으로 번호 매김
            # (실제 뱀 사다리 보드 모양처럼)
            if row % 2 == 0: # 짝수 줄 (0, 2, 4, ...)
                start = row * 10 + 1
                end = start + 10
                cells = range(start, end)
            else: # 홀수 줄 (1, 3, 5, ...)
                start = row * 10 + 10
                end = start - 10
                cells = range(start, end, -1)

            for i in cells:
                cell_str = str(i)
                # 플레이어 위치 표시
                players_on_cell = [f"P{p}" for p, pos in self.player_positions.items() if pos == i]
                if players_on_cell:
                    cell_str = ",".join(players_on_cell)
                # 뱀 머리 위치 표시
                elif i in self.snakes:
                    cell_str = f"S->{self.snakes[i]}"
                # 사다리 시작 위치 표시
                elif i in self.ladders:
                    cell_str = f"L->{self.ladders[i]}"
                
                # 칸 정렬을 위해 5칸으로 맞춤
                line.append(f"{cell_str:>5}")
            
            print(" ".join(line))
        print("-" * 60)

    def play_game(self):
        """
        메인 게임 루프.
        - 모든 플레이어가 돌아가며 주사위를 굴리고 말을 이동.
        - 한 플레이어가 100에 도착하면 게임 종료.
        """
        print("--- 뱀 사다리 게임 시작! ---")
        self._print_board()
        
        current_player = 1
        while True:
            # --- 현재 플레이어 턴 ---
            print(f"
>>> 플레이어 {current_player}의 차례입니다. 주사위를 굴리려면 Enter를 누르세요...")
            input() # 사용자 입력 대기

            # --- 주사위 굴리기 ---
            roll = self._roll_die()
            print(f"플레이어 {current_player}이(가) 주사위를 굴려 {roll}이(가) 나왔습니다.")
            
            current_position = self.player_positions[current_player]
            next_position = current_position + roll

            # --- 승리 조건 확인 ---
            if next_position == self.board_size:
                self.player_positions[current_player] = self.board_size
                self._print_board()
                print(f"
*** 축하합니다! 플레이어 {current_player}이(가) {self.board_size}에 도착하여 승리했습니다! ***")
                break
            # 100을 초과하면 이동하지 않음
            elif next_position > self.board_size:
                print(f"{self.board_size}을(를) 초과하여 이동할 수 없습니다. 현재 위치({current_position})에 머무릅니다.")
            # 일반적인 이동
            else:
                self.player_positions[current_player] = next_position
                print(f"플레이어 {current_player}이(가) {current_position}에서 {next_position}으로 이동합니다.")

                # --- 뱀 또는 사다리 확인 ---
                # 뱀을 만났을 때
                if next_position in self.snakes:
                    destination = self.snakes[next_position]
                    print(f"으악! 뱀을 만났습니다! {next_position}에서 {destination}으로 미끄러집니다.")
                    self.player_positions[current_player] = destination
                # 사다리를 만났을 때
                elif next_position in self.ladders:
                    destination = self.ladders[next_position]
                    print(f"와! 사다리를 찾았습니다! {next_position}에서 {destination}으로 올라갑니다.")
                    self.player_positions[current_player] = destination
            
            # --- 보드 출력 및 다음 턴 준비 ---
            self._print_board()
            
            # 다음 플레이어로 턴 넘기기
            current_player = (current_player % self.num_players) + 1
            time.sleep(0.5) # 게임 진행 속도 조절

def main():
    """
    CLI 인자를 파싱하고 게임을 실행하는 메인 함수.
    --players: 플레이어 수 (기본값 2)
    --snakes: 뱀의 수 (기본값 5)
    --ladders: 사다리 수 (기본값 5)
    --seed: 랜덤 시드 (기본값 없음)
    """
    # --- CLI 인자 파서 설정 ---
    parser = argparse.ArgumentParser(description="텍스트 기반 뱀 사다리 게임")
    parser.add_argument("--players", type=int, default=2, help="플레이어 수 (기본값: 2)")
    parser.add_argument("--snakes", type=int, default=5, help="뱀의 수 (기본값: 5)")
    parser.add_argument("--ladders", type=int, default=5, help="사다리의 수 (기본값: 5)")
    parser.add_argument("--seed", type=int, default=None, help="랜덤 시드 (재현성을 위해 사용)")
    
    args = parser.parse_args()

    # --- 게임 인스턴스 생성 및 실행 ---
    game = SnakeLadderGame(
        num_players=args.players,
        num_snakes=args.snakes,
        num_ladders=args.ladders,
        seed=args.seed
    )
    game.play_game()

# 이 스크립트가 직접 실행될 때만 main() 함수를 호출
if __name__ == "__main__":
    main()

# ======================================================================
#
# 실행 방법 및 사용법:
#
# 1. 기본 실행 (2인용, 뱀 5개, 사다리 5개):
#    python snake_ladder_game.py
#
# 2. 4인용 게임 실행:
#    python snake_ladder_game.py --players 4
#
# 3. 뱀 10개, 사다리 8개로 실행:
#    python snake_ladder_game.py --snakes 10 --ladders 8
#
# 4. 특정 랜덤 시드로 실행 (매번 동일한 뱀/사다리 배치로 게임):
#    python snake_ladder_game.py --seed 123
#
# 5. 모든 옵션 사용:
#    python snake_ladder_game.py --players 3 --snakes 7 --ladders 7 --seed 42
#
# ======================================================================
#
# 예시 출력:
#
# --- 뱀 사다리 게임 시작! ---
# ------------------------------------------------------------
#   100  S->80     98     97     96  L->99     94     93     92     91
#    81     82     83     84     85     86     87     88     89     90
#  S->61     80     79     78     77     76     75     74     73     72
#    61     62     63     64     65     66     67     68     69     70
#    60     59     58     57     56     55     54     53     52     51
#    41     42     43     44     45     46     47     48     49     50
#  S->20     40     39     38     37     36     35     34     33     32
#    21     22     23     24     25     26     27     28     29     30
#    20     19     18     17     16     15     14     13     12     11
#  P1,P2      2   L->18      4      5      6      7      8      9     10
# ------------------------------------------------------------
#
# >>> 플레이어 1의 차례입니다. 주사위를 굴리려면 Enter를 누르세요...
#
# 플레이어 1이(가) 주사위를 굴려 4이(가) 나왔습니다.
# 플레이어 1이(가) 1에서 5으로 이동합니다.
# ------------------------------------------------------------
#   100  S->80     98     97     96  L->99     94     93     92     91
#   ... (보드 생략) ...
#    20     19     18     17     16     15     14     13     12     11
#     P2      2   L->18      4     P1      6      7      8      9     10
# ------------------------------------------------------------
#
# >>> 플레이어 2의 차례입니다. 주사위를 굴리려면 Enter를 누르세요...
#
# ======================================================================
